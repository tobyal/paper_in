"""Python 3 standard-library receiver. No repository-wide staging or deletions."""
import contextlib, datetime, fcntl, hashlib, json, os, re, stat, subprocess, sys, uuid, zipfile
from pathlib import Path, PurePosixPath

RULE = '/paper/**/submission/'

def fail(message): raise RuntimeError(message)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def write_json(p,data):
    tmp=p.with_name(p.name+'.new')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    os.replace(tmp,p)
def safe_path(root,name):
    parts=PurePosixPath(name).parts
    if not parts or name!=PurePosixPath(name).as_posix() or name.startswith('/') or any(x in ('.','..') or x.lower()=='.git' for x in parts) or re.search(r'[\x00-\x1f\x7f\\:]',name):fail('Unsafe path: '+name)
    p=root
    for part in parts:
        p=p/part
        if p.is_symlink():fail('Symbolic link refused: '+str(p))
    if not p.resolve().is_relative_to(root.resolve()):fail('Path escapes workspace: '+name)
    return p

class Sync:
    def __init__(self,manifest_path):
        self.input=Path(manifest_path).resolve();self.job=self.input.parent
        self.m=json.loads(self.input.read_text(encoding='utf-8-sig'));self.cfg=self.m['config']
        if self.cfg['branch']!='main':fail('Only main publication is supported.')
        self.repo=Path(self.cfg['repository']).resolve()
        self.env=os.environ.copy();self.env.update(GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0',GIT_LITERAL_PATHSPECS='1',LC_ALL='C.UTF-8')
        # Preserve server Git/SSH identity and configuration. Bound every command.
        if self.git(self.repo,'rev-parse','--show-toplevel').strip()!=str(self.repo):fail('Configured repository is not its Git top-level; refusing parent repository.')
        if self.git(self.repo,'remote','get-url','origin').strip()!=self.cfg['origin']:fail('Origin does not match sync.config.json.')
        self.common=Path(self.git(self.repo,'rev-parse','--path-format=absolute','--git-common-dir').strip()).resolve()
        self.work=self.common/'paper-sync-main';self.meta=self.common/'paper-sync-state'
        if self.work.is_symlink() or self.meta.is_symlink():fail('Publication/state path is a symbolic link.')
        self.meta.mkdir(exist_ok=True);self.statefile=self.meta/'state.json'
        if self.statefile.is_symlink():fail('Publication state is a symbolic link.')
        self.files={};self.init=bool(self.m.get('initialize'));self.skipped=int(self.m.get('skipped_figures',0))
        for entry in self.m['files']:
            name=entry['path'];safe_path(self.work,name)
            if not name.startswith('paper/') and not (self.init and name=='prompt.md'):fail('Manifest file outside allowed scope: '+name)
            if name in self.files:fail('Duplicate manifest path: '+name)
            if not re.fullmatch('[0-9a-f]{64}',entry['sha256']) or not isinstance(entry['size'],int) or entry['size']<0:fail('Invalid file metadata: '+name)
            if 'figures' in [p.casefold() for p in PurePosixPath(name).parts] and PurePosixPath(name).suffix.lower()!='.png':
                self.skipped+=1
                continue
            self.files[name]=entry
        self.dirs=set(self.m['directories'])
        for name in self.dirs:
            safe_path(self.work,name)
            if name!='paper' and not name.startswith('paper/'):fail('Directory outside paper: '+name)
        if set(self.files)&self.dirs:fail('File/directory collision in manifest.')
        for name in self.files:
            if any(p.as_posix() in self.files for p in PurePosixPath(name).parents):fail('Nested file collision: '+name)

    def git(self,cwd,*args,data=None,allowed=(0,)):
        r=subprocess.run(['git','-C',str(cwd),*args],input=data,capture_output=True,env=self.env,timeout=90)
        if r.returncode not in allowed:fail('git '+ ' '.join(args[:3])+' failed: '+r.stderr.decode('utf-8','replace').strip())
        return r.stdout.decode('utf-8','strict')
    def code(self,*args):
        env=self.env.copy()
        # check-ignore accepts literal filenames, not Git pathspec magic.
        if args and args[0]=='check-ignore':env.pop('GIT_LITERAL_PATHSPECS',None)
        return subprocess.run(['git','-C',str(self.work),*args],capture_output=True,env=env,timeout=60).returncode
    def names(self,*args):return [x for x in self.git(self.work,*args).split('\0') if x]
    def head(self):return self.git(self.work,'rev-parse','HEAD').strip()
    def save(self):write_json(self.statefile,self.state)
    @contextlib.contextmanager
    def locked(self):
        with (self.meta/'sync.lock').open('a') as f:
            try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:fail('Another paper sync is running. Retry after it finishes.')
            yield
    def clean(self):
        if self.code('diff','--cached','--quiet')!=0:fail('Publication index has staged changes. Preserved; resolve manually before syncing.')
        if self.code('diff','--quiet')!=0:fail('Publication worktree has tracked changes. Preserved; resolve manually before syncing.')
        tracked=self.names('ls-files','-z')
        if any(p.startswith('paper/') and 'submission' in PurePosixPath(p).parts for p in tracked):fail('submission contains already tracked files; ignore rules cannot hide tracked files. Resolve manually.')
    def bootstrap(self):
        self.git(self.repo,'fetch','--no-tags','origin','refs/heads/main:refs/remotes/origin/main')
        remote=self.git(self.repo,'rev-parse','refs/remotes/origin/main').strip()
        if self.statefile.exists():
            self.state=json.loads(self.statefile.read_text())
            if self.state['origin']!=self.cfg['origin'] or self.state['worktree']!=str(self.work):fail('Existing publication state belongs to another repository.')
        else:self.state={'origin':self.cfg['origin'],'worktree':str(self.work),'files':{}}
        if not self.work.exists():
            if not self.init:fail('Publication worktree is not initialized. Run sync_paper.ps1 -Initialize once.')
            self.git(self.repo,'worktree','add','--detach','--no-checkout',str(self.work),remote)
            self.git(self.work,'sparse-checkout','set','--no-cone','--stdin',data=b'/paper/\n/prompt.md\n/.gitignore\n/.gitattributes\n')
            self.git(self.work,'checkout','--detach',remote)
        if self.git(self.work,'rev-parse','--show-toplevel').strip()!=str(self.work) or Path(self.git(self.work,'rev-parse','--path-format=absolute','--git-common-dir').strip()).resolve()!=self.common:fail('Wrong publication worktree ownership.')
        if self.code('symbolic-ref','-q','HEAD')==0:fail('Publication worktree must use detached HEAD; an existing branch is preserved, not switched automatically.')
        # Recover only this tool's completed commit, including an interrupted push.
        tx=self.state.get('transaction')
        if tx and self.head()!=tx['base']:
            if self.git(self.work,'rev-parse','HEAD^').strip()!=tx['base'] or self.git(self.work,'rev-parse','HEAD^{tree}').strip()!=tx['tree'] or tx['token'] not in self.git(self.work,'log','-1','--format=%B'):fail('Unrecognized publication history; stopped without merge/reset.')
            self.state['pending']=self.head();self.state.pop('transaction');self.save()
        self.clean()
        pending=self.state.get('pending')
        if pending:
            if self.head()!=pending:fail('Pending publication commit no longer matches HEAD.')
            if self.code('merge-base','--is-ancestor',pending,remote)==0:
                self.state.pop('pending');self.state['last_pushed']=pending;self.save()
                if pending!=remote:self.git(self.work,'checkout','--detach',remote)
            elif self.code('merge-base','--is-ancestor',remote,pending)==0:
                self.push();remote=self.head()
            else:fail('Remote main diverged from the retained paper commit; no automatic merge or force push.')
        elif self.head()!=remote:
            if self.code('merge-base','--is-ancestor','HEAD',remote)!=0:fail('Publication history is ahead/divergent without a known pending paper commit.')
            self.git(self.work,'checkout','--detach',remote)
        if self.state.get('transaction'):fail('Incomplete write/commit transaction preserved. Inspect publication changes; no automatic index cleanup.')
        self.clean()
        self.git(self.work,'var','GIT_AUTHOR_IDENT');self.git(self.work,'var','GIT_COMMITTER_IDENT')
        self.save()

    def push(self):
        head=self.head()
        # Normal push only. Failure leaves the commit and pending journal intact.
        self.git(self.work,'push','origin','HEAD:refs/heads/main')
        actual=self.git(self.work,'ls-remote','origin','refs/heads/main').split()[0]
        if actual!=head:fail('Remote main changed during push verification. Retained commit; inspect before retry.')
        self.state.pop('pending',None);self.state['last_pushed']=head;self.save()

    def ignored(self,name):
        result=self.code('check-ignore','-q','--',name)
        if result not in (0,1):fail('git check-ignore failed for '+name)
        return result==0
    def prepare(self):
        self.bootstrap();need=[];before={}
        for name,entry in self.files.items():
            p=safe_path(self.work,name)
            if p.exists() and not p.is_file():fail('File path is occupied by a directory: '+name)
            current=digest(p) if p.exists() else None;before[name]=current
            if current!=entry['sha256']:
                if current is not None and self.state['files'].get(name)!=current:fail('Server/local conflict, file preserved: '+name)
                need.append(name)
        for name in self.dirs:
            p=safe_path(self.work,name)
            if p.exists() and not p.is_dir():fail('Directory path occupied by file: '+name)
        ignore=safe_path(self.work,'.gitignore')
        raw=ignore.read_bytes() if ignore.exists() else b''
        generated=None
        if RULE not in raw.decode('utf-8-sig').splitlines():
            if not self.init:fail('Missing submission ignore rule. Daily sync never changes root .gitignore; run explicit initialization.')
            generated=(raw+(b'\n' if raw and not raw.endswith(b'\n') else b'')+RULE.encode()+b'\n').decode('utf-8')
        self.plan={'need':need,'head':self.head(),'before':before,'ignore_before':hashlib.sha256(raw).hexdigest(),
            'generated_ignore':generated,'manifest_sha256':digest(self.input),'token':uuid.uuid4().hex}
        write_json(self.job/'plan.json',self.plan)
        return {'ok':True,'need':need,'worktree':str(self.work),'head':self.head(),'skipped_figures':self.skipped}

    def apply(self):
        self.state=json.loads(self.statefile.read_text());plan=json.loads((self.job/'plan.json').read_text())
        if plan['manifest_sha256']!=digest(self.input):fail('Manifest changed after preflight.')
        if self.head()!=plan['head']:fail('Publication HEAD changed after preflight; rerun.')
        self.clean()
        if self.git(self.work,'remote','get-url','origin').strip()!=self.cfg['origin']:fail('Origin changed after preflight.')
        for name,old in plan['before'].items():
            p=safe_path(self.work,name)
            if (digest(p) if p.is_file() else None)!=old:fail('Server file changed after preflight: '+name)
        ignore=safe_path(self.work,'.gitignore');raw=ignore.read_bytes() if ignore.exists() else b''
        if hashlib.sha256(raw).hexdigest()!=plan['ignore_before']:fail('.gitignore changed after preflight.')
        # Validate the complete payload before modifying any worktree file.
        with zipfile.ZipFile(self.job/'payload.zip') as z:
            infos=z.infolist()
            if len(infos)!=len(plan['need']) or {i.filename for i in infos}!=set(plan['need']):fail('Payload does not match the planned incremental file list.')
            for i in infos:
                safe_path(self.work,i.filename)
                mode=i.external_attr>>16
                if stat.S_ISLNK(mode) or i.is_dir() or i.file_size!=self.files[i.filename]['size']:fail('Invalid ZIP entry: '+i.filename)
                h=hashlib.sha256()
                with z.open(i) as f:
                    for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
                if h.hexdigest()!=self.files[i.filename]['sha256']:fail('Upload hash mismatch: '+i.filename)
            for name in sorted(self.dirs):safe_path(self.work,name).mkdir(parents=True,exist_ok=True)
            for i in infos:
                dst=safe_path(self.work,i.filename);dst.parent.mkdir(parents=True,exist_ok=True)
                tmp=dst.with_name(dst.name+'.paper-sync-'+plan['token'])
                try:
                    with tmp.open('xb') as f,z.open(i) as source:
                        for b in iter(lambda:source.read(1024*1024),b''):f.write(b)
                    os.replace(tmp,dst)
                finally:
                    if tmp.exists():tmp.unlink()
        if plan['generated_ignore'] is not None:ignore.write_bytes(plan['generated_ignore'].encode('utf-8'))
        for name,entry in self.files.items():
            if digest(safe_path(self.work,name))!=entry['sha256']:fail('Post-upload hash mismatch: '+name)
        candidates=[name for name in self.files if not self.ignored(name)]
        if self.init and plan['generated_ignore'] is not None:candidates.append('.gitignore')
        for name in self.files:
            if 'submission' in PurePosixPath(name).parts and not self.ignored(name):fail('submission is not ignored: '+name)
        if self.code('diff','--cached','--quiet')!=0:fail('Index changed concurrently; preserved without staging.')
        changed=set(self.names('diff','--name-only','-z'))
        if not changed.issubset(set(candidates)):fail('Unrelated tracked changes appeared; preserved without staging.')
        if candidates:
            self.git(self.work,'add','--pathspec-from-file=-','--pathspec-file-nul',data=b''.join(n.encode('utf-8')+b'\0' for n in candidates))
        staged=set(self.names('diff','--cached','--name-only','-z'))
        if not staged.issubset(set(candidates)) or self.names('diff','--cached','--name-only','--diff-filter=D','-z'):fail('Unexpected staged path/deletion; preserved without commit.')
        if self.code('diff','--quiet')!=0:fail('Worktree/index changed while staging; preserved without commit.')
        for name,entry in self.files.items():
            if digest(safe_path(self.work,name))!=entry['sha256']:fail('Source changed during staging: '+name)
        self.state['files'].update({n:e['sha256'] for n,e in self.files.items()})
        if not staged:
            self.save()
            return {'ok':True,'message':'No Git changes; no empty commit. Uploaded %d file(s).'%len(plan['need']),'head':self.head(),'worktree':str(self.work),'uploaded':len(plan['need']),'committed':False,'skipped_figures':self.skipped}
        now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')
        tree=self.git(self.work,'write-tree').strip()
        token='Paper-Sync-Transaction: '+plan['token']
        self.state['transaction']={'base':self.head(),'tree':tree,'token':token,'paths':sorted(staged)};self.save()
        self.git(self.work,'commit','-m',('Initialize paper management ' if self.init else 'Sync paper ')+now,'-m',token)
        tx=self.state['transaction']
        if self.git(self.work,'rev-parse','HEAD^{tree}').strip()!=tree or self.git(self.work,'rev-parse','HEAD^').strip()!=tx['base']:fail('Commit hook changed expected content/history; retained, not pushed.')
        self.state['pending']=self.head();self.state.pop('transaction');self.save()
        self.clean();self.push()
        return {'ok':True,'message':'Committed and pushed main.','head':self.head(),'worktree':str(self.work),'uploaded':len(plan['need']),'committed':True,'committed_paths':sorted(staged),'skipped_figures':self.skipped}

def main():
    try:
        if len(sys.argv)!=3 or sys.argv[1] not in ('prepare','apply'):fail('Usage: sync_paper_server.py prepare|apply manifest.json')
        sync=Sync(sys.argv[2])
        with sync.locked():result=getattr(sync,sys.argv[1])()
        if sys.argv[1]=='apply':(sync.job/'payload.zip').unlink(missing_ok=True)
        print(json.dumps(result,ensure_ascii=False))
    except Exception as e:
        print(json.dumps({'ok':False,'error':str(e)},ensure_ascii=False));return 1
    return 0
if __name__=='__main__':sys.exit(main())
