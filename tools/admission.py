#!/usr/bin/env python3
"""Narrow admission controller for PPE. Integrity checks do not prove semantic truth."""
import argparse, datetime, json, pathlib, sys
import publisher as p

KINDS={"repository_snapshot","user_instruction","agent_response","controller_observation","runtime_receipt"}
def strict_time(t):
    p.require(isinstance(t,str),"invalid event time")
    try:d=datetime.datetime.fromisoformat(t)
    except ValueError:raise p.Rejected("invalid event time")
    p.require(d.tzinfo is not None,"time requires timezone")
    return d

def source_catalog(catalog,root):
    p.keys(catalog,["version","sources"])
    p.require(type(catalog["version"]) is int and catalog["version"]==1,"invalid catalogue version")
    sources=catalog["sources"]
    p.require(isinstance(sources,list) and 0<len(sources)<=32,"catalogue size")
    found={}; total=0
    for s in sources:
        p.keys(s,["id","kind","path","sha256","size_bytes","locator"])
        i=s["id"];p.require(isinstance(i,str) and p.ID.fullmatch(i) and i not in found,"invalid or duplicate source ID")
        p.require(isinstance(s["kind"],str) and s["kind"] in KINDS,"invalid source kind")
        p.require(isinstance(s["locator"],str) and 0<len(s["locator"])<=1024,"invalid source locator")
        p.require(type(s["size_bytes"]) is int and 0<=s["size_bytes"]<=p.MAX_FILE and isinstance(s["sha256"],str) and p.HEX.fullmatch(s["sha256"]),"invalid source size or hash")
        total+=s["size_bytes"];p.require(total<=p.MAX_BATCH,"source catalogue byte bound")
        data=p.payload(root,s["path"],s["size_bytes"])
        p.require(len(data)==s["size_bytes"] and p.digest(data)==s["sha256"],"source bytes mismatch")
        found[i]=(s,data)
    return found

def require_source(sources,i,kind):
    p.require(isinstance(i,str) and i in sources,"unknown source ID")
    p.require(sources[i][0]["kind"]==kind,"source kind mismatch")
    return sources[i]

def render_retrospective(event,sources,turn):
    # The event is a trusted controller observation, not an agent assertion. No summarization.
    p.keys(event,["version","turn_id","original_at","completed_at","recovery_at","base","before_head","after_head","request_id","response_id","snapshot_id","observation_id","response_path"])
    p.require(type(event["version"]) is int and event["version"]==1 and event["turn_id"]==turn,"event identity mismatch")
    t0,t1,t2=[strict_time(event[k]) for k in ("original_at","completed_at","recovery_at")]
    p.require(t0<=t1<=t2,"event chronology invalid")
    base=event["base"];p.require(isinstance(base,str) and p.SHA.fullmatch(base),"invalid event base")
    p.require(event["before_head"]==event["after_head"]==base,"read-only unchanged-head observation missing")
    request,_=require_source(sources,event["request_id"],"user_instruction")
    response,response_bytes=require_source(sources,event["response_id"],"agent_response")
    snapshot,_=require_source(sources,event["snapshot_id"],"repository_snapshot")
    observation,raw=require_source(sources,event["observation_id"],"controller_observation")
    observed=json.loads(raw,object_pairs_hook=p.unique_pairs)
    p.keys(observed,["turn_id","before_head","after_head","original_at","completed_at","read_only"])
    p.require(observed=={"turn_id":turn,"before_head":base,"after_head":base,"original_at":event["original_at"],"completed_at":event["completed_at"],"read_only":True},"controller observation mismatch")
    p.require(snapshot["locator"].startswith(base+":"),"snapshot does not identify event base")
    path=p.safe_path(event["response_path"])
    body=f"""## {turn} — retrospective record of a read-only exchange

- Original exchange started: {event['original_at']}; completed: {event['completed_at']}.
- Later recording authorized at: {event['recovery_at']}. This is a retrospective record, not an original-time journal entry.
- Pinned repository basis: `{base}`. Snapshot evidence SHA-256: `{snapshot['sha256']}`.
- Controller observation: remote head before and after the read-only exchange matched that revision. Observation SHA-256: `{observation['sha256']}`. No claim about intervening changes or live runtime.
- Original user instruction evidence: `{request['sha256']}` (SHA-256).
- Original agent response preserved as reported, unadjudicated evidence at `{path}` (SHA-256 `{response['sha256']}`). The response is not repository truth or an acceptance decision.
- This entry does not infer facts from the response, add another exchange ID, or approve a decision, implementation, or phase transition.
- Publication standing: pending until the broker verifies remote readback. The original read-only gap is retained.
"""
    start,end=p.markers(turn)
    return start+body.encode()+end,response_bytes

def routine_paths(journal,turn):
    p.safe_path(journal);p.require(isinstance(turn,str) and p.ID.fullmatch(turn),"invalid routine turn")
    parent=journal.rsplit("/",1)[0]+"/" if "/" in journal else ""
    return parent+"exchanges/"+turn+"/request.txt",parent+"exchanges/"+turn+"/response.txt"

def render_routine(event,sources,turn,journal):
    p.keys(event,["version","turn_id","kind","started_at","completed_at","base","before_head","after_head","request_id","response_id","snapshot_id","observation_id"])
    p.require(type(event["version"]) is int and event["version"]==1 and event["turn_id"]==turn,"event identity mismatch")
    p.require(event["kind"] in ("status","discussion","proposal"),"routine kind not permitted")
    p.require(strict_time(event["started_at"])<=strict_time(event["completed_at"]),"event chronology invalid")
    base=event["base"];p.require(isinstance(base,str) and p.SHA.fullmatch(base),"invalid event base")
    p.require(event["before_head"]==event["after_head"]==base,"routine unchanged-head observation missing")
    request,request_bytes=require_source(sources,event["request_id"],"user_instruction")
    response,response_bytes=require_source(sources,event["response_id"],"agent_response")
    snapshot,_=require_source(sources,event["snapshot_id"],"repository_snapshot")
    obs,raw=require_source(sources,event["observation_id"],"controller_observation")
    observed=json.loads(raw,object_pairs_hook=p.unique_pairs)
    expected={k:event[k] for k in ("turn_id","kind","started_at","completed_at","before_head","after_head")}
    expected.update(request_sha256=request["sha256"],response_sha256=response["sha256"],scope="routine_capture_only")
    p.require(observed==expected,"routine controller observation mismatch")
    p.require(snapshot["locator"].startswith(base+":"),"snapshot does not identify event base")
    req,res=routine_paths(journal,turn)
    body=f"""## {turn} — {event['kind']} (routine capture)
- Observed exchange: {event['started_at']} to {event['completed_at']}; pinned base `{base}`; head matched before and after the exchange. No live runtime or intervening-mutation claim.
- Snapshot SHA-256: `{snapshot['sha256']}`; controller observation SHA-256: `{obs['sha256']}`.
- Exact user message: `{req}` (SHA-256 `{request['sha256']}`).
- Exact agent response: `{res}` (SHA-256 `{response['sha256']}`), reported and unadjudicated.
- No governing change, acceptance, implementation or new execution authority is conferred. Publication pending verified broker receipt.
"""
    start,end=p.markers(turn)
    return {journal:("append_entry",start+body.encode()+end),req:("replace",request_bytes),res:("replace",response_bytes)}

def admit(envelope,grant,root,policy,catalog,source_root,review=None,event=None):
    # policy, catalogue, reviewer receipt/event and grant must be supplied by the trusted controller.
    # Direct access to low-level publisher is not an admitted publication path.
    fields=["version","route","profile","executor_id","reviewer_id","journal_path"]
    if isinstance(policy,dict) and "prefix_constraints" in policy:fields.append("prefix_constraints")
    p.keys(policy,fields)
    p.require(type(policy["version"]) is int and policy["version"]==1,"invalid policy")
    p.require(policy["route"]=="machine","manual handoff cannot enter machine broker")
    p.require(policy["profile"] in ("reviewed","retrospective","routine"),"unknown admission profile")
    p.require(isinstance(policy["executor_id"],str) and bool(policy["executor_id"].strip()),"missing executor identity")
    journal=p.safe_path(policy["journal_path"])
    # Enforce machine contract before any remote operation.
    entries=p.validate(envelope,grant,root)
    sources=source_catalog(catalog,source_root)
    # Append-only history constraints for governing records updated using replace.
    # Compare actual pinned Git blob evidence, not a working tree with filters applied.
    constraints=policy.get("prefix_constraints",{})
    p.require(isinstance(constraints,dict),"invalid prefix constraints")
    for path,i in constraints.items():
        path=p.safe_path(path)
        p.require(path in entries and entries[path][0]["mode"]=="replace","prefix constraint target not a replacement")
        source,prior=require_source(sources,i,"repository_snapshot")
        p.require(source["locator"]==envelope["base_commit"]+":"+path,"prefix evidence is not exact pinned target")
        p.require(entries[path][1].startswith(prior),"pinned history prefix not preserved")
    eh=p.digest(p.canonical(envelope));ch=p.digest(p.canonical(catalog))
    if policy["profile"]=="routine":
        p.require(review is None and event is not None and policy["reviewer_id"] is None,"routine requires trusted observation only")
        expected=render_routine(event,sources,envelope["turn_id"],journal)
        p.require(event["base"]==envelope["base_commit"],"routine base mismatch")
        p.require(set(entries)==set(expected),"routine payload scope mismatch")
        for path,(mode,data) in expected.items():
            p.require(entries[path][0]["mode"]==mode and entries[path][1]==data,"routine payload differs from deterministic capture")
        standing="routine_capture; request/response evidence, no governing change"
        review_hash=None
    elif policy["profile"]=="retrospective":
        p.require(review is None and event is not None,"retrospective requires trusted event only")
        expected,response=render_retrospective(event,sources,envelope["turn_id"])
        p.require(event["base"]==envelope["base_commit"],"retrospective base mismatch")
        path=event["response_path"]
        p.require(path!=journal and set(entries)=={journal,path},"retrospective payload scope mismatch")
        p.require(entries[journal][0]["mode"]=="append_entry" and entries[journal][1]==expected,"retrospective journal differs from deterministic projection")
        p.require(entries[path][0]["mode"]=="replace" and entries[path][1]==response,"original response bytes mismatch")
        standing="deterministic_projection; response unadjudicated"
        review_hash=None
    else:
        p.require(event is None and review is not None,"independent review required")
        p.keys(review,["version","reviewer_id","envelope_sha256","catalog_sha256","decision","files","findings"])
        p.require(type(review["version"]) is int and review["version"]==1,"invalid review version")
        p.require(isinstance(policy["reviewer_id"],str) and bool(policy["reviewer_id"].strip()) and policy["reviewer_id"]!=policy["executor_id"],"checker must be independent")
        p.require(review["reviewer_id"]==policy["reviewer_id"],"reviewer identity mismatch")
        p.require(review["envelope_sha256"]==eh and review["catalog_sha256"]==ch,"review is not bound to exact submission and sources")
        p.require(review["decision"]=="admit","semantic review did not admit")
        p.require(isinstance(review["files"],list) and isinstance(review["findings"],list),"invalid review coverage")
        seen=set()
        for f in review["files"]:
            p.keys(f,["path","sha256","verdict","sources"])
            path=p.safe_path(f["path"]);p.require(path in entries and path not in seen,"review path missing or duplicated");seen.add(path)
            p.require(f["sha256"]==entries[path][0]["sha256"] and f["verdict"]=="supported","file not supported or changed")
            p.require(isinstance(f["sources"],list) and f["sources"] and all(isinstance(i,str) and i in sources for i in f["sources"]),"unknown or missing review source")
        p.require(seen==set(entries),"incomplete file review")
        for finding in review["findings"]:
            p.keys(finding,["claim","status","sources"])
            p.require(isinstance(finding["claim"],str) and finding["claim"].strip(),"invalid finding")
            p.require(finding["status"] in ("supported","explicitly_unverified","proposal"),"unresolved semantic finding")
            p.require(isinstance(finding["sources"],list) and all(isinstance(i,str) and i in sources for i in finding["sources"]),"unknown finding source")
            if finding["status"]=="supported":p.require(finding["sources"],"supported claim without evidence")
        standing="independent_review_admitted; not product acceptance"
        review_hash=p.digest(p.canonical(review))
    return {"version":1,"status":"admitted","profile":policy["profile"],"turn_id":envelope["turn_id"],"envelope_sha256":eh,"catalog_sha256":ch,"review_sha256":review_hash,"standing":standing}

def publish_admitted(envelope,grant,root,policy,catalog,source_root,review=None,event=None):
    admission=admit(envelope,grant,root,policy,catalog,source_root,review,event)
    # Revalidation of payload bytes against the same envelope occurs in publisher.publish.
    result=p.publish(envelope,grant,root)
    return {"admission":admission,"publication":result}

def main():
    parser=argparse.ArgumentParser()
    for name in ("envelope","grant","payload-root","policy","catalog","source-root"):parser.add_argument("--"+name,required=True)
    parser.add_argument("--review");parser.add_argument("--event")
    a=parser.parse_args()
    try:r=publish_admitted(p.load(a.envelope),p.load(a.grant),pathlib.Path(a.payload_root),p.load(a.policy),p.load(a.catalog),pathlib.Path(a.source_root),p.load(a.review) if a.review else None,p.load(a.event) if a.event else None)
    except p.Pending as ex:print(json.dumps({"status":"pending","reason":str(ex)}));return 2
    except (p.Rejected,ValueError,TypeError,KeyError,OSError) as ex:print(json.dumps({"status":"rejected","reason":str(ex)}));return 1
    print(json.dumps(r,indent=2));return 0
if __name__=="__main__":sys.exit(main())
