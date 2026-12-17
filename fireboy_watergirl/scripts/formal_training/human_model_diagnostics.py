"""Audit existing human policies without training, changing reward or selecting new checkpoints.

Offline reads original demonstration actions and completed Human Model reports.
Runtime adds held-out recorded-action cadence replay and matched-seed greedy rollouts.
Only aggregate results are written; source data and model parameters stay private.
Run from fireboy_watergirl with python -m scripts.formal_training.human_model_diagnostics.
"""
import argparse
import csv
import hashlib
import io
import json
import subprocess
import tempfile
import zipfile
from collections import Counter
from pathlib import Path
import numpy as np

LEVELS = tuple(range(1, 9))
PURPOSES = ("bc", "hproxy")
SUBSETS = ("train", "val")
ACTIONS = ("IDLE", "LEFT", "RIGHT", "JUMP", "LEFT_JUMP", "RIGHT_JUMP")


class Input:
    """ZIP or directory with exactly one matching root; no archive extraction."""
    def __init__(self, path, marker):
        self.path = Path(path)
        self.z = zipfile.ZipFile(self.path) if self.path.is_file() else None
        names = self.z.namelist() if self.z else [p.relative_to(self.path).as_posix() for p in self.path.rglob(Path(marker).name) if p.is_file()]
        roots = [n[:-len(marker)] for n in names if n == marker or n.endswith("/" + marker)]
        if len(roots) != 1:
            raise ValueError(f"Expected one {marker} root in {path}, found {len(roots)}")
        self.prefix = roots[0]

    def read(self, name):
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("Unsafe input member")
        key = self.prefix + name
        return self.z.read(key) if self.z else (self.path / key).read_bytes()

    def read_json(self, name):
        return json.loads(self.read(name))

    def manifest(self, purpose, subset):
        return list(csv.DictReader(io.StringIO(self.read(f"{purpose}/{subset}_manifest.csv").decode("utf-8-sig"))))

    def actions(self, row):
        eid = row["episode_id"]
        if Path(eid).name != eid:
            raise ValueError("Unsafe episode ID")
        a = np.load(io.BytesIO(self.read(f"data/episodes/{eid}.act.npy")), allow_pickle=False)
        if a.shape != (int(row["T"]), 2) or not len(a) or not np.issubdtype(a.dtype,np.integer) or not np.all((a >= 0) & (a < 6)):
            raise ValueError("Invalid source joint actions")
        return a

    def close(self):
        if self.z:
            self.z.close()


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def ratio(a, b):
    return float(a / b) if b else None


def action_stats(a):
    labels = a[::2]
    mask = np.ones(labels.shape, bool)
    k = len(a) // 2
    mask[:k] = a[:2*k:2] == a[1::2]
    j = a >= 3
    onset = j.copy()
    onset[1:] &= ~j[:-1]
    # A rising jump command followed immediately by non-jump (or recording end).
    # Odd-start singletons not followed by a recorded tick are censored, not counted lost.
    one = np.zeros(j.shape, bool)
    one[:-1] = onset[:-1] & ~j[1:]
    held = np.repeat(labels, 2, axis=0)[:len(a)]
    return dict(ticks_role=int(a.size), anchors=int(labels.size), retained=int(mask.sum()),
                joint_anchors=len(labels), joint_retained=int(mask.all(1).sum()),
                jump_anchors=int((labels >= 3).sum()), retained_jump=int(((labels >= 3) & mask).sum()),
                jump_onsets=int(onset.sum()), odd_jump_onsets=int(onset[1::2].sum()),
                odd_single_tick_jump_onsets=int(one[1::2].sum()),
                held_action_mismatches=int((held != a).sum()),
                held_jump_flag_mismatches=int(((held >= 3) != j).sum()),
                raw_action_counts=np.bincount(a.ravel(), minlength=6).tolist(),
                anchor_action_counts=np.bincount(labels.ravel(), minlength=6).tolist(),
                stable_action_counts=np.bincount(labels[mask], minlength=6).tolist())


def combine(items):
    out = Counter()
    vectors = {k: np.zeros(6, dtype=np.int64) for k in ("raw_action_counts", "anchor_action_counts", "stable_action_counts")}
    for item in items:
        for k, v in item.items():
            if k in vectors:
                vectors[k] += v
            else:
                out[k] += v
    return dict(out, **{k: v.tolist() for k, v in vectors.items()})


def outcome_stats(rows):
    c = Counter(r["end_reason"] for r in rows)
    if set(c) - {"success", "death", "timeout"}:
        raise ValueError("Unexpected source episode outcome")
    return dict(episodes=len(rows), **{k: c[k] for k in ("success", "death", "timeout")},
                **{k+"_rate": ratio(c[k], len(rows)) for k in ("success", "death", "timeout")})


def jump_metrics(cm):
    cm = np.asarray(cm, dtype=np.int64)
    if cm.shape != (6,6) or (cm < 0).any():
        raise ValueError("Invalid 6x6 confusion matrix")
    n = int(cm[3:, :].sum())
    tp = int(cm[3:, 3:].sum())
    pred = int(cm[:, 3:].sum())
    exact = int(np.trace(cm[3:,3:]))
    per_action = {}
    for i in range(3, 6):
        support = int(cm[i].sum())
        per_action[ACTIONS[i]] = dict(support=support, recall=ratio(int(cm[i,i]),support),
            precision=ratio(int(cm[i,i]),int(cm[:,i].sum())))
    return dict(support=n, predicted_jump=pred, jump_detected=tp, exact_jump_action=exact,
                binary_jump_recall=ratio(tp,n), binary_jump_precision=ratio(tp,pred),
                exact_jump_action_recall=ratio(exact,n), per_action=per_action)


def audit(source, models):
    groups = {}
    ids, pairs, people = set(), set(), set()
    source_hash = hashlib.sha256()
    whole = []
    per_split = {}
    model_hashes = {}
    total_cm = {p: np.zeros((6,6),np.int64) for p in PURPOSES}
    reports = []
    for purpose in PURPOSES:
        for subset in SUBSETS:
            rows = source.manifest(purpose, subset)
            ei = {r["episode_id"] for r in rows}
            pa = {r["pair_key"] for r in rows}
            pe = {r[k] for r in rows for k in ("fire_id","water_id")}
            if not rows or len(ei) != len(rows) or ei&ids or pa&pairs or pe&people:
                raise ValueError("Episode/pair/participant split leakage")
            ids |= ei; pairs |= pa; people |= pe
            source_hash.update(source.read(f"{purpose}/{subset}_manifest.csv"))
            groups[purpose,subset] = rows
            per_split[purpose,subset] = {}
            for l in LEVELS:
                rlevel = [r for r in rows if int(r["level_id"]) == l]
                if not rlevel:
                    raise ValueError(f"Missing layout {l} in {purpose}/{subset}")
                stats = []
                for r in rlevel:
                    a = source.actions(r)
                    source_hash.update(a.tobytes())
                    s = action_stats(a); stats.append(s); whole.append(s)
                per_split[purpose,subset][l] = dict(outcome_stats(rlevel), cadence=combine(stats))
    all_rows = sum(groups.values(), [])
    for l in LEVELS:
        rec = dict(level=l, human_all=outcome_stats([r for r in all_rows if int(r["level_id"])==l]),
                   cadence_all=combine([per_split[p,s][l]["cadence"] for p in PURPOSES for s in SUBSETS]))
        for purpose in PURPOSES:
            prefix = f"L{l:02}/{purpose}"
            e = models.read_json(f"L{l:02}/evaluation/{purpose}/summary.json")
            sel = models.read_json(prefix+"/selection.json")
            cfg = models.read_json(prefix+"/config.json")
            h = sha(models.read(prefix+"/selected.pt"))
            if h != sel["selected_sha256"] or h != e["identity"]["file_sha256"] or e["identity"]["level"] != l or e["identity"]["purpose"] != purpose or e["identity"]["fixture"]:
                raise ValueError("Selected checkpoint/report identity mismatch")
            if cfg["settings"]["interface"] != "fwg-h1n-664-r2-v1" or cfg["smoke"]:
                raise ValueError("Human Model interface or training scope mismatch")
            cm = np.array(e["heldout_validation"]["confusion"], dtype=np.int64)
            tr = per_split[purpose,"train"][l]
            va = per_split[purpose,"val"][l]
            if tr["cadence"]["retained"] != cfg["train_samples"] or va["cadence"]["retained"] != cfg["val_samples"] or int(cm.sum()) != cfg["val_samples"] or cm.sum(1).tolist() != va["cadence"]["stable_action_counts"]:
                raise ValueError(f"Original/converted support mismatch: {l}/{purpose}")
            total_cm[purpose] += cm
            model_hashes[f"L{l:02}/{purpose}"] = h
            result = e["results"][0]
            rec[purpose] = dict(seed=sel["chosen"]["seed"], human_validation=va, human_training=tr,
                validation_accuracy=e["heldout_validation"]["accuracy"], jump=jump_metrics(cm),
                stochastic={k:result[k] for k in ("episodes","seed_base","success","death","timeout","success_rate","death_rate","timeout_rate","mean_ticks")},
                checkpoint_sha256=h, dataset_sha256=e["identity"]["dataset_sha256"])
        reports.append(rec)
    if len({r[p]["dataset_sha256"] for r in reports for p in PURPOSES}) != 1:
        raise ValueError("Inconsistent converted dataset identities")
    return dict(schema="human-model-diagnostics-v1",status="PASS_OFFLINE_ONLY", action_names=ACTIONS,
                source_actions_manifest_sha256=source_hash.hexdigest(), models=model_hashes,
                split_audit=dict(episodes=len(ids),pairs=len(pairs),participants=len(people),leakage=False),
                source_all=outcome_stats(all_rows), cadence_all=combine(whole),
                pooled_jump={p:jump_metrics(total_cm[p]) for p in PURPOSES}, levels=reports,
                note="Source baseline uses observed recorded outcomes. Stable anchor counts and validation class supports cross-checked, but original bytes are not the converted shard fingerprint. Jump means a command, not confirmed physical takeoff. No new policy training."),groups


def rollout_stats(rows):
    c = Counter(r["outcome"] for r in rows)
    return dict(episodes=len(rows), **{k:c[k] for k in ("success","death","timeout","recording_exhausted")},
                **{k+"_rate":ratio(c[k],len(rows)) for k in ("success","death","timeout","recording_exhausted")},
                mean_ticks=float(np.mean([r["ticks"] for r in rows])),
                crossings=sum(r["cross"] for r in rows), takeoffs=sum(r["takeoff"] for r in rows))


def replay_actions(env, actions, force_repeat, capture=None):
    env.reset(seed=0)
    cross = take = ticks = 0
    outcome = "recording_exhausted"
    # Clip to original recording length; never call an unfinished trajectory a timeout.
    for i in range(len(actions)):
        if capture is not None and i % 2 == 0:
            o = env.observe()
            stable = actions[i] == actions[i+1] if i+1<len(actions) else np.ones(2,bool)
            onset = (actions[i]>=3) & ((actions[i-1]<3) if i else np.ones(2,bool))
            capture.append((np.stack([o["fire"],o["water"]]),actions[i].copy(),stable,onset))
        a = actions[i-i%2] if force_repeat else actions[i]
        _, t, q, info = env._tick(a)
        ticks += 1; cross += info["cross"]; take += info["takeoff"]
        if t or q:
            outcome=info["termination_reason"]
            break
    return dict(outcome=outcome,ticks=ticks,cross=cross,takeoff=take)


def replay_anchor_predictions(model, records):
    import torch
    x=np.stack([r[0] for r in records]).reshape(-1,664)
    y=np.stack([r[1] for r in records]).ravel()
    stable=np.stack([r[2] for r in records]).ravel()
    onset=np.stack([r[3] for r in records]).ravel()
    pred=[]
    with torch.no_grad():
        for i in range(0,len(x),512):
            pred.extend(model(torch.from_numpy(x[i:i+512])).argmax(-1).numpy().tolist())
    pred=np.asarray(pred)
    result={}
    for key,mask in (("stable",stable),("unstable",~stable),("even_tick_jump_onset",onset)):
        cm=np.bincount(6*y[mask]+pred[mask],minlength=36).reshape(6,6)
        result[key]=dict(n=int(mask.sum()),accuracy=ratio(int(np.trace(cm)),int(mask.sum())),
                         jump=jump_metrics(cm),confusion=cm.tolist())
    return result


def runtime(source, models, groups, offline, out, levels, episodes, do_replay, do_greedy, converted):
    import torch
    from environment.transfer_env import TransferEnv
    from evaluation.native_eval import evaluate
    from training.common.checkpoint import load_human
    torch.set_num_threads(1)
    try:
        commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    except (OSError,subprocess.CalledProcessError):
        commit=None
    if converted:
        from training.behavior_cloning.data import audit as audit_converted
        _, _, data = audit_converted(converted)
        if data["dataset_sha256"] != offline["levels"][0]["bc"]["dataset_sha256"]:
            raise ValueError("Converted dataset fingerprint mismatch")
    else:
        data = None
    resume_key = sha(json.dumps(dict(source=offline["source_actions_manifest_sha256"],models=offline["models"],
              source_commit=commit, script=sha(Path(__file__).read_bytes()),episodes=episodes,converted=data),
              sort_keys=True).encode())
    report = dict(status="IN_PROGRESS", source_commit=commit, resume_key=resume_key, converted_dataset_audit=data,
                  levels=list(levels), greedy_episodes=episodes, replay={}, greedy={},
                  note="Greedy and recorded stochastic metrics use identical initial reset seeds. Greedy is an inference diagnostic, not new model selection. Cadence replay is open-loop recorded actions; recording exhaustion is not native timeout.")
    for l in levels:
        for purpose in PURPOSES:
            key=f"L{l:02}/{purpose}"
            if do_replay:
                cache=out/"cadence_replay"/f"L{l:02}_{purpose}.json"
                if cache.exists() and json.loads(cache.read_text()).get("resume_key")==resume_key:
                    result=json.loads(cache.read_text())["result"]
                else:
                    originals=[]; repeated=[]; paired=Counter(); anchors=[]
                    env=TransferEnv(l)
                    try:
                        for row in groups[purpose,"val"]:
                            if int(row["level_id"])!=l:continue
                            a=source.actions(row)
                            ref=replay_actions(env,a,False,capture=anchors)
                            if ref["outcome"]!=row["end_reason"] or ref["ticks"]!=int(row["T"]):
                                raise ValueError(f"Exact replay mismatch for L{l}/{purpose}")
                            alt=replay_actions(env,a,True)
                            originals.append(ref); repeated.append(alt)
                            paired[f'{ref["outcome"]}_to_{alt["outcome"]}']+=1
                    finally:
                        env.close()
                    with tempfile.TemporaryDirectory() as tmp:
                        cp=Path(tmp)/"selected.pt"
                        cp.write_bytes(models.read(key+"/selected.pt"))
                        model,identity=load_human(cp,purpose,expected_level=l)
                        if identity["file_sha256"]!=offline["models"][key]:
                            raise ValueError("Loaded checkpoint fingerprint mismatch")
                        pred=replay_anchor_predictions(model,anchors)
                    archived=models.read_json(f"L{l:02}/evaluation/{purpose}/summary.json")["heldout_validation"]["confusion"]
                    result=dict(original=rollout_stats(originals),repeat2=rollout_stats(repeated),outcome_transitions=dict(paired),
                        exact_replay_verified=True, replay_anchor_predictions=pred,
                        stable_confusion_matches_archived=(pred["stable"]["confusion"]==archived),
                        prediction_note="Unstable anchor and even-tick jump onset predictions are diagnostics on human states, not valid extra repeat-2 training targets.")
                    write_json(cache,dict(resume_key=resume_key,result=result))
                report["replay"][key]=result
                write_json(out/"runtime_report.json",report)
                print("Cadence replay",key,result["original"]["success"],"->",result["repeat2"]["success"],flush=True)
            if do_greedy:
                cache=out/"greedy"/f"L{l:02}_{purpose}.json"
                if cache.exists() and json.loads(cache.read_text()).get("resume_key")==resume_key:
                    result=json.loads(cache.read_text())["result"]
                else:
                    e=models.read_json(f"L{l:02}/evaluation/{purpose}/summary.json")
                    sr=e["results"][0]
                    rows=models.read_json(f"L{l:02}/evaluation/{purpose}/L{l:02}_episodes.json")
                    if not isinstance(rows,list) or len(rows)!=sr["episodes"] or episodes>len(rows) or [r["seed"] for r in rows]!=list(range(sr["seed_base"],sr["seed_base"]+len(rows))):
                        raise ValueError("Invalid original stochastic episode records")
                    if any(sum(r["outcome"]==k for r in rows)!=sr[k] for k in ("success","death","timeout")):
                        raise ValueError("Stochastic episode/summary mismatch")
                    with tempfile.TemporaryDirectory() as tmp:
                        cp=Path(tmp)/"selected.pt"
                        cp.write_bytes(models.read(key+"/selected.pt"))
                        model,identity=load_human(cp,purpose,expected_level=l)
                        if identity["file_sha256"]!=offline["models"][key]:
                            raise ValueError("Loaded checkpoint fingerprint mismatch")
                        _, gres=evaluate(model,l,episodes,sr["seed_base"],"greedy",human_only=True)
                    if [r["seed"] for r in gres] != [r["seed"] for r in rows[:episodes]]:
                        raise ValueError("Unmatched evaluation seeds")
                    result=dict(greedy=rollout_stats(gres),stochastic_matched=rollout_stats(rows[:episodes]),
                                stochastic_all=rollout_stats(rows),seed_base=sr["seed_base"],
                                checkpoint_sha256=identity["file_sha256"])
                    write_json(cache,dict(resume_key=resume_key,result=result))
                report["greedy"][key]=result
                write_json(out/"runtime_report.json",report)
                print("Greedy",key,result["greedy"]["success"],"/",episodes,"vs stochastic",result["stochastic_matched"]["success"],flush=True)
    report["status"]="COMPLETE_DIAGNOSTIC" if (do_replay and do_greedy and len(levels)==8) else "PARTIAL_DIAGNOSTIC"
    write_json(out/"runtime_report.json",report)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,required=True,help="Original Human Dataset ZIP or directory")
    p.add_argument("--models",type=Path,required=True,help="human_models.zip or complete output directory")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--converted-data",type=Path,help="Optional original completed human_664 directory, not a report alone")
    p.add_argument("--levels",type=int,nargs="+",default=list(LEVELS))
    p.add_argument("--greedy-episodes",type=int,default=10)
    p.add_argument("--offline-only",action="store_true")
    p.add_argument("--skip-replay",action="store_true")
    p.add_argument("--skip-greedy",action="store_true")
    a=p.parse_args()
    if not a.levels or not set(a.levels)<=set(LEVELS) or len(set(a.levels))!=len(a.levels) or not 1<=a.greedy_episodes<=50:
        p.error("Unique L1-L8; greedy episodes 1-50")
    src=Input(a.source,"bc/train_manifest.csv")
    models=Input(a.models,"selection_summary.json")
    try:
        off,groups=audit(src,models)
        write_json(a.out/"offline_report.json",off)
        print("Offline audit PASS",off["source_all"],flush=True)
        if not a.offline_only:
            runtime(src,models,groups,off,a.out,a.levels,a.greedy_episodes,not a.skip_replay,not a.skip_greedy,a.converted_data)
    finally:
        src.close()
        models.close()

if __name__=="__main__":
    main()
