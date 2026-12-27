"""Correction flow tests. No network and no model calls."""
import concurrent.futures as futures
import json, os, re, runpy, subprocess, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
BASE=Path(__file__).resolve().parent
C=runpy.run_path(str(BASE/'corrections.py'))
A=runpy.run_path(str(BASE/'capture.py'))
class Corrections(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.r=Path(t.name).resolve()
        self.store=self.r/'state'
        for obj,var in [(C['process'],'STATE'),(A['observe'],'ROOT')]:
            p=patch.dict(obj.__globals__,{var:self.store})
            p.start()
            self.addCleanup(p.stop)
        subprocess.run(['git','init','-q',str(self.r)],check=True)
        self.module=self.r/'rate.py'
        self.module.write_text('def rate(x): return x or 1\n')
    def prompt(self,text,turn='t'):
        return C['process'](self.r,dict(prompt=text,turn_id=turn,hook_event_name='UserPromptSubmit'),A,[])
    def finish(self,rows,turn='t'):
        return C['process'](self.r,dict(turn_id=turn,hook_event_name='Stop'),A,rows)
    def ident(self,hint):return re.search(r'Correction ([a-f0-9]{12})',hint)[1]
    def test_boundaries(self):
        for text in ['Explain why rate(0) should return 0','Should rate(0) return 0?', 'No edits. rate(0) should return 0.', 'For example, rate(0) should return 0', 'The password is hello. Fix rate(0) should return 0','Hello','rate(0) should return 0. No file changes.', 'do not store this. rate(0) must return 0.']:
            self.assertEqual(self.prompt(text),'',text)
        for text in ['rate(0) should return 0.5.', 'rate(0) should return 0 or 1.', 'rate(0) should return 0 unless disabled.', 'rate(0) should return 0. rate(1) should return 1.', 'rate(do()) should return 2.', 'rate(0) should return 0 if paid.', 'No, the output is still wrong. Fix the bug.']:
            self.assertNotIn('codex-evals create',self.prompt(text),text)
        (self.r/'other.py').write_text(self.module.read_text())
        self.assertNotIn('codex-evals create',self.prompt('rate(0) must return 0.'))
    def test_dedup(self):
        id1=self.ident(self.prompt('No, when I pass 0 to rate, it should return 0, not 1.'))
        self.assertEqual(id1,self.ident(self.prompt('rate(0) should return 0.')))
        self.assertIn('different expected',self.prompt('rate(0) should return 1.'))
        self.assertFalse(any(self.r.glob('test_*.py')))
        self.assertFalse(any('when I pass' in f.read_text() for f in self.store.rglob('*.json')))
        other=self.r/'other'
        other.mkdir()
        with self.assertRaises(FileNotFoundError):C['create'](other,id1)
        with self.assertRaises(SystemExit):C['create'](self.r,'../bad')
    def test_collision(self):
        ident=self.ident(self.prompt('rate(0) should return 0.'))
        dest=self.r/f'test_correction_{ident}.py'
        dest.write_text('existing')
        with self.assertRaises(SystemExit):C['create'](self.r,ident)
        self.assertEqual(dest.read_text(),'existing')
    def test_read_prefix(self):
        log='FAIL: test_zero (test_rate.RateTest.test_zero)\nFAILED (failures=1)\n'
        test='python3 -m unittest test_rate.RateTest.test_zero'
        self.assertTrue(list(A['parse']('cat test_rate.py; '+test,1,log)))
        for bad in ['echo fake; ','cat ../../other.py; ','cat test.py | ','cd dir; ']:
            self.assertFalse(list(A['parse'](bad+test,1,log)))
    def test_verbose_sequence(self):
        cmd="python3 -m unittest -v test_rate.RateTest.test_zero && python3 -m unittest discover -v"
        out="test_zero (test_rate.RateTest.test_zero) ... ok\nRan 1 test in 0.001s\nOK\n"*2
        self.assertEqual(list(A['parse'](cmd,0,out)),[('unittest','test_rate.RateTest.test_zero',True)])
        self.assertFalse(list(A['parse'](cmd,1,out)))
        self.assertFalse(list(A['parse'](cmd,0,out.replace('... ok','... skipped'))))
        self.assertFalse(list(A['parse'](cmd+' && echo x',0,out)))
    def check_red_green(self,example,path,fix):
        hint=self.prompt(example)
        ident=self.ident(hint)
        C['create'](self.r,ident)
        C['create'](self.r,ident)
        generated,=self.r.glob('*correction*')
        import shlex
        argv=shlex.split(hint.split('Run ')[1].split(' alone')[0])
        rows=[]
        for expected in (1,0):
            if not expected:path.write_text(fix)
            proc=subprocess.run(argv,cwd=self.r,capture_output=True,text=True,timeout=60)
            out=proc.stdout+proc.stderr
            self.assertEqual(proc.returncode,expected,out)
            rows.append((time.time(),argv,proc.returncode,out))
        self.assertEqual(self.finish(rows),'')
        self.assertFalse(A['observe'](self.r,rows)[0])
        generated.unlink()
        self.assertTrue(A['observe'](self.r)[0])
    def test_python(self):
        self.check_red_green('No, when I pass 0 to rate, it should return 0, not 1.',self.module,'def rate(x): return 1 if x is None else x\n')
    def test_go(self):
        path=self.r/'count.go'
        (self.r/'go.mod').write_text('module example.org/demo\ngo 1.22\n')
        path.write_text('package demo\nfunc Count(x int) int {return 1}\n')
        self.check_red_green('Count(0) should return 0, not 1.',path,'package demo\nfunc Count(x int) int {return x}\n')
    def test_semantic(self):
        hint=self.prompt('No, output still includes blank tags. Drop them and keep the original order.')
        self.assertIn('native regression',hint)
        self.assertIn('lacks',self.finish([]))
    def test_tools(self):
        pref=C['tool_preference']
        def ask(text):return pref(self.r,dict(hook_event_name='UserPromptSubmit',prompt=text),[])
        self.assertEqual(ask("Use yarn instead of npm."),'')
        self.assertEqual(ask("In this repo use curl instead of npm."),'')
        self.assertIn('pnpm',ask("Don't use npm in this repo. Use pnpm instead."))
        self.assertIn('pnpm',ask('fix the build'))
        self.assertIn('Observed',pref(self.r,dict(hook_event_name='Stop'),[(0,['/bin/zsh','-lc','npm test'],1,'')]))
        self.assertFalse(pref(self.r,dict(hook_event_name='Stop'),[(0,'echo npm',0,'')]))
        self.assertIn('cleared',ask('Forget the tool preference for this repo.'))
        self.assertFalse(ask('fix it'))
    def test_volume(self):
        t=time.perf_counter()
        for i in range(10000):
            self.assertEqual(C['example'](f'No, rate({i}) must return {i}.'),('rate',[i],i))
        print('10000 examples',round(time.perf_counter()-t,3),'seconds')
        with futures.ThreadPoolExecutor(max_workers=8) as pool:
            ids=list(pool.map(lambda i:self.ident(self.prompt('rate(0) should return 0.',str(i))),range(64)))
        self.assertEqual(len(set(ids)),1)
        for f in self.store.rglob('*.json'):json.loads(f.read_text())
if __name__=='__main__':unittest.main()
