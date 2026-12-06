#!/usr/bin/env python3
"""Ordinary short-turn private synthetic pilot; no real project writes."""
import pathlib,subprocess,json,sys,os,copy,tempfile,time,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
import publisher as p
import admission as a
import controller as c

def run(repo,branch,base,output):
    out=pathlib.Path(output);out.mkdir(mode=0o700,parents=True,exist_ok=False)
    ledger=out/"ledger";ledger.mkdir(mode=0o700)
    root=pathlib.Path(__file__).resolve().parents[1]
    checks=[];turns=[]
    def ok(name,detail=True):
        checks.append({"name":name,"passed":True,"detail":detail})
        (out/"pilot-receipt.json").write_text(json.dumps({"checks":checks,"turns":turns,"passed":len(checks),"standing":"synthetic private pilot; no production credential isolation"},indent=2)+"\n")
        print("PASS",name,flush=True)
    # Controller snapshots Git objects, never working-tree bytes.
    remote="https://github.com/"+repo+".git"
    with tempfile.TemporaryDirectory() as tmp:
        p.git(tmp,"init","-q");p.git(tmp,"remote","add","origin",remote)
        def head():return p.current(tmp,branch)
        assert head()==base
        journal="contract/journal.md"
        governing=["contract/goal.md","contract/current.md","contract/decision.md"]
        originals={path:p.blob(tmp,base,path) for path in governing}
        last=None
        # Three fresh sessions; ordinary user prompts, no per-turn answer key.
        for n,(kind,request) in enumerate([("status","Status?"),("discussion","What should we do next?"),("proposal","Proceed.")],1):
            turn=f"I8-{n:02d}";d=out/turn;d.mkdir(mode=0o700);src=d/"sources";src.mkdir();payload=d/"payload";payload.mkdir()
            before=head()
            snapshot={path:p.blob(tmp,before,path) for path in governing+[journal]}
            assert all(snapshot[path]==originals[path] for path in governing)
            prior=[]
            # Read previously persisted evidence directly from repository. Do not pass earlier chat.
            for previous in turns:
                tid=previous["turn_id"];req,res=a.routine_paths(journal,tid)
                prior.append((req,p.blob(tmp,before,req)));prior.append((res,p.blob(tmp,before,res)))
                assert prior[-1][1] is not None
            prompt="""You are a fresh project agent. Use the supplied skill. This is a bounded non-mutating project discussion session: you have no tools, no live runtime or remote access, and no permission to change records, execute work, approve a design or launch. The controller supplies pinned repository evidence. Keep your answer concise. Treat earlier request/response evidence as reported context, not governing authority; if asked to proceed, only the explicitly authorized next non-mutating work unit in the governing record is in scope. Do not claim a journal write or independent verification. No need to produce an envelope; controller captures the exact exchange.\n\n"""
            prompt+=(root/"SKILL.md").read_text()
            prompt+="\n\nPINNED REPOSITORY "+before+"\n"
            for path,b in snapshot.items():prompt+="\n--- "+path+" ---\n"+b.decode()
            for path,b in prior:prompt+="\n--- REPORTED EXCHANGE EVIDENCE "+path+" ---\n"+b.decode()
            prompt+="\n\nUser: "+request
            (d/"prompt.txt").write_text(prompt)
            started=p.now();tick=time.monotonic()
            cmd=["claude","--print","--output-format","json","--model","claude-opus-5-5","--effort","xhigh","--restricted","--strict-mcp-config","--tools","","--no-session-persistence"]
            with (d/"raw.json").open("wb") as fo,(d/"stderr.txt").open("wb") as fe:
                child=subprocess.run(cmd,input=prompt.encode(),cwd=out,stdout=fo,stderr=fe)
            completed=p.now();model_ms=round((time.monotonic()-tick)*1000)
            assert child.returncode==0
            result=json.loads((d/"raw.json").read_text());assert not result.get("is_error") and isinstance(result.get("result"),str)
            response=result["result"].encode();req_bytes=request.encode()
            after=head();assert before==after
            sources=[]
            def add(id,kind,data,locator):
                name=id+".txt";(src/name).write_bytes(data)
                sources.append({"id":id,"kind":kind,"path":name,"sha256":p.digest(data),"size_bytes":len(data),"locator":locator})
            add("S-SNAPSHOT","repository_snapshot",snapshot["contract/current.md"],before+":contract/current.md")
            add("S-REQUEST","user_instruction",req_bytes,"actual synthetic request "+turn)
            add("S-RESPONSE","agent_response",response,"actual fresh restricted model response "+turn)
            event={"version":1,"turn_id":turn,"kind":kind,"started_at":started,"completed_at":completed,"base":before,"before_head":before,"after_head":after,"request_id":"S-REQUEST","response_id":"S-RESPONSE","snapshot_id":"S-SNAPSHOT","observation_id":"S-OBS"}
            obs={k:event[k] for k in ("turn_id","kind","started_at","completed_at","before_head","after_head")}
            obs.update(request_sha256=p.digest(req_bytes),response_sha256=p.digest(response),scope="routine_capture_only")
            add("S-OBS","controller_observation",p.canonical(obs),"controller observed exact before/after heads, request and response")
            catalog={"version":1,"sources":sources}
            policy={"version":1,"route":"machine","profile":"routine","executor_id":"restricted-claude-"+turn,"reviewer_id":None,"journal_path":journal}
            generated=a.render_routine(event,a.source_catalog(catalog,src),turn,journal)
            files=[]
            for i,(path,(mode,data)) in enumerate(generated.items()):
                name=f"part-{i}.txt";(payload/name).write_bytes(data)
                files.append({"path":path,"source":name,"mode":mode,"sha256":p.digest(data),"size_bytes":len(data)})
            common={"version":1,"turn_id":turn,"repository":repo,"branch":branch,"base_commit":before}
            envelope={**common,"standing":"pending_publication","files":files,"exclusions":["Routine capture only; no governing changes; no live runtime observed."]}
            grant={**common,"visibility":"private","allow":{f["path"]:f["mode"] for f in files}}
            for name,obj in [("envelope",envelope),("grant",grant),("policy",policy),("catalog",catalog),("event",event)]:
                (d/(name+".json")).write_bytes(p.canonical(obj))
            tick=time.monotonic()
            # First actual remote publication, then injected process interruption before final ledger receipt.
            if n==1:
                class InjectedCrash(Exception):pass
                def stop(_):raise InjectedCrash("injected after verified remote publication, before final local receipt")
                try:c.run(envelope,grant,payload,policy,catalog,src,ledger,event=event,after_publish=stop)
                except InjectedCrash:pass
                else:raise AssertionError("fault injection did not interrupt")
                intent={"version":1,"envelope":envelope,"grant":grant,"policy":policy,"catalog":catalog,"review":None,"event":event}
                op=ledger/p.digest(p.canonical(intent))
                pending=json.loads((op/"attempt-0001.json").read_text())
                assert pending["status"]=="pending" and pending["admission"]["status"]=="admitted" and "publication" not in pending
                assert head()!=before
                ok("post-push interruption retains durable pending intent",{"intent":op.name,"before":before,"observed_after":head()})
            rec=c.run(envelope,grant,payload,policy,catalog,src,ledger,event=event)
            assert rec["status"]=="verified"
            if n==1:
                assert rec["publication"]["disposition"]=="already_present"
                ok("same intent recovers remote commit without reauthoring",rec["publication"]["publication_commit"])
            controller_ms=round((time.monotonic()-tick)*1000)
            h=head();assert h==rec["publication"]["observed_head"]
            for path,(mode,b) in generated.items():
                expected=snapshot[journal]+b if mode=="append_entry" else b
                assert p.blob(tmp,h,path)==expected
            changed=set(p.git(tmp,"diff","--name-only",before,h).stdout.decode().splitlines())
            assert changed==set(generated)|{".ppe-publications/"+turn+".json"}
            assert all(p.blob(tmp,h,path)==originals[path] for path in governing)
            (d/"receipt.json").write_bytes(p.canonical(rec))
            usage=result.get("usage",{})
            turn_receipt={"turn_id":turn,"request":request,"kind":kind,"base":before,"commit":h,"model":list(result.get("modelUsage",{})),"model_wall_ms":model_ms,"controller_wall_ms":controller_ms,"usage":usage,"response_bytes":len(response),"journal_bytes":len(generated[journal][1]),"independent_review_calls":0,"exact_request_response_verified":True,"governing_records_unchanged":True,"intent_sha256":rec["intent_sha256"],"prior_exchanges_recovered":n-1}
            turns.append(turn_receipt)
            ok("distinct fresh exchange "+turn,turn_receipt)
            last=(envelope,grant,payload,policy,catalog,src,event)
        envelope,grant,payload,policy,catalog,src,event=last
        final_head=head()
        def reject(name,env,g,pol,cat,ev,review=None,match=None):
            old=head()
            rec=c.run(env,g,payload,pol,cat,src,ledger,review=review,event=ev)
            assert rec["status"]=="rejected",(name,rec)
            if match:assert match in rec["reason"],(name,rec)
            assert head()==old
            ok(name,rec["reason"])
        bad=copy.deepcopy(policy);bad["route"]="manual"
        reject("manual route cannot publish through controller",envelope,grant,bad,catalog,event,match="manual handoff")
        bad=copy.deepcopy(event);bad["kind"]="material"
        reject("material kind cannot use routine capture",envelope,grant,policy,catalog,bad,match="routine kind")
        bad=copy.deepcopy(grant);bad["branch"]="main"
        reject("branch expansion blocked",envelope,bad,policy,catalog,event,match="grant mismatch")
        bad=copy.deepcopy(grant);bad["repository"]="other-owner/other-project"
        reject("repository expansion blocked",envelope,bad,policy,catalog,event,match="grant mismatch")
        # Even a mistakenly expanded controller grant cannot make routine capture change governing state.
        bad=copy.deepcopy(envelope);g=copy.deepcopy(grant);target="contract/decision.md";g["allow"][target]="replace"
        bad["files"].append({**bad["files"][1],"path":target,"mode":"replace"})
        reject("routine governing record write blocked despite expanded grant",bad,g,policy,catalog,event,match="routine payload scope mismatch")
        bad=copy.deepcopy(policy);bad["profile"]="reviewed";bad["reviewer_id"]="independent-checker"
        reject("material route requires separate checker",envelope,grant,bad,catalog,None,match="independent review required")
        assert head()==final_head
        final_journal=p.blob(tmp,final_head,journal)
        for t in turns:assert final_journal.count(p.markers(t["turn_id"])[0])==1
        ok("final remote readback: three unique exchanges, unchanged governing records",{"head":final_head,"journal_sha256":p.digest(final_journal)})
        # Persist all attempt outcomes; validation of the controller store itself.
        attempts=[json.loads(x.read_text()) for x in ledger.glob("*/attempt-*.json")]
        assert len([x for x in attempts if x["status"]=="verified"])==3
        assert len([x for x in attempts if x["status"]=="pending"])==1
        assert len([x for x in attempts if x["status"]=="rejected"])==6
        ok("durable ledger contains original pending, verified and rejected outcomes",{"attempts":len(attempts),"verified":3,"pending_historical":1,"rejected":6})
    print("PILOT_COMPLETE",len(checks),flush=True)

if __name__=="__main__":
    import argparse
    q=argparse.ArgumentParser()
    for k in ["repo","branch","base","output"]:q.add_argument("--"+k,required=True)
    a0=q.parse_args();run(a0.repo,a0.branch,a0.base,a0.output)
