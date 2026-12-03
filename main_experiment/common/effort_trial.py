"""Small paired effort experiment; never changes the production configuration."""
import re
import ast
import json
import random
from collections import Counter
from .validation import sha256,json_bytes
from .batch_api_client import _rows
from .phase1_runtime import parse_json
from .phase1_probe_texts import audit_results,duplicate_results,norm

SOURCE="ad0af5370120cbc8b61e0f9171b658514a016917"
PREFIX="pt-explore-c02-01-20-r0-"
IDS=[PREFIX+x for x in ("train-X-structure-gen","train-Y-action-gen","explore-X-situation-gen","explore-Y-function-gen",
     "train-X-structure-audit","train-Y-action-audit","explore-X-situation-audit","explore-Y-function-audit","dup-0000","dup-0001")]

def plan(manifest,read):
    out=[]
    for i,cid in enumerate(IDS):
        jobs=[j for j in manifest["api_jobs"].values() if j["request_ids"]==[cid] and j["status"]=="collected" and j["successful_ids"]==[cid]]
        if len(jobs)!=1:raise ValueError("source request not uniquely successful")
        j=jobs[0];raw=read(j["input_path"])
        if sha256(raw)!=j["input_sha256"]:raise ValueError("input SHA mismatch")
        rows=_rows(raw)
        if len(rows)!=1 or rows[0]["custom_id"]!=cid:raise ValueError("input ID mismatch")
        body=rows[0]["body"]
        if set(body)!={"model","input","reasoning","max_output_tokens","store"} or body["model"]!="gpt-6-luna" or body["reasoning"]!={"effort":"medium"} or body["store"] is not False:
            raise ValueError("source request settings mismatch")
        kind="generation" if cid.endswith("-gen") else "quality" if cid.endswith("-audit") else "duplicate"
        out.append({"id":f"effort-{i:02d}","source_id":cid,"kind":kind,"body":body,
                    "bound":j["bounds"][cid],"source_input_sha":j["input_sha256"]})
    return out

def assess(r,text):
    prompt=r["body"]["input"]
    if r["kind"]=="generation":
        n=int(re.match(r"Create exactly (\d+) ",prompt)[1])
        forbidden=ast.literal_eval(prompt.split("Forbidden lexical forms: ",1)[1].split(". Return JSON",1)[0])
        arr=parse_json(text)["sentences"]
        if not isinstance(arr,list) or len(arr)!=n or any(not isinstance(s,str) for s in arr):raise ValueError("generation count or type")
        rows=[]
        for i,s in enumerate(arr):
            clean=" "+norm(s)+" "
            valid=bool(6<=len(s.split())<=40 and re.search("[A-Za-z]",s) and "\n" not in s and "\r" not in s and not s.endswith("?") and not re.match(r"^\s*(?:\d+[.)]|[-*])",s) and not any(" "+w+" " in clean for w in forbidden))
            rows.append({"id":str(i),"text":s,"machine_pass":valid,"prompt_length_pass":10<=len(s.split())<=24})
        return rows
    if r["kind"]=="quality":
        decoder=json.JSONDecoder()
        rest=prompt.split("No extra prose. X=",1)[1]
        _,end=decoder.raw_decode(rest)
        rest=rest[end:].strip()
        if not rest.startswith("Y="):raise ValueError("missing Y definition")
        _,end=decoder.raw_decode(rest[2:])
        stimuli=json.loads(rest[2+end:].strip())
        d=audit_results(text,stimuli)
        return [{**s,"decision":d[s["id"]]["status"],"audit":d[s["id"]]} for s in stimuli]
    stimuli=json.loads(prompt.split("No extra prose. ",1)[1])
    d=duplicate_results(text,stimuli)
    return [{**s,"decision":d[s["id"]]["verdict"]} for s in stimuli]

def compare(requests,arms):
    """Blind human files plus descriptive agreement. No automatic adoption."""
    results=[];review=[];mapping=[]
    for r in requests:
        k=r["id"];a=arms["medium"][k];b=arms["low"][k]
        row={"id":k,"kind":r["kind"],"medium_output_tokens":a["output_tokens"],"low_output_tokens":b["output_tokens"],
             "medium_reasoning_tokens":a.get("reasoning_tokens"),"low_reasoning_tokens":b.get("reasoning_tokens"),
             "medium_seconds":a.get("seconds"),"low_seconds":b.get("seconds"),"valid":False}
        try:
            ma=assess(r,a["text"]);lo=assess(r,b["text"]);row["valid"]=True
        except (ValueError,TypeError,KeyError,AttributeError,IndexError):
            results.append(row);continue
        if r["kind"]=="generation":
            row.update(medium_machine_pass=sum(x["machine_pass"] for x in ma),low_machine_pass=sum(x["machine_pass"] for x in lo),n=len(ma))
            for effort,data in (("medium",ma),("low",lo)):
                for x in data:
                    blind=sha256(json_bytes([k,effort,x["id"],x["text"]]))[:20]
                    review.append({"blind_id":blind,"kind":"generation","context":r["body"]["input"],"a":x["text"],"b":"","decision":"","reason":"","reviewer":""})
                    mapping.append({"blind_id":blind,"effort":effort,"request":k,"item":x["id"]})
        else:
            assert [x["id"] for x in ma]==[x["id"] for x in lo]
            row.update(n=len(ma),agreement=sum(x["decision"]==y["decision"] for x,y in zip(ma,lo)),
                       unsafe_relaxations=sum(x["decision"] in {"fail","uncertain","duplicate"} and y["decision"] in {"pass","distinct"} for x,y in zip(ma,lo)))
            # Review every original item without showing either AI decision.
            for x,y in zip(ma,lo):
                blind=sha256(json_bytes([k,x["id"]]))[:20]
                review.append({"blind_id":blind,"kind":r["kind"],"context":r["body"]["input"] if r["kind"]=="quality" else "",
                    "a":x.get("sentence",x.get("a","")),"b":x.get("b",""),"decision":"","reason":"","reviewer":""})
                mapping.append({"blind_id":blind,"request":k,"item":x["id"],"medium":x["decision"],"low":y["decision"]})
        results.append(row)
    random.Random(42).shuffle(review)
    return {"rows":results,"human_review":review,"private_mapping":mapping,"adopted":False}
