"""Read-only regression against the M017 snapshot. No API client or writer."""
import csv
from collections import Counter
from pathlib import Path
from .response_validation import strict_json,transport_state,validate_response,quality_status,ResponseValidationError
from .validation import sha256

def expected_from_request(kind,prompt):
    import re
    if kind in ("concept_generation","probe_generation"):
        match=re.match(r"(?:Return|Create) exactly (\d+)",prompt)
        if not match: raise ValueError("expected count missing")
        return int(match[1]),None
    if kind=="concept_audit": payload=prompt.split("Candidates=",1)[1]
    elif kind=="probe_quality": payload=prompt[prompt.rindex("\n[\n")+1:]
    elif kind=="duplicate_audit": payload=prompt.split("No extra prose. ",1)[1]
    else: raise ValueError("unknown kind")
    return None,[r["id"] for r in strict_json(payload)]

def inspect_snapshot(root,report_csv,manifest,*,read_bytes=None):
    """Use the same runtime validator and existing approved transformations. No writes."""
    from .phase1_concepts import candidates,audits
    from .phase1_probe_texts import audit_results,duplicate_results,m015_duplicate_response,m017_duplicate_response
    root=Path(root)
    def read(path,digest):
        p=(root/path).resolve()
        if not p.is_relative_to(root.resolve()): raise ValueError("unsafe path")
        raw=p.read_bytes() if read_bytes is None else read_bytes(path)
        if sha256(raw)!=digest: raise ValueError("file hash mismatch: "+path)
        return raw.decode("utf-8")
    with open(report_csv,encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    seen=set()
    for ref in rows:
        rid=ref["request_id"]; kind=ref["kind"]; jid=ref["job_id"]
        if rid in seen: raise ValueError("duplicate request in CSV")
        seen.add(rid)
        job=manifest["api_jobs"][jid]
        c=manifest["chunks"]["api-"+jid+"-"+f'{job["event"]:04d}']
        raw_art=next(a for a in c["artifacts"] if "/output-" in a["path"])
        norm_art=next(a for a in c["artifacts"] if "/normalized-" in a["path"])
        inp=strict_json(read(job["input_path"],ref["input_file_sha256"]))
        raw=strict_json(read(raw_art["path"],ref["raw_file_sha256"]))
        normal=strict_json(read(norm_art["path"],ref["normalized_file_sha256"]))
        if inp["custom_id"]!=rid or inp["body"]["model"]!=job["model"]:
            raise ValueError("request mismatch")
        transport_state(raw,normal,job)
        text=normal["text"]
        if sha256(text.encode())!=ref["raw_response_sha256"]: raise ValueError("text hash mismatch")
        count,ids=expected_from_request(kind,inp["body"]["input"])
        rule=ref["approved_rule"]; processed=ref["processed"]=="processed"
        expected_rows=[{"id":i} for i in ids] if ids is not None else None
        original=text
        if rule=="M015": text,h=m015_duplicate_response(text,rid)
        elif rule=="M017": text,h=m017_duplicate_response(text,rid,expected_rows)
        else: h=None
        if rule in ("M015","M017") and (h is None or h["rule_version"]!=rule+"-v1"):
            raise ValueError("approved rule did not apply")
        allowed_x=rid[7:] if rule=="M013" else None
        value,excluded=validate_response(text,kind,count=count,ids=ids,allow_extra_id=allowed_x)
        saved=None
        if processed:
            chunk=manifest["chunks"][ref["checkpoint"]]
            a=next(a for a in chunk["artifacts"] if a["path"].endswith("/data.json"))
            saved=strict_json(read(a["path"],a["sha256"]))
        if kind=="concept_generation":
            prefix=rid[5:]+("-y" if rid.startswith("ygen") else "")
            result=candidates(text,count,prefix,saved[0]["category"])
            if result!=saved: raise ValueError("candidate result changed: "+rid)
        elif kind=="concept_audit":
            history={}
            result=audits(text,expected_rows,x_id=allowed_x,history=history if allowed_x else None)
            if result!=saved: raise ValueError("concept verdict changed: "+rid)
            if allowed_x:
                a=next(a for a in chunk["artifacts"] if a["path"].endswith("/audit_processing.json"))
                if history!=strict_json(read(a["path"],a["sha256"])): raise ValueError("M013 history changed")
        elif kind=="probe_generation":
            if [r["text"] for r in saved]!=value["sentences"]: raise ValueError("generated sentences changed")
        elif kind=="probe_quality":
            result=audit_results(text,expected_rows)
            if result!=saved: raise ValueError("quality result changed")
        elif kind=="duplicate_audit":
            result=duplicate_results(text,expected_rows)
            # Independent legacy comparison, including approved map/suffix transforms.
            import json
            legacy=json.loads(original[:-len("</|fim_suffix|>")] if rule=="M015" else original)
            old={k:{"id":k,**v} for k,v in legacy.items()} if rule=="M017" else {d["id"]:d for d in legacy["decisions"]}
            if result!=old or (processed and result!=saved): raise ValueError("duplicate verdict changed")
        yield {"request_id":rid,"classification":ref["classification"],"rule":rule,
               "processed":processed,"transport":"completed","semantic":"validated"}
