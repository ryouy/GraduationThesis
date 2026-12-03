"""Offline sensitivity analysis using frozen November 26 candidate pools."""
import hashlib,json,itertools,unicodedata,sys
from pathlib import Path
from difflib import SequenceMatcher
import numpy as np,pandas as pd
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.stats import rankdata
ROOT=Path("experiments/2026-11/1126_concept_pair_selection/results/20261126_concept_pair_distance_B_v1")
RAW=Path("experiments/2026-11/1126_cue_selection_luna/results/20261126_cue_selection_luna_v1")
CFG={"styles":["structure","action","situation","function"],"rho_target":.30,"spread_target":.05,"steps_per_seed":1200}
SLOTS=list(itertools.product(range(6),CFG["styles"]))
CONFLICT={}
def norm(s):return " ".join(unicodedata.normalize("NFKC",str(s)).casefold().split())
def read(root,name):
    m=json.loads((root/"manifest.json").read_text())
    raw=(root/name).read_bytes()
    digest=m["files"].get(name)
    if not isinstance(digest,str) or hashlib.sha256(raw).hexdigest()!=digest:raise RuntimeError("source hash mismatch "+name)
    import io
    return pd.read_csv(io.BytesIO(raw))
def prepare(q,centers):
    g=q[q.fixed_band>=0].sort_values('id').reset_index(drop=True)
    slots=[np.flatnonzero((g.fixed_band==b)&(g['style']==s)) for b,s in SLOTS]
    n=len(g);c=np.zeros((n,n),dtype=bool)
    ids={v:i for i,v in enumerate(g.id)}
    for a,b in CONFLICT[q.pair.iloc[0]] if len(q) else []:
        if a in ids and b in ids:c[ids[a],ids[b]]=c[ids[b],ids[a]]=True
    A=[]
    for v in slots:
        row=np.zeros(n);row[v]=1;A.append(row)
    for i,j in zip(*np.where(np.triu(c,1))):
        row=np.zeros(n);row[[i,j]]=1;A.append(row)
    band=g.fixed_band.to_numpy(dtype=int);dx=g.d_x.to_numpy(float);dy=g.d_y.to_numpy(float)
    err=np.zeros(n);rel=band<5;err[rel]=abs(dx[rel]-centers[band[rel]])
    initial=np.full(24,-1,dtype=int)
    if n:
        A=np.array(A);cons=LinearConstraint(A,0,1)
        res=milp(-np.ones(n),integrality=np.ones(n),bounds=Bounds(0,1),constraints=cons,options={'time_limit':60,'mip_rel_gap':0})
        if not res.success:raise RuntimeError('Exact cardinality solver failed: '+str(res.message))
        maximum=int(np.rint(res.x).sum())
        # Min center error without using dY; small ID-order tie break.
        res2=milp(err+1e-9*np.arange(n),integrality=np.ones(n),bounds=Bounds(0,1),constraints=[cons,LinearConstraint(np.ones((1,n)),maximum,maximum)],options={'time_limit':60,'mip_rel_gap':0})
        if not res2.success:raise RuntimeError('Baseline solver failed: '+str(res2.message))
        chosen=set(np.flatnonzero(np.rint(res2.x)))
        for i,pool in enumerate(slots):
            z=chosen.intersection(pool)
            assert len(z)<=1
            if z:initial[i]=next(iter(z))
    else:maximum=0
    assert (initial>=0).sum()==maximum
    return g,slots,c,band,dx,dy,err,initial,maximum
def diagnostics(state,band,dx,dy,err):
    idx=state[state>=0];idx=idx[band[idx]<5]
    counts=np.bincount(band[idx],minlength=5)
    coverage=int(np.count_nonzero(counts))
    rho=np.nan;spread=np.nan
    if len(idx)>=3:
        a=rankdata(dx[idx]);b=rankdata(dy[idx]);a-=a.mean();b-=b.mean()
        den=np.sqrt((a@a)*(b@b))
        if den>0:rho=float(np.clip(a@b/den,-1,1))
    if coverage==5:
        means=np.bincount(band[idx],weights=dy[idx],minlength=5)/counts
        spread=float(means.max()-means.min())
    return rho,spread,float(dy[idx].std(ddof=0)) if len(idx) else np.nan,coverage,float(err[idx].mean()) if len(idx) else np.nan
def quality_score(state,band,dx,dy,err):
    rho,spread,_,coverage,center=diagnostics(state,band,dx,dy,err)
    if coverage<5:return 1000.+100*(5-coverage)
    if not np.isfinite(rho) or not np.isfinite(spread):return 900.
    a=abs(rho)/CFG['rho_target'];b=spread/CFG['spread_target']
    return max(a,b)+.1*(a+b)+1e-5*center
def passed(rho,spread):
    return bool(np.isfinite(rho) and np.isfinite(spread) and abs(rho)<=CFG['rho_target'] and spread<=CFG['spread_target'])
def validate(state,g,pools,c,maximum):
    idx=state[state>=0]
    assert len(idx)==maximum and len(set(idx))==maximum
    assert not c[np.ix_(idx,idx)].any()
    for j,k in enumerate(state):
        if k>=0:assert k in pools[j]
    if len(idx):assert g.iloc[idx].id.is_unique and g.iloc[idx].quality_pass.all() and not g.iloc[idx].y_name_exposed.any()
def optimize(initial,pools,c,band,dx,dy,err,seed):
    rng=np.random.default_rng(seed)
    cur=initial.copy();cur_score=quality_score(cur,band,dx,dy,err)
    best=cur.copy();best_score=cur_score
    rho,spread,*_=diagnostics(cur,band,dx,dy,err)
    best_pass=cur.copy() if passed(rho,spread) else None;best_pass_score=cur_score if best_pass is not None else np.inf
    steps=CFG['steps_per_seed']
    if not (cur>=0).any():return best,best_score,False
    for step in range(steps):
        prop=cur.copy();filled=np.flatnonzero(cur>=0);empty=np.flatnonzero(cur<0)
        if len(empty) and rng.random()<.2:
            source=int(rng.choice(filled));dest=int(rng.choice(empty))
            if not len(pools[dest]):continue
            prop[source]=-1
        else:dest=int(rng.choice(filled))
        if not len(pools[dest]):continue
        candidate=int(rng.choice(pools[dest]))
        if prop[dest]==candidate:continue
        prop[dest]=candidate;idx=prop[prop>=0]
        if c[np.ix_(idx,idx)].any():continue
        val=quality_score(prop,band,dx,dy,err)
        if val<best_score-1e-12:best=prop.copy();best_score=val
        if val<best_pass_score and val<=1.20002:
            rho,spread,*_=diagnostics(prop,band,dx,dy,err)
            if passed(rho,spread):best_pass=prop.copy();best_pass_score=val
        temp=.5*(.002/.5)**(step/max(steps-1,1))
        if val<=cur_score or rng.random()<np.exp(min(0.,(cur_score-val)/temp)):
            cur=prop;cur_score=val
    if best_pass is not None:return best_pass,best_pass_score,True
    return best,best_score,False

def main():
    initial=read(RAW,"cue_candidates_measured.csv")
    pairs=read(ROOT,"candidate_pairs.csv")
    m=read(ROOT,"cue_distances_all_eligible.csv")
    pairs=pairs[pairs.primary_selected & (pairs.distance_xy>=.6)].sort_values(["pair","candidate_id"])
    assert len(pairs)==29
    m=m[m.candidate_id.isin(pairs.candidate_id)]
    assert m.groupby("candidate_id").size().eq(140).all()
    assert initial.groupby("pair").size().eq(140).all()
    results=[]
    for pid,h in initial.groupby("pair"):
        h=h.sort_values("id")
        rows=list(h[["id","cue"]].itertuples(index=False,name=None))
        CONFLICT[pid]={(a,c) for (a,b),(c,d) in itertools.combinations(rows,2) if SequenceMatcher(None,norm(b),norm(d)).ratio()>=.8}
        for seed in [101,211,307]:
            rng=np.random.default_rng(seed)
            order={k:rng.permutation(g.id.to_numpy()) for k,g in h.groupby(["related","style","intended"],sort=True)}
            for n in [80,100,120,140]:
                if n==140 and seed!=101:continue
                ids={i for k,v in order.items() for i in v[:(5 if k[0]==0 else (n-20)//20)]}
                assert len(ids)==n
                # Recompute centers from the initial subset's old-quality related cues; no outcome-based selection.
                rel=h[h.id.isin(ids)&h.quality_pass&(h.related==1)].sort_values(["d_x","id"])
                centers=np.array([np.median(a) for a in np.array_split(rel.d_x.to_numpy(),5)])
                mid=(centers[:-1]+centers[1:])/2
                lo=np.maximum(centers-.06,np.r_[0,mid+.005]);hi=np.minimum(centers+.06,np.r_[mid-.005,2])
                for pair in pairs[pairs.pair==pid].itertuples():
                    q=m[(m.candidate_id==pair.candidate_id)&m.id.isin(ids)&m.quality_pass&~m.y_name_exposed].copy()
                    # E's provisional pool, not full new-Y quality approval. Use B's dX values
                    # for both center calculations and band assignment to avoid precision drift.
                    base=m[(m.candidate_id==pair.candidate_id)&m.id.isin(ids)&m.quality_pass&(m.related==1)].sort_values(["d_x","id"])
                    cs=np.array([np.median(a) for a in np.array_split(base.d_x.to_numpy(),5)])
                    mid=(cs[:-1]+cs[1:])/2;low=np.maximum(cs-.06,np.r_[0,mid+.005]);high=np.minimum(cs+.06,np.r_[mid-.005,2])
                    q["fixed_band"]=-1
                    for j in range(5):
                        if low[j]<=high[j]:q.loc[(q.related==1)&q.d_x.between(low[j],high[j]),"fixed_band"]=j
                    q.loc[q.related==0,"fixed_band"]=5
                    g,pools,c,band,dx,dy,err,state,maximum=prepare(q,cs)
                    # Only complete selections can pass the joint gate. Skip expensive search for incomplete.
                    full=False;rho=None;spread=None
                    if maximum==24:
                        best=None
                        for jointseed in [11,23,37]:
                            st,val,ok=optimize(state,pools,c,band,dx,dy,err,jointseed)
                            validate(st,g,pools,c,maximum)
                            key=(not ok,val,jointseed)
                            if best is None or key<best[0]:best=(key,st)
                        rho,spread,*_=diagnostics(best[1],band,dx,dy,err)
                        full=passed(rho,spread)
                    results.append(dict(pair=pid,candidate_id=pair.candidate_id,n=n,seed=seed,maximum=maximum,complete=maximum==24,full=full,rho=rho,spread=spread))
                print(pid,n,seed,flush=True)
    df=pd.DataFrame(results)
    agg=df.groupby("n").agg(trials=("full","size"),complete=("complete","sum"),full=("full","sum"),mean_max=("maximum","mean")).reset_index()
    agg["complete_rate"]=agg.complete/agg.trials;agg["full_rate"]=agg.full/agg.trials
    print("RESULT_JSON "+agg.to_json(orient="records"),flush=True)
    out=Path(sys.argv[1] if len(sys.argv)>1 else "/tmp/cue-size");out.mkdir(parents=True,exist_ok=True)
    df.to_csv(out/"details.csv",index=False);agg.to_csv(out/"summary.csv",index=False)
if __name__=="__main__":main()
