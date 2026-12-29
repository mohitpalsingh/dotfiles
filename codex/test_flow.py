import os,sys,subprocess,json,tempfile,unittest,runpy,shutil
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parent
flow=runpy.run_path(str(R/'codex-flow'))
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        before=Path.cwd()
        self.addCleanup(os.chdir,before)
        os.chdir(self.temp.name)
        self.d=Path.cwd()
        self.git('init','-q')
        Path('file').write_text('old')
        self.git('add','file')
        self.git('-c','user.email=test@example.invalid','-c','user.name=Test','-c','commit.gpgsign=false','commit','-qm','base')
        self.cases=Path('.codex/regressions')
        self.cases.mkdir(parents=True)
    def git(self,*args):
        return subprocess.check_output(['git','-c','core.hooksPath=/dev/null',*args])
    def hook(self,event,active=False):
        return json.loads(subprocess.check_output([R/'codex-evals','hook'],input=json.dumps(dict(cwd=str(self.d),hook_event_name=event,stop_hook_active=active)).encode()))
    def test_hook(self):
        self.assertEqual(self.hook('Stop'),{})
        f=self.cases/'bad.json'
        f.write_text('{"file":"file","kind":"absent","value":"old"}')
        self.assertIn('bad',str(self.hook('UserPromptSubmit')))
        self.assertEqual(self.hook('Stop')['decision'],'block')
        self.assertNotIn('decision',self.hook('Stop',True))
        Path('file').write_text('new')
        self.assertEqual(self.hook('Stop'),{})
        f.write_text('{"file":"file","kind":"test","value":"new","watch":["source"],"argv":["test","-f","source-ok"]}')
        Path('source').write_text('start')
        self.assertIn('Native tests',str(self.hook('UserPromptSubmit')))
        self.assertEqual(self.hook('Stop')['decision'],'block')
        cmd=[R/'codex-evals','prove','bad','--']
        Path('source-ok').touch()
        subprocess.run(cmd+['test','-f','source-ok'],check=True)
        self.assertEqual(self.hook('Stop'),{})
        self.assertNotEqual(subprocess.run(cmd+['true'],stderr=subprocess.DEVNULL).returncode,0)
        Path('source-ok').unlink()
        self.assertNotEqual(subprocess.run(cmd+['test','-f','source-ok'],stderr=subprocess.DEVNULL).returncode,0)
        self.assertEqual(self.hook('Stop')['decision'],'block')
        Path('source-ok').touch()
        subprocess.run(cmd+['test','-f','source-ok'],check=True)
        Path('source').write_text('changed')
        self.assertEqual(self.hook('Stop')['decision'],'block')
        for data in ['invalid','{"file":"../file","kind":"contains","value":"new"}','{"kind":"cmd","file":"file","value":"new"}']:
            f.write_text(data)
            self.assertEqual(self.hook('Stop')['decision'],'block')
    def test_writable_registry(self):
        registry=Path('codex-regressions')
        registry.mkdir()
        case=registry/'write-path.json'
        case.write_text('{"kind":"absent","file":"file","value":"old"}')
        self.assertIn('write-path',str(self.hook('UserPromptSubmit')))
        self.assertEqual(self.hook('Stop')['decision'],'block')
        Path('file').write_text('fixed')
        self.assertEqual(self.hook('Stop'),{})
        shutil.copy(case,self.cases)
        self.assertEqual(self.hook('Stop')['decision'],'block')
        for f in [case,self.cases/case.name]:
            f.write_text(json.dumps(dict(kind='test',file='file',value='fixed',watch=['file'],argv=['true'])))
        result=subprocess.run([R/'codex-evals','prove','write-path','--','true'],capture_output=True)
        self.assertNotEqual(result.returncode,0)
    def test_previous_mistakes(self):
        for f in (R.parent/'.codex/regressions').glob('codex-*.json'):
            if json.loads(f.read_text())["kind"]!="absent": continue
            shutil.copy(f,self.cases)
        self.assertEqual(len(list(self.cases.glob('*.json'))),2)
        Path('codex').mkdir()
        runner=Path('codex/codex-flow')
        runner.write_text("'sandbox','macos' --no-subagents")
        self.assertIn('Failed regression guards(2)',self.hook('Stop')['reason'])
        shutil.copy(R/'codex-flow',runner)
        self.assertEqual(self.hook('Stop'),{})
    def test_routes(self):
        for t,r in [('fix typo in README','scout'),('fix typo in billing','specialist'),('implement api','reviewer'),('cross-service race','specialist')]:
            self.assertEqual(flow['route'](t),'flow_'+r)
    def test_drift(self):
        base=self.git('rev-parse','HEAD')
        with self.assertRaises(SystemExit): flow['snapshot'](base)
        Path('other').write_text('a')
        stamp=flow['snapshot'](base)
        Path('other').write_text('b')
        self.assertNotEqual(flow['snapshot'](base),stamp)
    def test_read_only_packet(self):
        rt=flow['rt']
        with rt.tools(True) as env:
            self.assertEqual(env['GIT_OPTIONAL_LOCKS'],'0')
            self.assertEqual(rt.profile(env)[:2],['-a','never'])
            self.assertIn('allow_login_shell=false',rt.profile(env))
            for k in ('GOCACHE','GOMODCACHE','GOPATH','TMPDIR','GOTMPDIR','HOME'):
                self.assertTrue(Path(env[k]).is_relative_to(self.d))
            if sys.platform=='darwin':
                cmd=[flow['CLI'],*rt.profile(env),'-c','sandbox_mode="read-only"','sandbox','--log-denials','--']
                result=subprocess.run(cmd+['/bin/zsh','-fc','git status --short && nl -ba file | sed -n "1p"'],
                                      env=dict(os.environ,**env,CODEX_HOME=os.environ.get('CODEX_HOME',str(Path.home()/'.codex'))),
                                      capture_output=True,timeout=20)
                self.assertEqual(result.returncode,0,result.stderr[-800:])
                self.assertIn(b'old',result.stdout)
                for x in [b'index.lock',b'sh-thd-',b'operation not permitted',b'trace2.sock']:
                    self.assertNotIn(x,result.stderr.lower())
                denied=subprocess.run(cmd+['touch','blocked'],capture_output=True,timeout=20)
                self.assertNotEqual(denied.returncode,0)
                self.assertIn(b'Operation not permitted',denied.stderr)
                self.assertFalse(Path('blocked').exists())
        self.assertFalse(Path(env['HOME']).exists())
        Path('file').write_text('new')
        doc=json.loads(rt.packet(['true'],'PASS'))
        self.assertIn('+new',doc['diff'])
        self.assertEqual(doc['output_tail'],'PASS')

    def test_warning_vs_rejection(self):
        audit=flow['rt'].Audit()
        with patch('builtins.print') as log:
            audit.record('WARN codex_sandboxing::violation: recorded sandbox violation: operation_not_permitted path=unknown')
            self.assertFalse(audit.failed)
            audit.record(dict(type='item.started',item=dict(id='1',command='git status --token private')))
            audit.record(dict(type='error',item_id='1',message='approval denied',token='private'))
            self.assertTrue(audit.failed)
            self.assertIn('git status',str(log.call_args))
            self.assertNotIn('private',str(log.call_args))

    def test_meter(self):
        from types import SimpleNamespace
        rt=flow['rt']
        Path('rates').write_text('{"sol":{"fresh_input":2,"cached_input":1,"output":3}}')
        usage=[dict(input_tokens=10,cached_input_tokens=7,output_tokens=2)]
        for key in ('max_attempt_turns','max_calls','max_tokens','max_attempt_tokens'):
            b=rt.Budget(SimpleNamespace(rates=Path('rates'),**{key:1}))
            start=b.start('sol')
            with self.assertRaisesRegex(SystemExit,'budget_exceeded'):
                b.finish(start,'sol','writer',1,usage)
                b.start('sol')
            self.assertEqual((b.calls,b.cost,b.tokens),(1,19e-6,12))

    def test_oracle(self):
        doc=dict(verdict='pass',summary='ok',blocking_findings=[],coverage_notes=[])
        for bad in [dict(doc,verdict='fix'),dict(doc,coverage_notes=['drops payload CR']),
                    dict(doc,verdict='fix',blocking_findings=[dict(input='x')])]:
            with self.assertRaises(SystemExit):flow['rt'].review(json.dumps(bad))

    def test_frozen(self):
        rt=flow['rt']
        Path('go.mod').write_text('module local.example/check\ngo 1.22\n')
        src=Path('x.go')
        src.write_text('package x\nfunc F(i int) int { return 0 }\n')
        test=Path('x_test.go')
        test.write_text('package x\nimport "testing"\nfunc TestOne(t *testing.T){if F(1)!=1 {t.Fatal()}}\n')
        sandbox=[flow['CLI'],'-c','sandbox_mode="workspace-write"','sandbox','--']
        gate=rt.Frozen(['go','test','-json','-count=1','.'],sandbox)
        src.write_text('package x\nfunc F(i int) int { return 1 }\n')
        self.assertTrue(gate.green())
        src.write_text('package x\nfunc F(i int) int { return i }\n')
        Path('retry_test.go').write_text('package x\nimport "testing"\nfunc TestTwo(t *testing.T){if F(2)!=2 {t.Fatal()}}\n')
        self.assertTrue(gate.green(1))
        test.write_text('package x')
        with self.assertRaisesRegex(SystemExit,'locked'):gate.green()
        for event in [dict(Action='build-fail'),dict(Action='pass'),dict(Action='skip',Test='X')]:
            with self.assertRaises(SystemExit):rt.parse_go(json.dumps(event),0)

    def test_loop(self):
        cli=self.d/'.git/fake'
        cli.write_text('#!/bin/sh\nshift 4\nexec "$@"\n')
        cli.chmod(0o700)
        calls=[]
        def stub(role,prompt,review=False):
            calls.append(review)
            if not review: Path('file').write_text(str(len(calls)))
            if len(calls)==3: Path('test_case.py').write_text('def test_case(): assert True')
            return json.dumps(dict(verdict='pass' if len(calls)==4 else 'fix',summary='fixture',
                blocking_findings=[] if len(calls)==4 else [dict(input='1',expected='3',observed='1',oracle='spec')],coverage_notes=[]))
        run=flow['run']
        with patch.dict(run.__globals__,dict(CLI=str(cli),agent=stub)):
            run('task',['true'],'flow_reviewer')
            self.assertEqual(calls,[False,True,False,True])
            with self.assertRaises(SystemExit): run('task',['true'],'flow_reviewer')
            Path('file').write_text('old')
            Path('test_case.py').unlink()
            calls.clear()
            with self.assertRaisesRegex(SystemExit,'Attempt limit'):run('task',['false'],'flow_reviewer')
            self.assertEqual(calls,[False,False])
    def test_planner_contract(self):
        choose=flow['choose_plan']
        plan=dict(scope='bounded',brief='Fix the one branch',failure='Wrong empty value')
        for scope,role in [('bounded','scout'),('routine','reviewer'),('complex','specialist')]:
            self.assertEqual(choose('repair parser',json.dumps(dict(plan,scope=scope)))[0],'flow_'+role)
        self.assertEqual(choose('repair billing',json.dumps(plan))[0],'flow_specialist')
        for bad in [[],dict(plan,check='true'),dict(plan,brief=' '),dict(plan,failure='x'*401),dict(plan,scope='blocked'),dict(plan,scope='other')]:
            with self.assertRaises(SystemExit): choose('task',json.dumps(bad))

    def test_planned_repair(self):
        cli=self.d/'.git/fake'
        cli.write_text('#!/bin/sh\nshift 4\nexec "$@"\n')
        cli.chmod(0o700)
        calls=[]
        def stub(role,prompt,review=False,planning=False):
            calls.append((role,review,planning))
            if planning: return json.dumps(dict(scope='bounded',brief='Change file',failure='old remains'))
            if review: return json.dumps(dict(verdict='pass',summary='checked',coverage_notes=[],blocking_findings=[]))
            self.assertIn('old remains',prompt)
            Path('file').write_text('new' if len(calls)==3 else 'wrong')
        run=flow['run']
        with patch.dict(run.__globals__,dict(CLI=str(cli),agent=stub)):
            run('repair parser',['grep','-q','new','file'],'flow_reviewer',planned=True)
        self.assertEqual(calls,[('flow_specialist',True,True),('flow_scout',False,False),('flow_reviewer',False,False),('flow_reviewer',True,False)])
    def test_planned_permissions(self):
        cli=self.d/'.git/fake'
        cli.write_text("""#!/usr/bin/env python3
import json,os,sys
from pathlib import Path
a=sys.argv
if a[3]=='sandbox':
    os.execvp(a[5],a[5:])
def arg(k): return a[a.index(k)+1]
prompt=sys.stdin.read()
assert a[1:3]==['-a','never'] and 'allow_login_shell=false' in a
assert 'agents.enabled=false' in a
if '--output-schema' in a:
    assert arg('-s')=='read-only'
    props=json.loads(Path(arg('--output-schema')).read_text())['properties']
    if 'scope' in props:
        answer=dict(scope='bounded',brief='edit file',failure='old')
    else:
        assert 'Independently inspect' in prompt
        answer=dict(verdict='pass',summary='checked',coverage_notes=[],blocking_findings=[])
else:
    assert arg('-s')=='workspace-write'
    assert 'only local writer' in prompt and 'Read only.' not in prompt
    Path('file').write_text('new')
    answer='done'
with open('.git/calls','a') as f: print(arg('-m'),arg('-s'),file=f)
Path(arg('-o')).write_text(json.dumps(answer))
""")
        cli.chmod(0o700)
        run=flow['run']
        for task in ['repair parser','fix typo in file','repair billing']:
            with self.subTest(task=task),patch.dict(run.__globals__,dict(CLI=str(cli))):
                run(task,['grep','-q','new','file'],flow['route'](task),planned=True)
                log=Path('.git/calls')
                plan=['gpt-6.3-astra read-only']
                expected=[] if task.startswith('fix typo') else plan.copy()
                if 'billing' in task:
                    expected+=['gpt-6.3-astra workspace-write']+plan
                else:
                    expected+=['gpt-6-luna workspace-write','gpt-6.2-sol read-only']
                self.assertEqual(log.read_text().splitlines(),expected)
                log.unlink()
                Path('file').write_text('old')

    def test_access_fallback(self):
        run=flow['agent']
        denied="The 'gpt-6.3-astra' model is not supported when using Codex with this account."
        def exercise(message,role='flow_specialist',started=False,review=True,planning=True):
            calls=[]
            real_run=subprocess.run
            def fake(cmd,**kw):
                if cmd==["/usr/bin/xcode-select","-p"]:return real_run(cmd,**kw)
                calls.append((cmd[cmd.index('-m')+1],cmd[cmd.index('-s')+1],kw['input']))
                if len(calls)==1:
                    if started: kw['stdout'].write(b'{"type":"item.started"}\n')
                    kw['stdout'].write(json.dumps(dict(type='turn.failed',error=dict(message=message))).encode())
                    return subprocess.CompletedProcess(cmd,1)
                Path(cmd[cmd.index('-o')+1]).write_text('ok')
                return subprocess.CompletedProcess(cmd,0)
            with patch.object(subprocess,'run',fake):
                run(role,'goal',review,planning)
            return calls
        self.assertEqual(exercise(denied),[(m,'read-only',b'goal') for m in ['gpt-6.3-astra','gpt-6.2-sol']])
        for review in [True,False]:
            expected='read-only' if review else 'workspace-write'
            self.assertEqual(exercise(denied,review=review,planning=False),
                [(m,expected,b'goal') for m in ['gpt-6.3-astra','gpt-6.2-sol']])
        with self.assertRaises(subprocess.CalledProcessError): exercise(denied,'flow_reviewer')
        for msg in ['usage limit reached','unauthorized','network failed','model overloaded','gpt-6.3-astra is temporarily unavailable']:
            with self.assertRaises(subprocess.CalledProcessError): exercise(msg)
        with self.assertRaises(subprocess.CalledProcessError): exercise(denied,started=True)
        with self.assertRaises(subprocess.CalledProcessError): exercise(denied,'flow_scout')

    def test_interactive_access(self):
        lookup=flow['interactive_role']
        sol='gpt-6.2-sol'
        astra='gpt-6.3-astra'
        for models,cursor,expected in [([sol],None,'reviewer'),([sol,astra],None,'specialist'),
                                       ([sol],'more','specialist'),([],None,'specialist')]:
            reply=dict(id=2,result=dict(data=[dict(model=m) for m in models],nextCursor=cursor))
            cli=self.d/'.git/catalog'
            cli.write_text('#!/bin/sh\nread init\necho \'{"id":1}\'\nread ready\nread list\necho '+repr(json.dumps(reply))+'\n')
            cli.chmod(0o700)
            with patch.dict(lookup.__globals__,dict(CLI=str(cli))):
                self.assertEqual(lookup('flow_specialist'),'flow_'+expected)
                self.assertEqual(lookup('flow_scout'),'flow_scout')
                self.assertEqual(lookup('flow_reviewer'),'flow_reviewer')

    def test_install(self):
        env=dict(os.environ,HOME=str(self.d),CODEX_HOME=str(self.d/'profile'))
        conf=Path('profile/config.toml')
        conf.parent.mkdir()
        conf.write_text('model = "other"\n[features]\nhooks = true\n')
        def install():
            return subprocess.check_output([sys.executable,R/'install.py'],env=env)
        install()
        self.assertIn('hooks = true',conf.read_text())
        self.assertIn('model = "other"',conf.read_text())
        role=Path('profile/agents/flow_reviewer.toml')
        self.assertTrue(role.is_symlink())
        self.assertEqual(role.resolve(),R/'agents/flow_reviewer.toml')
        self.assertTrue(Path('profile/skills/feature-engineering/SKILL.md').is_symlink())
        self.assertEqual(install(),b'')
        # Codex may move hook trust records inside the managed region.
        reordered=conf.read_text().replace('# codex-flow:end','[hooks.state.fixture]\nenabled = true\n# codex-flow:end')
        conf.write_text(reordered)
        self.assertEqual(install(),b'')
        self.assertEqual(conf.read_text(),reordered)
        broken=reordered.replace('# codex-flow:end','')
        conf.write_text(broken)
        result=subprocess.run([sys.executable,R/'install.py','--check'],env=env,capture_output=True)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(conf.read_text(),broken)
if __name__=='__main__':unittest.main()
