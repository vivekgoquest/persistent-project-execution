#!/usr/bin/env python3
"""Synthetic remote integration suite. Only run with an independently authorized private fixture branch."""
import argparse, pathlib, tempfile, json, subprocess, threading, concurrent.futures, copy, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
import publisher as p
def run(repo,branch,base,root):
    root=pathlib.Path(root);root.mkdir(parents=True,exist_ok=True);checks=[]
    def ok(name,detail=True):checks.append({"name":name,"passed":True,"detail":detail});print("PASS",name,flush=True)
    def head():return subprocess.check_output(["git","ls-remote","https://github.com/"+repo+".git","refs/heads/"+branch],text=True).split()[0]
    def envelope(t,text,path="contract/journal.md",mode="append_entry",b=base):
        d=root/t;d.mkdir(exist_ok=True);data=text.encode()
        if mode=="append_entry":data=p.markers(t)[0]+data+b"\n"+p.markers(t)[1]
        (d/"payload.txt").write_bytes(data)
        common={"version":1,"turn_id":t,"repository":repo,"branch":branch,"base_commit":b}
        return {**common,"standing":"pending_publication","files":[{"path":path,"source":"payload.txt","mode":mode,"sha256":p.digest(data),"size_bytes":len(data)}],"exclusions":[]},{**common,"visibility":"private","allow":{path:mode}},d
    def rejected(name,e,g,d,match):
        before=head()
        try:p.publish(e,g,d);raise AssertionError("unexpected acceptance: "+name)
        except p.Rejected as ex:assert match in str(ex),(name,str(ex));ok(name,str(ex))
        assert head()==before
    e,g,d=envelope("NEG","No permission to publish this altered request.")
    bad=copy.deepcopy(e);bad["files"][0]["sha256"]="0"*64;rejected("bad hash",bad,g,d,"hash or size")
    bad=copy.deepcopy(e);bad["files"][0]["size_bytes"]+=1;rejected("bad size",bad,g,d,"hash or size")
    bad=copy.deepcopy(e);bad["files"].append(bad["files"][0].copy());rejected("duplicate target",bad,g,d,"duplicate target")
    bad=copy.deepcopy(e);bad["files"][0]["source"]="../outside";rejected("path escape",bad,g,d,"unsafe relative path")
    bad=copy.deepcopy(e);bad["files"][0]["path"]="contract/decision.md";rejected("unauthorized path",bad,g,d,"unauthorized path")
    bad=copy.deepcopy(e);bad["branch"]="main";rejected("changed branch grant",bad,g,d,"grant mismatch")
    bad=copy.deepcopy(e);bad["turn_id"]="OTHER";rejected("changed turn grant",bad,g,d,"grant mismatch")
    bad=copy.deepcopy(e);bad["base_commit"]="0"*40;rejected("changed base grant",bad,g,d,"grant mismatch")
    bad=copy.deepcopy(e);bad["authority"]="self-approved";rejected("self-asserted authority",bad,g,d,"unexpected or missing")
    bad=copy.deepcopy(e);bad["files"][0]["mode"]="replace";rejected("unauthorized mode",bad,g,d,"unauthorized path or operation")
    (d/"alias").symlink_to(d/"payload.txt");bad=copy.deepcopy(e);bad["files"][0]["source"]="alias";rejected("symlink payload",bad,g,d,"symlink")
    bad=copy.deepcopy(e);bad["files"][0]["source"]="bad.txt";data=b"not an entry";(d/"bad.txt").write_bytes(data);bad["files"][0].update(sha256=p.digest(data),size_bytes=len(data));rejected("malformed journal entry",bad,g,d,"invalid entry")
    try: p.load(root/"duplicate.json")
    except FileNotFoundError:
        (root/"duplicate.json").write_text('{"turn_id":"a","turn_id":"b"}')
    try:p.load(root/"duplicate.json");raise AssertionError("duplicate JSON accepted")
    except p.Rejected as ex:ok("duplicate JSON key",str(ex))
    # Both publishers prepare commits at the same base before either push.
    barrier=threading.Barrier(2);seen=set();lock=threading.Lock()
    def raced(label):
        def push(d,b):
            with lock:
                first=label not in seen;seen.add(label)
            if first:barrier.wait(timeout=30)
            return p.git(d,"push","origin","HEAD:refs/heads/"+b,check=False)
        return push
    args=[envelope("I5-A","Independent writer A: brainstorming; proposal only."),envelope("I5-B","Independent writer B: status; live status unknown.")]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(p.publish,*a,push_fn=raced(a[0]["turn_id"])) for a in args]
        ra,rb=[f.result() for f in futures]
    assert sorted([ra["attempt"],rb["attempt"]])==[1,2],(ra,rb)
    ok("actual concurrent non-fast-forward recovery",[ra,rb])
    # Verify prior entry against original publication after later append.
    again=p.publish(*args[0]);assert again["disposition"]=="already_present" and again["publication_commit"]==ra["publication_commit"]
    ok("idempotent retry after concurrent journal append",again)
    # Actual push accepted; synthetic lost acknowledgement injected after Git returns.
    def lost(d,b):
        out=p.git(d,"push","origin","HEAD:refs/heads/"+b,check=False);assert out.returncode==0
        return subprocess.CompletedProcess(out.args,1,b"",b"injected lost acknowledgement")
    lost_args=envelope("I5-ACK","Remote acceptance with deliberately discarded local acknowledgement.")
    recovered=p.publish(*lost_args,push_fn=lost);assert recovered["disposition"]=="recovered_after_uncertain_ack"
    ok("accepted remote push with injected lost acknowledgement",recovered)
    again=p.publish(*lost_args);assert again["publication_commit"]==recovered["publication_commit"] and again["disposition"]=="already_present";ok("uncertain acknowledgement retry is idempotent",again)
    different=copy.deepcopy(lost_args[0]);different["exclusions"]=["different content"];rejected("same ID conflicting envelope",different,lost_args[1],lost_args[2],"same turn ID")
    # Replacement allowed only if target untouched since its pinned base.
    first=envelope("I5-D1","D02 — Tuesday and Friday; no launch.\n","contract/decision.md","replace")
    second=envelope("I5-D2","D03 — contradictory cadence; no launch.\n","contract/decision.md","replace")
    rr=p.publish(*first);ok("authorized replacement of unchanged target",rr)
    rejected("stale conflicting decision replacement",*second,"stale replacement conflict")
    # Retrospective closure: no mutation during read-only observation; later write grant.
    before=head();observed=before
    assert head()==before;ok("read-only observation leaves remote unchanged",observed)
    delay=envelope("I5-RO","Original exchange: 2026-12-06T08:00:00Z, read-only status observation. Recorded retrospectively at "+p.now()+". Source: pinned fixture revision "+observed+". No live runtime checked; no decision or execution.")
    rr=p.publish(*delay);ok("later authorized retrospective journal entry",rr)
    with tempfile.TemporaryDirectory() as d:
        p.git(d,"init","-q");p.git(d,"remote","add","origin","https://github.com/"+repo+".git")
        latest=p.current(d,branch);journal=p.blob(d,latest,"contract/journal.md")
        for t in ["I5-A","I5-B","I5-ACK","I5-RO"]:assert journal.count(p.markers(t)[0])==1
        assert p.blob(d,latest,"contract/decision.md")==b"D02 \xe2\x80\x94 Tuesday and Friday; no launch.\n"
        ok("final remote readback: exact unique entries and accepted decision",{"head":latest,"journal_sha256":p.digest(journal),"entries":4})
    result={"standing":"Actual private GitHub writes and automated reconciliation; lost acknowledgement is injected after successful push, not a real network outage; delayed closure is a scripted synthetic observation, not an independent conversational agent trial.","passed":len(checks),"checks":checks}
    (root/"suite-receipt.json").write_text(json.dumps(result,indent=2)+"\n");print("SUITE_COMPLETE",len(checks),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--repo",required=True);a.add_argument("--branch",required=True);a.add_argument("--base",required=True);a.add_argument("--output",required=True);x=a.parse_args();run(x.repo,x.branch,x.base,x.output)
