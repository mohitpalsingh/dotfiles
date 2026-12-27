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
    def test_loop(self):
        cli=self.d/'.git/fake'
        cli.write_text('#!/bin/sh\nshift 4\nexec "$@"\n')
        cli.chmod(0o700)
        calls=[]
        def stub(role,prompt,review=False):
            calls.append(review)
            if not review: Path('file').write_text(str(len(calls)))
            return json.dumps(dict(verdict='pass' if len(calls)==4 else 'fix',evidence='fixture'))
        run=flow['run']
        with patch.dict(run.__globals__,dict(CLI=str(cli),agent=stub)):
            run('task',['true'],'flow_reviewer')
            self.assertEqual(calls,[False,True,False,True])
            with self.assertRaises(SystemExit): run('task',['true'],'flow_reviewer')
            Path('file').write_text('old')
            calls.clear()
            with self.assertRaisesRegex(SystemExit,'Attempt limit'):run('task',['false'],'flow_reviewer')
            self.assertEqual(calls,[False,False])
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
