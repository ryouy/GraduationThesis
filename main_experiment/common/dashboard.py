"""manifestからGitHub README内の進捗欄を生成する。追加のWeb APIは不要。"""
import json
import math
import re
from pathlib import Path
from html import escape
from urllib.parse import quote, urlsplit
from .validation import config, json_bytes, safe_id

START = "<!-- main-experiment-progress:start -->"
END = "<!-- main-experiment-progress:end -->"
REGISTRY = "main_experiment/runs/progress_index.json"
LABELS = {"not_started":"未開始","running":"実行中","audit_wait":"監査待ち","completed":"完了",
          "error":"エラー","paused":"停止・再開待ち","rejected":"不合格"}

def summarize(m):
    safe_id(m["run_id"])
    totals={}
    sizes=0
    for chunk in m["chunks"].values():
        step=chunk["step_id"]
        totals[step]=totals.get(step,0)+chunk["units"]
        sizes+=sum(a["bytes"] for a in chunk["artifacts"])
    steps={}
    for phase in config("phases")["phases"]:
        for s in phase["steps"]:
            state=m.get("steps",{}).get(s["id"],{})
            steps[s["id"]]={**{k:state[k] for k in ("status","target","message","counts","links","resume_from","missing","errors") if k in state},
                            "saved":totals.get(s["id"],0)}
    metrics={k:v for k,v in m.get("metrics",{}).items() if k in {"github_api","api_tokens","api_usd","gpu_seconds","adopted_concepts","formal_confirmed","probe_passed","cue_complete","audited","api_usage_by_mode","api_reserved_usd","api_budget_usd"}}
    metrics["saved_bytes"]=sizes
    jobs=[{k:j.get(k) for k in ("job_id","step_id","mode","status","batch_id","response_id","provider_counts","updated_at","estimated_usd","reserved_usd","standard_intent_epoch","standard_reserved_tokens")} | {"requests":len(j["request_ids"]),"success":len(j.get("successful_ids",[])),"failed":len(j.get("retryable_ids",[])),"unknown":len(j.get("unknown_ids",[]))} for j in m.get("api_jobs",{}).values()]
    return {"run_id":m["run_id"],"mode":m["mode"],"updated_at":m.get("updated_at"),"steps":steps,
            "categories":m.get("categories",{}),"metrics":metrics,"api_jobs":jobs,
            "manifest_path":"main_experiment/runs/"+m["run_id"]+"/manifest.json"}

def make_dashboard(root):
    root=Path(root)
    runs=[]
    for path in sorted((root/"runs").glob("*/manifest.json")):
        m=json.loads(path.read_text(encoding="utf-8"))
        if m.get("schema")!=1 or m.get("run_id")!=path.parent.name:
            raise ValueError("不正manifest: "+str(path))
        runs.append(summarize(m))
    return {"schema":1,"protocol":"0.99","phases":config("phases")["phases"],"runs":runs,
            "target_concepts":100,"categories":config("experiment")["categories"]}

def write_dashboard(root,destination):
    Path(destination).write_bytes(json_bytes(make_dashboard(root)))

def text(value):
    """表の列・HTML・Markdownリンクを壊さない表示文字列。"""
    if value is None:
        return "—"
    if isinstance(value,(dict,list)):
        value=json.dumps(value,ensure_ascii=False,sort_keys=True)
    return escape(str(value).replace("\n"," ").replace("\r"," "),quote=False).replace("|","&#124;").replace("[","&#91;").replace("]","&#93;").replace("*","&#42;").replace("_","&#95;").replace("\u0060","&#96;").replace("\\","&#92;")

def num(value):
    return f"{value:,}" if isinstance(value,(int,float)) and not isinstance(value,bool) else "未確定"

def state(run,s):
    return run.get("steps",{}).get(s["id"],{}) if run else {}

def done(run,steps):
    return sum(state(run,s).get("status")=="completed" for s in steps)

def phase_status(run,steps):
    statuses=[state(run,s).get("status","not_started") for s in steps]
    if all(x=="completed" for x in statuses):
        return "完了"
    for x in ("error","paused","audit_wait","running","rejected"):
        if x in statuses:
            return LABELS[x]
    return "進行中" if "completed" in statuses else "未開始"


PHASE_SHORT = ("候補・説明文", "Probe・Cue準備", "本実験", "評価・分析")
PHASE_COLORS = ("#5584b3", "#4c998b", "#b68a50", "#8a76aa")
CHART_DIR = "main_experiment/runs"

def _svg_chart(title, rows):
    """静的な横棒グラフ。実績のない値は0または未記録、上限は計画値。"""
    height=58+len(rows)*27
    bar_x,bar_width=228,344
    esc=lambda v: escape(str(v),quote=True)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="680" height="{height}" viewBox="0 0 680 {height}" role="img" aria-label="{esc(title)}">',
         f'<title>{esc(title)}</title><rect width="680" height="{height}" rx="10" fill="#f5f7fa"/>',
         '<g font-family="system-ui, sans-serif" fill="#344054">',
         f'<text x="16" y="26" font-size="15" font-weight="600">{esc(title)}</text>']
    for i,(label,n,d,color) in enumerate(rows):
        y=42+i*27
        known=isinstance(n,(int,float)) and not isinstance(n,bool) and math.isfinite(n) and n>=0
        valid_target=isinstance(d,(int,float)) and not isinstance(d,bool) and math.isfinite(d) and d>0
        out += [f'<text x="16" y="{y+11}" font-size="12">{esc(label)}</text>',
                f'<rect x="{bar_x}" y="{y}" width="{bar_width}" height="12" rx="4" fill="#dfe5eb"/>']
        if known and valid_target and n>0:
            width=bar_width*min(1,n/d)
            out.append(f'<rect x="{bar_x}" y="{y}" width="{width:.2f}" height="12" rx="4" fill="{color}"/>')
        shown_n=num(n) if known else "—"
        shown_d=num(d) if valid_target else "—"
        out.append(f'<text x="663" y="{y+11}" font-size="12" text-anchor="end">{esc(shown_n)} / {esc(shown_d)}</text>')
    out.append("</g></svg>")
    return ("".join(out)+"\n").encode("utf-8")

def chart_files(run, base=CHART_DIR):
    phases=config("phases")["phases"]
    phase_rows=[(f"Phase {i+1}　{PHASE_SHORT[i]}",done(run,p["steps"]),len(p["steps"]),PHASE_COLORS[i])
                for i,p in enumerate(phases)]
    cats=run.get("categories",{}) if run else {}
    cat_rows=[(cat,cats.get(cat,{}).get("adopted",None if run else 0),config("experiment").get("target_per_category",10),"#5584b3")
              for cat in config("experiment")["categories"]]
    return {base+"/phase_progress.svg":_svg_chart("フェーズ別・完了工程数",phase_rows),
            base+"/category_progress.svg":_svg_chart("カテゴリー別・正式採択数",cat_rows)}

def latest_production(registry):
    runs=[r for r in registry["runs"].values() if r["mode"]!="test"]
    return max(runs,key=lambda r:(r.get("updated_at") or "",r["run_id"]),default=None)

def safe_link(label,url):
    if not isinstance(url,str) or re.search(r"[\s<>()\\]",url):
        return None
    u=urlsplit(url)
    if u.scheme!="https" or not u.hostname:
        return None
    return "["+text(label)+"]("+url+")"

def render_run(run=None, *, prefix="", test=False, chart_base=CHART_DIR):
    phases=config("phases")["phases"]
    all_steps=[s for p in phases for s in p["steps"]]
    m=run.get("metrics",{}) if run else {}
    adopted=m.get("adopted_concepts",0 if not run else None)
    if run:
        label=("技術テスト" if test else "本実験・準備")
        header=f"**{label}：{text(run['run_id'])}**　｜　**完了工程：{done(run,all_steps)} / {len(all_steps)}**"
        if not test:
            header+=f"　｜　**正式採択X：{num(adopted)} / {config('experiment')['target_concepts']}（目標）**"
        lines=[header,"",f"最終保存：{text(run.get('updated_at'))}　｜　[manifest]({prefix}main_experiment/runs/{quote(run['run_id'])}/manifest.json)",""]
    else:
        lines=["**本実験：未開始**　｜　**完了工程：0 / 20**　｜　**正式採択X：0 / 100（目標）**","",
               "共通基盤・Phase 1 Colab実装済み。実API技術試験・正式候補探索はこれからです。",""]
    lines+=[f"![フェーズ別の完了工程数]({chart_base}/phase_progress.svg)","", "| フェーズ | 完了工程 | 状態 |","|---|---:|---|"]
    for i,p in enumerate(phases,1):
        lines.append(f"| {i}. {p['label']} | {done(run,p['steps'])} / {len(p['steps'])} | {phase_status(run,p['steps'])} |")
    lines.append("")
    for i,p in enumerate(phases,1):
        lines+=["<details>",f"<summary>Phase {i}：{p['label']}（{done(run,p['steps'])} / {len(p['steps'])}）</summary>","",
                "| 工程 | 環境 | 保存済み / 対象数 | 状態 |","|---|---|---:|---|"]
        details=[]
        for s in p["steps"]:
            v=state(run,s)
            target=v.get("target",s["target"])
            suffix="" if "target" in v else "（計画値）" if run and target is not None else ""
            lines.append(f"| {s['id'].split('_')[0]} {s['label']} | {s['environment']} | {num(v.get('saved',0))} / {num(target)} {s['unit']}{suffix} | {LABELS.get(v.get('status','not_started'),'不明')} |")
            fields=[(k,v.get(k)) for k in ("counts","resume_from","missing","errors","message") if v.get(k) is not None]
            links=[safe_link(k,url) for k,url in v.get("links",{}).items()] if isinstance(v.get("links"),dict) else []
            links=[x for x in links if x]
            if fields or links:
                names={"counts":"内訳","resume_from":"再開位置","missing":"欠損","errors":"エラー","message":"メモ"}
                details.append("- **"+text(s["label"])+"**："+ " ／ ".join([names[k]+" "+text(val) for k,val in fields]+links))
        lines+=["",*details,"",f"[工程予定・Colab]({prefix}main_experiment/notebooks/{p['id']}/README.md)","","</details>",""]
    lines+=["<details>","<summary>カテゴリー別・実行資源</summary>",""]
    if not test:
        lines+=[f"![カテゴリー別の正式採択数]({chart_base}/category_progress.svg)",""]
    lines+=["| カテゴリー | 採択 / 目標 | 探索 / 初期候補 | 確認 | 監査 |","|---|---:|---:|---:|---:|"]
    for cat in config("experiment")["categories"]:
        v=run.get("categories",{}).get(cat,{}) if run else {}
        default=None if run else 0
        lines.append(f"| {cat} | {num(v.get('adopted',default))} / {config('experiment').get('target_per_category',10)} | {num(v.get('explored',default))} / {config('experiment').get('initial_x_per_category',20)} | {num(v.get('confirmed',default))} | {num(v.get('audited',default))} |")
    api=m.get("github_api",{})
    values=[("正式確認候補",m.get("formal_confirmed")),("Probe通過",m.get("probe_passed")),
            ("Cue充足ペア",m.get("cue_complete")),("人手監査済み",m.get("audited")),
            ("GitHub API残り枠（保存前の記録）",f"{api['remaining']} / {api.get('limit',500)}" if "remaining" in api else None),
            ("API使用トークン",m.get("api_tokens")),("API費用 USD",m.get("api_usd")),
            ("GPU時間（秒）",m.get("gpu_seconds")),("保存容量（bytes）",m.get("saved_bytes"))]
    lines+=["","| 指標 | 記録値 |","|---|---:|",*[f"| {k} | {text(v)} |" for k,v in values],"",
            "GitHub API上限：500回/60分（通常450回、保存予備50回）。未記録値は実績に含めません。","","</details>",""]
    if not run:
        lines+=["<details>","<summary>OpenAI API・Batch処理状況</summary>","","未送信・未計測。通常APIとBatch APIの使用量・予約費用・処理状態は送信後に記録します。","","</details>",""]
    if run and run.get("api_jobs"):
        usage=m.get("api_usage_by_mode",{})
        jobs=run["api_jobs"]
        lines+=["<details>","<summary>OpenAI API・Batch処理状況（"+str(len(jobs))+"ジョブ）</summary>","",
                "| API方式 | 入力token | 出力token | 費用推定 USD | 予約・未確定 USD |","|---|---:|---:|---:|---:|"]
        for mode in ("standard","batch","background"):
            v=usage.get(mode,{})
            lines.append(f"| {mode} | {num(v.get('input_tokens'))} | {num(v.get('output_tokens'))} | {v.get('estimated_usd',0):.6f} | {v.get('reserved_usd',0):.6f} |")
        batch_jobs=[j for j in jobs if j["mode"] in {"batch","background"}]
        active=sum(j["status"] in {"validating","in_progress","finalizing","cancelling","creating","queued","submitting"} for j in batch_jobs)
        queued=sum(j["status"] in {"prepared","uploaded"} for j in batch_jobs)
        collected=sum(j["status"]=="collected" for j in batch_jobs)
        terminal=sum(j["status"] in {"completed","failed","expired","cancelled","incomplete"} for j in batch_jobs)
        lines+=["",f"**Batch / Background：実行・送信確認中 {active} ／ 待機 {queued} ／ 回収待ち {terminal} ／ 回収済み {collected}**",""]
        lines+=["",f"run予算：{text(m.get('api_budget_usd'))} USD。費用はトークン単価からの推定（未確定分を別表示）。","",
                "| 工程 / job | API方式 | 状態 | 要求数 | 成功 / 失敗 / 不明 | Provider ID |","|---|---|---|---:|---|---|"]
        # READMEの肥大化を防ぐ。全件はmanifestで確認可能。
        for j in sorted(jobs,key=lambda x:x.get("updated_at") or "",reverse=True)[:20]:
            counts=j.get("provider_counts") or {}
            status=text(j["status"])
            if counts:
                status+=" ("+text(counts.get("completed"))+" 完了・"+text(counts.get("failed"))+" 失敗)"
            lines.append(f"| {text(j['step_id'])} / {text(j['job_id'])} | {text(j['mode'])} | {status} | {j['requests']} | {j['success']} / {j['failed']} / {j['unknown']} | {text(j.get('response_id') or j.get('batch_id'))} |")
        lines+=["","直近20ジョブのみ表示。成功はAPI結果の保存を意味し、文章品質合格や実験工程の完了とは別。全件はmanifest参照。","","</details>",""]
    return "\n".join(lines)

def render_root(registry):
    runs=list(registry["runs"].values())
    production=sorted((r for r in runs if r["mode"]!="test"),key=lambda r:(r.get("updated_at") or "",r["run_id"]),reverse=True)
    tests=sorted((r for r in runs if r["mode"]=="test"),key=lambda r:(r.get("updated_at") or "",r["run_id"]),reverse=True)
    lines=[START,"",render_run(production[0] if production else None)]
    if tests:
        t=tests[0]
        lines+=["<details>",f"<summary>技術テスト（最新：{text(t['run_id'])}）</summary>","",render_run(t,test=True,chart_base=CHART_DIR+"/"+t["run_id"]),"</details>",""]
    else:
        lines+=["技術テストrun：未開始。",""]
    if runs:
        lines+=["<details>","<summary>全runの記録</summary>","",
                "| Run | 種別 | 最終保存 |","|---|---|---|"]
        for r in production+tests:
            rid=safe_id(r["run_id"])
            lines.append(f"| [{text(rid)}](main_experiment/runs/{quote(rid)}/progress.md) | {'技術テスト' if r['mode']=='test' else '本実験・準備'} | {text(r.get('updated_at'))} |")
        lines+=["","</details>",""]
    lines+=["保存済みmanifestからチェックポイントと同時に更新します。Web版も同じREADMEを表示します。","",END]
    return "\n".join(lines)

def replace_section(readme,registry):
    if readme.count(START)!=1 or readme.count(END)!=1 or readme.index(START)>=readme.index(END):
        raise RuntimeError("README進捗マーカーが不正。既存READMEを上書きせず停止")
    start=readme.index(START);end=readme.index(END)+len(END)
    return readme[:start]+render_root(registry)+readme[end:]

def progress_files(storage,head,manifest):
    """既存READMEを固定HEADから読み、進捗領域だけ置換。manifestと同一commitで公開。"""
    if manifest.get("run_id","").startswith("v0100-"):
        if config("experiment")["protocol"]!="0.100":
            raise RuntimeError("新版runには新版configが必要")
        run=summarize(manifest)
        path="main_experiment/runs/"+run["run_id"]
        detail="# v0.100 Run: "+text(run["run_id"])+"\n\n"+render_run(run,prefix="../../../",test=False,chart_base=".")
        result={path+"/progress.md":detail.encode("utf-8"),**chart_files(run,path)}
        if run["run_id"]=="v0100-bg-main-001" and run["mode"]=="main":
            raw=storage.read_bytes("README.md",ref=head,reserve=True)
            if raw is None:
                raise RuntimeError("READMEが見つからない")
            readme=raw.decode("utf-8")
            if readme.count(START)!=1 or readme.count(END)!=1 or readme.index(START)>=readme.index(END):
                raise RuntimeError("README進捗マーカーが不正")
            section=START+"\n\n"+render_run(run)+"\n\n"+END
            result["README.md"]=(readme[:readme.index(START)]+section+readme[readme.index(END)+len(END):]).encode("utf-8")
            result.update(chart_files(run))
        return result
    raw=storage.read_bytes("README.md",ref=head,reserve=True)
    if raw is None:
        raise RuntimeError("READMEが見つからない")
    prior=storage.read_bytes(REGISTRY,ref=head,reserve=True,missing_ok=True)
    registry=json.loads(prior) if prior else {"schema":1,"runs":{}}
    if registry.get("schema")!=1 or not isinstance(registry.get("runs"),dict):
        raise RuntimeError("進捗索引の形式が不正")
    run=summarize(manifest)
    registry["runs"][run["run_id"]]=run
    readme=replace_section(raw.decode("utf-8"),registry)
    detail="# Run: "+text(run["run_id"])+"\n\n"+render_run(run,prefix="../../../",test=run["mode"]=="test",chart_base=".")
    return {"README.md":readme.encode("utf-8"),REGISTRY:json_bytes(registry),
            "main_experiment/runs/"+run["run_id"]+"/progress.md":detail.encode("utf-8"),
            **chart_files(latest_production(registry)),
            **chart_files(run,CHART_DIR+"/"+run["run_id"])}
