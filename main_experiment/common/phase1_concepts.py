"""v0.99 §3.1: 固定定義・距離・事前順位。正式採択は行わない。"""
import math
import re
import unicodedata
from collections import Counter
from .validation import config,json_bytes,sha256
from .phase1_runtime import parse_json,csv_bytes,Phase1
from .response_validation import validate_response,ResponseValidationError
from .recovery_registry import recover_for_phase

STEP="01_concept_candidates"
def norm(s):
    return " ".join(re.findall(r"[a-z0-9]+",unicodedata.normalize("NFKC",s).lower()))

def scope_plan(max_items,target_concepts):
    if target_concepts!=100 or not isinstance(max_items,int) or not 1<=max_items<=200:
        raise ValueError("本実験目標100、初期候補最大200")
    cats=config("experiment")["categories"]
    if max_items==200:
        return [(f"c{i:02d}",cat,20) for i,cat in enumerate(cats,1)]
    # 技術試験ではカテゴリーをまたいで先頭から1件ずつ均等配分。
    return [(f"c{i:02d}",cat,max_items//10+(i<=max_items%10)) for i,cat in enumerate(cats,1)
            if max_items//10+(i<=max_items%10)>0]

def candidate_prompt(category,n,x=None):
    spec=("Return exactly "+str(n)+" distinct common English concepts belonging to "+category+
          ". Order by general familiarity and clarity, best first." if x is None else
          "Return exactly "+str(n)+" distinct plausible comparison concepts Y for target X "+json_bytes(x).decode()+
          ". Same or different category allowed; prefer common clear concepts, same part of speech; avoid synonyms, alternate names, direct hypernyms or hyponyms. Vary semantic proximity, not just maximum distance.")
    return (spec+" Use one fixed short English dictionary-style definition per concept (one sentence, no alternative definitions). "
            "Return JSON object with candidates array in fixed order, each object name, definition, aliases (array of obvious English alternative names), "
            "pos (part of speech), ambiguity, concreteness, familiarity, clarity (short English descriptions). No extra prose.")

def candidates(text,n,prefix,category):
    rows=validate_response(text,"concept_generation",count=n)[0]["candidates"]
    if not isinstance(rows,list) or len(rows)!=n:
        raise ValueError("候補数不一致。原応答確認が必要")
    out=[]
    for i,r in enumerate(rows,1):
        fields=("name","definition","pos","ambiguity","concreteness","familiarity","clarity")
        if not isinstance(r,dict) or any(not isinstance(r.get(k),str) or not r[k].strip() for k in fields):
            raise ValueError("候補メタデータ不備")
        if not isinstance(r.get("aliases"),list) or any(not isinstance(a,str) or not norm(a) for a in r["aliases"]):
            raise ValueError("別名不備")
        if not norm(r["name"]):
            raise ValueError("名称不備")
        out.append({**{k:r[k].strip() for k in fields},"aliases":r["aliases"],"id":f"{prefix}-{i:02d}",
                    "category":category,"generation_rank":i})
    return out

def audit_prompt(rows,x=None):
    target_rule = "" if x is None else "X is context only: never audit X or include its ID. Audit exactly the IDs in Candidates, once each. "
    return (target_rule+"Independently audit the following fixed English concept definitions without rewriting them. "
            "Check general familiarity, clarity, definition accuracy, ambiguity, alternative names and part of speech. "
            "For Y also check same part of speech and absence of synonym, alias, direct hypernym/hyponym relation to X. "
            "Return JSON object audits array, exactly one object per id: id, verdict (pass/fail/uncertain), reason, "
            "missing_aliases (list of obvious English alternate names). Uncertain is not pass. "
            "Do not infer or estimate distances or probe performance. X="+json_bytes(x).decode()+"\nCandidates="+json_bytes(rows).decode())

def audits(text,rows,*,x_id=None,history=None):
    obj,excluded=validate_response(text,"concept_audit",ids=[r["id"] for r in rows],
                                   allow_extra_id=x_id if history is not None else None)
    data=obj["audits"]
    out={r["id"]:r for r in data}
    for r in data:
        if r.get("verdict") not in {"pass","fail","uncertain"} or not isinstance(r.get("reason"),str) or not isinstance(r.get("missing_aliases"),list) or any(not isinstance(a,str) or not norm(a) for a in r["missing_aliases"]):
            raise ValueError("監査形式不備")
    if history is not None:
        history.update(rule_version="M013-v1",excluded_ids=excluded,
                       reason="X_context_only" if excluded else "exact_Y_ids",
                       raw_response_sha256=sha256(text.encode("utf-8")))
    return out

def with_audit(r,a):
    return {**r,"aliases":sorted(set(r["aliases"]+a["missing_aliases"]),key=lambda t:(norm(t),t)),
            "audit":a,"excluded_reasons":[] if a["verdict"]=="pass" else ["concept_audit_"+a["verdict"]]}

def rank_key(r):
    return (r["dxy"]<0.60,r["token_diff"]!=0,r["token_diff"],-r["dxy"],r["id"])

def rank_pairs(x,ys,embedding,tokenizer):
    import numpy as np
    names=[x]+ys
    vectors=np.asarray(embedding.encode([r["definition"] for r in names],normalize_embeddings=True,batch_size=32))
    if vectors.ndim!=2 or len(vectors)!=len(names) or not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors,axis=1),1,atol=1e-4):
        raise RuntimeError("埋め込み不正")
    tx=len(tokenizer.encode(x["name"],add_special_tokens=False))
    used=set()
    out=[]
    for i,y in enumerate(ys,1):
        ty=len(tokenizer.encode(y["name"],add_special_tokens=False))
        d=float(np.clip(1-np.dot(vectors[0],vectors[i]),0,2))
        reasons=list(y["excluded_reasons"])
        if x["excluded_reasons"]: reasons.append("X_ineligible")
        xn={norm(t) for t in [x["name"],*x["aliases"]]}
        yn={norm(t) for t in [y["name"],*y["aliases"]]}
        if xn&yn: reasons.append("alias_overlap_X")
        if norm(y["name"]) in used: reasons.append("duplicate_Y_name")
        elif yn & used: reasons.append("duplicate_Y_alias")
        used.update(yn)
        if norm(x["pos"])!=norm(y["pos"]): reasons.append("part_of_speech")
        if not tx or not ty or abs(tx-ty)>1: reasons.append("token_difference")
        out.append({**y,"x_id":x["id"],"pair_id":x["id"]+"-"+y["id"].split("-")[-1],
                    "dxy":d,"x_tokens":tx,"y_tokens":ty,"token_diff":abs(tx-ty),
                    "excluded_reasons":reasons,"eligible":not reasons,"rank":None,"exploration_allowed":False})
    good=sorted((r for r in out if r["eligible"]),key=rank_key)
    for i,r in enumerate(good,1):
        r["rank"]=i
        r["exploration_allowed"]=i<=5
    return out

def concept_tick(p,scope,embedding,tokenizer):
    p.start()
    # X候補の生成順位はカテゴリー単位で固定。全Xの名称重複を確定してからYを準備。
    categories=scope["categories"]
    raw={}
    for cid,cat,n in categories:
        key="xraw-"+cid
        rows=p.get(key)
        if rows is None:
            txt=p.result("xgen-"+cid,candidate_prompt(cat,n),max_output=9000)
            if txt is not None:
                try: rows=candidates(txt,n,cid,cat)
                except (ValueError,TypeError,KeyError) as exc:
                    if isinstance(p,Phase1): p.quarantine("xgen-"+cid,txt,exc,kind="concept_generation")
                    raise
                p.put(key,rows)
        if rows is not None:
            raw[cid]=rows
    # カテゴリーごとの監査を先行し、事前カテゴリー順で重複チェックを固定する。
    audited={}
    for cid,cat,n in categories:
        if cid not in raw: continue
        rows=raw[cid];key="xaudit-"+cid
        a=p.get(key)
        if a is None:
            txt=p.result(key,audit_prompt(rows))
            if txt is not None:
                try: a=audits(txt,rows)
                except (ValueError,TypeError,KeyError) as exc:
                    if isinstance(p,Phase1): p.quarantine(key,txt,exc,kind="concept_audit")
                    raise
                p.put(key,a)
        if a is not None: audited[cid]=a
    x_fixed=[];used=set();all_fixed=True
    for cid,cat,n in categories:
        key="xfixed-"+cid
        fixed=p.get(key)
        if fixed is None:
            if cid not in audited:
                all_fixed=False;break
            fixed=[]
            for row in raw[cid]:
                r=with_audit(row,audited[cid][row["id"]])
                names={norm(t) for t in [r["name"],*r["aliases"]]}
                if names&used: r["excluded_reasons"].append("duplicate_X_name_or_alias")
                used.update(names)
                fixed.append(r)
            p.put(key,fixed)
        for r in fixed:
            used.update(norm(t) for t in [r["name"],*r["aliases"]])
        x_fixed.extend(fixed)
    if all_fixed and not p.exists("x-fixed"):
        p.put("x-fixed",x_fixed,extra={"x_candidates.csv":csv_bytes(x_fixed)})
    ranked=[]
    initial=config("experiment").get("initial_x_per_category")
    eligible_x=[x for x in x_fixed if initial is None or x["generation_rank"]<=initial]
    if all_fixed:
        for x in eligible_x:
            xid=x["id"];key="rank-"+xid
            done=p.get(key)
            if done is not None:
                ranked.append(done);continue
            rawkey="yraw-"+xid;ys=p.get(rawkey)
            if ys is None:
                txt=p.result("ygen-"+xid,candidate_prompt(x["category"],20,x),max_output=9000)
                if txt is None: continue
                try: ys=candidates(txt,20,xid+"-y",x["category"])
                except (ValueError,TypeError,KeyError) as exc:
                    if isinstance(p,Phase1): p.quarantine("ygen-"+xid,txt,exc,kind="concept_generation")
                    raise
                p.put(rawkey,ys)
            ak="yaudit-"+xid
            aa=p.get(ak)
            if aa is None:
                txt=p.result(ak,audit_prompt(ys,x))
                if txt is None: continue
                history={}
                processed=txt
                try:
                    if isinstance(p,Phase1) and getattr(p,"recovery_registry",None) is not None:
                        try: aa=audits(txt,ys)
                        except (ValueError,TypeError,KeyError):
                            processed,history=recover_for_phase(p,ak,txt,"concept_audit",[r["id"] for r in ys])
                            aa=audits(processed,ys)
                    else: aa=audits(txt,ys,x_id=xid,history=history)
                except (ValueError,TypeError,KeyError) as exc:
                    if isinstance(p,Phase1): p.quarantine(ak,txt,exc,kind="concept_audit")
                    raise
                evidence={"audit_processing.json":json_bytes(history),"audit_response.txt":txt.encode("utf-8")}
                if processed!=txt: evidence["audit_processed_response.txt"]=processed.encode("utf-8")
                p.put(ak,aa,extra=evidence)
            ys=[with_audit(y,aa[y["id"]]) for y in ys]
            result={"x":x,"y_candidates":rank_pairs(x,ys,embedding,tokenizer),"models":config("models")}
            p.put(key,result,units=1,extra={"pairs.csv":csv_bytes(result["y_candidates"])})
            ranked.append(result)
    count=sum(min(n,initial) if initial is not None else n for _,_,n in categories)
    # 保存済みチャンクと同時に公開する実績。探索・正式採択とは別。
    counts={"x_generated":sum(len(v) for v in raw.values()),"x_ranked":len(ranked),
            "y_ranked":sum(len(r["y_candidates"]) for r in ranked),
            "y_eligible":sum(y["eligible"] for r in ranked for y in r["y_candidates"]),
            "formal_adopted":0,"per_category":{cat:{"x_generated":len(raw.get(cid,[])),
                "x_ranked":sum(r["x"]["category"]==cat for r in ranked),
                "y_ranked":sum(len(r["y_candidates"]) for r in ranked if r["x"]["category"]==cat)}
                for cid,cat,n in categories}}
    progress={"status":"completed" if all_fixed and len(ranked)==count else "running","target":count,
              "counts":counts,"resume_from":"all ranked" if all_fixed and len(ranked)==count else "candidate generation/audit/ranking",
              "errors":p.blocked,"message":"候補順位のみ。Probe/Cue探索・正式採択は未実施"}
    if ranked:
        from .dashboard import _svg_chart
        snapshot_id="concept-summary-"+sha256(json_bytes([r["x"]["id"] for r in ranked]))[:20]
        if not p.exists(snapshot_id):
            ds=[y["dxy"] for r in ranked for y in r["y_candidates"] if y["eligible"]]
            bins=[sum(i/10<=v<(i+1)/10 or (i==19 and v==2) for v in ds) for i in range(20)]
            rows=[(f"{i/10:.1f}–{(i+1)/10:.1f}",n,len(ds),"#5584b3") for i,n in enumerate(bins)]
            cat_rows=[(cat,counts["per_category"][cat]["x_ranked"],n,"#4c998b") for _,cat,n in categories]
            p.put(snapshot_id,{"counts":counts,"eligible_distances":len(ds),"histogram":bins},
                  extra={"category_candidates.svg":_svg_chart("カテゴリー別・順位計算済みX",cat_rows),
                         "distance_distribution.svg":_svg_chart("適格YのdXY分布",rows)})
    p.flush(progress)
    return {"progress":progress,"api":p.dispatch(),"ranked":ranked}
