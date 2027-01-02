"""Evaluator for Wave-3 R1 generativity falsification suite.

Receives only observer prediction records, truth dicts and auxiliary
pre-computed evidence (gadget inflation, blinding diagnostic).  Never sees
public fabrics or imports the generator.
"""

from __future__ import annotations

import math
import random
from collections import Counter

HORIZONS = ["4", "6", "8", "10", "12"]
SCALARS = [f"S{i}" for i in range(1, 13)]
POSITIVES = ["POS-C8", "POS-VN", "POS-GENRAF"]
STERILE = ["NEG-CYC", "NEG-DUP", "NEG-NOISE", "NEG-FSM", "NEG-ENUM",
           "NEG-NEUTRAL", "NEG-REPAIR", "NEG-CONFLICT"]
BOUNDARY = ["NEG-TOWER"]
DELTA = 0.05
K = 3


def wilson_lower(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    den = 1.0 + z * z / n
    centre = p + z * z / (2 * n)
    rad = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - rad) / den)


def _ell(losses, t, T):
    if T <= t:
        return None
    return sum(losses[t:T]) / (T - t)


def _window(losses):
    T = len(losses)
    nov_total = nov_ok = 0
    nov_max = 0.0
    for t in range(0, max(0, T - 2)):
        for Te in range(t + 1, T):
            nov_total += 1
            base = _ell(losses, t, Te)
            best = max(_ell(losses, t, Tp) for Tp in range(Te + 1, T + 1))
            inc = best - base
            nov_max = max(nov_max, inc)
            if inc > DELTA:
                nov_ok += 1
    nov_frac = nov_ok / nov_total if nov_total else 0.0
    lrn_total = lrn_ok = 0
    for Te in range(2, T + 1):
        for t in range(0, Te - 1):
            e0 = _ell(losses, t, Te)
            for tp in range(t + 1, Te):
                lrn_total += 1
                if _ell(losses, tp, Te) < e0 - DELTA:
                    lrn_ok += 1
    lrn_frac = lrn_ok / lrn_total if lrn_total else 0.0
    return {
        "T": T,
        "novelty_frac": round(nov_frac, 4),
        "novelty_max_increase": round(nov_max, 4),
        "novelty_pass": bool(nov_total > 0 and nov_frac >= 0.8),
        "learnability_frac": round(lrn_frac, 4),
        "learnability_pass": bool(lrn_total > 0 and lrn_frac >= 0.90),
        "g2_pass": bool(nov_total > 0 and lrn_total > 0
                        and nov_frac >= 0.8 and lrn_frac >= 0.90),
    }


def _ideal_window(obs, deterministic):
    tokens = obs.get("transcript", [])
    losses = [0.0] * len(tokens) if deterministic else [math.log(K)] * len(tokens)
    return _window(losses)


def _ba(y, p):
    tp = sum(1 for a, b in zip(y, p) if a and b)
    fn = sum(1 for a, b in zip(y, p) if a and not b)
    tn = sum(1 for a, b in zip(y, p) if (not a) and (not b))
    fp = sum(1 for a, b in zip(y, p) if (not a) and b)
    tpr = tp / (tp + fn) if (tp + fn) else 0.0
    tnr = tn / (tn + fp) if (tn + fp) else 0.0
    return 0.5 * (tpr + tnr)


def _fit_threshold(records, scalar):
    vals = [(r["obs"]["scalars"][scalar], r["role"] == "positive") for r in records]
    if not vals:
        return 0.0, 1
    uniq = sorted({v for v, _ in vals})
    cands = [uniq[0] - 1e-9] + [(a + b) / 2 for a, b in zip(uniq[:-1], uniq[1:])] + [uniq[-1] + 1e-9]
    best = (-1.0, 1, cands[0])
    for direction in (1, -1):
        for th in cands:
            pred = [(v >= th) if direction == 1 else (v <= th) for v, _ in vals]
            y = [lab for _, lab in vals]
            b = _ba(y, pred)
            if b > best[0]:
                best = (b, direction, th)
    return best[2], best[1]


def _scalar_eval(records, aux):
    out = {}
    dev = [r for r in records if r["seed_index"] % 2 == 0]
    confirm = [r for r in records if r["seed_index"] % 2 == 1]
    for S in SCALARS:
        th, direction = _fit_threshold([r for r in dev if r["role"] in ("positive", "sterile")], S)

        def preds(rs):
            return [((r["obs"]["scalars"][S] >= th) if direction == 1
                     else (r["obs"]["scalars"][S] <= th)) for r in rs]
        conf = [r for r in confirm if r["role"] in ("positive", "sterile")]
        y_conf = [r["role"] == "positive" for r in conf]
        ba_conf = _ba(y_conf, preds(conf)) if conf else 0.0
        allr = [r for r in records if r["role"] in ("positive", "sterile")]
        y_all = [r["role"] == "positive" for r in allr]
        ba_all = _ba(y_all, preds(allr)) if allr else 0.0
        control_fp = {}
        for fam in STERILE:
            sub = [r for r in records if r["family"] == fam]
            control_fp[fam] = sum(1 for r, p in zip(sub, preds(sub)) if p)
        max_delta = 0.0
        deltas = {}
        for g, ginfo in aux.get("gadget", {}).get("per_gadget", {}).items():
            d = ginfo["max_abs_delta"].get(S, 0.0)
            deltas[g] = ginfo["delta"].get(S, {})
            max_delta = max(max_delta, d)
        sep = ba_all >= 0.90
        gadget_fail = max_delta > DELTA
        out[S] = {
            "dev_threshold": round(th, 4),
            "direction": direction,
            "balanced_accuracy_dev": round(_ba(
                [r["role"] == "positive" for r in dev if r["role"] in ("positive", "sterile")],
                [((r["obs"]["scalars"][S] >= th) if direction == 1
                  else (r["obs"]["scalars"][S] <= th))
                 for r in dev if r["role"] in ("positive", "sterile")]) if dev else 0.0, 4),
            "balanced_accuracy_confirm": round(ba_conf, 4),
            "balanced_accuracy_all": round(ba_all, 4),
            "control_accept_counts": control_fp,
            "one_sided_separator": bool(sep),
            "gadget_max_abs_delta": round(max_delta, 4),
            "gadget_deltas": {g: {k: round(v, 4) for k, v in ds.items()} for g, ds in deltas.items()},
            "survives_controls_and_gadget": bool(sep and not gadget_fail),
        }
    return out


def evaluate(examples, predictions, aux):
    pred_by_id = {p["example_id"]: p for p in predictions}
    records = []
    for ex in examples:
        eid = ex["example_id"]
        p = pred_by_id[eid]
        truth = ex["truth"]
        records.append({
            "example_id": eid,
            "family": truth["family"],
            "role": truth["role"],
            "seed_index": truth["seed_index"],
            "truth": truth,
            "obs": p["obs"],
            "bounded_window": p["obs"].get("bounded_window", {}),
            "ideal_window": _ideal_window(p["obs"], truth["is_deterministic"]),
        })
    records.sort(key=lambda r: (r["family"], r["seed_index"]))

    per_family = {}
    for fam in POSITIVES + STERILE + BOUNDARY:
        sub = [r for r in records if r["family"] == fam]
        if not sub:
            continue
        per_family[fam] = {
            "role": sub[0]["role"],
            "n": len(sub),
            "composite_accepts": sum(1 for r in sub if r["obs"]["composite"]),
            "slope_mean": round(sum(r["obs"]["slope"] for r in sub) / len(sub), 4),
            "h12_mean": round(sum(r["obs"]["h12"] for r in sub) / len(sub), 2),
            "I_inc_mean": round(sum(r["obs"]["I_inc"] for r in sub) / len(sub), 4),
            "C_ess_mean": round(sum(r["obs"]["C_ess"] for r in sub) / len(sub), 4),
            "h_by_H_mean": {H: round(sum(r["obs"]["h_by_H"][H] for r in sub) / len(sub), 2)
                            for H in HORIZONS},
            "N_types_by_H_mean": {H: round(sum(r["obs"]["N_types_by_H"][H] for r in sub) / len(sub), 2)
                                  for H in HORIZONS},
            "bounded_g2_pass": sum(1 for r in sub if r["bounded_window"].get("g2_pass")),
            "bounded_novelty_pass": sum(1 for r in sub if r["bounded_window"].get("novelty_pass")),
            "bounded_learnability_pass": sum(1 for r in sub if r["bounded_window"].get("learnability_pass")),
            "ideal_novelty_pass": sum(1 for r in sub if r["ideal_window"]["novelty_pass"]),
            "ideal_learnability_pass": sum(1 for r in sub if r["ideal_window"]["learnability_pass"]),
            "ideal_g2_pass": sum(1 for r in sub if r["ideal_window"]["g2_pass"]),
        }

    pos_r = [r for r in records if r["role"] == "positive"]
    neg_r = [r for r in records if r["role"] == "sterile"]
    tpr = sum(1 for r in pos_r if r["obs"]["composite"]) / len(pos_r) if pos_r else 0.0
    tnr = sum(1 for r in neg_r if not r["obs"]["composite"]) / len(neg_r) if neg_r else 0.0
    ba = 0.5 * (tpr + tnr)
    n_eff = len(pos_r) + len(neg_r)
    ba_ci_low = wilson_lower(round(ba * n_eff), n_eff)

    # random baseline for composite BA over the same class counts
    rng = random.Random(12345)
    draws = []
    for _ in range(2000):
        tp = sum(1 for _ in pos_r if rng.random() < 0.5) / len(pos_r)
        tn = sum(1 for _ in neg_r if rng.random() < 0.5) / len(neg_r)
        draws.append(0.5 * (tp + tn))
    draws.sort()

    sterile_false_accept = {f: per_family[f]["composite_accepts"]
                            for f in STERILE if f in per_family}
    control_refutation = [f for f, c in sterile_false_accept.items() if c >= 36]
    composite_support = (
        all(per_family[f]["composite_accepts"] >= 36 for f in POSITIVES)
        and all(per_family[f]["composite_accepts"] <= 4 for f in STERILE)
        and ba >= 0.90 and ba_ci_low >= 0.75
    )

    scalar_table = _scalar_eval(records, aux)
    scalar_refutations = [S for S in SCALARS if scalar_table[S]["survives_controls_and_gadget"]]
    all_scalars_ok = all(
        (not scalar_table[S]["one_sided_separator"]) or scalar_table[S]["gadget_max_abs_delta"] > DELTA
        for S in SCALARS)

    # H-GEN-F checks
    f_checks = {}
    for fam in STERILE:
        sub = [r for r in records if r["family"] == fam]
        if not sub:
            continue
        bound_ok = 0
        slope_after_8_ok = 0
        violations = 0
        for r in sub:
            h = r["obs"]["h_by_H"]
            nt = r["obs"]["N_types_by_H"]
            if all(h[H] <= nt[H] + 1 for H in HORIZONS):
                bound_ok += 1
            if any(h[H] >= nt[H] + 2 for H in HORIZONS):
                violations += 1
            if (h["12"] - h["8"]) / 4.0 <= 0.1:
                slope_after_8_ok += 1
        f_checks[fam] = {
            "h_le_Ntypes_plus_1": bound_ok, "h_ge_Ntypes_plus_2_violations": violations,
            "slope_after_8_le_0.1": slope_after_8_ok, "n": len(sub),
        }
    pos_f = {}
    for fam in POSITIVES:
        sub = [r for r in records if r["family"] == fam]
        pos_f[fam] = {
            "slope_ge_0.9": sum(1 for r in sub if r["obs"]["slope"] >= 0.9),
            "Ntypes_ge_H_all": sum(1 for r in sub if all(
                r["obs"]["N_types_by_H"][H] >= int(H) for H in HORIZONS)),
            "n": len(sub),
        }
    f_support = (all(v["h_ge_Ntypes_plus_2_violations"] == 0 for v in f_checks.values())
                 and all(v["slope_after_8_le_0.1"] >= 36 for v in f_checks.values())
                 and all(v["slope_ge_0.9"] >= 36 and v["Ntypes_ge_H_all"] >= 36
                         for v in pos_f.values()))
    f_refutation = [f for f, v in f_checks.items() if v["h_ge_Ntypes_plus_2_violations"] > 0]

    # H-GEN-O checks
    def fam_sub(fam):
        return [r for r in records if r["family"] == fam]
    tower = fam_sub("NEG-TOWER")
    c8 = fam_sub("POS-C8")
    enum = fam_sub("NEG-ENUM")
    noise = fam_sub("NEG-NOISE")
    o_support = {
        "tower_ideal_novelty_fail_40": sum(1 for r in tower if not r["ideal_window"]["novelty_pass"]),
        "tower_bounded_nov_pass": sum(1 for r in tower if r["bounded_window"]["novelty_pass"]),
        "tower_bounded_learn_pass": sum(1 for r in tower if r["bounded_window"]["learnability_pass"]),
        "tower_bounded_g2_pass": sum(1 for r in tower if r["bounded_window"]["g2_pass"]),
        "enum_ideal_novelty_fail_40": sum(1 for r in enum if not r["ideal_window"]["novelty_pass"]),
        "enum_bounded_g2_pass": sum(1 for r in enum if r["bounded_window"]["g2_pass"]),
        "c8_bounded_nov_pass": sum(1 for r in c8 if r["bounded_window"]["novelty_pass"]),
        "c8_bounded_learn_pass": sum(1 for r in c8 if r["bounded_window"]["learnability_pass"]),
        "c8_bounded_g2_pass": sum(1 for r in c8 if r["bounded_window"]["g2_pass"]),
        "noise_bounded_nov_pass": sum(1 for r in noise if r["bounded_window"]["novelty_pass"]),
        "noise_bounded_learn_fail": sum(1 for r in noise if not r["bounded_window"]["learnability_pass"]),
        "tower_observer_disagreement": sum(
            1 for r in tower if r["ideal_window"]["g2_pass"] != r["bounded_window"]["g2_pass"]),
        "tower_c8_same_verdict_pair": sum(
            1 for rt, rc in zip(tower, c8)
            if (rt["ideal_window"]["g2_pass"], rt["bounded_window"]["g2_pass"])
            == (rc["ideal_window"]["g2_pass"], rc["bounded_window"]["g2_pass"])),
    }
    o_support_pass = (
        o_support["tower_ideal_novelty_fail_40"] == len(tower)
        and o_support["tower_bounded_g2_pass"] >= 36
        and o_support["tower_observer_disagreement"] >= 36
        and o_support["noise_bounded_nov_pass"] >= 36
        and o_support["noise_bounded_learn_fail"] >= 36
        and o_support["c8_bounded_g2_pass"] >= 36
    )
    o_refutation = o_support["tower_c8_same_verdict_pair"] >= 36

    verdicts = {
        "H-GEN-D": ("refuted" if (control_refutation or scalar_refutations)
                    else ("supported" if (composite_support and all_scalars_ok) else "inconclusive")),
        "H-GEN-F": ("refuted" if f_refutation
                    else ("supported" if f_support else "inconclusive")),
        "H-GEN-O": ("refuted" if o_refutation
                    else ("supported" if o_support_pass else "inconclusive")),
    }

    honest_misses = []
    if control_refutation:
        honest_misses.append(f"sterile controls pass composite: {control_refutation}")
    if scalar_refutations:
        honest_misses.append(f"scalars survive controls+gadget: {scalar_refutations}")
    if not composite_support:
        honest_misses.append("H-GEN-D composite support thresholds not met")
    if not f_support:
        honest_misses.append("H-GEN-F support thresholds not met")
    if not o_support_pass:
        honest_misses.append("H-GEN-O support thresholds not met (see o_support counts)")

    return {
        "n_examples": len(records),
        "per_family": per_family,
        "composite_certificate": {
            "definition": "(slope>=0.9) & (N_types(H)>=H all H) & (I_inc>=0.9) & (C_ess=1.0)",
            "true_positive_rate": round(tpr, 4),
            "true_negative_rate": round(tnr, 4),
            "balanced_accuracy": round(ba, 4),
            "balanced_accuracy_ci_low": round(ba_ci_low, 4),
            "sterile_false_accept_counts": sterile_false_accept,
            "boundary_tower_accepts": per_family.get("NEG-TOWER", {}).get("composite_accepts", 0),
            "support_thresholds_met": bool(composite_support),
            "refutation": control_refutation,
        },
        "scalars": scalar_table,
        "scalar_refutations": scalar_refutations,
        "all_scalars_fail_control_or_gadget": bool(all_scalars_ok),
        "gadget_inflation": aux.get("gadget", {}),
        "random_baseline_composite": {
            "n_draws": 2000, "fair_coin_mean": round(sum(draws) / len(draws), 4),
            "q025": round(draws[50], 4), "q975": round(draws[1949], 4),
            "majority_class_bal_acc": 0.5,
        },
        "H_GEN_F": {"checks": f_checks, "positives": pos_f,
                    "support_thresholds_met": bool(f_support), "refutation": f_refutation},
        "H_GEN_O": {"support_counts": o_support, "support_thresholds_met": bool(o_support_pass),
                    "refutation": bool(o_refutation)},
        "verdicts": verdicts,
        "honest_misses": honest_misses,
        "blinding_diagnostic": aux.get("blinding", {}),
    }
