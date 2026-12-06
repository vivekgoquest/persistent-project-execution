#!/usr/bin/env python3
"""Narrow GitHub publisher reference implementation; no deployment or acceptance authority."""
import argparse, hashlib, json, pathlib, re, subprocess, tempfile, datetime, sys

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")
HEX = re.compile(r"[0-9a-f]{64}\Z")
SHA = re.compile(r"[0-9a-f]{40}\Z")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
BRANCH = re.compile(r"[A-Za-z0-9][A-Za-z0-9_./-]{0,100}\Z")
PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*\Z")
RESERVED = ".ppe-publications"
class Rejected(Exception): pass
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
def load(path): return json.loads(pathlib.Path(path).read_text(),object_pairs_hook=unique_pairs)
def keys(x, expected):
    require(isinstance(x,dict) and set(x)==set(expected),"unexpected or missing fields")
def safe_path(p):
    require(isinstance(p,str) and PATH.fullmatch(p) and all(x not in (".","..") and x.lower()!=".git" for x in p.split("/")),"unsafe relative path")
    require(p.split("/")[0]!=RESERVED,"reserved receipt path")
    return p
def payload(root,p):
    p=safe_path(p)
    cur=root
    for part in p.split("/"):
        cur=cur/part
        require(not cur.is_symlink(),"symlink payload")
    require(cur.is_file() and cur.resolve().is_relative_to(root.resolve()),"payload not contained regular file")
    return cur.read_bytes()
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
    require(isinstance(e["files"],list) and e["files"],"empty payload")
    require(isinstance(e["exclusions"],list) and all(isinstance(x,str) for x in e["exclusions"]),"invalid exclusions")
    require(isinstance(g["allow"],dict) and g["allow"],"missing trusted allowlist")
    result={}
    for f in e["files"]:
        keys(f,["path","source","mode","sha256","size_bytes"])
        p=safe_path(f["path"]);source=safe_path(f["source"])
        require(p not in result,"duplicate target")
        require(f["mode"] in ("append_entry","replace") and g["allow"].get(p)==f["mode"],"unauthorized path or operation")
        require(isinstance(f["sha256"],str) and HEX.fullmatch(f["sha256"]) and type(f["size_bytes"]) is int and 0<=f["size_bytes"]<=1048576,"invalid hash or size")
        b=payload(root,source)
        require(len(b)==f["size_bytes"] and digest(b)==f["sha256"],"payload hash or size mismatch")
        if f["mode"]=="append_entry":verify_entry(b,e["turn_id"])
        result[p]=(f,b)
    require(set(result)==set(g["allow"]),"grant payload incomplete")
    require(not any(p.startswith(q+"/") for p in result for q in result if p!=q),"target path overlap")
    return result
def git(d,*args,check=True):
    p=subprocess.run(["git","-c","core.hooksPath=/dev/null",*args],cwd=d,capture_output=True)
    if check and p.returncode: raise Rejected("git operation failed: "+args[0])
    return p
def blob(d,rev,p):
    r=git(d,"ls-tree",rev,"--",p)
    if not r.stdout:return None
    rows=r.stdout.splitlines();require(len(rows)==1,"ambiguous tree path")
    meta,name=rows[0].split(b"\t",1);mode,typ,obj=meta.split()
    require(name.decode()==p and mode in (b"100644",b"100755") and typ==b"blob","target is not regular blob")
    return git(d,"cat-file","blob",obj.decode()).stdout
def current(d,branch):
    git(d,"fetch","--no-tags","origin","refs/heads/"+branch)
    return git(d,"rev-parse","FETCH_HEAD").stdout.decode().strip()
def verify_published(d,head,rpath,e,eh,entries):
    raw=blob(d,head,rpath)
    if raw is None:return None
    r=json.loads(raw,object_pairs_hook=unique_pairs)
    require(r.get("envelope_sha256")==eh and r.get("turn_id")==e["turn_id"],"same turn ID with conflicting content")
    require(set(r.get("applied",{}))==set(entries),"receipt payload set mismatch")
    commit=git(d,"log","-1","--format=%H",head,"--",rpath).stdout.decode().strip()
    require(SHA.fullmatch(commit) and blob(d,commit,rpath)==raw,"receipt history missing")
    # Validate the original publication, not equality to a later journal with more entries.
    for p,(f,b) in entries.items():
        published=blob(d,commit,p);require(published is not None,"published artifact missing")
        a=r["applied"][p];require(a["input_sha256"]==digest(b) and a["result_sha256"]==digest(published),"receipt hash mismatch")
        if f["mode"]=="append_entry":
            require(published.count(b)==1 and published.count(markers(e["turn_id"])[0])==1,"entry mismatch at publication")
            latest=blob(d,head,p)
            require(latest is not None and latest.count(b)==1 and latest.count(markers(e["turn_id"])[0])==1,"published journal entry lost or duplicated")
        else:require(published==b,"replacement bytes mismatch")
    return {"version":1,"turn_id":e["turn_id"],"status":"verified","repository":e["repository"],"branch":e["branch"],"publication_commit":commit,"observed_head":head,"observed_at":now(),"envelope_sha256":eh,"applied":r["applied"],"exclusions":e["exclusions"]}
def publish(e,g,root,*,push_fn=None):
    entries=validate(e,g,root);eh=digest(canonical(e));rpath=f"{RESERVED}/{e['turn_id']}.json"
    # Trusted grant is supplied by the caller from a separate control plane, not accepted from the executor.
    vis=subprocess.check_output(["gh","api","repos/"+g["repository"],"--jq",".visibility"],text=True).strip()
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
            git(d,"checkout","-q","--detach",head)
            git(d,"reset","--hard",head)
            applied={}
            for p,(f,b) in entries.items():
                old=blob(d,head,p);base=blob(d,e["base_commit"],p)
                if f["mode"]=="append_entry":
                    require(old is not None and base is not None and old.startswith(base) and old.endswith(b"\n"),"journal missing or non-append conflict")
                    start,end=markers(e["turn_id"]);require(start not in old and end not in old,"turn marker exists without verified receipt")
                    out=old+b
                else:
                    require(old==base,"stale replacement conflict")
                    out=b
                dst=d/p;cur=d
                for part in p.split("/"):
                    cur=cur/part;require(not cur.is_symlink(),"symlink target")
                dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(out)
                applied[p]={"mode":f["mode"],"input_sha256":digest(b),"result_sha256":digest(out)}
            rec={"version":1,"turn_id":e["turn_id"],"envelope_sha256":eh,"base_commit":e["base_commit"],"parent_head":head,"applied":applied}
            dst=d/rpath;require(not dst.parent.is_symlink(),"symlink receipt directory")
            dst.parent.mkdir(exist_ok=True);dst.write_bytes(canonical(rec))
            git(d,"add","--",*entries,rpath)
            git(d,"-c","user.name=PPE Publisher","-c","user.email=ppe-publisher@users.noreply.github.com","commit","-qm","PPE: "+e["turn_id"])
            candidate=git(d,"rev-parse","HEAD").stdout.decode().strip()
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
            require(observed!=head,"publication not observed; pending")
            # Head moved, retry only after observing the new remote state.
        raise Rejected("remote contention: pending after three transport attempts")
def main():
    p=argparse.ArgumentParser();p.add_argument("--envelope",required=True);p.add_argument("--grant",required=True);p.add_argument("--payload-root",required=True);a=p.parse_args()
    try:r=publish(load(a.envelope),load(a.grant),pathlib.Path(a.payload_root))
    except (Rejected,ValueError,OSError,subprocess.SubprocessError) as ex:
        print(json.dumps({"status":"rejected_or_pending","reason":str(ex)}));return 1
    print(json.dumps(r,indent=2));return 0
if __name__=="__main__":sys.exit(main())
