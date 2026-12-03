"""Offline integration tests using temporary local bare Git repositories only."""
import hashlib, importlib.util, json, os, subprocess, sys, tempfile, zipfile
from pathlib import Path
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('receiver',Path(__file__).with_name('remote_sync.py'))
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
Sync=module.Sync
ENV=os.environ.copy();ENV.update(GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0')
ROOT=Path(tempfile.mkdtemp(prefix='paper-sync-tests-'))
passed=[]
def git(p,*args):
    r=subprocess.run(['git','-C',str(p),*args],capture_output=True,text=True,env=ENV,timeout=30)
    assert r.returncode==0,(args,r.stderr)
    return r.stdout.strip()
def put(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def expect_error(fn,part):
    try:fn()
    except Exception as e:
        assert part.lower() in str(e).lower(),str(e)
    else:raise AssertionError('Expected error containing: '+part)

bare=ROOT/'remote.git';bare.mkdir();git(bare,'init','--bare','--initial-branch=main')
repo=ROOT/'research';repo.mkdir();git(repo,'init','--initial-branch=main')
git(repo,'config','user.name','Paper Sync Test');git(repo,'config','user.email','paper-sync@example.invalid')
put(repo/'code.py','original code\n');put(repo/'experiment.txt','frozen result\n');put(repo/'.gitignore','# existing rule\n*.cache\n')
git(repo,'add','--','code.py','experiment.txt','.gitignore');git(repo,'commit','-m','Fixture baseline')
git(repo,'remote','add','origin',str(bare));git(repo,'push','origin','main')
git(repo,'checkout','-b','research/preserved');put(repo/'code.py','user staged edit\n');git(repo,'add','--','code.py')
put(repo/'experiment.txt','user unstaged edit\n');put(repo/'untracked result.txt','must stay\n')
snapshot={n:sha(repo/n) for n in ['code.py','experiment.txt','untracked result.txt','.git/index']};head=git(repo,'rev-parse','HEAD')
local=ROOT/'client';(local/'paper/ori/figures').mkdir(parents=True);(local/'paper/ori/submission').mkdir()
put(local/'paper/README.md','paper workspace\n');put(local/'paper/ori/figure_mapping.md','mapping\n');put(local/'prompt.md','prompt\n')
cfg=dict(repository=str(repo),origin=str(bare),branch='main')
counter=0
def manifest(initialize=False):
    global counter
    counter+=1;job=ROOT/('job-'+str(counter));job.mkdir()
    files=[];dirs=['paper']
    for p in sorted((local/'paper').rglob('*')):
        rel=p.relative_to(local).as_posix()
        if p.is_dir():dirs.append(rel)
        else:files.append(dict(path=rel,sha256=sha(p),size=p.stat().st_size))
    if initialize:files.append(dict(path='prompt.md',sha256=sha(local/'prompt.md'),size=(local/'prompt.md').stat().st_size))
    path=job/'manifest.json';path.write_text(json.dumps(dict(config=cfg,initialize=initialize,files=files,directories=dirs),ensure_ascii=False),encoding='utf-8')
    return path
def prepare(path):
    s=Sync(path)
    with s.locked():plan=s.prepare()
    return s,plan
def pack(path,plan,corrupt=False):
    with zipfile.ZipFile(path.parent/'payload.zip','w') as z:
        for name in plan['need']:z.writestr(name,b'bad' if corrupt else (local/name).read_bytes())
def apply(path):
    s=Sync(path)
    with s.locked():return s.apply()
def run(initialize=False):
    path=manifest(initialize);s,plan=prepare(path);pack(path,plan);return s,plan,apply(path)

s,plan,result=run(True);work=s.work
assert result['committed'] and set(result['committed_paths'])=={'paper/README.md','paper/ori/figure_mapping.md','prompt.md','.gitignore'}
assert (work/'paper/ori/figures').is_dir() and (work/'paper/ori/submission').is_dir()
assert not (work/'code.py').exists()
assert s.code('symbolic-ref','-q','HEAD')==1
assert git(work,'config','core.sparseCheckout')=='true'
passed.append('isolated sparse worktree + explicit initialization boundary')
first=git(work,'rev-parse','HEAD');s,plan,result=run();assert plan['need']==[] and not result['committed'] and result['head']==first
passed.append('unchanged run has zero upload and no empty commit')

put(local/'paper/ori/figure_mapping.md','mapping changed\n');put(local/'paper/AEI/中文 空格/说明.md','新增期刊自动发现\n')
put(local/'paper/AEI/submission/draft.txt','private A\n');put(local/'paper/AEI/deep/submission/nested.txt','private B\n');put(local/'paper/submission/root.txt','private C\n')
put(work/'paper/server only.md','server only\n');put(work/'server-code.txt','do not stage\n')
s,plan,result=run();assert len(plan['need'])==5
assert len(result['committed_paths'])==2
tracked=git(work,'ls-tree','-r','--name-only','HEAD').splitlines()
assert not any('/submission/' in n for n in tracked)
assert all((work/name).exists() for name in ['paper/AEI/submission/draft.txt','paper/AEI/deep/submission/nested.txt','paper/submission/root.txt'])
assert 'paper/server only.md' not in tracked and 'server-code.txt' not in tracked
passed.append('incremental add/edit + new journal + Unicode/spaces + nested ignored submission + server-only files retained')
(local/'paper/AEI/中文 空格/说明.md').unlink()
s,plan,result=run();assert not result['committed'] and (work/'paper/AEI/中文 空格/说明.md').exists()
passed.append('local deletion does not remove server file or create commit')

put(work/'unrelated.txt','staged elsewhere');git(work,'add','--sparse','--','unrelated.txt');index=sha(Path(git(work,'rev-parse','--absolute-git-dir'))/'index')
expect_error(lambda:prepare(manifest()),'staged changes')
assert sha(Path(git(work,'rev-parse','--absolute-git-dir'))/'index')==index
git(work,'restore','--staged','--','unrelated.txt') # Restore only this temporary test fixture.
passed.append('unrelated staged changes cause stop and remain intact')

put(local/'paper/ori/new.txt','new value\n');path=manifest();s,plan=prepare(path);pack(path,plan,True);before=git(work,'rev-parse','HEAD')
expect_error(lambda:apply(path),'invalid ZIP entry')
assert git(work,'rev-parse','HEAD')==before and not (work/'paper/ori/new.txt').exists()
passed.append('corrupt payload stops before writes/commit/push')
s,plan,result=run()

hook=bare/'hooks/pre-receive';put(hook,'#!/bin/sh\necho deliberate-test-rejection >&2\nexit 1\n');hook.chmod(0o700)
put(local/'paper/ori/new.txt','second value\n');path=manifest();s,plan=prepare(path);pack(path,plan);oldhead=git(work,'rev-parse','HEAD')
expect_error(lambda:apply(path),'deliberate-test-rejection')
pending=git(work,'rev-parse','HEAD');assert pending!=oldhead
assert json.loads(s.statefile.read_text())['pending']==pending
hook.rename(hook.with_suffix('.disabled'))
s,plan,result=run();assert result['head']==pending and not result['committed'] and plan['need']==[]
assert git(bare,'rev-parse','refs/heads/main')==pending
passed.append('push failure retains commit; next run retries without duplicate/empty commit')

put(work/'paper/README.md','server edit\n');expect_error(lambda:prepare(manifest()),'tracked changes');put(work/'paper/README.md','paper workspace\n')
passed.append('uncommitted tracked publication edits stop sync')
(work/'paper/link').symlink_to(ROOT,target_is_directory=True)
put(local/'paper/link/escape.md','attempt\n');expect_error(lambda:prepare(manifest()),'symbolic link')
(local/'paper/link/escape.md').unlink();(local/'paper/link').rmdir();(work/'paper/link').unlink()
path=manifest();m=json.loads(path.read_text());m['files'][0]['path']='paper/../escape';path.write_text(json.dumps(m))
expect_error(lambda:Sync(path),'unsafe path')
passed.append('symlink and path traversal refused')

# Unmanaged publication commits are not merged or pushed automatically.
put(work/'paper/unmanaged.md','unmanaged');git(work,'add','--','paper/unmanaged.md');git(work,'commit','-m','Unmanaged fixture commit')
expect_error(lambda:prepare(manifest()),'ahead/divergent')
passed.append('unmanaged publication history stops without merge/force push')
assert git(repo,'branch','--show-current')=='research/preserved' and git(repo,'rev-parse','HEAD')==head
for name,value in snapshot.items():assert sha(repo/name)==value,name
assert not (repo/'paper').exists() and not (repo/'prompt.md').exists()
passed.append('research branch, staged index, tracked edits, untracked results and root layout unchanged')
result=dict(status='passed',checks=passed,temporary_root=str(ROOT),production_remote_used=False)
print(json.dumps(result,ensure_ascii=False,indent=2))
