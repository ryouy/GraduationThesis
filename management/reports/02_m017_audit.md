# M017 全保存応答の一括検証

固定参照 `90f010109e23a59f4f2499940dd56fc76a612223`。以下は読み取り専用検証の実行ロジック（GitHubの担当報告CSVへの書き込みのみ）。

```javascript

async function runAudit(tools,lo,hi) {
 const repo="ryouy/GraduationThesis",ref="90f010109e23a59f4f2499940dd56fc76a612223",branch="agent/02-m017-response-audit";
 const root="main_experiment/runs/v0100-bg-integration-001/";
 const get=async path=>(await tools.mcp__GitHub__fetch_file({repository_full_name:repo,path,ref})).result.content;
 function sha(s) {
   const e=encodeURIComponent(s),b=[];
   for(let i=0;i<e.length;i++) {if(e[i]==="%"){b.push(parseInt(e.slice(i+1,i+3),16));i+=2}else b.push(e.charCodeAt(i))}
   const bit=b.length*8;b.push(128);while(b.length%64!==56)b.push(0);
   for(let i=7;i>=0;i--)b.push(Math.floor(bit/Math.pow(256,i))%256);
   const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
   const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],r=(x,n)=>(x>>>n)|(x<<(32-n));
   for(let off=0;off<b.length;off+=64){const w=[];for(let i=0;i<16;i++)w.push((b[off+i*4]<<24)|(b[off+i*4+1]<<16)|(b[off+i*4+2]<<8)|b[off+i*4+3]);for(let i=16;i<64;i++){let x=w[i-15],y=w[i-2];w[i]=((r(x,7)^r(x,18)^(x>>>3))+w[i-16]+(r(y,17)^r(y,19)^(y>>>10))+w[i-7])|0}
   let [a,c,d,e,f,g,h,k]=H;for(let i=0;i<64;i++){let t1=(k+(r(f,6)^r(f,11)^r(f,25))+((f&g)^((~f)&h))+K[i]+w[i])|0;let t2=((r(a,2)^r(a,13)^r(a,22))+((a&c)^(a&d)^(c&d)))|0;k=h;h=g;g=f;f=(e+t1)|0;e=d;d=c;c=a;a=(t1+t2)|0} [a,c,d,e,f,g,h,k].forEach((v,i)=>H[i]=(H[i]+v)|0)}
   return H.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
 }
 if(sha("abc")!=="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")throw Error("SHA256 self-test failed");
 function strictJSON(s) {
   const value=JSON.parse(s);
   const ts=s.match(/"(?:\\[\s\S]|[^"\\])*"|[{}\[\]:,]|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?|true|false|null/g)||[];
   let i=0;const dup=[];
   function walk(path){let t=ts[i++];if(t==="{"){const keys=new Set();if(ts[i]==="}"){i++;return}while(true){let k=JSON.parse(ts[i++]);if(keys.has(k))dup.push(path+"."+k);keys.add(k);if(ts[i++]!==":")throw Error("scanner colon");walk(path+"."+k);let c=ts[i++];if(c==="}")break;if(c!==",")throw Error("scanner comma")}}else if(t==="["){let n=0;if(ts[i]==="]"){i++;return}while(true){walk(path+"["+n+++"]");let c=ts[i++];if(c==="]")break;if(c!==",")throw Error("scanner array")}}}
   walk("$");if(i!==ts.length)throw Error("scanner trailing");if(dup.length)throw Error("duplicate_json_keys:"+dup.join(";"));return value;
 }
 let dupSelf=false;try{strictJSON('{"a":1,"\\u0061":2}')}catch(e){dupSelf=String(e).includes("duplicate_json_keys")};if(!dupSelf)throw Error("duplicate-key self-test failed");
 const man=strictJSON(await get(root+"manifest.json"));
 const jobs=Object.entries(man.api_jobs).sort((a,b)=>a[1].request_ids[0].localeCompare(b[1].request_ids[0]));
 const isObj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 const str=x=>typeof x==="string",nonempty=x=>str(x)&&x.trim().length>0;
 const norm=x=>x.normalize("NFKC").toLowerCase().match(/[a-z0-9]+/g)?.join(" ")||"";
 const eqkeys=(x,keys)=>isObj(x)&&Object.keys(x).sort().join("|")===keys.slice().sort().join("|");
 const enumQ=["pass","fail","uncertain"],enumD=["distinct","duplicate","uncertain"];
 const suffix="</|fim_suffix|>",m15id="pt-explore-c01-02-10-r0-dup-0015",m15hash="eb5ca2bd4863fec7d064efb7a5c518f40fbf1000c8741c753498d1067c887bbb",m17id="pt-explore-c01-02-10-r0-dup-0021",m17hash="ccee194dd36497dd2b4928b5a4a6f26a77328213db7a5a432f2b391de96f3661";
 function kindOf(id){return /^[xy]gen-/.test(id)?"concept_generation":/^[xy]audit-/.test(id)?"concept_audit":id.endsWith("-gen")?"probe_generation":id.endsWith("-audit")?"probe_quality":/-dup-\d+$/.test(id)?"duplicate_audit":"unknown"}
 function keyOf(id,k){if(k==="concept_generation")return id.replace(/^([xy])gen-/,"$1raw-");if(k==="concept_audit")return id;if(k==="probe_generation")return id.replace(/-gen$/,"-generated");if(k==="probe_quality")return id.replace(/-audit$/,"-quality");return id+"-quality"}
 const rows=[];
 async function one([jid,j]){
   const id=j.request_ids[0],kind=kindOf(id),key=keyOf(id,kind),saved=man.chunks[key],issues=[],format=[],notes=[];
   let digest="",expected=[],n=null,actual=null,approved="",recovery="",state=saved?"processed":"unprocessed",api=j.provider_terminal_status||"",rawsha="",normsha="",inputsha="",markers=[],verdicts={};
   try {
     if(j.request_ids.length!==1)issues.push("unexpected_request_count");
     const c=man.chunks["api-"+jid+"-"+String(j.event).padStart(4,"0")];
     const ar=c.artifacts.filter(x=>/\/output-\d+\.jsonl\.part$/.test(x.path)),nr=c.artifacts.filter(x=>/\/normalized-\d+\.jsonl\.part$/.test(x.path));
     if(ar.length!==1||nr.length!==1)throw Error("unsupported_artifact_parts");
     const [it,ot,nt]=await Promise.all([get(j.input_path),get(ar[0].path),get(nr[0].path)]);
     inputsha=sha(it);rawsha=sha(ot);normsha=sha(nt);
     if(inputsha!==j.input_sha256)issues.push("input_hash_mismatch");
     if(rawsha!==ar[0].sha256)issues.push("raw_file_hash_mismatch");
     if(normsha!==nr[0].sha256)issues.push("normalized_file_hash_mismatch");
     const req=strictJSON(it),raw=strictJSON(ot),normal=strictJSON(nt),body=raw.response?.body;
     if(!body)throw Error("raw_response_body_missing");
     if(req.custom_id!==id||raw.custom_id!==id||normal.custom_id!==id||body.id!==j.response_id||normal.response_id!==j.response_id)issues.push("request_response_id_mismatch");
     if(raw.error!==null||raw.response.status_code!==200||body.status!=="completed"||body.incomplete_details!==null||body.error!==null||normal.status!=="success"||j.status!=="collected"||j.provider_terminal_status!=="completed")issues.push("api_terminal_anomaly");
     if(body.model!==normal.model||body.model!==j.model||req.body.model!==j.model)issues.push("model_mismatch");
     const content=body.output.flatMap(x=>x.type==="message"?x.content:[]);
     if(content.some(x=>x.type==="refusal"))issues.push("refusal");
     const rawText=content.filter(x=>x.type==="output_text").map(x=>x.text).join("");
     if(!str(normal.text))throw Error("normalized_text_missing");
     digest=sha(normal.text);
     if(rawText!==normal.text)issues.push("raw_normalized_text_mismatch");
     if(body.usage?.input_tokens!==normal.usage?.input_tokens||body.usage?.output_tokens!==normal.usage?.output_tokens||body.usage?.input_tokens!==j.input_tokens||body.usage?.output_tokens!==j.output_tokens)issues.push("usage_mismatch");
     const prompt=req.body.input;
     if(kind==="concept_generation"||kind==="probe_generation"){
       n=Number(prompt.match(/^(?:Return|Create) exactly (\d+)/)?.[1]);if(!Number.isInteger(n)||n<1)throw Error("expected_count_unavailable");
     } else {
       let arr;
       if(kind==="concept_audit")arr=strictJSON(prompt.slice(prompt.indexOf("Candidates=")+11));
       else if(kind==="probe_quality")arr=strictJSON(prompt.slice(prompt.lastIndexOf("\n[\n")+1));
       else if(kind==="duplicate_audit")arr=strictJSON(prompt.slice(prompt.indexOf("No extra prose. ")+16));
       else throw Error("unknown_request_type");
       expected=arr.map(x=>x.id);n=expected.length;
       if(new Set(expected).size!==n||expected.some(x=>!str(x)))issues.push("request_expected_id_invalid");
     }
     let s=normal.text.trim();
     if(s.startsWith("\x60\x60\x60json\n")&&s.endsWith("\x60\x60\x60")){notes.push("allowed_json_fence");s=s.slice(8,-3).trim()}
     markers=[...normal.text.matchAll(/<\/?\|[^<>\r\n]{1,80}\|>/g)].map(m=>m[0]);
     if(markers.length)format.push("special_marker");
     if(id===m15id&&digest===m15hash&&normal.text.endsWith(suffix)&&normal.text.split(suffix).length===2){
       approved="M015";s=normal.text.slice(0,-suffix.length);format.push("trailing_special_suffix");
     }
     let obj;
     try{obj=strictJSON(s)}catch(e){format.push(String(e).includes("duplicate_json_keys")?"duplicate_json_keys":"json_syntax");notes.push(String(e).slice(0,300))}
     if(obj!==undefined){
       const fld=kind==="concept_generation"?"candidates":kind==="probe_generation"?"sentences":kind==="duplicate_audit"?"decisions":"audits";
       if(id===m17id&&digest===m17hash&&isObj(obj)&&!Object.hasOwn(obj,"decisions")&&Object.values(obj).every(v=>eqkeys(v,["verdict","reason"]))){
          approved="M017";format.push("id_keyed_object");obj={decisions:Object.entries(obj).map(([id,v])=>({id,...v}))};
       }
       if(!eqkeys(obj,[fld]))format.push("top_level_structure_or_extra_fields");
       const arr=isObj(obj)?obj[fld]:null;
       if(!Array.isArray(arr))format.push("required_array_missing");
       else {
         actual=arr.length;
         if(kind==="concept_generation"){
           if(arr.length!==n)format.push("count_mismatch");
           const fields=["name","definition","aliases","pos","ambiguity","concreteness","familiarity","clarity"];
           for(const x of arr){if(!eqkeys(x,fields)||fields.filter(k=>k!=="aliases").some(k=>!nonempty(x[k]))||!Array.isArray(x.aliases)||x.aliases.some(a=>!str(a)||!norm(a))||!norm(x.name)){format.push("candidate_fields_invalid");break}}
         } else if(kind==="probe_generation"){
           if(arr.length!==n)format.push("count_mismatch");
           if(arr.some(x=>!nonempty(x)))format.push("sentence_type_or_empty");
         } else {
           if(arr.some(x=>!isObj(x)||!str(x.id)))format.push("id_type_invalid");
           else{
             let valid=arr;const ids=arr.map(x=>x.id);const missing=expected.filter(x=>!ids.includes(x)),extra=ids.filter(x=>!expected.includes(x)),duplicates=ids.filter((x,i)=>ids.indexOf(x)!==i);
             if(missing.length||extra.length||duplicates.length||ids.length!==n){
               format.push("id_mismatch");notes.push("missing="+missing.join(";")+" extra="+extra.join(";")+" duplicate="+duplicates.join(";"));
               if(id.startsWith("yaudit-")&&missing.length===0&&duplicates.length===0&&extra.length===1&&extra[0]===id.slice(7)&&ids.length===n+1){approved="M013";valid=arr.filter(x=>x.id!==id.slice(7))}
             }
             for(const x of valid){
               let ok;
               if(kind==="concept_audit")ok=eqkeys(x,["id","verdict","reason","missing_aliases"])&&enumQ.includes(x.verdict)&&str(x.reason)&&Array.isArray(x.missing_aliases)&&x.missing_aliases.every(a=>str(a)&&!!norm(a));
               else if(kind==="probe_quality")ok=eqkeys(x,["id","naturalness","facts","form","style","discriminative","exposure","reason"])&&Number.isInteger(x.naturalness)&&x.naturalness>=1&&x.naturalness<=5&&["facts","form","style","discriminative","exposure"].every(k=>enumQ.includes(x[k]))&&str(x.reason);
               else ok=eqkeys(x,["id","verdict","reason"])&&enumD.includes(x.verdict)&&str(x.reason);
               if(!ok)format.push("audit_fields_invalid:"+x.id);
               const v=kind==="probe_quality"?(x.naturalness<4||["facts","form","style","discriminative","exposure"].some(k=>x[k]==="fail")?"fail":["facts","form","style","discriminative","exposure"].some(k=>x[k]==="uncertain")?"uncertain":"pass"):x.verdict;
               verdicts[v]=(verdicts[v]||0)+1;
             }
           }
         }
       }
     }
     if(approved==="M013"){
       const h=JSON.parse(await get(saved.artifacts.find(x=>x.path.endsWith("/audit_processing.json")).path));
       if(h.rule_version!=="M013-v1"||h.raw_response_sha256!==digest||JSON.stringify(h.excluded_ids)!==JSON.stringify([id.slice(7)]))issues.push("M013_history_mismatch");
     }
     if(approved==="M015"&&saved){
       const h=JSON.parse(await get(saved.artifacts.find(x=>x.path.endsWith("/audit_processing.json")).path));
       if(h.rule_version!=="M015-v1"||h.raw_response_sha256!==digest)issues.push("M015_history_mismatch");
     }
     const allowed=approved==="M013"?["id_mismatch"]:approved==="M015"?["special_marker","trailing_special_suffix"]:approved==="M017"?["id_keyed_object"]:[];
     recovery=issues.length?"manual_investigation":format.length?(approved&&format.every(x=>allowed.includes(x))?"verified_"+approved:"unapproved_review"):"not_required";
   }catch(e){issues.push("verification_error:"+String(e).slice(0,300));recovery="unverified"}
   return {request_id:id,job_id:jid,response_id:j.response_id,kind,processed:state,checkpoint:key,provider_status:api,expected_count:n,actual_count:actual,raw_response_sha256:digest,input_file_sha256:inputsha,raw_file_sha256:rawsha,normalized_file_sha256:normsha,classification:issues.length?"verification_error":format.length?"format_anomaly":"normal",format_issues:[...new Set(format)].join(";"),integrity_issues:issues.join(";"),approved_rule:approved,recovery,markers:markers.join(";"),verdict_counts:JSON.stringify(verdicts),notes:notes.join(" | ")};
 }
 for(let start=lo;start<Math.min(hi,jobs.length);start+=8){
   const batch=await Promise.all(jobs.slice(start,Math.min(start+8,hi)).map(one));rows.push(...batch);
 }
 const cols=Object.keys(rows[0]);const esc=x=>'"'+String(x??"").replace(/"/g,'""')+'"';
 const lines=rows.map(o=>cols.map(k=>esc(o[k])).join(",")).join("\n")+"\n";
 const path="management/reports/02_m017_audit.csv";
 let res;
 if(lo===0){res=await tools.mcp__GitHub__create_file({repository_full_name:repo,path,branch,content:cols.join(",")+"\n"+lines,message:"02 M017: readonly response audit rows 1-"+hi})}
 else {const prev=(await tools.mcp__GitHub__fetch_file({repository_full_name:repo,path,ref:branch})).result; if(prev.content.trimEnd().split("\n").length!==lo+1)throw Error("CSV continuation mismatch");res=await tools.mcp__GitHub__update_file({repository_full_name:repo,path,branch,sha:prev.sha,content:prev.content+lines,message:"02 M017: readonly response audit rows "+(lo+1)+"-"+hi})}
 return {range:[lo,hi],total:jobs.length,commit:res.result.commit_sha,summary:rows.reduce((a,x)=>(a[x.classification]=(a[x.classification]||0)+1,a),{}),exceptions:rows.filter(x=>x.classification!=="normal").map(x=>({id:x.request_id,format:x.format_issues,integrity:x.integrity_issues,rule:x.approved_rule,processed:x.processed,sha:x.raw_response_sha256,notes:x.notes}))};
}

```

## 検証結果

- 固定スナップショット: `90f010109e23a59f4f2499940dd56fc76a612223`、実行固定SHA `bfc1845ae58d6ffefdf29411f8c99af4ab89764c`。
- 全123件取得、通常形式119件、形式異常4件、取得・整合性エラー0件。保存済み確定チャンク105件、未確定18件（すべて意味重複監査、うち通常形式16件、M015/M017各1件）。API終了状態は123件 completed。研究上の合否とは区別する。
- M013は2件（yaudit-c01-01/02）。いずれも既存の処理履歴で原応答ハッシュ・X除外ID・規則版を照合した。c01-01は初回集計で未承認と仮分類したが履歴を独立確認しCSVを訂正。追加復旧ルール不要。M015は1件（dup-0015）、M017は1件（dup-0021）。両方の確定チャンクは当該snapshotでは未保存。
- 詳細CSV: [02_m017_audit.csv](02_m017_audit.csv)。原応答、要求、正規化応答の保存ファイルSHA-256、response ID、usage、原文一致を全件照合した。JSON重複キーは構文走査で確認。特殊文字列は `<|...|>` と `</|...|>` 型を検出対象とした。検証はGitHub同期済みの固定snapshotのみ。ローカル未同期内容は対象外。
- 検証コードは記録用であり、共通基盤・既存runに変更なし。CSVは初回検証とc01-01の独立履歴確認を合わせた結果。
