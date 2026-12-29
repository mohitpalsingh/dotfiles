"""Offline gates and accounting for managed Codex runs."""
import json,subprocess as sp,tempfile,os,math,re
from pathlib import Path
from collections import Counter

def charge(u,rates):
    i,c,o=[u[k] for k in ('input_tokens','cached_input_tokens','output_tokens')]
    if not (all(type(n)==int and n>=0 for n in (i,c,o)) and c<=i and i+o and len(rates)==3 and all(math.isfinite(x) and x>=0 for x in rates)):
        raise ValueError('invalid billing inputs')
    return (i-c)*rates[0]+c*rates[1]+o*rates[2]

def validate(doc,rc):
    if set(doc)!={'passed','failed','skipped'} or doc['skipped']:
        raise SystemExit('Incomplete or skipped tests')
    ids=doc['passed']+doc['failed']
    if not ids or len(set(ids))!=len(ids) or not all(ids) or rc!=int(bool(doc['failed'])):
        raise SystemExit('Missing, duplicate or inconsistent tests')
    return set(ids),set(doc['failed'])

def parse_go(out,rc):
    doc=dict(passed=[],failed=[],skipped=[])
    runs=[]
    package=[]
    for line in out.splitlines():
        event=json.loads(line)
        action=event['Action']
        if action in ('build-fail','build-output') or event.get('FailedBuild'):
            raise SystemExit('Build diagnostics require inspection')
        if action=='run':runs.append(event['Test'])
        if action in ('pass','fail','skip'):
            if 'Test' in event:
                doc[{'pass':'passed','fail':'failed','skip':'skipped'}[action]].append(event['Test'])
            else:package.append(action)
    if package!=[('fail' if rc else 'pass')] or Counter(runs)!=Counter(sum(doc.values(),[])):
        raise SystemExit('Incomplete Go test stream')
    return validate(doc,rc)

def verdict(doc):
    findings=doc['blocking_findings']
    if doc['verdict'] not in ('pass','fix','blocked') or (doc['verdict']=='fix')!=bool(findings):
        raise SystemExit('Unsupported reviewer decision')
    for f in findings:
        if not all(isinstance(f.get(k),str) and f[k].strip() for k in ('input','expected','oracle','observed')):
            raise SystemExit('Incomplete finding')
    return doc['verdict']

def git(*args):return sp.check_output(['git',*args])
def object_schema(**fields):
    return dict(type='object',properties=fields,required=list(fields),additionalProperties=False)

STRING={'type':'string'}
ORACLE=object_schema(
    verdict=dict(type='string',enum=['pass','fix','blocked']),
    summary=STRING,
    blocking_findings=dict(type='array',items=object_schema(
        input=STRING,expected=STRING,oracle=STRING,observed=STRING)),
    coverage_notes=dict(type='array',items=STRING))

def sanitize(value):
    if isinstance(value,list): return [sanitize(v) for v in value]
    if isinstance(value,dict): return {k:sanitize(v) for k,v in value.items()}
    value=re.sub(r'(?ims)^\s*(?:user|assistant|system|developer|tool)\s*:.*','[transcript omitted]',value)
    value=re.sub(r'(?is)-----BEGIN [^-]*PRIVATE KEY-----.*?(?:-----END [^-]*PRIVATE KEY-----|$)','[redacted]',value)
    value=re.sub(r'(?i)(?:bearer\s+|(?:password|secret|authorization|cookie|(?:api[_-]?)?key|token)["\x27 ]*[:=]\s*["\x27 ]*)(?:bearer\s+)?[^\s,"\x27}]+','[redacted]',value)
    return re.sub(r'(?:sk-|gh[pousr]_|github_pat_|xox[baprs]-)[\w-]+|/(?:Users|home)/[^/\s]+|https?://[^/\s]+@','[redacted]',value)


import time, tomllib, contextlib

@contextlib.contextmanager
def tools(review=False):
    proxy=Path(os.environ.get('GOMODCACHE') or Path(os.environ.get('GOPATH') or Path.home()/'go')/'pkg/mod')/'cache/download'
    with tempfile.TemporaryDirectory(prefix='.flow-',dir=Path.cwd()) as tmp:
        env=dict(GOPROXY=proxy.resolve().as_uri() if proxy.is_dir() else 'off',
                 GOTOOLCHAIN='local',GOENV='off',GOMAXPROCS='2',GONOPROXY='none',
                 GIT_OPTIONAL_LOCKS='0',GIT_TRACE2_EVENT='0',GIT_CONFIG_COUNT='2',
                 GIT_CONFIG_KEY_0='core.fsmonitor',GIT_CONFIG_VALUE_0='false',
                 GIT_CONFIG_KEY_1='trace2.eventTarget',GIT_CONFIG_VALUE_1='0')
        for key in ('HOME','GOCACHE','GOMODCACHE','GOPATH','TMPDIR','GOTMPDIR'):
            d=Path(tmp)/key.lower()
            d.mkdir()
            env[key]=str(d)
        if review and os.sys.platform=='darwin':
            # Skip /usr/bin/git's xcrun cache writes in the read-only sandbox.
            developer=sp.check_output(['/usr/bin/xcode-select','-p'],text=True).strip()
            bin_dir=Path(developer)/'usr/bin'
            if (bin_dir/'git').is_file():env['PATH']=str(bin_dir)+os.pathsep+os.environ['PATH']
        yield env

def profile(env):
    args=['-a','never','--disable','shell_snapshot','--enable','omit_skill_descriptions',
          '-c','allow_login_shell=false']
    cfg=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'config.toml'
    if cfg.is_file():
        for name in tomllib.loads(cfg.read_text()).get('mcp_servers',{}):
            if not re.fullmatch('[A-Za-z0-9_-]+',name):continue
            args+=['-c','mcp_servers.'+name+'.enabled=false']
    for k,v in env.items():
        args+=['-c','shell_environment_policy.set.'+k+'='+json.dumps(v)]
    return args

def clean(x):
    if isinstance(x,dict):
        return {k:'[redacted]' if re.search('password|secret|token|cookie|authorization|api.key|prompt|transcript|messages|^env$',k,re.I)
                else clean(v) for k,v in x.items()}
    if isinstance(x,list):return [clean(v) for v in x]
    if isinstance(x,str):
        return sanitize(re.sub(r'(?i)--(?:token|password|secret|api-key)\s+(?:"[^"]*"|\S+)','[redacted]',x))
    return x

class Audit:
    def __init__(self):
        self.by_id={}
        self.previous=None
        self.failed=False

    def record(self,event):
        if isinstance(event,dict):
            item=event.get('item') or {}
            key=item.get('id') or event.get('item_id') or event.get('call_id')
            if item.get('command'):
                self.by_id[key]=self.previous=item['command']
            if event.get('type') not in ('error','turn.failed','item.failed') and not event.get('error') and not (
                    item.get('exit_code') or item.get('status')=='failed' or item.get('error')):
                return
            command=self.by_id.get(key,self.previous)
        else:
            command=self.previous
        if re.search(r'rejected.{0,20}approval|approval (?:request failed|denied)|sandbox[ _]?(?:denied|violation)|operation[ _]not[ _]permitted|permission denied',str(event),re.I):
            warning=isinstance(event,str) and 'WARN codex_sandboxing::violation:' in event and 'path=unknown' in event
            self.failed |= not warning
            print(json.dumps(clean(dict(kind='sandbox_warning' if warning else 'rejection',
                                      command=command,payload=event))),flush=True)

class Budget:
    def __init__(self,args=None):
        self.args=args
        self.calls=self.tokens=self.cost=0
        self.complete=True
        self.rates=json.loads(args.rates.read_text()) if args and args.rates else None
        self.reset()

    def reset(self):
        self.turns=self.spent=0

    def check(self,before=False):
        for name,n in [('calls',self.calls),('tokens',self.tokens),
                       ('attempt_turns',self.turns),('attempt_tokens',self.spent)]:
            limit=getattr(self.args,'max_'+name,None)
            if limit is not None and (n>limit or before and n==limit or
                                      'tokens' in name and not self.complete):
                raise SystemExit('budget_exceeded: '+name)

    def start(self,model):
        self.check(True)
        if self.rates is not None:
            prices=self.rates[model]
            if isinstance(prices,dict):prices=[prices[k] for k in ('fresh_input','cached_input','output')]
            charge(dict(input_tokens=1,cached_input_tokens=0,output_tokens=0),prices)
            self.prices=prices
        self.calls+=1
        self.turns+=1
        return time.monotonic()

    def finish(self,start,model,role,status,usage):
        row=dict(kind='call',model=model,role=role,call=self.calls,exit_status=status,
                 elapsed_s=round(time.monotonic()-start,4))
        try:
            if not usage:raise ValueError
            for u in usage:charge(u,[1,1,1])
            i,c,o=[sum(u[k] for u in usage) for k in ('input_tokens','cached_input_tokens','output_tokens')]
            self.tokens+=i+o
            self.spent+=i+o
            row.update(fresh_input_tokens=i-c,cached_input_tokens=c,output_tokens=o,total_tokens=i+o)
            if self.rates is not None:
                row['cost']=sum(charge(u,self.prices) for u in usage)/1_000_000
                self.cost+=row['cost']
        except (KeyError,TypeError,ValueError):
            self.complete=False
            row['usage']='unknown'
        print(json.dumps(row),flush=True)
        self.check()

def review(raw):
    doc=json.loads(raw)
    if (not isinstance(doc,dict) or set(doc)!=set(ORACLE['required'])
        or not isinstance(doc['summary'],str) or not doc['summary'].strip()
        or not isinstance(doc['blocking_findings'],list)
        or not all(isinstance(f,dict) and set(f)=={'input','expected','observed','oracle'}
                   for f in doc['blocking_findings'])
        or not isinstance(doc['coverage_notes'],list)
        or not all(isinstance(n,str) and n.strip() for n in doc['coverage_notes'])):
        raise SystemExit('Malformed review')
    verdict(doc)
    for note in doc['coverage_notes']:
        if re.search(r'data loss|loses |drops |corrupts? |truncates? |violates? |invariant (?:failure|violation)|overwrites? |deletes? ',note,re.I):
            raise SystemExit('Possible defect in coverage notes. Inspect.')
    return doc

def packet(check,log):
    args=['--no-ext-diff','--no-textconv']
    data=git('diff',*args,'HEAD','--')[:48001]
    for name in git('ls-files','--others','--exclude-standard','-z').split(b'\0')[:-1]:
        if len(data)>48000:break
        p=Path(os.fsdecode(name))
        data+=b'\nNEW '+name+b'\n'
        if p.is_symlink():data+=os.readlink(name)
        elif p.is_file():
            with p.open('rb') as f:data+=f.read(48001)
    return json.dumps(clean(dict(command=check,exit=0,output_tail=log[-3000:],
                                 diff=data[:48000].decode(errors='replace'),partial=len(data)>48000)))

def files():
    return {os.fsdecode(n) for n in git('ls-files','--cached','--others','--exclude-standard','-z').split(b'\0')[:-1]}

def read(name):
    p=Path(name)
    if not p.is_file() or p.resolve()!=Path.cwd()/name:raise SystemExit('Regular files only: '+name)
    return p.read_bytes()

def tests():
    return {n:read(n) for n in files() if re.search(r'(_test\.go|test_.*\.py|_test\.py|\.(test|spec)\.[jt]sx?|\.rs)$',Path(n).name)}

class Frozen:
    """Single-package Go repairs in small dedicated checkouts."""
    def __init__(self,check,sandbox):
        if check[:2]!=['go','test'] or '-json' not in check or '-count=1' not in check:
            raise SystemExit('Use go test -json -count=1 for --repair')
        self.check=sandbox+check
        self.seed={n:read(n) for n in files()}
        self.ids,self.red=self.report(self.seed)
        if not self.red:raise SystemExit('No red test')

    def report(self,tree):
        with tempfile.TemporaryDirectory() as d, contextlib.chdir(d):
            for name,body in tree.items():
                p=Path(name)
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(body)
            with tools() as env:
                r=sp.run(self.check,capture_output=True,timeout=600,
                         env=dict(os.environ,**env,CODEX_HOME=os.environ.get('CODEX_HOME',str(Path.home()/'.codex')),
                                  GOWORK='off',GOFLAGS='-mod=readonly'))
            self.log=r.stdout.decode(errors='replace')
            if r.stderr:print(clean(r.stderr.decode(errors='replace')[-1200:]))
            return parse_go(r.stdout,r.returncode)

    def green(self,required=0):
        now={n:read(n) for n in files()}
        for n,b in self.seed.items():
            if n not in now or (not n.endswith('.go') or n.endswith('_test.go')) and now[n]!=b:
                raise SystemExit('Changed locked file '+n)
        extra=now.keys()-self.seed.keys()
        if any(not n.endswith('_test.go') for n in extra):raise SystemExit('Unexpected new files')
        original={n:now[n] for n in self.seed}
        ids,failed=self.report(original)
        if self.ids!=ids:raise SystemExit('Test IDs changed')
        if failed:return False
        if required and any(now.get(n)!=b for n,b in self.previous.items() if n.endswith('_test.go')):
            raise SystemExit('Changed previous regression')
        if extra or required:
            ids,failed=self.report(now)
            if failed or not self.ids<=ids:return False
            if required:
                passed_log=self.log
                old,bad=self.report({**self.previous,**{n:now[n] for n in extra}})
                if old!=ids or bad & self.ids or len(bad-self.previous_ids)<required:
                    raise SystemExit('Missing red-to-green retry regression')
                self.log=passed_log
        self.previous,self.previous_ids=now,ids
        return True
