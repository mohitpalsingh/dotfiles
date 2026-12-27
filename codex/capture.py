"""Observe named test results. Never execute shell text or persist logs."""
import datetime, fcntl, hashlib, json, os, re, shlex, subprocess, tempfile, time
from pathlib import Path
from urllib.parse import unquote, urlsplit

EXT={'unittest':('.py','.pyi','.toml'), 'pytest':('.py','.pyi','.toml','.ini'),
     'go':('.go','.mod','.sum','.work'), 'rust':('.rs','.toml','.lock')}
IDENT=r'[A-Za-z_][A-Za-z_0-9]*'
DOTTED=IDENT+r'(?:\.'+IDENT+r')+'
PYTEST=r'(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.py(?:::'+IDENT+r')+'
CARGO=IDENT+r'(?:::'+IDENT+r')*'
ROOT=Path.home()/'.local/state/codex-evals'
def key(value):
    return hashlib.sha256(os.fsencode(value)).hexdigest()

def transcript(data,root):
    path=data.get('transcript_path')
    turn=data.get('turn_id')
    sid=data.get('session_id')
    if not (path and turn and sid):
        return
    p=Path(path)
    home=Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex')
    if not p.name.endswith(str(sid)+'.jsonl') or not p.resolve().is_relative_to((home/'sessions').resolve()) or not p.is_file():
        return
    calls={}
    with p.open('rb') as f:
        size=f.seek(0,2)
        f.seek(max(0,size-8*1024*1024))
        for raw in f:
            if (b'CommandExecution' not in raw and b'custom_tool_call' not in raw) or len(raw)>1024*1024:
                continue
            try:
                row=json.loads(raw)
                d=row['payload']
                if row['type']=='response_item' and d.get('internal_chat_message_metadata_passthrough',{}).get('turn_id')==turn:
                    if d.get('type')=='custom_tool_call' and d.get('name')=='exec':
                        source=d.get('input','')
                        if source.count('tools.exec_command(')!=1:continue
                        # Only a single literal invocation. Never evaluate tool source.
                        m=re.search(r"""tools\.exec_command\(\s*\{\s*cmd\s*:\s*(['"`])([^'"`\\\\\n]{1,512})\1""",source)
                        if not m:continue
                        if 'workdir' in source:
                            wd=re.search(r"""workdir\s*:\s*(['"`])([^'"`\\\\\n]+)\1""",source)
                            if not wd or Path(wd[2]).resolve()!=root:continue
                        calls[d['call_id']]=m[2]
                    if d.get('type')=='custom_tool_call_output' and d.get('call_id') in calls:
                        command=calls.pop(d['call_id'])
                        for block in d['output']:
                            text=block.get('text','')
                            if not text.startswith('{'):continue
                            result=json.loads(text)
                            if 'chunk_id' in result and 'exit_code' in result:
                                yield datetime.datetime.fromisoformat(row['timestamp']).timestamp(),command,result['exit_code'],result.get('output','')
                    continue
                if row['type']!='event_msg'  or d.get('type')!='item_completed' or d.get('turn_id')!=turn:
                    continue
                item=d['item']
                if item['type']!='CommandExecution' or item['status'] not in ('failed','completed'):
                    continue
                cwd=item['cwd']
                if cwd.startswith('file://'):
                    cwd=unquote(urlsplit(cwd).path)
                if Path(cwd).resolve()!=root:
                    continue
                moment=datetime.datetime.fromisoformat(row['timestamp']).timestamp()
                yield moment,item['command'],item['exit_code'],item.get('aggregated_output','')
            except (ValueError,TypeError,KeyError,AttributeError):
                continue

def parse(cmd,rc,out):
    if type(rc)!=int or not isinstance(out,str) or len(out)>500000:
        return
    if isinstance(cmd,list) and len(cmd)==3 and cmd[1] in ('-c','-lc') and Path(cmd[0]).name in ('sh','bash','zsh'):
        cmd=cmd[-1]
    if isinstance(cmd,str):
        if rc==0 and '&&' in cmd and len(cmd)<=1024:
            runs=cmd.split('&&')
            if len(runs)<=4 and all(re.fullmatch(r'python3? (?:-B )?-m unittest (?:discover -v|-v(?: [A-Za-z_][A-Za-z_0-9.]*)?)',run.strip()) for run in runs):
                if len(re.findall(r'^OK$',out,re.M))==len(runs):
                    for test in sorted(set(re.findall(r'^\w+ \(('+DOTTED+r')\) \.\.\. ok$',out,re.M))):
                        yield 'unittest',test,True
            return
        # A read of a single root-level test may precede its failing run.
        if rc==1:
            cmd=re.sub(r'^cat (?:test_[A-Za-z0-9_]+[.]py|[A-Za-z0-9_]+_test[.]go) *(?:;|&&) *','',cmd)
        if len(cmd)>1024 or re.search(r'[;&|<>\n`$]',cmd):
            return
        try: cmd=shlex.split(cmd)
        except ValueError: return
    if not cmd or not isinstance(cmd,list) or not all(isinstance(v,str) for v in cmd):
        return
    if cmd[0] in ('codex-evals','~/.local/bin/codex-evals',str(Path.home()/'.local/bin/codex-evals')) and cmd[1:2]==['prove'] and cmd[3:4]==['--']:
        cmd=cmd[4:]
    if not cmd: return
    cmd=cmd.copy()
    if cmd[0] in ('python','python3'):
        if cmd[1:2]==['-B']: del cmd[1]
        if cmd[1:2]!=['-m']: return
        cmd=cmd[2:]
    if not cmd: return
    out=re.sub(r'\x1b\[[0-9;]*m','',out)
    tokens=cmd[1:]
    selected=[v for v in tokens if not v.startswith('-')]
    if cmd[0]=='unittest':
        if any(x.startswith('-') and x not in ('-v','-q','-f','--verbose','--failfast') for x in tokens):return
        if rc==1 and re.search(r'^FAILED \(.*failures=[1-9]',out,re.M):
            for test in re.findall(r'^FAIL: \w+ \(('+DOTTED+r')\)',out,re.M):
                yield 'unittest',test,False
        elif rc==0 and re.search(r'^Ran [1-9]\d* tests? in ',out,re.M) and re.search(r'^OK\s*$',out,re.M):
            if len(selected)==1 and re.fullmatch(DOTTED,selected[0]) and re.search(r'^Ran 1 test in ',out,re.M):
                yield 'unittest',selected[0],True
            for test in re.findall(r'^\w+ \(('+DOTTED+r')\) \.\.\. ok$',out,re.M):
                yield 'unittest',test,True
    elif cmd[0]=='pytest':
        if rc==1 and re.search(r'\b[1-9]\d* failed\b',out):
            for test in re.findall(r'^FAILED ('+PYTEST+r')(?= |$)',out,re.M):
                yield 'pytest',test,False
        elif rc==0 and re.search(r'\b[1-9]\d* passed\b',out) and ' skipped' not in out:
            if len(selected)==1 and re.fullmatch(PYTEST,selected[0]) and re.search(r'\b1 passed\b',out):
                yield 'pytest',selected[0],True
            for test in re.findall(r'^('+PYTEST+r') PASSED\b',out,re.M):
                yield 'pytest',test,True
    elif cmd[:2]==['go','test']:
        args=cmd[2:]
        if '-run' in args:
            i=args.index('-run')
            del args[i:i+2]
        paths=[v for v in args if not v.startswith('-')]
        package=paths[0] if paths else '.'
        if len(paths)>1 or not re.fullmatch(r'\.(?:/[A-Za-z0-9_-]+)*',package):
            return
        if rc==1 and re.search(r'^FAIL\s',out,re.M):
            for test in re.findall(r'^--- FAIL: (Test\w+) \(',out,re.M):
                yield 'go',package+':'+test,False
        elif rc==0 and re.search(r'^ok\s',out,re.M):
            for test in re.findall(r'^--- PASS: (Test\w+) \(',out,re.M):
                yield 'go',package+':'+test,True
    elif cmd[:2]==['cargo','test'] and '--workspace' not in cmd and '-p' not in cmd:
        if rc==101 and 'test result: FAILED' in out:
            for test in re.findall(r'^test ('+CARGO+r') \.\.\. FAILED$',out,re.M):
                yield 'rust',test,False
        elif rc==0 and 'test result: ok.' in out:
            for test in re.findall(r'^test ('+CARGO+r') \.\.\. ok$',out,re.M):
                yield 'rust',test,True

def replay(kind,test):
    if kind=='go':
        pkg,fn=test.split(':')
        return ['go','test',pkg,'-v','-count=1','-run','^'+fn+'$']
    if kind=='rust': return ['cargo','test',test,'--','--exact']
    return ['python3','-m',kind,test]

def fingerprint(root,kind):
    """Fast change detector. No user commands, external filters or file contents."""
    files=subprocess.check_output(['git','-c','core.fsmonitor=false','-C',str(root),'ls-files','--cached','--others','--exclude-standard','-z','--',*['*'+ext for ext in EXT[kind]]],timeout=1)
    h=hashlib.sha256()
    newest=0
    modules={}
    if not files or files.count(b'\0')>12000: return None,float('inf'),modules
    for n in files.split(b'\0')[:-1]:
        p=root/os.fsdecode(n)
        try: st=p.lstat()
        except FileNotFoundError:continue
        meta=n+b'\0'+str((st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)).encode()+b'\0'
        if kind in ('pytest','unittest') and (p.name.startswith('test_') or p.name.endswith('_test.py')):
            modules[os.fsdecode(n)]=(key(meta),st.st_ctime)
            continue
        h.update(meta)
        newest=max(newest,st.st_ctime)
    return h.hexdigest(),newest,modules

def observe(root,events=(),show_all=False,allow_proof=True):
    db=ROOT/(key(root)+'.json')
    updates={}
    for stamp,cmd,rc,out in events:
        for kind,test,ok in parse(cmd,rc,out):
            if len(test)>200: continue
            ident=key(kind+' '+test)[:16]
            if ident not in updates or stamp>=updates[ident][0]:
                updates[ident]=(stamp,kind,test,ok,not ok or updates.get(ident,[False])[-1])
    if not db.exists() and not any(x[-1] for x in updates.values()):
        return [],[]
    if updates: ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
    lock=None
    try:
        if updates:
            lock=db.with_suffix('.lock').open('a')
            fcntl.flock(lock,fcntl.LOCK_EX)
        saved=json.loads(db.read_bytes()) if db.exists() else {}
        state=saved.copy()
        stamps={}
        def current(kind,test):
            if kind not in stamps: stamps[kind]=fingerprint(root,kind)
            shared,latest,modules=stamps[kind]
            if shared is None:return shared,latest
            if kind=='pytest':
                path=test.split('::')[0]
            elif kind=='unittest':
                path=test.rsplit('.',2)[0].replace('.','/')+'.py'
            else:
                return shared,latest
            local,changed=modules.get(path,('',0))
            return key(shared+local),max(latest,changed)
        for ident,(ts,kind,test,ok,red) in updates.items():
            if ident not in state and not red: continue
            if state.get(ident,{}).get('time',0)>=ts:continue
            proof=None
            if ok and allow_proof:
                value,latest=current(kind,test)
                if latest<=ts: proof=value
            state[ident]=dict(kind=kind,test=test,time=ts,passed=ok,proof=proof)
        if state!=saved:
            with tempfile.NamedTemporaryFile(dir=ROOT,delete=False,mode='w') as f:
                json.dump(state,f,sort_keys=True)
            os.replace(f.name,db)
        pending=[]
        for ident,case in sorted(state.items()):
            kind=case['kind']
            if case['proof'] and case['proof']==current(kind,case['test'])[0]: continue
            pending.append(('retest' if case['passed'] else 'failed')+' '+shlex.join(replay(kind,case['test'])))
        return pending,list(state.values()) if show_all else []
    finally:
        if lock: lock.close()
