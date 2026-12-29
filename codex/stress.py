"""Offline workload and failure injection. No model calls."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,os,runpy,statistics,subprocess,tempfile,time
from unittest.mock import patch
R=Path(__file__).resolve().parent
flow=runpy.run_path(str(R/'codex-flow'))
def git(*args):
    return subprocess.check_output(['git','-c','core.hooksPath=/dev/null',*args])
def hook(n):
    start=time.perf_counter()
    payload={'cwd':str(Path.cwd()),'hook_event_name':'Stop' if n%2 else 'UserPromptSubmit'}
    response=json.loads(subprocess.check_output([R/'codex-evals','hook'],input=json.dumps(payload).encode(),timeout=5))
    return response,round((time.perf_counter()-start)*1000)
def workload():
    git('init','-q')
    Path('app').write_text('baseline')
    folder=Path('.codex/regressions')
    folder.mkdir(parents=True)
    for i in range(300):
        (folder/f'case-{i}.json').write_text(json.dumps(dict(kind='absent',file='app',value='bad-'+str(i)+'!')))
    git('add','app','.codex')
    git('-c','user.email=local@example.invalid','-c','user.name=Fixture','-c','commit.gpgsign=false','commit','-qm','base')
    with ThreadPoolExecutor(max_workers=8) as pool:
        rows=list(pool.map(hook,range(64)))
    assert all(msg=={} for msg,ms in rows)
    times=sorted(ms for _,ms in rows)
    print('64 scans, 300 cases, 8 concurrent, ms median/p95/max',statistics.median(times),times[60],times[-1])
    Path('app').write_text(' '.join('bad-'+str(i)+'!' for i in range(300)))
    for n in [0,1]:
        msg=hook(n)[0]
        assert '(300)' in str(msg) and len(str(msg))<550
    Path('app').write_text('baseline')
    for i in range(10000):
        task,label=[('fix typo in notes','scout'),('fix typo in auth','specialist'),('implement filters','reviewer'),('billing migration','specialist')][i%4]
        assert flow['route'](task)=='flow_'+label
    print('10000 repeated rule checks, 4 templates. Both all-failing summaries bounded.')
    cli=Path('.git/simulate').resolve()
    cli.write_text('#!/bin/sh\nshift 4\nexec "$@"\n')
    cli.chmod(0o700)
    for mode in ['drift','empty','malformed','blocked','unknown','timeout','repeat-fix']:
        calls=[]
        def stub(role,prompt,review=False):
            calls.append(review)
            if not review:
                if len(calls)==3:Path('test_retry.py').write_text('def test_retry(): assert True')
                Path('app').write_text('updated')
                return ''
            if mode=='drift': Path('app').write_text('late edit')
            if mode=='timeout': raise subprocess.TimeoutExpired('fixture',1)
            if mode=='malformed': return 'invalid'
            return json.dumps(dict(verdict={'blocked':'blocked','unknown':'unknown','repeat-fix':'fix'}.get(mode,'pass'),summary='' if mode=='empty' else 'example',
                coverage_notes=[],blocking_findings=[dict(input='1',expected='x',observed='y',oracle='spec')] if mode=='repeat-fix' else []))
        run=flow['run']
        with patch.dict(run.__globals__,dict(CLI=str(cli),agent=stub)):
            try:
                run('change app',['true'],'flow_reviewer')
            except (SystemExit,json.JSONDecodeError,subprocess.TimeoutExpired):
                assert calls==[False,True]*(2 if mode=='repeat-fix' else 1)
            else:
                raise AssertionError(mode)
        Path('app').write_text('baseline')
    print('7 simulated review faults stopped without success.')
if __name__=='__main__':
    before=Path.cwd()
    with tempfile.TemporaryDirectory() as d:
        try:
            os.chdir(d)
            workload()
        finally: os.chdir(before)
