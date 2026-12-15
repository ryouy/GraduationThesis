"""v0.99 §3.2/3.3/4.6: Probe説明文の生成・全件監査・独立確認ゲート。"""
import csv
import hashlib
import io
import json
import re
import random
from collections import Counter,defaultdict
from difflib import SequenceMatcher
from pathlib import Path
from .phase1_concepts import norm
from .phase1_runtime import csv_bytes,parse_json,Phase1
from .validation import config,json_bytes,sha256
from .response_validation import validate_response,quality_status,ResponseValidationError
from .recovery_registry import recover_for_phase

STEP="02_probe_text_generation"
STYLES={"structure":"Concrete physical appearance, observable components, composition and construction.",
        "action":"Characteristic motion, behaviour or operation in real life.",
        "situation":"A concrete location, environment, interaction or typical situation.",
        "function":"Its purpose, role, practical utility or natural consequence."}
SEED=42
MAX_REGEN=config("experiment")["quality"]["probe_regeneration_max"]

def slots(pair_id,mode):
    probe=config("experiment")["probe"]
    split_counts={k:probe[k+"_per_label"]//len(STYLES) for k in (("train","explore") if mode=="explore" else ("confirm",))}
    if mode not in {"explore","confirm"}: raise ValueError("TEXT_MODE")
    return [{"slot_id":f"{pair_id}-{split}-{label}-{style}-{i:02d}","pair_id":pair_id,
             "split":split,"label":label,"style":style}
            for split,n in split_counts.items() for label in ("X","Y")
            for style in STYLES for i in range(1,n+1)]

def forbidden_forms(pair):
    forms=set()
    for c in (pair["x"],pair["y"]):
        for name in [c["name"],*c["aliases"]]:
            n=norm(name)
            if not n: continue
            forms.add(n)
            parts=n.split()
            w=parts[-1];pre=" ".join(parts[:-1])
            variants={w+"s",w+"es"}
            if w.endswith("y"): variants.add(w[:-1]+"ies")
            if w.endswith("s") and len(w)>3: variants.add(w[:-1])
            forms.update((pre+" "+v).strip() for v in variants)
    return sorted(forms)

def machine_reason(text,pair):
    if not isinstance(text,str) or not text.strip(): return "empty_or_nonstring"
    # Pilot v5: prompt 10–24 words; mechanical tolerable range 6–40.
    if not 6<=len(text.split())<=40: return "length_outside_pilot_guard_6_40"
    if "\n" in text or "\r" in text or not re.search(r"[A-Za-z]",text): return "format"
    if text.endswith("?") or re.match(r"^\s*(?:\d+[.)]|[-*])",text): return "not_description"
    n=" "+norm(text)+" "
    if any(" "+w+" " in n for w in forbidden_forms(pair)): return "name_or_alias_exposure"
    return None

def generation_prompt(pair,group):
    label=group[0]["label"];split=group[0]["split"];style=group[0]["style"]
    target=pair["x" if label=="X" else "y"]
    instructions={"train":"Use diverse elementary factual descriptions.",
                  "explore":"Create independently generated factual descriptions with varied informational angles and syntax.",
                  "confirm":"Create a new independently generated set of varied factual descriptions. Do not rely on any earlier dataset."}
    return (f"Create exactly {len(group)} independent true English descriptions. Target concept: {target['name']}. "
            f"Fixed definition: {target['definition']}. Dataset part: {split}. {instructions[split]} "
            f"Style: {style}: {STYLES[style]} Each description is a self-contained natural English sentence of 10–24 words. "
            "Describe the target without mentioning either concept, obvious aliases or inflections. Avoid same facts rephrased, unsupported claims, filler, templates, numbered lists and questions. "
            "Forbidden lexical forms: "+str(forbidden_forms(pair))+". Return only a JSON object with a sentences array of strings, exactly the requested count. Do not include context, labels, examples or extra items.")

def concept_for_audit(c):
    return {k:c[k] for k in ("name","definition","aliases")}

def quality_prompt(pair,rows):
    data=[{"id":r["id"],"sentence":r["text"],"label":r["label"],"style":r["style"]} for r in rows]
    return ("Independently audit each English description for the fixed concepts below, with no knowledge of generation results, distance or Probe scores. "
            "Audit only the supplied description IDs, exactly once each. X and Y are context only, not audit records. "
            "Naturalness 1–5; facts, form, style, discriminative (describes its target and distinguishes X/Y), exposure (pass means neither name, obvious alias nor inflection appears). "
            "Return JSON object audits, exactly one record per id: id, naturalness (integer), facts, form, style, discriminative, exposure "
            "(each pass/fail/uncertain as a string), reason. Use uncertain rather than guessing. No extra prose. "
            "X="+json_bytes(concept_for_audit(pair["x"])).decode()+" Y="+json_bytes(concept_for_audit(pair["y"])).decode()+"\n"+json_bytes(data).decode())

AUDIT_RULE_VERSION="02-strict-id-v1"

def audit_records(text,rows,field,kind):
    """監査対象以外は許容しない。API原応答は共通基盤に保持される。"""
    return validate_response(text,"duplicate_audit" if field=="decisions" else "probe_quality",
                             ids=[r["id"] for r in rows])[0][field]

def audit_evidence(text,request_id,expected_ids,status):
    return {"audit_response.txt":text.encode("utf-8"),
            "audit_processing.json":json_bytes({"rule_version":AUDIT_RULE_VERSION,
                "request_id":request_id,"expected_count":len(expected_ids),
                "expected_ids":list(expected_ids),"excluded_ids":[],"status":status,
                "raw_response_sha256":sha256(text.encode("utf-8"))})}

M015_REQUEST_ID="pt-explore-c01-02-10-r0-dup-0015"
M015_RAW_SHA256="eb5ca2bd4863fec7d064efb7a5c518f40fbf1000c8741c753498d1067c887bbb"
M015_SUFFIX="</|fim_suffix|>"

def m015_duplicate_response(text,request_id):
    """M015: 承認済みの単一原応答だけに適用する。内部文字列は変更しない。"""
    if not text.endswith(M015_SUFFIX):
        return text,None
    if (request_id!=M015_REQUEST_ID or sha256(text.encode("utf-8"))!=M015_RAW_SHA256
            or text.count(M015_SUFFIX)!=1):
        raise ValueError("M015承認対象外の末尾文字列")
    processed=text[:-len(M015_SUFFIX)]
    history={"rule_version":"M015-v1","request_id":request_id,
             "removed_suffix":M015_SUFFIX,"reason":"approved_exact_trailing_fim_suffix",
             "raw_response_sha256":sha256(text.encode("utf-8")),
             "processed_response_sha256":sha256(processed.encode("utf-8"))}
    return processed,history

M017_REQUEST_ID="pt-explore-c01-02-10-r0-dup-0021"
M017_RAW_SHA256="ccee194dd36497dd2b4928b5a4a6f26a77328213db7a5a432f2b391de96f3661"

def _m017_unique_object(pairs):
    out={}
    for key,value in pairs:
        if key in out:
            raise ValueError("M017 重複JSONキー: "+key)
        out[key]=value
    return out

def _m017_reject_constant(value):
    raise ValueError("M017 非標準JSON定数: "+value)

def m017_duplicate_response(text,request_id,rows):
    """M017承認済み原応答のみ、判定値を変えずIDキー形式から配列へ変換。"""
    raw_hash=sha256(text.encode("utf-8"))
    if request_id!=M017_REQUEST_ID or raw_hash!=M017_RAW_SHA256:
        return text,None
    obj=json.loads(text,object_pairs_hook=_m017_unique_object,
                   parse_constant=_m017_reject_constant)
    expected=[r["id"] for r in rows]
    if (any(not isinstance(i,str) for i in expected) or
            len(set(expected))!=len(expected) or not isinstance(obj,dict) or
            len(obj)!=len(expected) or set(obj)!=set(expected)):
        raise ValueError("M017 監査ID不一致")
    records=[]
    # 元オブジェクトの記載順を維持。判定・理由の文字列は加工しない。
    for rid,value in obj.items():
        if (not isinstance(value,dict) or set(value)!={"verdict","reason"} or
                not isinstance(value["verdict"],str) or
                value["verdict"] not in {"distinct","duplicate","uncertain"} or
                not isinstance(value["reason"],str)):
            raise ValueError("M017 監査形式不備: "+rid)
        records.append({"id":rid,"verdict":value["verdict"],"reason":value["reason"]})
    processed=json_bytes({"decisions":records}).decode("utf-8")
    history={"rule_version":"M017-v1","request_id":request_id,
             "reason":"approved_id_keyed_object_to_decisions_array",
             "transformation":"id_keyed_object_to_decisions_array",
             "raw_response_sha256":raw_hash,
             "processed_response_sha256":sha256(processed.encode("utf-8"))}
    return processed,history

def collect_audit(p,key,request_id,prompt,parser,rows,max_output):
    """同じrequest IDの保存済み応答を検証し、新規成果物へ証拠を併記。"""
    saved=p.get(key)
    if saved is not None:
        return saved
    text=p.result(request_id,prompt,max_output=max_output)
    if text is None:
        return None
    try:
        processed,history=text,None
        if isinstance(p,Phase1) and p.cp.manifest.get("run_id")=="v0100-bg-main-001" and p.exists("transport-policy-0004"):
            from .production_probe_recovery import recover_audit
            processed,history=recover_audit(p,request_id,text,parser,rows)
        elif parser is duplicate_results:
            try: parser(text,rows)
            except (ValueError,TypeError,KeyError):
                if isinstance(p,Phase1) and getattr(p,"recovery_registry",None) is not None:
                    processed,history=recover_for_phase(p,request_id,text,"duplicate_audit",[r["id"] for r in rows])
                else:
                    # Preserve existing explicitly approved legacy behavior until MASTER migration.
                    processed,history=m015_duplicate_response(text,request_id)
                    if history is None: processed,history=m017_duplicate_response(text,request_id,rows)
        result=parser(processed,rows)
    except (ValueError,TypeError,KeyError) as exc:
        if isinstance(p,Phase1):
            from .production_semantic_retry import defer
            kind="duplicate_audit" if parser is duplicate_results else "probe_quality"
            if defer(p,request_id,text,exc,kind): return None
            p.quarantine(request_id,text,exc,kind=kind)
        raise ValueError(f"{request_id}: {exc}; raw_response_sha256={sha256(text.encode('utf-8'))}") from exc
    evidence=audit_evidence(text,request_id,[r["id"] for r in rows],"validated")
    if history is not None:
        evidence["audit_processed_response.txt"]=processed.encode("utf-8")
        evidence["audit_processing.json"]=json_bytes({"expected_count":len(rows),
            "expected_ids":[r["id"] for r in rows],"excluded_ids":[],"status":"validated",**history})
    p.put(key,result,extra=evidence)
    return result

def audit_results(text,rows):
    data=audit_records(text,rows,"audits","品質監査")
    out={}
    for a in data:
        vals=[a.get(k) for k in ("facts","form","style","discriminative","exposure")]
        n=a.get("naturalness")
        if type(n)!=int or not 1<=n<=5 or any(not isinstance(v,str) or v not in {"pass","fail","uncertain"} for v in vals) or not isinstance(a.get("reason"),str):
            raise ValueError("品質監査形式不備")
        status=quality_status(a)
        out[a["id"]]={**a,"status":status}
    return out

def duplicate_candidates(new,prior,embedding):
    """固定済み集合優先。完全一致を除き類似度はAI比較候補抽出にだけ使う。"""
    import numpy as np
    prior=sorted(prior,key=lambda r:r["id"])
    order={"train":0,"explore":1,"confirm":2}
    new=sorted(new,key=lambda r:(order[r["split"]],r["id"]))
    all_rows=prior+new
    if not new: return [],{}
    if len({r["id"] for r in all_rows})!=len(all_rows):
        raise ValueError("重複した刺激ID")
    vectors=np.asarray(embedding.encode([r["text"] for r in all_rows],normalize_embeddings=True,batch_size=32))
    if not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors,axis=1),1,atol=1e-4):
        raise RuntimeError("埋め込み不正")
    cos=vectors@vectors.T
    normalized=[norm(r["text"]) for r in all_rows]
    exact={};edges={}
    for i in range(len(prior),len(all_rows)):
        r=all_rows[i]
        matches=[j for j in range(i) if normalized[i]==normalized[j]]
        if matches: exact[r["id"]]=all_rows[matches[0]]["id"];continue
        others=[j for j in range(len(all_rows)) if j!=i and normalized[i]!=normalized[j]]
        nearest=set(sorted(others,key=lambda j:(-float(cos[i,j]),all_rows[j]["id"]))[:5])
        for j in others:
            lo,hi=sorted((i,j))
            if lo<len(prior) and hi<len(prior): continue
            surface=SequenceMatcher(None,normalized[i],normalized[j],autojunk=False).ratio()
            sim=float(cos[i,j])
            if surface>=0.80 or sim>=0.85 or j in nearest:
                a,b=all_rows[lo],all_rows[hi]
                eid="dup-"+sha256(json_bytes([a["id"],b["id"]]))[:24]
                edges[eid]={"id":eid,"earlier":a["id"],"later":b["id"],"a":a["text"],"b":b["text"],
                            "sequence_similarity":surface,"cosine_similarity":sim}
    return [edges[k] for k in sorted(edges) if edges[k]["earlier"] not in exact and edges[k]["later"] not in exact],exact

def duplicate_prompt(edges):
    # 類似度や距離を提示しない。
    rows=[{"id":e["id"],"a":e["a"],"b":e["b"]} for e in edges]
    return ("Judge whether each pair of English sentences expresses substantively the same information, fact, function, context or explanation merely rephrased. "
            "General knowledge about a shared topic alone is not duplication. Judge only the supplied pair IDs, once each; no context or sentence IDs. Return JSON object decisions, exactly one per id with id, verdict (duplicate/distinct/uncertain), reason. "
            "No extra prose. "+json_bytes(rows).decode())

def duplicate_results(text,edges):
    ds=audit_records(text,edges,"decisions","意味重複監査")
    if any(not isinstance(d.get("verdict"),str) or d["verdict"] not in {"duplicate","distinct","uncertain"} or not isinstance(d.get("reason"),str) for d in ds):
        raise ValueError("意味重複監査形式不備")
    return {d["id"]:d for d in ds}

def groups_for(remaining):
    groups=defaultdict(list)
    for s in remaining: groups[(s["split"],s["label"],s["style"])].append(s)
    return [groups[k] for k in sorted(groups)]

def sample_rows(rows,pair_id,mode):
    """ラベル・集合別の固定seed抽出。タイプの偏りを抑える回転順。"""
    result=[];used=Counter()
    for split in (("train","explore") if mode=="explore" else ("confirm",)):
        for label in ("X","Y"):
            n=2 if split=="train" else 1
            pool=[r for r in rows if r["split"]==split and r["label"]==label]
            rng=random.Random(SEED+int(sha256(json_bytes([pair_id,split,label]))[:12],16))
            pool=sorted(pool,key=lambda r:r["id"]);rng.shuffle(pool)
            for _ in range(min(n,len(pool))):
                r=min(pool,key=lambda r:used[r["style"]]);pool.remove(r)
                used[r["style"]]+=1;result.append(r)
    return result

def task(kind,r,pair,peer=None):
    if kind=="duplicate":
        payload={"kind":kind,"stimulus_id":r["id"],"sentence":r["a"],"peer_sentence":r["b"],
                 "label":"","split":"","style":""}
    else:
        payload={"kind":kind,"stimulus_id":r["id"],"sentence":r["text"],"peer_sentence":"",
                 "label":r["label"],"split":r["split"],"style":r["style"]}
    payload.update(pair_id=pair["pair_id"],x=pair["x"]["name"],y=pair["y"]["name"],
                   x_definition=pair["x"]["definition"],y_definition=pair["y"]["definition"],seed=SEED)
    digest=sha256(json_bytes(payload))
    return {"task_id":"h-"+digest[:24],"task_sha256":digest,**payload,
            "decision":"","reason":"","reviewer":""}

def read_human(path,tasks):
    """判定者は仮名ID。内容・ID・ハッシュの変更や空欄を受理しない。"""
    if not path.exists(): return None
    expected={r["task_id"]:r for r in tasks}
    with path.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    if len(rows)!=len(expected) or {r.get("task_id") for r in rows}!=set(expected):
        raise ValueError("人手監査CSVのID/件数不一致")
    if all(not r.get("decision","").strip() for r in rows): return None
    result={}
    for r in rows:
        original=expected[r["task_id"]]
        for k,v in original.items():
            if k not in {"decision","reason","reviewer"} and r.get(k)!=str(v):
                raise ValueError("人手監査原文の変更禁止: "+k)
        allowed={"duplicate","distinct","uncertain"} if original["kind"]=="duplicate" else {"pass","fail","uncertain"}
        if r.get("decision") not in allowed or not r.get("reason","").strip() or not r.get("reviewer","").strip():
            return None
        result[original["stimulus_id"]]={k:r[k] for k in ("task_id","task_sha256","decision","reason","reviewer")}
    return result

def human_stage(p,key,tasks,folder):
    if not tasks: return {}
    saved=p.get(key+"-decisions")
    if saved is not None: return saved
    if not p.exists(key):
        p.put(key,tasks,extra={"human_audit.csv":csv_bytes(tasks)})
        return None # 保存後に人手入力を受け付ける
    if p.get(key)!=tasks:
        raise RuntimeError("監査対象が固定時点と不一致")
    path=folder/(key+".csv")
    folder.mkdir(parents=True,exist_ok=True)
    if not path.exists(): path.write_bytes(csv_bytes(tasks))
    decisions=read_human(path,tasks)
    if decisions is not None:
        p.put(key+"-decisions",decisions)
    return decisions

def exploration_pairs(p,window):
    """固定順位の次候補だけを選ぶ。Phase 2未実装のため決定なしなら前順位に留まる。"""
    ranked=[p.get(k) for k in sorted(p.cp.manifest["chunks"]) if re.fullmatch(r"rank-c\d\d-\d\d",k)]
    formal=Counter();active=Counter();out=[]
    for record in ranked:
        x=record["x"]
        if x["excluded_reasons"]: continue
        cat=x["category"]
        # 順位順のX候補。未決定Xを最大15の潜在確認候補に含める。
        if formal[cat]+active[cat]>=config("experiment")["confirmation_candidates_per_category"]: continue
        ys=sorted((y for y in record["y_candidates"] if y["exploration_allowed"]),key=lambda y:y["rank"])
        for y in ys:
            pair={"pair_id":y["pair_id"],"x":x,"y":y}
            decision=p.get("explore-decision-"+y["pair_id"])
            if decision is None:
                active[cat]+=1
                out.append(pair);break
            if decision.get("pair_id")!=y["pair_id"] or decision.get("decision") not in {"pass","fail"}:
                raise RuntimeError("Phase 2探索判定の形式不備")
            # テキスト不足による不通過を除き、保存済みProbe/Cue判定が必須。
            if decision.get("decision")=="pass":
                if not (decision.get("probe_pass") is True and decision.get("cue_pass") is True):
                    raise RuntimeError("探索通過基準が不明")
                for k in ("probe_chunk","cue_chunk"):
                    if not decision.get(k) or not p.cp.verify(decision[k]):
                        raise RuntimeError("探索通過根拠未保存")
                formal[cat]+=1;break
            if not decision.get("reason"):
                raise RuntimeError("探索不通過理由なし")
            if decision.get("text_fail") is True:
                if not p.cp.verify("probe-rejected-explore-"+y["pair_id"]):
                    raise RuntimeError("説明文不通過の根拠未保存")
            else:
                if decision.get("probe_pass") is False:
                    if not decision.get("probe_chunk") or not p.cp.verify(decision["probe_chunk"]):
                        raise RuntimeError("Probe不通過根拠未保存")
                elif decision.get("probe_pass") is True and decision.get("cue_pass") is False:
                    if any(not decision.get(k) or not p.cp.verify(decision[k]) for k in ("probe_chunk","cue_chunk")):
                        raise RuntimeError("Cue不通過根拠未保存")
                else:
                    raise RuntimeError("探索不通過判定の根拠が不明")
    # 説明文が完成済みのXはPhase 2の判定を待つが、別Xの生成枠を占有しない。
    ready=[];pending=[]
    for pair in out:
        pid=pair["pair_id"]
        if p.exists("probe-approved-explore-"+pid) or p.exists("probe-rejected-explore-"+pid):
            ready.append(pair)
        else:
            pending.append(pair)
    return ready+pending[:window]

def confirm_pairs(p):
    """正式確認候補集合全体の凍結が必須。個別ペアの先行確認は禁止。"""
    freeze=p.get("phase2-confirmation-freeze")
    if not freeze or freeze.get("protocol")!=config("experiment")["protocol"] or freeze.get("complete") is not True:
        raise RuntimeError("Phase 2の候補集合・Probe・Cue固定成果物がないため独立確認不可")
    entries=freeze.get("pairs")
    if not isinstance(entries,list) or not entries or freeze.get("pairs_sha256")!=sha256(json_bytes(entries)):
        raise RuntimeError("固定候補集合SHA不一致")
    out=[];seen=set();seen_x=set();cats=Counter()
    for e in entries:
        pair_id=e["pair_id"];xid=e["x_id"]
        if pair_id in seen or xid in seen_x: raise RuntimeError("固定ペア/X ID重複")
        seen.add(pair_id);seen_x.add(xid)
        record=p.get("rank-"+xid)
        ys=[y for y in record["y_candidates"] if y["pair_id"]==pair_id and y["exploration_allowed"]]
        if len(ys)!=1: raise RuntimeError("固定順位にない確認候補")
        pair={"pair_id":pair_id,"x":record["x"],"y":ys[0]}
        cats[pair["x"]["category"]]+=1
        if cats[pair["x"]["category"]]>config("experiment")["confirmation_candidates_per_category"]: raise RuntimeError("カテゴリー候補上限")
        decision=p.get("explore-decision-"+pair_id)
        if not decision or decision.get("decision")!="pass" or decision.get("probe_pass") is not True or decision.get("cue_pass") is not True:
            raise RuntimeError("探索・Cue通過未確認")
        for name in ("probe_chunk","cue_chunk"):
            if decision.get(name)!=e[name] or not p.cp.verify(e[name]):
                raise RuntimeError("固定成果物不一致")
            record_chunk=p.cp.manifest["chunks"][e[name]]
            if e[name+"_sha256"]!=sha256(json_bytes(record_chunk["artifacts"])):
                raise RuntimeError("固定成果物参照SHA不一致")
        old=p.get("probe-approved-explore-"+pair_id)
        if not old or len(old["rows"])!=2*(config("experiment")["probe"]["train_per_label"]+config("experiment")["probe"]["explore_per_label"]) or e.get("explore_sha256")!=sha256(json_bytes(old)):
            raise RuntimeError("学習・探索データ未固定")
        cues=p.get(e["cue_chunk"])
        if len(cues.get("rows",[]))!=24 or not all(r.get("quality_status")=="pass" for r in cues["rows"]):
            raise RuntimeError("Cue監査・24文充足未確認")
        prior=old["rows"]+[{"id":"cue-"+r["id"],"text":r["text"]} for r in cues["rows"]]
        out.append((pair,prior))
    return out

def process_pair(p,pair,mode,embedding,tokenizer,folder,external=()):
    pid=pair["pair_id"];base=f"pt-{mode}-{pid}"
    approved="probe-approved-"+mode+"-"+pid
    if p.exists(approved):
        data=p.get(approved)
        return {"status":"approved","approved":len(data["rows"]),"generated":data["counts"]["generated"],
                "audited":data["counts"]["audited"],"rejected":data["counts"]["rejected"],"regenerated":data["counts"]["regenerated"],"human_wait":0}
    all_slots=slots(pid,mode);accepted=[];history=[]
    counts=Counter(approved=0,generated=0,audited=0,rejected=0,regenerated=0,human_wait=0)
    for round_no in range(MAX_REGEN+1):
        tag=f"{base}-r{round_no}"
        decision=p.get(tag+"-round")
        if decision is not None:
            accepted=decision["accepted"];history.extend(decision["history"]);counts.update(decision["counts"])
            if decision.get("systemic_stop"):
                return {"status":"systemic_stop",**counts}
            if len(accepted)==len(all_slots): break
            continue
        remaining=[s for s in all_slots if s["slot_id"] not in {r["slot_id"] for r in accepted}]
        groups=groups_for(remaining)
        generated=[];all_ready=True
        for group in groups:
            split,label,style=(group[0][k] for k in ("split","label","style"))
            key=f"{tag}-{split}-{label}-{style}"
            part=p.get(key+"-generated")
            if part is None:
                text=p.result(key+"-gen",generation_prompt(pair,group),max_output=6000)
                if text is None: all_ready=False;continue
                try: arr=validate_response(text,"probe_generation",count=len(group))[0]["sentences"]
                except (ValueError,KeyError,TypeError) as exc:
                    if isinstance(p,Phase1):
                        from .production_semantic_retry import defer
                        if defer(p,key+"-gen",text,exc,"probe_generation"):
                            all_ready=False
                            continue
                        p.quarantine(key+"-gen",text,exc,kind="probe_generation")
                    raise
                valid=isinstance(arr,list) and len(arr)==len(group)
                part=[]
                for i,s in enumerate(group):
                    t=arr[i] if valid else None
                    reason=machine_reason(t,pair) if valid else "malformed_generation_or_count"
                    part.append({**s,"id":s["slot_id"]+f"-r{round_no}","attempt":round_no,"generation_group":key,
                                 "text":t if isinstance(t,str) else None,"machine_reason":reason,
                                 "word_count":len(t.split()) if isinstance(t,str) else None,
                                 "token_count":len(tokenizer.encode(t,add_special_tokens=False)) if isinstance(t,str) else None})
                p.put(key+"-generated",part,extra={"generation_response.txt":text.encode("utf-8"),
                    "generation_processing.json":json_bytes({"rule_version":AUDIT_RULE_VERSION,
                        "request_id":key+"-gen","expected_count":len(group),
                        "actual_count":len(arr) if isinstance(arr,list) else None,
                        "status":"count_valid" if valid else "malformed_generation_or_count",
                        "raw_response_sha256":sha256(text.encode("utf-8"))})})
            generated.extend(part)
        counts["generated"]+=len(generated)
        if round_no: counts["regenerated"]+=len(generated)
        # 品質監査は先に回収できた文章グループから進める。
        quality={};quality_ready=True
        for group in groups_for(generated):
            key=group[0]["generation_group"]
            clean=[r for r in group if not r["machine_reason"]]
            if not clean: continue
            q=collect_audit(p,key+"-quality",key+"-audit",quality_prompt(pair,clean),audit_results,clean,6000)
            if q is None: quality_ready=False;continue
            quality.update(q)
        counts["audited"]+=len(quality)
        counts["rejected"]+=sum(bool(r["machine_reason"]) or quality.get(r["id"],{}).get("status")=="fail" for r in generated)
        if not (all_ready and quality_ready): return {"status":"running",**counts}
        good=[r for r in generated if not r["machine_reason"] and quality[r["id"]]["status"]!="fail"]
        duplicates=p.get(tag+"-duplicate-candidates")
        if duplicates is None:
            edges,exact=duplicate_candidates(good,list(external)+accepted,embedding)
            duplicates={"edges":edges,"exact":exact}
            p.put(tag+"-duplicate-candidates",duplicates)
        edges=duplicates["edges"];exact=duplicates["exact"]
        dup_audits={};dup_ready=True
        for offset in range(0,len(edges),12):
            batch=edges[offset:offset+12];key=f"{tag}-dup-{offset//12:04d}"
            d=collect_audit(p,key+"-quality",key,duplicate_prompt(batch),duplicate_results,batch,4000)
            if d is None: dup_ready=False;continue
            dup_audits.update(d)
        if not dup_ready: return {"status":"running",**counts}
        rejected=dict((r["id"],r["machine_reason"]) for r in generated if r["machine_reason"])
        rejected.update({k:v["reason"] or "AI_quality_fail" for k,v in quality.items() if v["status"]=="fail"})
        rejected.update({k:"exact_duplicate:"+v for k,v in exact.items()})
        rejected.update({e["later"]:"semantic_duplicate:"+e["earlier"] for e in edges if dup_audits[e["id"]]["verdict"]=="duplicate"})
        provisional=[r for r in accepted+good if r["id"] not in rejected]
        samples=sample_rows(provisional,pid,mode)
        inspect={r["id"]:r for r in samples}
        inspect.update({r["id"]:r for r in good if r["id"] not in rejected and quality[r["id"]]["status"]=="uncertain"})
        tasks=[task("text",inspect[k],pair) for k in sorted(inspect)]
        tasks.extend(task("duplicate",e,pair) for e in edges if e["later"] not in rejected and dup_audits[e["id"]]["verdict"]=="uncertain")
        human=human_stage(p,tag+"-human",tasks,folder)
        if human is None: return {"status":"audit_wait",**{**counts,"human_wait":len(tasks)}}
        sample_ids={r["id"] for r in samples}
        bad_groups={r["generation_group"] for r in provisional if r["id"] in sample_ids and human.get(r["id"],{}).get("decision") in {"fail","uncertain"}}
        # 抽出監査で不合格が出た生成グループ・タイプを全件追加監査。
        escalation=[task("text",r,pair) for r in provisional if r["generation_group"] in bad_groups and r["id"] not in human]
        extra=human_stage(p,tag+"-escalation",escalation,folder)
        if extra is None: return {"status":"audit_wait",**{**counts,"human_wait":len(escalation)}}
        human={**human,**extra}
        # 系統的問題の判断は人手。明確な不合格があれば当該グループの確認票を要求。
        systemic=[]
        for group_id in sorted(bad_groups):
            r=next(r for r in provisional if r["generation_group"]==group_id)
            sys={**r,"id":"systemic-"+sha256(group_id.encode())[:20],"text":"Review all audited rows in group "+group_id+". Pass only if no systemic problem remains; fail/uncertain stops this pair."}
            systemic.append(task("systemic",sys,pair))
        clear=human_stage(p,tag+"-systemic",systemic,folder)
        if clear is None: return {"status":"audit_wait",**{**counts,"human_wait":len(systemic)}}
        for r in provisional:
            h=human.get(r["id"])
            if h and h["decision"]!="pass": rejected[r["id"]]="human_"+h["decision"]+":"+h["reason"]
        for e in edges:
            h=human.get(e["id"])
            if h and h["decision"]!="distinct": rejected[e["later"]]="human_duplicate_or_uncertain:"+e["earlier"]
        new_accepted=[{**r,"quality_status":"pass"} for r in provisional if r["id"] not in rejected]
        record_history=[{**r,"quality":quality.get(r["id"]),"human":human.get(r["id"]),
                         "status":"fail" if r["id"] in rejected else "pass",
                         "reason":rejected.get(r["id"])} for r in generated]
        # 過去ラウンドの候補が抽出監査で除外された場合も記録。
        record_history.extend({**r,"status":"fail","reason":rejected[r["id"]],"human":human.get(r["id"])}
                              for r in accepted if r["id"] in rejected)
        local_counts={"generated":len(generated),"audited":len(quality),"rejected":len(rejected),
                      "regenerated":len(generated) if round_no else 0}
        stop=any(h["decision"]!="pass" for h in clear.values())
        p.put(tag+"-round",{"accepted":new_accepted,"history":record_history,"counts":local_counts,
                            "human":human,"systemic_review":clear,"systemic_stop":stop})
        accepted=new_accepted;history.extend(record_history)
        if stop: return {"status":"systemic_stop",**counts}
        # 追加生成は次tick。前の判定を必ず保存してから開始する。
        if len(accepted)!=len(all_slots):
            if round_no==MAX_REGEN:
                p.put("probe-rejected-"+mode+"-"+pid,{"pair_id":pid,"mode":mode,"reason":"slots_unfilled_after_two_regenerations","counts":dict(counts),"accepted":accepted})
            return {"status":"running" if round_no<MAX_REGEN else "rejected",**counts}
        break
    if len(accepted)!=len(all_slots):
        if not p.exists("probe-rejected-"+mode+"-"+pid):
            p.put("probe-rejected-"+mode+"-"+pid,{"pair_id":pid,"mode":mode,"reason":"slots_unfilled_after_two_regenerations","counts":dict(counts),"accepted":accepted})
        return {"status":"rejected",**counts}
    if {r["slot_id"] for r in accepted}!={s["slot_id"] for s in all_slots}:
        raise RuntimeError("説明文スロット不一致")
    accepted=sorted(accepted,key=lambda r:r["slot_id"])
    summary=defaultdict(list)
    for r in accepted: summary[r["split"]+"-"+r["label"]].append(r)
    lengths={k:{"n":len(v),"mean_words":sum(r["word_count"] for r in v)/len(v),
                "mean_tokens":sum(r["token_count"] for r in v)/len(v),
                "min_words":min(r["word_count"] for r in v),"max_words":max(r["word_count"] for r in v)}
             for k,v in summary.items()}
    # 長さ偏りは閾値が未確定のため自動で新閾値を課さず、監査者に分布を表示し承認を要求。
    length_tasks=[]
    for split in sorted({r["split"] for r in accepted}):
        details={k:v for k,v in lengths.items() if k.startswith(split+"-")}
        r=next(r for r in accepted if r["split"]==split)
        r={**r,"id":"length-"+pid+"-"+split,"text":json_bytes(details).decode().strip()}
        length_tasks.append(task("length",r,pair))
    length_human=human_stage(p,base+"-length",length_tasks,folder)
    if length_human is None: return {"status":"audit_wait",**{**counts,"human_wait":len(length_tasks)}}
    if any(r["decision"]!="pass" for r in length_human.values()):
        return {"status":"length_review_stop",**counts}
    counts["approved"]=len(accepted)
    data={"pair_id":pid,"mode":mode,"pair":pair,"rows":accepted,"history":history,"length_summary":lengths,
          "length_review":length_human,"counts":dict(counts)}
    # Phase 2のHidden State入力: 刺激ID、concept、split、style、label、user_promptを明示。
    flat=[{**r,"concept":pair["x" if r["label"]=="X" else "y"]["name"],"user_prompt":r["text"]} for r in accepted]
    p.put(approved,data,units=len(accepted),extra={"probe_texts.csv":csv_bytes(flat),"history.csv":csv_bytes(history)})
    return {"status":"approved",**counts}

def probe_tick(p,mode,embedding,tokenizer,human_folder,window):
    p.start()
    folder=Path(human_folder)
    pairs=[(x,[]) for x in exploration_pairs(p,window)] if mode=="explore" else confirm_pairs(p)
    result={}
    for pair,prior in pairs:
        from .production_semantic_retry import RetryExhausted
        try:
            result[pair["pair_id"]]=process_pair(p,pair,mode,embedding,tokenizer,folder,prior)
        except RetryExhausted as exc:
            prior_counts=p.cp.manifest.get("steps",{}).get(STEP,{}).get("counts",{}).get("pair_counts",{}).get(mode+":"+pair["pair_id"],{})
            result[pair["pair_id"]]={**prior_counts,"status":"recovery_wait","recovery_request":str(exc),"human_wait":0}
        if result[pair["pair_id"]]["status"] in {"systemic_stop","length_review_stop"}:
            break
    previous=p.cp.manifest.get("steps",{}).get(STEP,{}).get("counts",{}).get("pair_counts",{})
    pair_counts=dict(previous)
    for pair,_ in pairs:
        pid=pair["pair_id"]
        if pid in result:
            pair_counts[mode+":"+pid]={**result[pid],"category":pair["x"]["category"]}
    totals=Counter();per_category={}
    for v in pair_counts.values():
        cat=per_category.setdefault(v["category"],Counter())
        for k in ("generated","audited","approved","rejected","regenerated","human_wait"):
            totals[k]+=v.get(k,0);cat[k]+=v.get(k,0)
    status="audit_wait" if totals["human_wait"] else "running"
    # v0.100: one pair waiting for human review does not stop independent running pairs.
    if config("experiment")["protocol"]=="0.100" and any(v["status"]=="running" for v in result.values()):
        status="running"
    if any(v["status"] in {"systemic_stop","length_review_stop"} for v in pair_counts.values()): status="paused"
    if status=="running" and not any(v["status"]=="running" for v in result.values()) and any(v["status"]=="recovery_wait" for v in result.values()): status="paused"
    if mode=="confirm" and result and all(v["status"] in {"approved","rejected"} for v in result.values()) and status!="paused":
        status="completed"
    progress={"status":status,"target":None,"counts":{**totals,"mode":mode,"pair_counts":pair_counts,
              "per_category":{k:dict(v) for k,v in per_category.items()}},
              "resume_from":"human review / next tick / Phase 2 decision","errors":p.blocked,
              "message":"全保存済みペアの説明文進捗。正式採択ではない。"}
    p.flush(progress)
    return {"progress":progress,"api":p.dispatch(submit=status not in {"paused","audit_wait","completed"}),"pairs":result}
