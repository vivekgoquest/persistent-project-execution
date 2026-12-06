#!/usr/bin/env python3
"""Narrow GitHub publisher reference implementation; no deployment or acceptance authority."""
import argparse, hashlib, json, pathlib, re, subprocess, tempfile, datetime, sys, os, stat, shutil

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
SHA = re.compile(r"[0-9a-f]{40}\Z")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
BRANCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9_./-]{0,100}\Z")
PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\Z")
RESERVED = ".ppe-publications"
MAX_FILE = 1048576
MAX_BATCH = 8 * MAX_FILE
MAX_FILES = 32
MAX_TREE_BLOB = 8 * MAX_FILE
GIT = shutil.which("git")
GH = shutil.which("gh")
class Rejected(Exception): pass
class Pending(Rejected): pass
def require(ok, why):
    if not ok: raise Rejected(why)
def digest(b): return hashlib.sha256(b).hexdigest()
def canonical(x): return (json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key: "+k);d[k]=v
    return d
def load(path):
    path=pathlib.Path(path)
    return json.loads(payload(path.parent,path.name,MAX_FILE),object_pairs_hook=unique_pairs)
def keys(x, expected):
    require(isinstance(x,dict) and set(x)==set(expected),"unexpected or missing fields")
def safe_path(p):
    require(isinstance(p,str) and PATH.fullmatch(p) and all(x not in (".","..") and x.lower()!=".git" for x in p.split("/")),"unsafe relative path")
    require(p.split("/")[0].lower()!=RESERVED and all(len(x)<=255 for x in p.split("/")) and len(p)<=1024,"reserved receipt path or excessive length")
    return p
def payload(root,p,limit=MAX_FILE):
    """Read from anchored directory descriptors; reject links, devices and concurrent mutation."""
    p=safe_path(p)
    root=pathlib.Path(root)
    flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
    fds=[]
    try:
        fds.append(os.open(root,flags))
        parts=p.split("/")
        for part in parts[:-1]:
            fds.append(os.open(part,flags,dir_fd=fds[-1]))
        fd=os.open(parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fds[-1])
        fds.append(fd)
        before=os.fstat(fd)
        require(stat.S_ISREG(before.st_mode),"payload not contained regular file")
        require(before.st_nlink==1,"hardlink payload")
        require(before.st_size<=limit,"payload hash or size bound exceeded")
        with os.fdopen(os.dup(fd),"rb") as stream:
            data=stream.read(limit+1)
        after=os.fstat(fd)
        signature=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
        require(signature(before)==signature(after) and len(data)==before.st_size and len(data)<=limit,"payload changed during read")
        return data
    except OSError as ex:
        raise Rejected("symlink payload or inaccessible path") from ex
    finally:
        for fd in reversed(fds):os.close(fd)
def markers(t): return (f"<!-- PPE:{t} -->\n".encode(),f"<!-- /PPE:{t} -->\n".encode())
def verify_entry(data,t):
    start,end=markers(t)
    require(data.startswith(start) and data.endswith(end) and data.count(start)==data.count(end)==1,"invalid entry delimiters")
    body=data[len(start):-len(end)]
    require(body.strip() and b"<!-- PPE:" not in body and b"<!-- /PPE:" not in body,"empty or embedded turn marker")
def validate(e,g,root):
    keys(e,["version","turn_id","repository","branch","base_commit","standing","files","exclusions"])
    keys(g,["version","repository","branch","visibility","turn_id","base_commit","allow"])
    require(type(e["version"]) is int and type(g["version"]) is int and e["version"]==g["version"]==1,"unsupported version")
    for k in ["repository","branch","turn_id","base_commit"]:require(e[k]==g[k],"grant mismatch: "+k)
    require(isinstance(e["repository"],str) and REPO.fullmatch(e["repository"]),"invalid repository")
    require(isinstance(e["branch"],str) and BRANCH.fullmatch(e["branch"]) and ".." not in e["branch"] and not e["branch"].endswith(("/",".lock")),"invalid branch")
    require(isinstance(e["turn_id"],str) and ID.fullmatch(e["turn_id"]),"invalid turn ID")
    require(isinstance(e["base_commit"],str) and SHA.fullmatch(e["base_commit"]),"invalid base")
    require(g["visibility"]=="private","reference publisher only supports private repos")
    require(e["standing"]=="pending_publication","invalid execution standing")
    require(isinstance(e["files"],list) and 0<len(e["files"])<=MAX_FILES,"empty payload or file count bound")
    require(isinstance(e["exclusions"],list) and len(e["exclusions"])<=MAX_FILES and all(isinstance(x,str) and len(x)<=4096 for x in e["exclusions"]),"invalid exclusions")
    require(isinstance(g["allow"],dict) and g["allow"],"missing trusted allowlist")
    result={}
    total=0
    for f in e["files"]:
        keys(f,["path","source","mode","sha256","size_bytes"])
        p=safe_path(f["path"]);source=safe_path(f["source"])
        require(p.casefold() not in {q.casefold() for q in result},"duplicate target or case collision")
        require(f["mode"] in ("append_entry","replace") and g["allow"].get(p)==f["mode"],"unauthorized path or operation")
        require(isinstance(f["sha256"],str) and HEX.fullmatch(f["sha256"]) and type(f["size_bytes"]) is int and 0<=f["size_bytes"]<=MAX_FILE,"invalid hash or size")
        total+=f["size_bytes"]
        require(total<=MAX_BATCH,"batch byte bound")
        b=payload(root,source,f["size_bytes"])
        require(len(b)==f["size_bytes"] and digest(b)==f["sha256"],"payload hash or size mismatch")
        if f["mode"]=="append_entry":verify_entry(b,e["turn_id"])
        result[p]=(f,b)
    require(set(result)==set(g["allow"]),"grant payload incomplete")
    require(not any(p.casefold().startswith(q.casefold()+"/") for p in result for q in result if p!=q),"target path overlap")
    return result
def git(d,*args,check=True,input=None):
    """No checkout, no hooks, no inherited Git config or arbitrary protocols."""
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT="0",
               GIT_CONFIG_SYSTEM=os.devnull,GIT_ATTR_NOSYSTEM="1")
    require(GIT is not None and GH is not None,"git or gh unavailable")
    cmd=[GIT,"-c","core.hooksPath=/dev/null","-c","credential.helper=","-c",
         "credential.helper=!"+GH+" auth git-credential","-c","protocol.allow=never",
         "-c","protocol.https.allow=always","-c","http.followRedirects=false",
         "-c","core.attributesFile=/dev/null","-c","commit.gpgsign=false",*args]
    try:p=subprocess.run(cmd,cwd=d,env=env,input=input,capture_output=True,timeout=90)
    except subprocess.TimeoutExpired:
        if not check:return subprocess.CompletedProcess(cmd,124,b"",b"transport timeout")
        raise Pending("git operation timed out: "+args[0])
    if check and p.returncode:
        if args[0] in ("fetch","push"):raise Pending("git transport failed: "+args[0])
        raise Rejected("git operation failed: "+args[0])
    return p
def blob(d,rev,p):
    r=git(d,"ls-tree",rev,"--",p)
    if not r.stdout:return None
    rows=r.stdout.splitlines();require(len(rows)==1,"ambiguous tree path")
    meta,name=rows[0].split(b"\t",1);mode,typ,obj=meta.split()
    require(name.decode()==p and mode in (b"100644",b"100755") and typ==b"blob","target is not regular blob")
    require(int(git(d,"cat-file","-s",obj.decode()).stdout)<=MAX_TREE_BLOB,"remote blob exceeds bound")
    return git(d,"cat-file","blob",obj.decode()).stdout
def current(d,branch):
    git(d,"fetch","--no-tags","origin","refs/heads/"+branch)
    return git(d,"rev-parse","FETCH_HEAD").stdout.decode().strip()
def verify_published(d,head,rpath,e,eh,entries):
    raw=blob(d,head,rpath)
    if raw is None:return None
    try:r=json.loads(raw,object_pairs_hook=unique_pairs)
    except (ValueError,UnicodeError) as ex:raise Rejected("malformed remote receipt") from ex
    keys(r,["version","turn_id","envelope_sha256","base_commit","parent_head","applied"])
    require(type(r["version"]) is int and r["version"]==1,"receipt version mismatch")
    require(r["envelope_sha256"]==eh and r["turn_id"]==e["turn_id"],"same turn ID with conflicting content")
    require(r["base_commit"]==e["base_commit"] and isinstance(r["parent_head"],str) and SHA.fullmatch(r["parent_head"]),"receipt base or parent mismatch")
    require(isinstance(r["applied"],dict) and set(r["applied"])==set(entries),"receipt payload set mismatch")
    history=git(d,"log","--full-history","--format=%H",head,"--",rpath).stdout.decode().splitlines()
    require(len(history)==1 and SHA.fullmatch(history[0]),"receipt history modified or missing")
    commit=history[0]
    require(blob(d,commit,rpath)==raw,"receipt history missing")
    parents=git(d,"rev-list","--parents","-n","1",commit).stdout.decode().split()
    require(parents==[commit,r["parent_head"]],"receipt parent mismatch")
    parent=r["parent_head"]
    require(git(d,"merge-base","--is-ancestor",e["base_commit"],parent,check=False).returncode==0,"receipt base not ancestor")
    require(set(git(d,"diff","--name-only",parent,commit).stdout.decode().splitlines())==set(entries)|{rpath},"receipt changed paths mismatch")
    for p,(f,b) in entries.items():
        published=blob(d,commit,p);require(published is not None,"published artifact missing")
        prior=blob(d,parent,p);base=blob(d,e["base_commit"],p)
        a=r["applied"][p];keys(a,["mode","input_sha256","result_sha256"])
        require(a["mode"]==f["mode"] and a["input_sha256"]==digest(b) and a["result_sha256"]==digest(published),"receipt hash or mode mismatch")
        if f["mode"]=="append_entry":
            require(prior is not None and base is not None and prior.startswith(base) and published==prior+b,"entry is not an exact append")
            require(published.count(b)==1 and published.count(markers(e["turn_id"])[0])==1,"entry mismatch at publication")
            latest=blob(d,head,p)
            require(latest is not None and latest.startswith(published) and latest.count(b)==1 and latest.count(markers(e["turn_id"])[0])==1,"published journal entry lost or duplicated")
        else:require(prior==base and published==b,"replacement bytes or base mismatch")
    return {"version":1,"turn_id":e["turn_id"],"status":"verified","repository":e["repository"],"branch":e["branch"],"publication_commit":commit,"observed_head":head,"observed_at":now(),"envelope_sha256":eh,"applied":r["applied"],"exclusions":e["exclusions"]}
def stage_blob(d,path,data):
    oid=git(d,"hash-object","-w","--stdin","--no-filters",input=data).stdout.decode().strip()
    require(SHA.fullmatch(oid),"invalid staged object")
    git(d,"update-index","--add","--cacheinfo","100644",oid,path)
def check_tree_path(d,head,p):
    # Reject case aliases and non-directory ancestors, without materializing the tree.
    parts=p.split("/")
    tree=head
    for i,part in enumerate(parts):
        rows=git(d,"ls-tree","-z",tree).stdout.split(b"\0")
        names={}
        for row in rows:
            if not row:continue
            meta,name=row.split(b"\t",1)
            try:key=name.decode().casefold()
            except UnicodeError:continue
            if key==part.casefold():
                require(name.decode()==part and key not in names,"case-colliding tree path")
                names[key]=meta.split()
        if part.casefold() not in names:return
        mode,typ,oid=names[part.casefold()]
        if i<len(parts)-1:
            require(typ==b"tree","target ancestor not directory")
            tree=oid.decode()
        else:require(typ==b"blob" and mode in (b"100644",b"100755"),"target is not regular blob")
def publish(e,g,root,*,push_fn=None):
    entries=validate(e,g,root);eh=digest(canonical(e));rpath=f"{RESERVED}/{e['turn_id']}.json"
    # Trusted grant is supplied by the caller from a separate control plane, not accepted from the executor.
    try:vis=subprocess.check_output([GH,"api","--hostname","github.com","repos/"+g["repository"],"--jq",".visibility"],text=True,timeout=30,stderr=subprocess.DEVNULL).strip()
    except (subprocess.SubprocessError,OSError) as ex:raise Pending("repository visibility could not be verified") from ex
    require(vis==g["visibility"],"repository visibility changed")
    remote="https://github.com/"+g["repository"]+".git"
    with tempfile.TemporaryDirectory(prefix="ppe-publish-") as tmp:
        d=pathlib.Path(tmp);git(d,"init","-q");git(d,"remote","add","origin",remote)
        for attempt in range(3):
            head=current(d,e["branch"])
            found=verify_published(d,head,rpath,e,eh,entries)
            if found:return {**found,"disposition":"already_present","attempt":attempt+1}
            require(git(d,"merge-base","--is-ancestor",e["base_commit"],head,check=False).returncode==0,"base not ancestor of current head")
            # Build a fresh temporary worktree; never mutate caller's checkout.
            git(d,"read-tree",head)
            applied={}
            for p,(f,b) in entries.items():
                check_tree_path(d,head,p)
                old=blob(d,head,p);base=blob(d,e["base_commit"],p)
                if f["mode"]=="append_entry":
                    require(old is not None and base is not None and old.startswith(base) and old.endswith(b"\n"),"journal missing or non-append conflict")
                    start,end=markers(e["turn_id"]);require(start not in old and end not in old,"turn marker exists without verified receipt")
                    out=old+b
                else:
                    require(old==base,"stale replacement conflict")
                    out=b
                require(len(out)<=MAX_TREE_BLOB,"result blob exceeds bound")
                stage_blob(d,p,out)
                applied[p]={"mode":f["mode"],"input_sha256":digest(b),"result_sha256":digest(out)}
            rec={"version":1,"turn_id":e["turn_id"],"envelope_sha256":eh,"base_commit":e["base_commit"],"parent_head":head,"applied":applied}
            check_tree_path(d,head,rpath)
            stage_blob(d,rpath,canonical(rec))
            tree=git(d,"write-tree").stdout.decode().strip()
            candidate=git(d,"-c","user.name=PPE Publisher","-c","user.email=ppe-publisher@users.noreply.github.com","commit-tree",tree,"-p",head,"-m","PPE: "+e["turn_id"]).stdout.decode().strip()
            git(d,"update-ref","HEAD",candidate)
            require(blob(d,candidate,rpath)==canonical(rec),"staged receipt bytes differ")
            for p,a in applied.items():require(digest(blob(d,candidate,p))==a["result_sha256"],"staged payload bytes differ")
            changed=set(git(d,"diff","--name-only",head,candidate).stdout.decode().splitlines())
            require(changed==set(entries)|{rpath},"unexpected changed paths or no-op replacement")
            # Non-forced push: GitHub rejects non-fast-forward races.
            push=push_fn(d,e["branch"]) if push_fn else git(d,"push","origin","HEAD:refs/heads/"+e["branch"],check=False)
            # A successful push response is not closure. Read back even if push failed.
            observed=current(d,e["branch"])
            found=verify_published(d,observed,rpath,e,eh,entries)
            if found:return {**found,"disposition":"published" if push.returncode==0 else "recovered_after_uncertain_ack","attempt":attempt+1,"push_returncode":push.returncode}
            if observed==head:raise Pending("publication not observed; pending")
            # Head moved, retry only after observing the new remote state.
        raise Pending("remote contention: pending after three transport attempts")
def main():
    p=argparse.ArgumentParser();p.add_argument("--envelope",required=True);p.add_argument("--grant",required=True);p.add_argument("--payload-root",required=True);a=p.parse_args()
    try:r=publish(load(a.envelope),load(a.grant),pathlib.Path(a.payload_root))
    except Pending as ex:
        print(json.dumps({"status":"pending","reason":str(ex)}));return 2
    except (Rejected,ValueError,OSError,TypeError,KeyError,subprocess.SubprocessError) as ex:
        print(json.dumps({"status":"rejected","reason":str(ex)}));return 1
    print(json.dumps(r,indent=2));return 0
if __name__=="__main__":sys.exit(main())
