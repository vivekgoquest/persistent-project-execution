#!/usr/bin/env python3
"""Small trusted-controller adapter: durable intent/attempt/result receipts for admitted writes.

Requires a controller-owned ledger and sealed inputs. Does not create credentials or a sandbox.
"""
import argparse, fcntl, json, os, pathlib, tempfile, sys
import admission as a
import publisher as p

def atomic(path,data):
    path=pathlib.Path(path)
    fd,tmp=tempfile.mkstemp(prefix=".write-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(dfd)
        finally:os.close(dfd)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def run(envelope,grant,root,policy,catalog,source_root,ledger,review=None,event=None,*,after_publish=None):
    # Controller—not executor—selects route and passes grant, policy and evidence.
    # Bind every trusted input and payload manifest into one immutable intent.
    intent={"version":1,"envelope":envelope,"grant":grant,"policy":policy,"catalog":catalog,"review":review,"event":event}
    raw=p.canonical(intent);key=p.digest(raw)
    ledger=pathlib.Path(ledger)
    p.require(ledger.is_dir() and not ledger.is_symlink(),"trusted ledger unavailable")
    op=ledger/key
    op.mkdir(mode=0o700,exist_ok=True)
    p.require(not op.is_symlink(),"unsafe ledger path")
    with (op/"lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        ip=op/"intent.json"
        if ip.exists():p.require(ip.read_bytes()==raw,"ledger intent changed")
        else:atomic(ip,raw)
        attempt=len(list(op.glob("attempt-*.json")))+1
        ap=op/f"attempt-{attempt:04d}.json"
        record={"intent_sha256":key,"attempt":attempt,"started_at":p.now(),"status":"pending","standing":"intent persisted before admission or remote operation"}
        atomic(ap,p.canonical(record))
        try:
            admitted=a.admit(envelope,grant,root,policy,catalog,source_root,review,event)
            record["admission"]=admitted
            atomic(ap,p.canonical(record))
            result=p.publish(envelope,grant,root)
            if after_publish:after_publish(result)
            record.update(status="verified",completed_at=p.now(),publication=result)
        except p.Pending as exc:
            record.update(status="pending",completed_at=p.now(),reason=str(exc))
        except (p.Rejected,ValueError,TypeError,KeyError) as exc:
            record.update(status="rejected",completed_at=p.now(),reason=str(exc))
        # Unexpected errors/crash leave the prior pending record, never a false success.
        atomic(ap,p.canonical(record))
        return record

def main():
    q=argparse.ArgumentParser()
    for n in ("envelope","grant","payload-root","policy","catalog","source-root","ledger"):q.add_argument("--"+n,required=True)
    q.add_argument("--review");q.add_argument("--event")
    x=q.parse_args()
    try:r=run(p.load(x.envelope),p.load(x.grant),pathlib.Path(x.payload_root),p.load(x.policy),p.load(x.catalog),pathlib.Path(x.source_root),pathlib.Path(x.ledger),p.load(x.review) if x.review else None,p.load(x.event) if x.event else None)
    except (p.Rejected,ValueError,TypeError,KeyError,OSError) as e:
        print(json.dumps({"status":"rejected_or_controller_unavailable","reason":str(e)}));return 1
    print(json.dumps(r,indent=2))
    return {"verified":0,"rejected":1,"pending":2}[r["status"]]
if __name__=="__main__":sys.exit(main())
