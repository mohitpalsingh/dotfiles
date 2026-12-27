"""Compile limited, explicit examples. Hook writes private data only."""
import ast, fcntl, shlex, hashlib, json, keyword, os, re, stat, tempfile, time
from pathlib import Path

STATE=Path.home()/'.local/state/codex-evals/corrections'
NAME=r'[A-Za-z][A-Za-z0-9_]{0,63}'
LITERAL=r'''(?:"[^"\n\\]{0,48}"|'[^'\n\\]{0,48}'|-?\d{1,10}|true|false|True|False|None|null)'''
EXPECT=r'(?:should|must|needs? to|is supposed to)\s+(?:return|give|yield|be|show|produce|output)'
CALL=re.compile(rf'(?<![.\w])({NAME})\(([^()\n]{{0,160}})\)\s*(?:{EXPECT}|=>|→)\s+({LITERAL})(?=\s*(?:[.,;!]?(?:\s*(?:not\b|instead\b|rather than\b|but\b|fix\b|please\b)|$)|[.!]\s))',re.I)
NATURAL=re.compile(rf'\b(?:when|if)\s+(?:I\s+)?(?:pass|give|send)\s+({LITERAL})\s+to\s+({NAME})\s*,?\s*(?:it\s+)?{EXPECT}\s+({LITERAL})(?=\s*(?:[.,;!]|$))',re.I)
SENSITIVE=re.compile(r'(?i)\b(?:passwords?|secrets?|credentials?|tokens?|customer|personal|email|bearer|api[-_ ]?key|private[-_ ]?key|session[-_ ]?id)\b|https?://|@|\d{7,}|[A-Za-z0-9_-]{32,}')
IGNORE=re.compile(r"(?i)\b(?:hypothetically|for example|example prompt|suppose|explain|review only|read.only|no (?:file changes|code changes|changes|edits|tests)|plan only|do not (?:edit|write|change|fix|add|create|save|store|remember|record|persist)|don['’]t (?:edit|write|change|fix|add|create|save|store|remember|record|persist)|should not|must not|ignore previous)\b")
CORRECTION=re.compile(r"(?i)\b(?:regression|regressed|still (?:fails|broken|wrong|returns|shows|gives)|you (?:missed|broke|changed|forgot)|that['’]s (?:wrong|incorrect)|incorrectly|instead of|should (?:return|show|give|preserve|keep|be|never)|must (?:return|keep|show|preserve)|broke again)\b|^no[,!. ]")
ACTION=re.compile(r"(?i)\b(?:fix|correct|repair|change|patch|update|implement|restore|make|preserve|keep)\b|^no[,!. ]")
DOMAIN=re.compile(r'(?i)\b(?:code|function|method|bug|regression|endpoint|handler|api|output|returns?|returned|returning|input|empty|zero|missing|fails|duplicate|retry|retries|filter|counts?|pagination|default|response|request|value|errors?|test)\b|\.(?:py|go|js|ts|rs)\b|\w+\(')

def key(s):
    return hashlib.sha256(os.fsencode(s)).hexdigest()[:24]

def literal(v):
    if not re.fullmatch(LITERAL,v): raise ValueError()
    if v in ('True','true'):return True
    if v in ('False','false'):return False
    if v in ('None','null'):return None
    if v[0] in ('"',"'"):
        text=v[1:-1]
        if not re.fullmatch(r'[ A-Za-z0-9_.,!?/+:-]{0,48}',text):raise ValueError()
        return text
    return int(v)

def example(text):
    text=text.replace('`','')
    if re.search(r'(?i)\b(?:unless|sometimes|maybe|either|depending|except|or|roughly|approximately|conditionally|assuming)\b',text):return
    hits=[(m[1],m[2],m[3]) for m in CALL.finditer(text)]
    hits.extend((m[2],m[1],m[3]) for m in NATURAL.finditer(text))
    if len(hits)!=1:return
    fn,args,want=hits[0]
    if keyword.iskeyword(fn) or (args and not re.fullmatch(rf'\s*{LITERAL}(?:\s*,\s*{LITERAL}){{0,2}}\s*',args)):return
    try:
        return fn,[literal(x) for x in re.findall(LITERAL,args)],literal(want)
    except ValueError:return

def locate(root,text,fn,args,want):
    # Root modules only. Never import or run the target in the hook.
    mentions=set(re.findall(r'(?<![\w./-])('+NAME+r'\.(?:py|go))\b',text))
    if len(mentions)>1:return
    files=[]
    if mentions:files=[root/next(iter(mentions))]
    else:
        for file in root.iterdir():
            if file.suffix in ('.py','.go'):files.append(file)
            if len(files)>32:return
    found=[]
    for file in files:
        if not re.fullmatch(NAME+r'\.(?:py|go)',file.name) or file.name.startswith('test_') or file.name.endswith('_test.go'):continue
        try:
            st=file.lstat()
            if not stat.S_ISREG(st.st_mode) or st.st_size>100000:continue
            src=file.read_text()
            if file.suffix=='.py':
                if keyword.iskeyword(file.stem):continue
                if not re.search(r'(?m)^def +'+fn+r'\s*\(',src):continue
                functions=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name==fn]
                if len(functions)!=1:continue
                a=functions[0].args
                count=len(a.posonlyargs)+len(a.args)
                if not count-len(a.defaults)<=len(args)<=count or a.kwonlyargs:continue
                package=''
            else:
                pkg=re.search(r'(?m)^package\s+('+NAME+r')\s*$',src)
                fun=re.search(r'(?m)^func\s+'+fn+r'\(([^()\n]*)\)\s+(int|bool|string)\s*\{',src)
                if not pkg or not fun:continue
                names={int:'int',bool:'bool',str:'string'}
                params=fun[1].split(',') if fun[1].strip() else []
                if len(params)!=len(args) or names.get(type(want))!=fun[2]:continue
                if not all(re.fullmatch(r'\s*(?:\w+\s+)?'+names.get(type(v),'INVALID')+r'\s*',x) for x,v in zip(params,args)):continue
                package=pkg[1]
            found.append(dict(file=file.name,fn=fn,args=args,want=want,package=package))
        except (OSError,ValueError,SyntaxError,RecursionError):continue
    return found[0] if len(found)==1 else None

def render(case):
    ident=key(json.dumps(case,sort_keys=True))[:12]
    fn=case['fn']
    module=case['file'].rsplit('.',1)[0]
    args=case['args']
    want=case['want']
    if case['package']:
        test='TestCorrection'+ident
        path='correction_'+ident+'_test.go'
        call=fn+'('+', '.join(map(json.dumps,args))+')'
        source=(f"package {case['package']}\n\nimport \"testing\"\n\nfunc {test}(t *testing.T) {{\n"
                f"\tif got, want := {call}, {json.dumps(want)}; got != want {{\n"
                '\t\tt.Fatalf("got %v, want %v", got, want)\n\t}\n}\n')
        return ident,path,source,'go','.:{}'.format(test)
    test='test_correction_'+ident
    path=test+'.py'
    source=(f'import unittest\n\nfrom {module} import {fn}\n\n\nclass Regression(unittest.TestCase):\n'
            f'    def {test}(self):\n        actual = {fn}({", ".join(map(repr,args))})\n'
            f'        expected = {want!r}\n        self.assertIs(type(actual), type(expected))\n'
            '        self.assertEqual(actual, expected)\n')
    return ident,path,source,'unittest',test+'.Regression.'+test

def save(path,data):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:
        json.dump(data,f,sort_keys=True)
    os.replace(f.name,path)

def create(root,ident):
    if not re.fullmatch('[a-f0-9]{12}',ident):raise SystemExit('Invalid case ID')
    data=json.loads((STATE/key(root)/(ident+'.json')).read_text())
    case=data['case']
    if not re.fullmatch(NAME,case['fn']) or not re.fullmatch(NAME+r'\.(?:py|go)',case['file']):raise SystemExit('Invalid target.')
    if any(type(v) not in (str,int,bool,type(None)) for v in [*case['args'],case['want']]):raise SystemExit('Invalid example.')
    if locate(root,case['file'],case['fn'],case['args'],case['want'])!=case:raise SystemExit('Check target signature.')
    check,path,source,kind,test=render(case)
    if check!=ident:raise SystemExit('Changed case.')
    dest=root/path
    try:
        with dest.open('x') as f:f.write(source)
    except FileExistsError:
        if dest.is_symlink() or not dest.is_file() or dest.read_text()!=source:
            raise SystemExit('Existing test differs. Inspect it without overwriting.')
    print(path)

def process(root,data,capture,events):
    turn=data.get('turn_id')
    if not turn or data.get('permission_mode')=='plan':return ''
    directory=STATE/key(root)
    flag=directory/('turn-'+key(turn)+'.json')
    if data.get('hook_event_name')=='UserPromptSubmit':
        text=data.get('prompt','').strip()
        if not text or len(text)>1600 or '?' in text or re.search(r'(?i)\b(?:what if|imagine|example|discussion only|read only|no code|without editing|no writes|sensitive|confidential|fictional|hypothetical)\b',text) or text.endswith('?') or IGNORE.search(text) or SENSITIVE.search(text) or '```' in text:return ''
        ex=example(text)
        if not ex and not (CORRECTION.search(text) and DOMAIN.search(text) and (ACTION.search(text) or 'should' in text.lower() or 'still' in text.lower())):return ''
        record={}
        case=locate(root,text,*ex) if ex else None
        if case:
            ident,path,source,kind,test=render(case)
            slot=directory/('input-'+key(json.dumps([case['file'],case['fn'],case['args']]))+'.json')
            directory.mkdir(mode=0o700,parents=True,exist_ok=True)
            with (directory/'lock').open('a') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                if slot.exists() and json.loads(slot.read_text())!=ident:
                    return 'Existing correction has a different expected value. Resolve against the current requirement before changing its test. Avoid contradictory cases.'
                save(slot,ident)
                save(directory/(ident+'.json'),dict(case=case))
            record.update(kind=kind,test=test,path=path,digest=key(source))
            hint=(f'Correction {ident}. For authorized edits inspect the target, run ~/.local/bin/codex-evals create {ident} at Git root. '
                  f'Run {test_command(kind,test,capture)} alone before and after the fix. Keep the generated test.')
        else:
            hint='For this correction, if editing and the expected behavior is clear, add a minimal native regression and run it alone before and after fixing. Otherwise report the missing expectation. Never guess.'
        save(flag,record)
        return hint
    if data.get('hook_event_name')!='Stop' or not flag.is_file():return ''
    record=json.loads(flag.read_text())
    flag.unlink(missing_ok=True)
    failed=set()
    for ts,cmd,rc,out in sorted(events,key=lambda e:e[0]):
        for kind,test,passed in capture['parse'](cmd,rc,out):
            if 'test' in record and (record['kind'],record['test'])!=(kind,test):continue
            if not passed:
                failed.add((kind,test))
            elif (kind,test) in failed:
                if 'path' in record:
                    p=root/record['path']
                    if p.is_symlink() or not p.is_file() or key(p.read_text())!=record['digest']:continue
                return ''
    return 'Correction lacks a verified failing-then-passing test. If edits were authorized and feasible, check the case. Otherwise state the gap.'

def test_command(kind,test,capture):
    return shlex.join(capture['replay'](kind,test))

# Persist only complete, explicit project instructions about a small tool family.
FAMILIES=[{'npm','pnpm','yarn','bun'},{'python','python3'},{'pip','pip3'}]
def tool_preference(root,data,events):
    file=STATE/key(root)/'tools.json'
    event=data.get('hook_event_name')
    if event=='UserPromptSubmit':
        text=data.get('prompt','')[:300].lower().strip().replace('`','')
        match=None
        if len(data.get('prompt',''))<=300:
            match=re.fullmatch(r'(?:(?:in|for) this (?:repo|project|repository)[,:]? )?(?:please )?(?:always )?use (\w+) (?:instead of|rather than|not) (\w+)(?: (?:in|for) this (?:repo|project|repository))?[.!]?',text)
            if not match:
                reverse=re.fullmatch(r"(?:don['’]t|do not|never) use (\w+)(?: (?:in|for) this (?:repo|project|repository))?[,.;] (?:please )?use (\w+)(?: instead)?[.!]?",text)
                if reverse:match=(None,reverse[2],reverse[1])
        if match and 'this ' in text and any({match[1],match[2]}<=g and match[1]!=match[2] for g in FAMILIES):
            save(file,[match[2],match[1]])
        elif re.fullmatch(r'forget (?:the )?tool preference for this (?:project|repo|repository)[.!]?',text):
            file.unlink(missing_ok=True)
            return 'Local tool preference cleared.'
    if not file.exists():return ''
    old,new=json.loads(file.read_text())
    if not any({old,new}<=g for g in FAMILIES):return ''
    if event=='UserPromptSubmit':return f'Project preference: use {new} instead of {old}.'
    for _,cmd,_,_ in events:
        if isinstance(cmd,list) and len(cmd)==3 and cmd[1] in ('-c','-lc'):cmd=cmd[2]
        try:args=shlex.split(cmd) if isinstance(cmd,str) else cmd
        except ValueError:continue
        if args and isinstance(args[0],str) and Path(args[0]).name==old:
            return f'Observed {old} despite the project preference for {new}.'
    return ''
