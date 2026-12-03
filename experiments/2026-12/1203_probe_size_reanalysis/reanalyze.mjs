function analyze(desc,pred) {
  // The final three columns of the original descriptions CSV are style, style_index, text_id.
  const styles=new Map();
  for(const line of desc.trim().split(/\r?\n/).slice(1)){
    const m=line.match(/,(structure|action|situation|function),\d+,(T\d+)$/);
    if(!m||styles.has(m[2]))throw Error("invalid description row");
    styles.set(m[2],m[1]);
  }
  if(styles.size!==960)throw Error("expected 960 distinct descriptions");
  const fits=new Map();
  for(const line of pred.trim().split(/\r?\n/).slice(1)){
    const [pair,n,seed,id,label,score]=line.split(",");
    if(!styles.has(id)||!["0","1"].includes(label)||!Number.isFinite(+score))throw Error("invalid prediction");
    if(!["32","64"].includes(n))continue;
    const key=[pair,n,seed].join("/");
    if(!fits.has(key))fits.set(key,[]);
    fits.get(key).push({id,label:+label,score:+score,style:styles.get(id)});
  }
  const styleNames=["structure","action","situation","function"];
  const seeds=[42,101,211,307,503];
  function rng(seed){let state=seed>>>0;return ()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296}}
  function pick(a,n,r){const b=a.slice();for(let i=0;i<n;i++){const j=i+Math.floor(r()*(b.length-i));[b[i],b[j]]=[b[j],b[i]]}return b.slice(0,n)}
  function auc(rows){const a=rows.filter(x=>x.label===1),b=rows.filter(x=>x.label===0);let win=0;for(const x of a)for(const y of b)win+=x.score>y.score?1:x.score===y.score?.5:0;return win/(a.length*b.length)}
  function perm(rows,seed){
    const r=rng(seed), sorted=rows.slice().sort((a,b)=>a.score-b.score), ranks=new Map();
    for(let i=0;i<sorted.length;){let j=i+1;while(j<sorted.length&&sorted[j].score===sorted[i].score)j++;for(let k=i;k<j;k++)ranks.set(sorted[k].id,(i+1+j)/2);i=j}
    const groups=styleNames.map(s=>rows.filter(x=>x.style===s).map(x=>ranks.get(x.id)));
    const k=rows.filter(x=>x.label===1).length;
    const actual=rows.filter(x=>x.label===1).reduce((a,x)=>a+ranks.get(x.id),0);
    let exceed=0;for(let i=0;i<9999;i++){let sum=0;for(const g of groups){for(const v of pick(g,g.length/2,r))sum+=v}if(sum>=actual-1e-12)exceed++}
    return (exceed+1)/10000;
  }
  const pairIds=[...new Set([...fits.keys()].map(k=>k.split("/")[0]))].sort();
  if(pairIds.length!==5||fits.size!==30)throw Error("unexpected fit count");
  const report=[], details=[];
  const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
  for(const [pi,pair] of pairIds.entries()){
    const base=fits.get(pair+"/64/42");
    for(const rows of [base,...seeds.map(s=>fits.get(pair+"/32/"+s))]){
      if(rows.length!==64||new Set(rows.map(x=>x.id)).size!==64)throw Error("evaluation ID mismatch");
      for(const style of styleNames)for(const label of [0,1])if(rows.filter(x=>x.style===style&&x.label===label).length!==8)throw Error("unbalanced styles");
      if(rows.map(x=>x.id).sort().join()!==base.map(x=>x.id).sort().join())throw Error("different evaluation IDs");
    }
    const baseAuc=auc(base),baseP=perm(base,42000+pi);
    const basePass=baseAuc>=.8&&baseP<=.05;
    const subsets=Array.from({length:100},(_,i)=>{
      const r=rng(100000+1000*pi+i),ids=[];
      for(const style of styleNames)for(const label of [0,1])ids.push(...pick(base.filter(x=>x.style===style&&x.label===label).map(x=>x.id).sort(),4,r));
      return new Set(ids);
    });
    const halfAucs=[],fullAucs=[],baseHalfAucs=[],fixedPasses=[],baseHalfPasses=[];
    for(const seed of seeds){
      const rows=fits.get(pair+"/32/"+seed);const full=auc(rows);fullAucs.push(full);
      const fixed=rows.filter(x=>subsets[0].has(x.id)),fixedAuc=auc(fixed),fixedP=perm(fixed,52000+pi);
      fixedPasses.push(fixedAuc>=.8&&fixedP<=.05);
      for(const [i,ids] of subsets.entries()){
        const a=auc(rows.filter(x=>ids.has(x.id))),b=auc(base.filter(x=>ids.has(x.id)));
        halfAucs.push(a);baseHalfAucs.push(b);
        details.push({pair,train_seed:seed,eval_subset:i,auc_32train_16eval:a,auc_64train_16eval:b,auc_32train_32eval:full,auc_64train_32eval:baseAuc});
      }
      if(seed===42){const bh=base.filter(x=>subsets[0].has(x.id)),p=perm(bh,52000+pi);baseHalfPasses.push(auc(bh)>=.8&&p<=.05)}
    }
    report.push({pair,baseline_auc:baseAuc,baseline_p:baseP,baseline_pass:basePass,
      mean_auc_32train_32eval:mean(fullAucs),mean_auc_32train_16eval:mean(halfAucs),
      mean_auc_64train_16eval:mean(baseHalfAucs),mean_abs_auc_error_due_to_eval:mean(details.filter(x=>x.pair===pair).map(x=>Math.abs(x.auc_32train_16eval-x.auc_32train_32eval))),
      auc_gate_rate_32train_16eval:mean(halfAucs.map(x=>+(x>=.8))),
      auc_gate_agreement_with_baseline:mean(halfAucs.map(x=>+((x>=.8)===(baseAuc>=.8)))),
      fixed_subset_combined_gate_rate:mean(fixedPasses.map(Number)),baseline_half_fixed_pass:baseHalfPasses[0]});
  }
  return {source_commit:"29eaf0366dcd64c52b89d09611b6af7e12e7307f",n_pairs:5,n_train_seeds:5,n_eval_subsets:100,permutation_reps:9999,report,details};
}

import fs from "node:fs";
import crypto from "node:crypto";
const root=process.argv[2] || "experiments/2026-11/1126_probe_learning_curve/results/20261126_probe_learning_curve_v1/";
const out=process.argv[3] || ".";
const m=JSON.parse(fs.readFileSync(root+"/manifest.json","utf8"));
const read=name=>{const b=fs.readFileSync(root+"/"+name);if(crypto.createHash("sha256").update(b).digest("hex")!==m.files[name])throw Error("source SHA mismatch");return b.toString("utf8")};
const result=analyze(read("descriptions.csv"),read("l24_eval_predictions.csv"));
fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(out+"/result.json",JSON.stringify(result,null,2)+"\n");
console.log(JSON.stringify(result.report,null,2));
