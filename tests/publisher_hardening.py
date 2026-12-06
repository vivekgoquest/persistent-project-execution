#!/usr/bin/env python3
"""Iteration 6 hardening tests; explicit disposable private branch required."""
import pathlib, tempfile, sys, json, hashlib, copy, os, subprocess, argparse, socket
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
import publisher as p

def run(repo,branch,base,output):
    output=pathlib.Path(output);output.mkdir(parents=True,exist_ok=True)
    checks=[]
    def ok(name,detail=True):
        checks.append({"name":name,"passed":True,"detail":detail})
        (output/"hardening-receipt.json").write_text(json.dumps({"passed":len(checks),"checks":checks,"standing":"local adversarial inputs and actual disposable private GitHub operations; controlled fault injection where noted"},indent=2)+"\n")
        print("PASS",name,flush=True)
    def head():
        return subprocess.check_output(["git","ls-remote","https://github.com/"+repo+".git","refs/heads/"+branch],text=True).split()[0]
    def env(t,text="Synthetic entry",path="contract/journal.md",mode="append_entry",revision=base):
        d=output/t;d.mkdir(exist_ok=True)
        b=text.encode()
        if mode=="append_entry":b=p.markers(t)[0]+b+b"\n"+p.markers(t)[1]
        (d/"entry").write_bytes(b)
        common={"version":1,"repository":repo,"branch":branch,"base_commit":revision,"turn_id":t}
        return {**common,"standing":"pending_publication","files":[{"path":path,"source":"entry","mode":mode,"sha256":p.digest(b),"size_bytes":len(b)}],"exclusions":[]},{**common,"visibility":"private","allow":{path:mode}},d
    def reject(name,fn,match,remote=False,typ=p.Rejected):
        before=head() if remote else None
        try:fn()
        except typ as e:
            assert match in str(e),(name,str(e));detail=str(e)
        else:raise AssertionError("unexpected pass "+name)
        if remote:assert head()==before,"rejected request changed remote"
        ok(name,detail)
    e,g,d=env("H-LOCAL")
    outside=output/"outside";outside.write_bytes((d/"entry").read_bytes())
    os.link(outside,d/"hard")
    e1=copy.deepcopy(e);e1["files"][0]["source"]="hard"
    reject("hardlink to outside file",lambda:p.validate(e1,g,d),"hardlink")
    (d/"symdir").symlink_to(output,target_is_directory=True)
    e1=copy.deepcopy(e);e1["files"][0]["source"]="symdir/outside"
    reject("symlink ancestor",lambda:p.validate(e1,g,d),"symlink")
    link=output/"rootlink";link.symlink_to(d,target_is_directory=True)
    reject("symlink payload root",lambda:p.validate(e,g,link),"symlink")
    os.mkfifo(d/"fifo")
    e1=copy.deepcopy(e);e1["files"][0]["source"]="fifo"
    reject("FIFO nonblocking rejection",lambda:p.validate(e1,g,d),"regular file")
    (d/"large").write_bytes(b"x"*(p.MAX_FILE+1))
    reject("oversized file rejected before read",lambda:p.payload(d,"large"),"size bound")
    e1=copy.deepcopy(e);e1["files"]*=33
    reject("file count bound",lambda:p.validate(e1,g,d),"file count bound")
    e1=copy.deepcopy(e);g1=copy.deepcopy(g);e1["files"]=[];g1["allow"]={}
    data=b"x"*p.MAX_FILE;(d/"mb").write_bytes(data)
    for i in range(9):
        path="contract/big"+str(i);e1["files"].append({"path":path,"source":"mb","mode":"replace","sha256":p.digest(data),"size_bytes":len(data)});g1["allow"][path]="replace"
    reject("aggregate byte bound",lambda:p.validate(e1,g1,d),"batch byte bound")
    e1=copy.deepcopy(e);g1=copy.deepcopy(g);e1["files"].append({**e1["files"][0],"path":"contract/JOURNAL.md"});g1["allow"]["contract/JOURNAL.md"]="append_entry"
    reject("case-colliding target set",lambda:p.validate(e1,g1,d),"case collision")
    e1=copy.deepcopy(e);g1=copy.deepcopy(g);e1["files"][0]["path"]=".PPE-PUBLICATIONS/h.json";g1["allow"]={".PPE-PUBLICATIONS/h.json":"append_entry"}
    reject("reserved namespace case alias",lambda:p.validate(e1,g1,d),"reserved receipt path")
    e1=copy.deepcopy(e);e1["files"][0]["size_bytes"]=True
    reject("boolean size rejected",lambda:p.validate(e1,g,d),"invalid hash or size")
    e1=copy.deepcopy(e);e1["files"][0]["source"]=["entry"]
    reject("malformed source type rejected",lambda:p.validate(e1,g,d),"unsafe relative path")
    # Controlled injection: mutate the same file after the first fstat, before reading.
    m=d/"mutating";m.write_bytes(b"abc");real=p.os.fstat;counter=[0]
    def mutated(fd):
        result=real(fd);counter[0]+=1
        if counter[0]==1:m.write_bytes(b"abcd")
        return result
    with patch.object(p.os,"fstat",side_effect=mutated):
        reject("injected concurrent file mutation",lambda:p.payload(d,"mutating"),"payload changed")
    # Controlled directory substitution after opening the directory descriptor.
    (d/"anchored").mkdir();(d/"anchored"/"item").write_bytes(b"original")
    realopen=p.os.open
    def renamed(path,*args,**kw):
        fd=realopen(path,*args,**kw)
        if path=="anchored":
            (d/"anchored").rename(d/"old-anchored");(d/"anchored").mkdir();(d/"anchored"/"item").write_bytes(b"substitute")
        return fd
    with patch.object(p.os,"open",side_effect=renamed):
        assert p.payload(d,"anchored/item")==b"original"
    ok("directory substitution remains anchored to original descriptor")
    # Git config injection applies only to the publisher subprocess; harmless filter fails if invoked.
    args=env("H-CONFIG","Exact LF bytes despite fixture attributes.")
    inject={"GIT_CONFIG_COUNT":"3","GIT_CONFIG_KEY_0":"filter.ppe-adversarial.clean","GIT_CONFIG_VALUE_0":"false","GIT_CONFIG_KEY_1":"filter.ppe-adversarial.required","GIT_CONFIG_VALUE_1":"true","GIT_CONFIG_KEY_2":"core.autocrlf","GIT_CONFIG_VALUE_2":"true","GIT_DIR":str(output/"nonexistent-git")}
    with patch.dict(os.environ,inject):
        rec=p.publish(*args)
    assert rec["status"]=="verified"
    ok("hostile Git config ignored; exact object publication",rec)
    # Confirm actual transport refusal via loopback proxy. No real network settings changed.
    args=env("H-TRANSPORT","Recovery after unavailable transport.")
    fail_receipt={}
    def refuse(d,b):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
            result=p.git(d,"-c","http.proxy=http://127.0.0.1:"+str(port),"-c","http.proxyAuthMethod=basic","push","origin","HEAD:refs/heads/"+b,check=False)
        assert result.returncode!=0
        fail_receipt.update(returncode=result.returncode,diagnostic="loopback non-listening proxy; git push failed")
        return result
    reject("actual refused Git transport yields pending",lambda:p.publish(*args,push_fn=refuse),"pending",remote=True,typ=p.Pending)
    ok("transport failure observed",fail_receipt)
    rec=p.publish(*args);assert rec["status"]=="verified"
    ok("later authorized retry after refused transport",rec)
    # Readback fails after real accepted push, then recover on next invocation.
    args=env("H-READBACK","Accepted push with unavailable readback.")
    real_current=p.current;calls=[0]
    def unavailable(d,b):
        calls[0]+=1
        if calls[0]==2:raise p.Pending("injected post-push readback interruption")
        return real_current(d,b)
    before=head()
    with patch.object(p,"current",side_effect=unavailable):
        reject("injected post-push readback interruption remains pending",lambda:p.publish(*args),"readback interruption",typ=p.Pending)
    assert head()!=before
    rec=p.publish(*args);assert rec["disposition"]=="already_present"
    ok("later readback recovers accepted commit without duplication",rec)
    args=env("H-CASE","Alias",path="contract/Journal.md")
    reject("remote case alias rejected",lambda:p.publish(*args),"case-colliding tree path",remote=True)
    # Build deliberately hostile remote tree on this dedicated branch via Git plumbing.
    def mutate(changes,message):
        with tempfile.TemporaryDirectory() as t:
            p.git(t,"init","-q");p.git(t,"remote","add","origin","https://github.com/"+repo+".git")
            old=p.current(t,branch);p.git(t,"read-tree",old)
            for path,data,mode in changes:
                oid=p.git(t,"hash-object","-w","--stdin","--no-filters",input=data).stdout.decode().strip()
                p.git(t,"update-index","--add","--cacheinfo",mode,oid,path)
            tree=p.git(t,"write-tree").stdout.decode().strip()
            commit=p.git(t,"-c","user.name=PPE Test","-c","user.email=ppe-test@users.noreply.github.com","commit-tree",tree,"-p",old,"-m",message).stdout.decode().strip()
            p.git(t,"update-ref","HEAD",commit);p.git(t,"push","origin","HEAD:refs/heads/"+branch)
            assert p.current(t,branch)==commit
            return commit
    rev=mutate([("contract/link",b"journal.md","120000"),("contract/alias-parent",b"journal.md","120000")],"Synthetic hostile symlink tree")
    args=env("H-REMOTELINK","Should not replace symlink",path="contract/link",mode="replace",revision=rev)
    reject("remote symlink target rejected",lambda:p.publish(*args),"not regular blob",remote=True)
    args=env("H-PARENT","Should not enter symlink",path="contract/alias-parent/item",mode="replace",revision=rev)
    reject("remote symlink ancestor rejected",lambda:p.publish(*args),"ancestor not directory",remote=True)
    # Tamper with actual receipt after accepted publication, preserving history.
    args=env("H-TAMPER","Receipt tamper target.",revision=rev)
    rec=p.publish(*args);assert rec["status"]=="verified";ok("original receipt before tampering",rec)
    with tempfile.TemporaryDirectory() as t:
        p.git(t,"init","-q");p.git(t,"remote","add","origin","https://github.com/"+repo+".git");h=p.current(t,branch)
        raw=json.loads(p.blob(t,h,".ppe-publications/H-TAMPER.json"))
    raw["applied"]["contract/journal.md"]["mode"]="replace"
    mutate([(".ppe-publications/H-TAMPER.json",p.canonical(raw),"100644")],"Synthetic receipt tamper")
    reject("tampered remote receipt rejected",lambda:p.publish(*args),"receipt history modified",remote=True)
    # Entirely malformed receipt for fresh turn.
    args=env("H-BADRECEIPT","Fresh turn malformed receipt.")
    mutate([(".ppe-publications/H-BADRECEIPT.json",b"[]\n","100644")],"Synthetic malformed receipt")
    reject("malformed receipt shape rejected",lambda:p.publish(*args),"unexpected or missing fields",remote=True)
    print("HARDENING_COMPLETE",len(checks),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--repo",required=True);a.add_argument("--branch",required=True);a.add_argument("--base",required=True);a.add_argument("--output",required=True);x=a.parse_args();run(x.repo,x.branch,x.base,x.output)
