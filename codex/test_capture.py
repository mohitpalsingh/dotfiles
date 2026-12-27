"""Offline capture regressions. Optional live tests use only disposable projects."""
import concurrent.futures as futures
import datetime, json, os, runpy, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parent
C=runpy.run_path(str(R/'capture.py'))
red='FAIL: test_zero (test_rate.RateTest.test_zero)\nAssertionError: private text\nFAILED (failures=1)\n'
green='Ran 1 test in 0.003s\n\nOK\n'
target='python3 -m unittest test_rate.RateTest.test_zero'

class Capture(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name).resolve()
        self.store=self.root/'state'
        self.watch=self.root/'rate.py'
        self.watch.write_text('x=0')
        subprocess.run(['git','init','-q',str(self.root)],check=True)
        p=patch.dict(C['observe'].__globals__,ROOT=self.store)
        p.start()
        self.addCleanup(p.stop)
    def observe(self,*rows):
        return C['observe'](self.root,rows,True)
    def test_transition(self):
        t=time.time()
        first=(t,target,1,red)
        self.assertEqual(self.observe(first)[0],['failed '+target])
        self.assertEqual(len(self.observe(first,first)[1]),1)
        self.assertNotIn('private text',next(self.store.glob('*.json')).read_text())
        for result in ['Ran 0 tests in 0s\nOK','Ran 1 test in 0s\nOK (skipped=1)','',green.replace('OK','OK (expected failures=1)')]:
            self.assertTrue(self.observe((t+1,target,0,result))[0])
        self.assertTrue(self.observe((t+1,target+'2',0,green))[0])
        self.assertFalse(self.observe((t+2,target,0,green))[0])
        self.assertFalse(self.observe(first)[0])
        (self.root/'test_other.py').write_text('def test_other(): pass')
        self.assertFalse(self.observe()[0])
        (self.root/'test_rate.py').write_text('def test_zero(): pass')
        self.assertTrue(self.observe()[0])
        self.assertFalse(self.observe((t+2.5,target,0,green))[0])
        self.watch.write_text('x=1')
        self.assertEqual(self.observe()[0],['retest '+target])
        self.assertTrue(self.observe((t+3,target,1,red))[0])
    def test_negative_controls(self):
        for cmd,rc,out in [('ls',1,red),(target,124,red),(target,1,'ImportError: no package'),(target+';echo bad',1,red),('pytest',1,'ERROR tests/test_x.py::test_a'),('go test ./...',1,'FAIL'),('cargo test',101,'build failed')]:
            self.assertEqual(list(C['parse'](cmd,rc,out)),[])
        self.assertFalse(self.observe((time.time(),target,0,green))[1])
        self.assertFalse(self.store.exists())
    def test_runner(self):
        flow=runpy.run_path(str(R/'codex-flow'))
        acceptance=flow['acceptance']
        before=Path.cwd()
        self.addCleanup(os.chdir,before)
        os.chdir(self.root)
        def fake(argv,**kw):
            kw['stdout'].write((red if self.fail_run else green).encode())
            return subprocess.CompletedProcess(argv,int(self.fail_run))
        with patch.dict(acceptance.__globals__,capture=C),patch('subprocess.run',side_effect=fake),patch('builtins.print'):
            self.fail_run=True
            self.assertEqual(acceptance([],target.split()),1)
            self.assertTrue(self.observe()[0])
        with patch.dict(acceptance.__globals__,capture=C),patch('builtins.print'):
            (self.root/'test_rate.py').write_text('import unittest\nclass RateTest(unittest.TestCase):\n def test_zero(self): pass\n')
            self.assertEqual(acceptance([],target.split()),0)
            self.assertFalse(self.observe()[0])
    def test_turn_scope(self):
        home=self.root/'home'
        f=home/'sessions'/'run-abc.jsonl'
        f.parent.mkdir(parents=True)
        data=dict(session_id='abc',turn_id='1',transcript_path=str(f))
        meta={'turn_id':'1'}
        row=dict(type='event_msg',payload=dict(type='item_completed',turn_id='1',item=dict(
            type='CommandExecution',command=['/bin/zsh','-lc',target],status='failed',exit_code=1,cwd=self.root.as_uri(),aggregated_output=red)))
        call=dict(type='response_item',payload=dict(type='custom_tool_call',call_id='A',name='exec',input='text(await tools.exec_command({cmd:"'+target+'"}))',internal_chat_message_metadata_passthrough=meta))
        reply=dict(type='response_item',payload=dict(type='custom_tool_call_output',call_id='A',output=[dict(text=json.dumps(dict(chunk_id='abc',exit_code=1,output=red)))],internal_chat_message_metadata_passthrough=meta))
        for r in [row,call,reply]:
            r['timestamp']=datetime.datetime.now(datetime.timezone.utc).isoformat()
        f.write_text('broken\n'+'\n'.join(map(json.dumps,[row,call,reply])))
        with patch.dict(os.environ,CODEX_HOME=str(home)):
            events=list(C['transcript'](data,self.root))
            self.assertEqual(len(events),2)
            self.assertEqual(len(self.observe(*events)[1]),1)
            self.assertFalse(list(C['transcript'](dict(data,turn_id='other'),self.root)))
            self.assertFalse(list(C['transcript'](dict(data,session_id='other'),self.root)))
    def test_concurrent(self):
        def one(i):
            return self.observe((time.time(),target,1,red.replace('test_zero','test_zero'+str(i))))
        with futures.ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(one,range(64)))
        self.assertEqual(len(self.observe()[1]),64)
    def test_volume(self):
        t=time.time()
        events=[(t+i/100000,target,1,red.replace('test_zero','test_zero'+str(i%500))) for i in range(10000)]
        start=time.perf_counter()
        pending,items=self.observe(*events)
        self.assertEqual((len(pending),len(items)),(500,500))
        print('10000 observations, 500 unique, seconds',round(time.perf_counter()-start,3))
    @unittest.skipUnless(os.environ.get('CODEX_CAPTURE_LIVE')=='1','optional native toolchains')
    def test_native(self):
        cases=[
            ('unittest',['python3','-B','-m','unittest','-v'],'test_unit.py','import unittest\nclass T(unittest.TestCase):\n def test_bug(self): self.assertEqual(1,VALUE)\n'),
            ('pytest',['python3','-m','pytest','test_case.py','-q'],'test_case.py','def test_bug(): assert 1==VALUE\n'),
            ('go',['go','test','.','-v','-count=1'],'rate_test.go','package demo\nimport "testing"\nfunc TestBug(t *testing.T) {if 1!=VALUE {t.Fatal("wrong")}}\n'),
            ('rust',['cargo','test'],'src/lib.rs','#[test] fn check_bug(){assert_eq!(1,VALUE);}\n')]
        (self.root/'go.mod').write_text('module example.org/demo\ngo 1.22\n')
        (self.root/'Cargo.toml').write_text('[package]\nname="demo"\nversion="0.1.0"\nedition="2021"\n')
        (self.root/'src').mkdir()
        for kind,cmd,file,program in cases:
            with self.subTest(kind=kind):
                path=self.root/file
                for value in ['0','1']:
                    path.write_text(program.replace('VALUE',value))
                    proc=subprocess.run(cmd,cwd=self.root,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
                    records=list(C['parse'](cmd,proc.returncode,proc.stdout))
                    self.assertEqual(len(records),1,proc.stdout[-700:])
                    k,name,ok=records[0]
                    self.assertEqual((k,ok),(kind,value=='1'))
                    pending,_=self.observe((time.time(),cmd,proc.returncode,proc.stdout))
                    self.assertEqual(bool(pending),not ok,pending)
                    cmd=C['replay'](k,name)
                print('real red/green',kind,cmd)

if __name__=='__main__':unittest.main()
