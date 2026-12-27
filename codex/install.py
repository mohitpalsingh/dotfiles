"""Install only managed files and blocks. Rerun for a separate CODEX_HOME."""
import json, os, re, shutil, sys, tempfile, tomllib
from pathlib import Path
from datetime import datetime

source=Path(__file__).resolve().parent
home=Path.home()
target=Path(os.environ.get('CODEX_HOME') or home/'.codex').expanduser().resolve()
backup=home/'.dotfiles-backups'/('codex-flow-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
changes={}

def managed_link(dest, origin, preserve=False):
    if dest.is_symlink() and dest.resolve()==origin:
        return
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink() or not dest.is_file() or dest.read_bytes()!=origin.read_bytes():
            if preserve:
                print('Preserve local customization',dest)
                return
            raise SystemExit('Managed file conflict: '+str(dest))
    changes[dest]=origin
def current(p):
    if p.is_symlink():
        raise SystemExit('Inspect existing symlink: '+str(p))
    return p.read_text() if p.exists() else ''
def block(p,body,start,end,old=None):
    if old is None: old=current(p)
    if start in old or end in old:
        if old.count(start)!=1 or old.count(end)!=1 or old.index(end)<old.index(start):
            raise SystemExit('Check markers in '+str(p))
        return old[:old.index(start)]+body.rstrip()+old[old.index(end)+len(end):]
    return old+('\n' if old.endswith('\n') else '\n\n' if old else '')+body.rstrip()+'\n'

instructions=target/'AGENTS.md'
if (target/'AGENTS.override.md').exists():
    raise SystemExit('Global override found. Reconcile before installation.')
changes[instructions]=block(instructions,(source/'guidance.md').read_text(),'<!-- codex-flow:start -->','<!-- codex-flow:end -->')
for p in (source/'agents').glob('*.toml'):
    tomllib.loads(p.read_text())
    dest=target/'agents'/p.name
    managed_link(dest,p)
for p in (source/'feature-engineering').rglob('*'):
    if p.is_file():
        managed_link(target/'skills'/p.relative_to(source),p,preserve=True)
for name in ('codex-flow','codex-evals'):
    managed_link(home/'.local/bin'/name,source/name)

config=target/'config.toml'
old=current(config)
parsed=tomllib.loads(old)
if 'agents' in parsed and '# codex-flow:start' not in old:
    raise SystemExit('Existing agents table, reconcile first.')
s=old
for key,value in [('model','gpt-6.2-sol'),('model_reasoning_effort','medium')]:
    if key not in parsed:
        s=key+' = '+json.dumps(value)+'\n'+s
hooks='# codex-flow:start\n[agents]\nmax_concurrent_threads_per_session = 2\n'
import shlex
cmd=shlex.join([sys.executable,str(home/'.local/bin/codex-evals'),'hook'])
for event in ['UserPromptSubmit','Stop']:
    hooks+=f'\n[[hooks.{event}]]\n[[hooks.{event}.hooks]]\ntype = "command"\ncommand = {json.dumps(cmd)}\ntimeout = 5\n'
hooks+='# codex-flow:end'
if '# codex-flow:start' in old:
    if old.count("# codex-flow:start")!=1 or old.count("# codex-flow:end")!=1 or old.index("# codex-flow:start")>old.index("# codex-flow:end"):
        raise SystemExit("Check config markers before reinstall.")
    # Codex can move its own [hooks.state] inside our comments after approval.
    # Never rewrite this region on reinstall or remove its trust records.
    required=tomllib.loads(hooks)
    if any(parsed.get('agents',{}).get(k)!=v for k,v in required['agents'].items()) or any(
        group not in parsed.get('hooks',{}).get(event,[])
        for event,groups in required['hooks'].items() for group in groups):
        raise SystemExit('Review changed agent or hook configuration before reinstall.')
    new=s
else:
    new=block(config,hooks,'# codex-flow:start','# codex-flow:end',s)
checked=tomllib.loads(new)
if not all(isinstance(checked.get(k),str) for k in ('model','model_reasoning_effort')):
    raise SystemExit('Unrecognized model configuration')
changes[config]=new
for p,val in changes.items():
    if isinstance(val,str) and current(p)==val: continue
    print('Install',p)
    if '--check' in sys.argv: continue
    p.parent.mkdir(exist_ok=True,parents=True)
    backup.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (backup/'manifest.jsonl').open('a') as log:
        print(json.dumps([str(p),p.exists()]),file=log)
    if p.exists():
        dest=backup/str(p).lstrip('/')
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,dest)
    if isinstance(val,Path):
        with tempfile.TemporaryDirectory(dir=p.parent) as tmp:
            link=Path(tmp)/p.name
            link.symlink_to(val)
            os.replace(link,p)
    else:
        with tempfile.NamedTemporaryFile('w',dir=p.parent,delete=False) as f:
            f.write(val)
        os.replace(f.name,p)
if backup.exists(): print('Backup',backup)
