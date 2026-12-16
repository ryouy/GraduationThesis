#!/usr/bin/env python3
"""Create an isolated, synthetic 02-format fixture with the checked-out v0.100 code.
Run from Colab or locally with the actual repository and its dependencies available.
No OpenAI calls, remote Git writes, or real research data. Never merge generated fixture data into main.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import subprocess
import sys

# Clauses are deliberately templated: technical fixture, NOT research-quality descriptions.
BANK = {
    "bicycle": {
        "structure": ["two wheels are joined by a lightweight metal frame", "a chain connects the crank to a rear sprocket", "a padded saddle sits above the central frame", "handlebars steer the forward wheel through a fork", "rubber tires cover both circular metal rims"],
        "action": ["a rider pushes alternating pedals to propel the frame", "hand levers engage brakes to slow both wheels", "a rider balances by making small steering adjustments", "the rear wheel spins as the chain moves", "a gear change alters the effort required on hills"],
        "situation": ["commuters travel along marked lanes beside moving traffic", "a rider waits at an intersection with one foot grounded", "a lightweight frame rests against a public parking rack", "people travel along paved trails in fair weather", "a repair stand supports the frame above a workshop floor"],
        "function": ["human muscle power provides transport over short trips", "gearing helps people travel up slopes with less effort", "two narrow wheels allow travel along compact paths", "a saddle supports the body during seated movement", "pedaling offers a way to exercise while traveling"],
    },
    "canoe": {
        "structure": ["an elongated open hull has a pointed front and rear", "a broad interior provides space for seated passengers", "thin sides rise above a shallow floating bottom", "a narrow wooden crosspiece spans the open hull", "a curved rigid shell holds air above the waterline"],
        "action": ["a person draws a single bladed paddle through water", "alternating strokes move the floating hull forward", "a stern passenger adjusts the direction with a paddle stroke", "the hull glides after the blade leaves the water", "people shift their weight carefully to keep the hull level"],
        "situation": ["passengers launch from a shallow bank into still water", "a small open hull crosses a quiet lake", "campers carry a lightweight hull between two waterways", "people load sealed bags before entering a river", "a floating vessel rests close to a wooded shoreline"],
        "function": ["a shallow hull allows travel over calm inland water", "an open interior holds passengers and camping supplies", "a paddle provides propulsion without a powered engine", "a narrow hull moves efficiently across small lakes", "the floating shell keeps occupants above the water surface"],
    },
    "piano": {
        "structure": ["rows of black and white keys control hidden mechanisms", "felt covered hammers sit near tensioned metal strings", "a broad wooden soundboard amplifies vibrations from strings", "foot pedals operate mechanisms beneath the main body", "a heavy cast frame supports many tightly stretched strings"],
        "action": ["pressing a key makes a hammer strike a string", "the player lifts their fingers to allow notes to stop", "a foot pedal lets multiple notes continue sounding", "both hands can sound groups of notes simultaneously", "a softer press produces a quieter musical note"],
        "situation": ["a musician sits on a bench before rows of keys", "a large wooden body stands in a concert hall", "a learner practices finger placement beside printed sheet music", "a technician adjusts the tension of individual strings", "a performer uses both hands during a solo recital"],
        "function": ["the keys allow a performer to play melody and harmony", "weighted mechanisms let a musician vary loudness through touch", "a sustained vibration supports long notes during a performance", "the wide note range accommodates complex musical arrangements", "a resonant wooden board projects the sound into a room"],
    },
    "trumpet": {
        "structure": ["a flared metal bell opens at the end of curved tubing", "three valves redirect air through different tube lengths", "a small cup shaped mouthpiece fits into a narrow pipe", "the shiny curved tube forms several compact bends", "a sliding section permits small changes in overall length"],
        "action": ["a player buzzes their lips against a small mouthpiece", "fingers press valves to change the length of vibrating air", "controlled breath sustains a bright musical tone", "changes in lip tension produce different notes", "the performer releases valves while continuing to blow air"],
        "situation": ["a musician stands among other brass players during a rehearsal", "a performer lifts a gleaming bell toward the audience", "students practice breathing exercises in a school music room", "a player joins a marching ensemble in an outdoor parade", "a musician empties moisture from tubing between musical passages"],
        "function": ["the flared bell directs sound outward toward listeners", "adjustable tubing allows a performer to change musical pitch", "compressed breath can create a powerful carrying musical tone", "the handheld metal body suits mobile musical performances", "valves make a range of melodic notes accessible"],
    },
}
FRAMES = ["In a typical example, {}.", "One characteristic detail is that {}.", "It is common to observe that {}.", "A useful observation is that {}."]
PAIRS = [
    ("c01-01-01", "乗り物", "bicycle", "A human-powered two-wheeled vehicle propelled by pedals.", ["bike"], "canoe", "A narrow open boat propelled using paddles.", []),
    ("c03-01-01", "楽器", "piano", "A musical instrument in which keys control hammers striking strings.", [], "trumpet", "A brass wind instrument with valves and a flared bell.", []),
]
SPLIT_OFFSET = {"train": 0, "explore": 8, "confirm": 12}
RUN_ID = "v0100-demo-03-001"

def sentence(name, style, split, i):
    j = SPLIT_OFFSET[split] + i - 1
    return FRAMES[j // 5].format(BANK[name][style][j % 5])

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True, type=pathlib.Path)
    p.add_argument("--output", required=True, type=pathlib.Path)
    p.add_argument("--offline-test-token-count", action="store_true", help="Only for CPU schema tests; counts are synthetic, not Qwen measurements.")
    args = p.parse_args()
    repo, out = args.repo.resolve(), args.output.resolve()
    if out == repo or repo in out.parents:
        raise SystemExit("Fixture output must be OUTSIDE the real Git checkout.")
    if out.exists():
        raise SystemExit("Choose a new, empty output path (avoid overwriting).")
    sys.path.insert(0, str(repo))
    from main_experiment.common.validation import config, config_digest, json_bytes, sha256, select_config_profile
    select_config_profile("v0100")
    from main_experiment.common.phase1_probe_texts import slots, machine_reason, task
    from main_experiment.common.phase1_runtime import csv_bytes
    spec = config("models")["models"]["0.5B"]
    if config("experiment")["protocol"] != "0.100" or config("experiment")["probe"]["train_per_label"] != 32 or config("experiment")["probe"]["explore_per_label"] != 16 or config("experiment")["probe"]["confirm_per_label"] != 32:
        raise SystemExit("Expected v0.100 split sizes 32/16/32; recheck the current contract.")
    code_sha = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    if args.offline_test_token_count:
        # Explicitly synthetic numeric fields for offline schema regression.
        class OfflineTokenizer:
            def encode(self, t, **kwargs): return t.split()
        tokenizer = OfflineTokenizer()
    else:
        from transformers import AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(spec["id"], revision=spec["revision"], trust_remote_code=False)
    timestamp = "2026-12-16T00:00:00Z"  # fixed fixture timestamp, not a real audit timestamp
    chunk_records = {}
    payloads = {}
    def concept(name, definition, aliases, ident, cat):
        return {"name":name,"definition":definition,"aliases":aliases,"id":ident,"category":cat,"pos":"noun","generation_rank":1,"excluded_reasons":[]}
    def add_chunk(pid, mode, pair):
        rows=[]
        for slot in slots(pid, mode):
            i=int(slot["slot_id"].rsplit("-",1)[1])
            c=pair["x" if slot["label"]=="X" else "y"]
            t=sentence(c["name"],slot["style"],slot["split"],i)
            assert machine_reason(t,pair) is None, (slot,t)
            rows.append({**slot,"id":slot["slot_id"]+"-r0","attempt":0,
                         "generation_group":f"pt-{mode}-{pid}-r0-{slot['split']}-{slot['label']}-{slot['style']}",
                         "text":t,"machine_reason":None,"word_count":len(t.split()),
                         "token_count":len(tokenizer.encode(t,add_special_tokens=False)),"quality_status":"pass"})
        rows.sort(key=lambda r:r["slot_id"])
        assert len(rows)==(96 if mode=="explore" else 64)
        assert len({r["id"] for r in rows})==len({r["text"].casefold().strip() for r in rows})==len(rows)
        groups=collections.defaultdict(list)
        for r in rows: groups[r["split"]+"-"+r["label"]].append(r)
        lengths={k:{"n":len(v),"mean_words":sum(r["word_count"] for r in v)/len(v),"mean_tokens":sum(r["token_count"] for r in v)/len(v),"min_words":min(r["word_count"] for r in v),"max_words":max(r["word_count"] for r in v)} for k,v in groups.items()}
        # Mock audit fields exercise the schema only; no genuine AI/human reviews occurred.
        history=[{k:v for k,v in r.items() if k!="quality_status"} | {"quality":{"id":r["id"],"naturalness":4,"facts":"pass","form":"pass","style":"pass","discriminative":"pass","exposure":"pass","reason":"SYNTHETIC TEST ONLY","status":"pass"},"human":None,"status":"pass","reason":None} for r in rows]
        length_review={}
        for sp in sorted({r["split"] for r in rows}):
            r=next(r for r in rows if r["split"]==sp)
            r={**r,"id":f"length-{pid}-{sp}","text":json_bytes({k:v for k,v in lengths.items() if k.startswith(sp+"-")}).decode().strip()}
            a=task("length",r,pair)
            length_review[r["id"]]={"task_id":a["task_id"],"task_sha256":a["task_sha256"],"decision":"pass","reason":"SYNTHETIC TEST ONLY","reviewer":"MOCK_NOT_HUMAN"}
        data={"pair_id":pid,"mode":mode,"pair":pair,"rows":rows,"history":history,"length_summary":lengths,"length_review":length_review,"counts":{"approved":len(rows),"generated":len(rows),"audited":len(rows),"rejected":0,"regenerated":0,"human_wait":0}}
        flat=[{**r,"concept":pair["x" if r["label"]=="X" else "y"]["name"],"user_prompt":r["text"]} for r in rows]
        chunk=f"probe-approved-{mode}-{pid}"
        refs=[]
        for filename,raw in {"data.json":json_bytes(data),"probe_texts.csv":csv_bytes(flat),"history.csv":csv_bytes(history)}.items():
            path=f"main_experiment/runs/{RUN_ID}/checkpoints/{chunk}/{filename}"
            payloads[path]=raw
            refs.append({"kind":"git","path":path,"sha256":sha256(raw),"git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"bytes":len(raw)})
        chunk_records[chunk]={"step_id":"02_probe_text_generation","units":len(rows),"artifacts":refs,"saved_at":timestamp}
    for pid,cat,x,xd,xa,y,yd,ya in PAIRS:
        xid=pid.rsplit("-",1)[0]
        cx=concept(x,xd,xa,xid,cat)
        cy=concept(y,yd,ya,xid+"-y-"+pid.rsplit("-",1)[1],cat)
        tx=len(tokenizer.encode(x,add_special_tokens=False));ty=len(tokenizer.encode(y,add_special_tokens=False))
        # Placeholder distance only; intentionally not an embedding measurement.
        cy.update(x_id=xid,pair_id=pid,dxy=0.7,x_tokens=tx,y_tokens=ty,token_diff=abs(tx-ty),eligible=True,rank=1,exploration_allowed=True)
        pair={"pair_id":pid,"x":cx,"y":cy}
        add_chunk(pid,"explore",pair)
        add_chunk(pid,"confirm",pair)
    # Mock 05 freeze references exercise the real fail-closed 03 confirm reader.
    # These are test-only placeholders, never an actual Probe/Cue pass.
    def extra_chunk(key, data, step):
        raw=json_bytes(data)
        path=f"main_experiment/runs/{RUN_ID}/checkpoints/{key}/data.json"
        payloads[path]=raw
        chunk_records[key]={"step_id":step,"units":0,"saved_at":timestamp,"artifacts":[
            {"kind":"git","path":path,"sha256":sha256(raw),"git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"bytes":len(raw)}]}
    entries=[]
    for pid,*_ in PAIRS:
        probe="demo-frozen-probe-"+pid
        cue="demo-frozen-cue-"+pid
        extra_chunk(probe,{"synthetic_test_only":True,"pair_id":pid,"probe_pass":True},"04_probe_training")
        extra_chunk(cue,{"synthetic_test_only":True,"rows":[{"id":f"demo-cue-{pid}-{i:02d}","text":f"Synthetic unrelated cue fixture {pid} number {i:02d}.","quality_status":"pass"} for i in range(24)]},"07_cue_selection")
        extra_chunk("explore-decision-"+pid,{"synthetic_test_only":True,"decision":"pass","probe_pass":True,"cue_pass":True,"probe_chunk":probe,"cue_chunk":cue},"05_concept_selection")
        old=payloads[f"main_experiment/runs/{RUN_ID}/checkpoints/probe-approved-explore-{pid}/data.json"]
        entries.append({"pair_id":pid,"x_id":pid.rsplit("-",1)[0],"explore_sha256":sha256(old),
                        "probe_chunk":probe,"cue_chunk":cue,"probe_chunk_sha256":sha256(json_bytes(chunk_records[probe]["artifacts"])),
                        "cue_chunk_sha256":sha256(json_bytes(chunk_records[cue]["artifacts"]))})
    extra_chunk("phase2-confirmation-freeze",{"synthetic_test_only":True,"protocol":"0.100","complete":True,"pairs":entries,"pairs_sha256":sha256(json_bytes(entries))},"05_concept_selection")
    for stage in ("explore","confirm"):
        root=out/stage
        use={k:v for k,v in chunk_records.items() if stage=="confirm" or k.startswith("probe-approved-explore-")}
        records=list(use.values())
        manifest={"schema":1,"run_id":RUN_ID,"mode":"test","code_commit":code_sha,"config_sha256":config_digest(),"created_at":timestamp,"updated_at":timestamp,"protocol":"0.100","contract_version":"phase1-v0.1","synthetic_test_only":True,"token_count_method":"offline_word_count" if args.offline_test_token_count else "fixed_qwen_tokenizer","chunks":use,"steps":{"02_probe_text_generation":{"status":"completed","target":sum(r["units"] for r in records),"counts":{"approved":sum(r["units"] for r in records)}}},"categories":{},"metrics":{}}
        for rec in records:
            for ref in rec["artifacts"]:
                raw=payloads[ref["path"]]
                assert sha256(raw)==ref["sha256"] and len(raw)==ref["bytes"]
                f=root/ref["path"];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
        f=root/f"main_experiment/runs/{RUN_ID}/manifest.json"
        f.write_bytes(json_bytes(manifest))
        (root/"DEMO_ONLY.txt").write_text("SYNTHETIC DATA. NO ACTUAL AI OR HUMAN AUDITS. Mock freeze references only; no real candidate freeze or confirmation. Do not sync to main or count as research data.\n",encoding="utf-8")
        print(stage, "approved-format rows:", sum(r["units"] for r in records), "chunks:",len(records), "manifest:",f)
    print("Use local/mock storage or a temporary local git repository; no remote writes.")

if __name__=="__main__":
    main()
