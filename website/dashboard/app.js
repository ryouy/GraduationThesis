"use strict";
const $=id=>document.getElementById(id);
const labels={not_started:"未開始",running:"実行中",audit_wait:"監査待ち",completed:"完了",error:"エラー",paused:"停止・再開待ち",rejected:"不合格"};
let data=null;
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=String(text);return e}
function add(parent,tag,cls,text){const e=el(tag,cls,text);parent.append(e);return e}
function fmt(n){return typeof n==="number"&&Number.isFinite(n)?n.toLocaleString("ja-JP"):"—"}
function bar(parent,n,d){const b=add(parent,"div","bar"),fill=add(b,"span");fill.style.width=(typeof d==="number"&&d>0?Math.min(100,Math.max(0,n/d*100)):0)+"%"}
function metric(parent,label,value){const c=add(parent,"div","metric");add(c,"span","",label);add(c,"b","",value)}
function link(parent,label,url){const u=new URL(url,location.href);if(u.protocol!=="https:"&&u.origin!==location.origin)return;const a=add(parent,"a","",label);a.href=u.href}
function value(v){if(v==null)return "—";return typeof v==="object"?JSON.stringify(v):String(v)}
function state(run,s){return run?.steps?.[s.id]||{saved:0}}
function render(){
 if(!data)return;
 const run=data.runs.find(x=>x.run_id===$("run").value);
 const m=run?.metrics||{}, filter=$("filter").value;
 $("notice").textContent=run?((run.mode==="test"?"技術テスト":"本実験・準備run")+" / "+run.run_id+" / 最終保存："+(run.updated_at?new Date(run.updated_at).toLocaleString("ja-JP"):"未記録")):"実験runはまだありません。以下は予定工程です。基盤整備済み、本実験は未開始。";
 const summary=$("summary");summary.replaceChildren();
 const all=data.phases.flatMap(p=>p.steps), done=all.filter(s=>state(run,s).status==="completed").length;
 metric(summary,"完了工程",done+" / "+all.length);
 metric(summary,"正式採択X",fmt(m.adopted_concepts)+" / "+data.target_concepts);
 metric(summary,"正式確認候補",fmt(m.formal_confirmed));
 metric(summary,"Probe通過",fmt(m.probe_passed));
 metric(summary,"Cue充足ペア",fmt(m.cue_complete));
 metric(summary,"人手監査済み",fmt(m.audited));
 metric(summary,"GitHub API 残り枠（保存時）",m.github_api?fmt(m.github_api.remaining)+" / "+m.github_api.limit:"—");
 metric(summary,"API使用トークン",fmt(m.api_tokens));
 metric(summary,"API費用 USD",typeof m.api_usd==="number"?m.api_usd.toFixed(2):"—");
 metric(summary,"GPU時間",typeof m.gpu_seconds==="number"?(m.gpu_seconds/3600).toFixed(2)+" h":"—");
 metric(summary,"保存容量",typeof m.saved_bytes==="number"?(m.saved_bytes/1e6).toFixed(2)+" MB":"—");
 const cats=$("categories");cats.replaceChildren();add(cats,"h2","","カテゴリー別進捗");
 const grid=add(cats,"div","category-grid");
 for(const name of data.categories){const c=add(grid,"div","category");add(c,"strong","",name);const v=run?.categories?.[name]||{};add(c,"p","muted","採択 "+fmt(v.adopted)+" / 10　確認 "+fmt(v.confirmed));bar(c,v.adopted||0,10);add(c,"div","muted","探索 "+fmt(v.explored)+" / 20　監査 "+fmt(v.audited))}
 const root=$("phases");root.replaceChildren();add(root,"h2","","フェーズ・工程別詳細");
 for(const [i,p] of data.phases.entries()){
   const section=add(root,"details","phase");section.open=true;const header=add(section,"summary","",("Phase "+(i+1)+"　"+p.label));const finished=p.steps.filter(s=>state(run,s).status==="completed").length;add(header,"small","",finished+"/"+p.steps.length+" 工程完了");bar(section,finished,p.steps.length);
   for(const s of p.steps){
     const v=state(run,s),status=v.status||"not_started";
     if(filter==="pending"&&status==="completed"||filter==="attention"&&!["audit_wait","error","paused","rejected"].includes(status))continue;
     const item=add(section,"details","step");item.open=false;const h=add(item,"summary");const left=add(h,"div");add(left,"div","step-name",s.id+" — "+s.label);const target=Object.hasOwn(v,"target")?v.target:s.target;
     add(left,"div","muted",s.environment+"　保存済み "+fmt(v.saved||0)+" / "+fmt(target)+" "+s.unit+(run&&Object.hasOwn(v,"target")?"":"（計画値）"));bar(left,v.saved||0,target);add(h,"span","status "+status,labels[status]||status);
     const body=add(item,"div","details-grid");for(const [label,val] of [["実行環境",s.environment],["単位",s.unit],["保存済み",v.saved||0],["対象数",target],["再開位置",v.resume_from],["欠損",v.missing],["エラー",v.errors],["内訳",v.counts],["メモ",v.message]]){const d=add(body,"div");add(d,"span","muted",label);add(d,"div","",value(val))}
     const links=add(item,"div","links");link(links,"工程予定・ノートブック","../?file="+encodeURIComponent("main_experiment/notebooks/"+p.id+"/README.md"));
     if(run)link(links,"run manifest","../?file="+encodeURIComponent(run.manifest_path));
     if(v.links&&typeof v.links==="object")for(const [label,url] of Object.entries(v.links)){if(typeof url==="string")try{link(links,label,url)}catch(_){}}
   }
 }
}
async function load(){
 try{const r=await fetch("data.json",{cache:"no-cache"});if(!r.ok)throw Error("HTTP "+r.status);const next=await r.json();if(next.schema!==1||!Array.isArray(next.runs))throw Error("Invalid data");data=next;const select=$("run"),prev=select.value;select.replaceChildren();if(!data.runs.length)add(select,"option","","未開始（計画）").value="";for(const x of data.runs)add(select,"option","",(x.mode==="test"?"[テスト] ":"[本番・準備] ")+x.run_id).value=x.run_id;if(data.runs.some(x=>x.run_id===prev))select.value=prev;else if(data.runs.length)select.value=data.runs.at(-1).run_id;render()}catch(e){$("notice").textContent="進捗データの取得に失敗しました。再読み込みしてください。 "+e.message}}
$("run").addEventListener("change",render);$("filter").addEventListener("change",render);$("refresh").addEventListener("click",load);$("expand").addEventListener("click",()=>{const all=[...document.querySelectorAll("details")],open=all.some(x=>!x.open);all.forEach(x=>x.open=open);$("expand").textContent=open?"すべて折りたたむ":"すべて展開"});load();

