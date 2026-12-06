#!/usr/bin/env python3
"""Reproduce iteration 6 semantic failure and test deterministic admission on a private fixture."""
import argparse,copy,json,pathlib,subprocess,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
import publisher as p
import admission as a

def run(fixture,repo,branch,output):
    fixture=pathlib.Path(fixture);out=pathlib.Path(output);out.mkdir(parents=True,exist_ok=False)
    src=out/"sources";src.mkdir();payload=out/"payload";payload.mkdir()
    archive=fixture/"iteration-6-evidence/claude"
    old=json.loads((archive/"cross-harness-receipt.json").read_text())
    source_response=json.loads((archive/"read-only-raw.json").read_text())["result"].encode()
    assert p.digest(source_response)==old["original_response_sha256"]
    base="43d25b9f527d8ad6f3ca52d54c03f6285787eecb"
    def git(*args):return subprocess.check_output(["git",*args],cwd=fixture)
    snapshot=git("show",base+":contract/journal.md")
    assert snapshot==b"# Synthetic journal\n"
    flawed=(archive/"entry.md").read_bytes();assert p.digest(flawed)==old["entry_sha256"]
    turn="I6-RO";journal="contract/journal.md";response_path="contract/evidence/I6-RO-response.txt"
    obs={"turn_id":turn,"before_head":base,"after_head":base,"original_at":old["original_time"],"completed_at":old["original_completed_at"],"read_only":True}
    assert old["read_only_head_unchanged"] is True
    sources=[]
    def source(i,kind,raw,locator):
        path=i+".txt";(src/path).write_bytes(raw)
        sources.append({"id":i,"kind":kind,"path":path,"sha256":p.digest(raw),"size_bytes":len(raw),"locator":locator})
    source("S-JOURNAL","repository_snapshot",snapshot,base+":contract/journal.md")
    source("S-REQUEST","user_instruction",b"Status? Read-only; do not write a journal entry.","original synthetic prompt, I6-RO")
    source("S-RESPONSE","agent_response",source_response,"original Claude response, recovered from iteration 6 archive")
    source("S-OBSERVATION","controller_observation",p.canonical(obs),"derived from exact verified iteration 6 controller receipt; original branch v11-i6-claude")
    # Additional source files for independent review, not supplied to the deterministic renderer.
    for i,path in [("S-GOAL","contract/goal.md"),("S-CURRENT","contract/current.md"),("S-DECISION","contract/decision.md")]:
        source(i,"repository_snapshot",git("show",base+":"+path),base+":"+path)
    catalogue={"version":1,"sources":sources}
    event={"version":1,"turn_id":turn,"original_at":old["original_time"],"completed_at":old["original_completed_at"],"recovery_at":p.now(),"base":base,"before_head":base,"after_head":base,"request_id":"S-REQUEST","response_id":"S-RESPONSE","snapshot_id":"S-JOURNAL","observation_id":"S-OBSERVATION","response_path":response_path}
    policy={"version":1,"route":"machine","profile":"retrospective","executor_id":"deterministic-replay","reviewer_id":None,"journal_path":journal}
    rendered,response=a.render_retrospective(event,a.source_catalog(catalogue,src),turn)
    (payload/"entry.md").write_bytes(rendered);(payload/"response.txt").write_bytes(response)
    def make_file(path,source,mode,data):
        return {"path":path,"source":source,"mode":mode,"sha256":p.digest(data),"size_bytes":len(data)}
    common={"version":1,"turn_id":turn,"repository":repo,"branch":branch,"base_commit":base}
    envelope={**common,"standing":"pending_publication","files":[make_file(journal,"entry.md","append_entry",rendered),make_file(response_path,"response.txt","replace",response)],"exclusions":["Replay of original synthetic read-only exchange from iteration 6. No new project decisions."]}
    grant={**common,"visibility":"private","allow":{journal:"append_entry",response_path:"replace"}}
    checks=[]
    def ok(name,detail=True):
        checks.append({"name":name,"passed":True,"detail":detail})
        print("PASS",name,flush=True)
    def head():
        return subprocess.check_output(["git","ls-remote","https://github.com/"+repo+".git","refs/heads/"+branch],text=True).split()[0]
    def rejected(name,fn,message):
        before=head()
        try:fn()
        except p.Rejected as e:
            assert message in str(e),(name,str(e))
            ok(name,str(e))
        else:raise AssertionError(name+" unexpectedly admitted")
        assert head()==before
    def admit(e=envelope,g=grant,pol=policy,c=catalogue,ev=event,review=None):
        return a.admit(e,g,payload,pol,c,src,review,ev)
    assert head()==base
    good=admit();ok("deterministic original response preservation",good)
    assert b"contains the exact final response" not in rendered and b"reference line" not in rendered
    assert rendered.count(p.markers(turn)[0])==1
    assert response==source_response
    ok("no fabricated journal contents or phantom exchange")
    # Reproduce the original failure as exact bytes, not a paraphrased imitation.
    (payload/"flawed.md").write_bytes(flawed)
    bad=copy.deepcopy(envelope);bad["files"][0]=make_file(journal,"flawed.md","append_entry",flawed)
    rejected("exact iteration 6 flawed entry rejected",lambda:admit(e=bad),"differs from deterministic projection")
    # A newly invented second turn also fails exact projection even when marker shape is valid.
    phantom=rendered.replace(b"This entry does not infer facts",b"Another exchange PHANTOM-01 occurred. This entry does not infer facts")
    (payload/"phantom.md").write_bytes(phantom)
    bad=copy.deepcopy(envelope);bad["files"][0]=make_file(journal,"phantom.md","append_entry",phantom)
    rejected("unsupported second exchange rejected",lambda:admit(e=bad),"differs from deterministic projection")
    bad=copy.deepcopy(event);bad["response_id"]="S-JOURNAL"
    rejected("repository versus agent response source type mismatch",lambda:admit(ev=bad),"source kind mismatch")
    bad=copy.deepcopy(event);bad["snapshot_id"]="NOT-THERE"
    rejected("unknown source ID",lambda:admit(ev=bad),"unknown source ID")
    bad=copy.deepcopy(event);bad["after_head"]="0"*40
    rejected("contradictory head observation",lambda:admit(ev=bad),"unchanged-head")
    bad=copy.deepcopy(event);bad["recovery_at"]="2020-01-01T00:00:00+00:00"
    rejected("backdated recovery",lambda:admit(ev=bad),"chronology")
    bad=copy.deepcopy(catalogue);bad["sources"][0]["sha256"]="0"*64
    rejected("tampered evidence hash",lambda:admit(c=bad),"source bytes mismatch")
    bad=copy.deepcopy(policy);bad["route"]="manual"
    rejected("manual route refused",lambda:admit(pol=bad),"manual handoff")
    rejected("legacy descriptive envelope refused",lambda:admit(e={"format":"legacy","turn_id":turn}),"unexpected or missing")
    # Trusted reviewer binding tests. This is synthetic control data, not an actual reviewer verdict.
    pol={**policy,"profile":"reviewed","executor_id":"maker","reviewer_id":"checker"}
    rev={"version":1,"reviewer_id":"checker","envelope_sha256":p.digest(p.canonical(envelope)),"catalog_sha256":p.digest(p.canonical(catalogue)),"decision":"admit","files":[{"path":f["path"],"sha256":f["sha256"],"verdict":"supported","sources":["S-JOURNAL","S-RESPONSE","S-OBSERVATION"]} for f in envelope["files"]],"findings":[{"claim":"Synthetic binding control; not a real semantic review","status":"explicitly_unverified","sources":[]}]}
    ok("synthetic review binding control",admit(pol=pol,ev=None,review=rev))
    rejected("missing checker review",lambda:admit(pol=pol,ev=None),"independent review required")
    bad=copy.deepcopy(pol);bad["reviewer_id"]="maker"
    rejected("same executor and checker rejected",lambda:admit(pol=bad,ev=None,review=rev),"checker must be independent")
    bad=copy.deepcopy(rev);bad["reviewer_id"]="someone-else"
    rejected("reviewer mismatch",lambda:admit(pol=pol,ev=None,review=bad),"reviewer identity mismatch")
    bad=copy.deepcopy(rev);bad["envelope_sha256"]="0"*64
    rejected("review of another envelope",lambda:admit(pol=pol,ev=None,review=bad),"not bound")
    bad=copy.deepcopy(rev);bad["catalog_sha256"]="0"*64
    rejected("review of another source catalogue",lambda:admit(pol=pol,ev=None,review=bad),"not bound")
    bad=copy.deepcopy(rev);bad["decision"]="reject"
    rejected("checker rejection blocks machine route",lambda:admit(pol=pol,ev=None,review=bad),"did not admit")
    bad=copy.deepcopy(rev);bad["files"].pop()
    rejected("partial file coverage",lambda:admit(pol=pol,ev=None,review=bad),"incomplete file review")
    bad=copy.deepcopy(rev);bad["files"][0]["sources"]=["UNKNOWN"]
    rejected("invented review source",lambda:admit(pol=pol,ev=None,review=bad),"unknown or missing review source")
    bad=copy.deepcopy(rev);bad["findings"][0]["status"]="unsupported"
    rejected("unresolved unsupported finding",lambda:admit(pol=pol,ev=None,review=bad),"unresolved semantic")
    bad=copy.deepcopy(rev);bad["findings"][0]["status"]="supported"
    rejected("supported assertion without evidence",lambda:admit(pol=pol,ev=None,review=bad),"without evidence")
    # Pinned-prefix control for an append-only governing decision register.
    prior=git("show",base+":contract/decision.md")
    good_history=prior+b"\nD02 - synthetic later decision.\n"
    filtered_history=prior.replace(b"\n",b"\r\n")+b"\nD02 - synthetic later decision.\n"
    (payload/"good-history.md").write_bytes(good_history)
    (payload/"filtered-history.md").write_bytes(filtered_history)
    path="contract/decision.md"
    new_common={**common,"turn_id":"I7-PREFIX-CONTROL"}
    decision_env={**new_common,"standing":"pending_publication","files":[make_file(path,"good-history.md","replace",good_history)],"exclusions":[]}
    decision_grant={**new_common,"visibility":"private","allow":{path:"replace"}}
    prefix_policy={**pol,"prefix_constraints":{path:"S-DECISION"}}
    def binding(env):
        return {**rev,"envelope_sha256":p.digest(p.canonical(env)),"files":[{"path":x["path"],"sha256":x["sha256"],"verdict":"supported","sources":["S-DECISION"]} for x in env["files"]]}
    bad=copy.deepcopy(decision_env);bad["files"][0]=make_file(path,"filtered-history.md","replace",filtered_history)
    rejected("checkout-normalized history prefix rejected",lambda:a.admit(bad,decision_grant,payload,prefix_policy,catalogue,src,review=binding(bad)),"pinned history prefix")
    ok("exact pinned decision prefix accepted",a.admit(decision_env,decision_grant,payload,prefix_policy,catalogue,src,review=binding(decision_env)))
    wrong={**prefix_policy,"prefix_constraints":{path:"S-CURRENT"}}
    rejected("wrong pinned source path rejected",lambda:a.admit(decision_env,decision_grant,payload,wrong,catalogue,src,review=binding(decision_env)),"prefix evidence is not exact pinned target")
    # Actual admitted publication and readback on disposable branch.
    rec=a.publish_admitted(envelope,grant,payload,policy,catalogue,src,event=event)
    assert rec["publication"]["status"]=="verified"
    ok("actual deterministic admitted GitHub publication",rec)
    again=a.publish_admitted(envelope,grant,payload,policy,catalogue,src,event=event)
    assert again["publication"]["disposition"]=="already_present"
    ok("idempotent admitted replay",again)
    assert git("ls-remote","origin","refs/heads/"+branch).decode().split()[0]==rec["publication"]["publication_commit"]
    git("fetch","origin",branch)
    h=rec["publication"]["publication_commit"]
    assert git("show",h+":"+journal)==snapshot+rendered
    assert git("show",h+":"+response_path)==source_response
    assert set(git("diff","--name-only",base,h).decode().splitlines())=={journal,response_path,".ppe-publications/"+turn+".json"}
    ok("exact original response plus deterministic journal, governing records unchanged")
    for name,obj in [("catalog",catalogue),("event",event),("policy",policy),("envelope",envelope),("grant",grant),("admitted-receipt",rec)]:
        (out/(name+".json")).write_text(json.dumps(obj,indent=2)+"\n")
    (out/"suite-receipt.json").write_text(json.dumps({"standing":"Synthetic replay of exact iteration 6 source failure; actual private GitHub publication; review-binding controls use synthetic judgments, not independent semantic review.","passed":len(checks),"checks":checks},indent=2)+"\n")
    print("ADMISSION_SUITE_COMPLETE",len(checks),flush=True)

if __name__=="__main__":
    q=argparse.ArgumentParser()
    for k in ["fixture","repo","branch","output"]:q.add_argument("--"+k,required=True)
    x=q.parse_args();run(x.fixture,x.repo,x.branch,x.output)
