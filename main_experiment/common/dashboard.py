"""保存済みmanifestから静的ダッシュボードデータを生成する。ネットワーク不要。"""
import json
from pathlib import Path
from .validation import config, json_bytes

def make_dashboard(root):
    root=Path(root)
    phases=config("phases")["phases"]
    runs=[]
    for path in sorted((root/"runs").glob("*/manifest.json")):
        m=json.loads(path.read_text(encoding="utf-8"))
        if m.get("schema")!=1 or m.get("run_id")!=path.parent.name:
            raise ValueError("不正manifest: "+str(path))
        totals={}
        sizes=0
        for chunk in m["chunks"].values():
            step=chunk["step_id"]
            totals[step]=totals.get(step,0)+chunk["units"]
            sizes+=sum(a["bytes"] for a in chunk["artifacts"])
        steps={}
        for phase in phases:
            for s in phase["steps"]:
                state=m.get("steps",{}).get(s["id"],{})
                steps[s["id"]]={**{k:state[k] for k in ("status","target","message","counts","links","resume_from","missing","errors") if k in state},
                    "saved":totals.get(s["id"],0)}
        # 予備runと本番runを混ぜない。metricsは呼出し側が明示した公開可能な集計だけ。
        metrics={k:v for k,v in m.get("metrics",{}).items() if k in {"github_api","api_tokens","api_usd","gpu_seconds","adopted_concepts","formal_confirmed","probe_passed","cue_complete","audited"}}
        metrics["saved_bytes"]=sizes
        runs.append({"run_id":m["run_id"],"mode":m["mode"],"updated_at":m.get("updated_at"),"steps":steps,
                     "categories":m.get("categories",{}),"metrics":metrics,
                     "manifest_path":"main_experiment/runs/"+m["run_id"]+"/manifest.json"})
    return {"schema":1,"protocol":"0.99","phases":phases,"runs":runs,"target_concepts":100,
            "categories":config("experiment")["categories"]}

def write_dashboard(root,destination):
    Path(destination).write_bytes(json_bytes(make_dashboard(root)))

