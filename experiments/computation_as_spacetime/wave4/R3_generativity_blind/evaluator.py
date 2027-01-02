"""R3 evaluator (Wave 4).

Receives observer features and hidden truth AFTER features are frozen. Never imports generator.
Computes pre-registered bands, scalars, baselines and misses.
"""

import math
import random

from observer import certificate

POS = ["POS-ACCUM-XOR", "POS-ACCUM-ROT", "POS-ACCUM-CMP"]
CTRL = ["NEG-2CYC", "NEG-DUP", "NEG-NOISE", "NEG-FSM", "NEG-TOWER", "NEG-REPAIR"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def ideal_g2(family):
    """Observer class O_ideal: exact generator-aware predictor.
    deterministic families -> loss 0 everywhere; NEG-NOISE -> ln2 everywhere.
    """
    if family == "NEG-NOISE":
        novelty_delta = 128 * math.log(2.0)
        learn_delta = 0.0
    else:
        novelty_delta = 0.0
        learn_delta = 0.0
    novelty = novelty_delta > 0.5
    learn = learn_delta > 0.10
    return {
        "ideal_novelty_delta": novelty_delta,
        "ideal_learn_delta": learn_delta,
        "ideal_novelty_pass": bool(novelty),
        "ideal_learn_pass": bool(learn),
        "ideal_G2": int(bool(novelty and learn)),
    }


AXES = [
    ("axis1_new_late", "a1_new_late"),
    ("axis2_incorporation", "a2_incorporation"),
    ("axis4_nonperiodic", "a4_nonperiodic"),
    ("axis5_G2", "a5_G2"),
]


def evaluate(features, truth, blinding, n_random=200, B_perm=1000, perm_seed=12345):
    assert len(features) == len(truth)
    for f, t in zip(features, truth):
        f["_family"] = t["family"]
        f["_positive"] = t["positive"]
        f["_kind"] = t["kind"]
        f["_seed"] = t["seed"]
        f["_gadget"] = t["gadget"]
        f["_k"] = t["k"]
        f["_cert"] = certificate(f)
        f.update(ideal_g2(t["family"]))

    main = [f for f in features if f["_kind"] == "main"]
    by_fam = {fam: [f for f in main if f["_family"] == fam] for fam in POS + CTRL}

    # ---- per-family summaries ----
    fam_summary = {}
    for fam in POS + CTRL:
        fs = by_fam[fam]
        n = len(fs)
        acc = sum(1 for f in fs if f["_cert"])
        fam_summary[fam] = {
            "n": n,
            "certificate_accepted": acc,
            "certificate_rate": acc / n if n else 0.0,
            "mean_axes": {
                "a1_new_late": mean([f["a1_new_late"] for f in fs]),
                "a2_incorporation": mean([f["a2_incorporation"] for f in fs]),
                "a3_persistence": mean([f["a3_persistence"] for f in fs]),
                "a4_nonperiodic": mean([f["a4_nonperiodic"] for f in fs]),
                "a5_G2": mean([f["a5_G2"] for f in fs]),
                "a5_novelty_delta": mean([f["a5_novelty_delta"] for f in fs]),
                "a5_learn_delta": mean([f["a5_learn_delta"] for f in fs]),
            },
            "learner_G2_pass": sum(1 for f in fs if f["a5_G2"]),
            "ideal_G2_pass": sum(1 for f in fs if f["ideal_G2"]),
            "disagreement_ideal_fail_learner_pass": sum(
                1 for f in fs if f["ideal_G2"] == 0 and f["a5_G2"] == 1
            ),
            "state_growth_pass": sum(1 for f in fs if f["state_growth"]),
        }

    pos_main = [f for f in main if f["_positive"]]
    ctrl_main = [f for f in main if not f["_positive"]]
    n_pos, n_ctrl = len(pos_main), len(ctrl_main)
    pos_acc = sum(1 for f in pos_main if f["_cert"])
    ctrl_acc = sum(1 for f in ctrl_main if f["_cert"])
    tpr = pos_acc / n_pos
    tnr = (n_ctrl - ctrl_acc) / n_ctrl
    ba = 0.5 * (tpr + tnr)
    pooled_acc = (pos_acc + (n_ctrl - ctrl_acc)) / (n_pos + n_ctrl)
    pooled_wilson = wilson(pos_acc + (n_ctrl - ctrl_acc), n_pos + n_ctrl)

    # ---- B1 positives ----
    b1_conditions = {
        "each_positive_family_ge_18_of_20": all(
            fam_summary[f]["certificate_accepted"] >= 18 for f in POS
        ),
        "aggregate_positives_ge_57_of_60": pos_acc >= 57,
    }
    b1 = all(b1_conditions.values())

    # ---- B2 sterile controls ----
    b2_conditions = {
        "each_control_le_1_of_20": all(
            fam_summary[f]["certificate_accepted"] <= 1 for f in CTRL
        ),
        "aggregate_controls_le_2_of_120": ctrl_acc <= 2,
    }
    b2 = all(b2_conditions.values())

    # ---- B3 observer-relative G2 / non-saturation ----
    b3_conditions = {
        "ideal_G2_pass_le_1_of_20_each_family": all(
            fam_summary[f]["ideal_G2_pass"] <= 1 for f in POS + CTRL
        ),
        "learner_G2_ge_18_of_20_each_positive": all(
            fam_summary[f]["learner_G2_pass"] >= 18 for f in POS
        ),
        "learner_G2_tower_ge_15_of_20": fam_summary["NEG-TOWER"]["learner_G2_pass"] >= 15,
        "learner_G2_noise_fail_le_2_of_20": fam_summary["NEG-NOISE"]["learner_G2_pass"] <= 2,
        "disagreement_ge_18_each_positive": all(
            fam_summary[f]["disagreement_ideal_fail_learner_pass"] >= 18 for f in POS
        ),
        "disagreement_tower_ge_15": fam_summary["NEG-TOWER"]["disagreement_ideal_fail_learner_pass"] >= 15,
        "state_growth_ge_19_of_20_positives": all(
            fam_summary[f]["state_growth_pass"] >= 19 for f in POS
        ),
        "no_state_shrink_any_main_record": all(
            f["state_256"] >= f["state_128"] for f in main
        ),
    }
    b3 = all(b3_conditions.values())

    # ---- B4 scalars / single-axis insufficiency ----
    scalars = {}
    axis_preds = {
        "axis1_new_late": lambda f: f["a1_new_late"] >= 0.0625,
        "axis2_incorporation": lambda f: f["a2_incorporation"] >= 0.25,
        "axis4_nonperiodic": lambda f: f["a4_nonperiodic"] == 1,
        "axis5_G2": lambda f: f["a5_G2"] == 1,
        "sum_equal_weight_axes124_diag_thresh1.5": lambda f: (
            f["a1_new_late"] + f["a2_incorporation"] + f["a4_nonperiodic"] >= 1.5
        ),
    }
    for name, pred in axis_preds.items():
        pacc = sum(1 for f in pos_main if pred(f))
        cacc = sum(1 for f in ctrl_main if pred(f))
        sba = 0.5 * (pacc / n_pos + (n_ctrl - cacc) / n_ctrl)
        scalars[name] = {
            "positive_accept_rate": pacc / n_pos,
            "control_accept_rate": cacc / n_ctrl,
            "balanced_accuracy": sba,
            "control_accepted_by_family": {
                fam: sum(1 for f in by_fam[fam] if pred(f)) for fam in CTRL
            },
            "tower_accepted": sum(1 for f in by_fam["NEG-TOWER"] if pred(f)),
        }
    single_separator = [
        k for k, v in scalars.items()
        if v["balanced_accuracy"] >= 0.95 and v["control_accept_rate"] == 0.0
    ]
    b4_conditions = {
        "no_single_axis_full_separator": len(single_separator) == 0,
        "a5_G2_alone_accepts_tower": scalars["axis5_G2"]["tower_accepted"] > 0,
    }
    b4 = all(b4_conditions.values())

    # ---- B5 blinding ----
    b5_conditions = {
        "zero_forbidden_metadata": blinding["forbidden_violations"] == 0,
        "zero_schema_variation": blinding["schema_variation"] == 0,
        "metadata_classifier_ba_le_0.60": blinding["metadata_classifier_ba"] <= 0.60,
        "shuffled_token_positive_accept_le_0.10": blinding["shuffle_positive_accept_rate"] <= 0.10,
    }
    b5 = all(b5_conditions.values())

    # ---- B6 baselines ----
    rng = random.Random(perm_seed)
    labels = [f["_positive"] for f in main]
    preds = [f["_cert"] for f in main]
    perm_ge = 0
    for _ in range(B_perm):
        sh = labels[:]
        rng.shuffle(sh)
        tp = sum(1 for p, y in zip(preds, sh) if p and y)
        tn = sum(1 for p, y in zip(preds, sh) if (not p) and (not y))
        pba = 0.5 * (tp / n_pos + tn / n_ctrl)
        if pba >= ba:
            perm_ge += 1
    perm_p = (perm_ge + 1) / (B_perm + 1)

    frng = random.Random(777)
    coin_acc = 0
    for _ in range(n_random):
        toks = [frng.getrandbits(1) for _ in range(256)]
        from observer import observe_record
        feat = observe_record({"format": "blind_binary_transcript_v1", "tokens": toks})
        if certificate(feat):
            coin_acc += 1
    coin_rate = coin_acc / n_random
    coin_ci = wilson(coin_acc, n_random)

    b6_conditions = {
        "balanced_accuracy_ge_0.95": ba >= 0.95,
        "wilson_lower_ge_0.85": pooled_wilson[0] >= 0.85,
        "permutation_p_lt_0.001": perm_p < 0.001,
        "fair_coin_false_accept_le_0.05": coin_rate <= 0.05,
    }
    b6 = all(b6_conditions.values())

    # ---- B7 gadget inflation ----
    gadget_only = [f for f in features if f["_kind"] == "gadget_only"]
    g_only_acc = sum(1 for f in gadget_only if f["_cert"])
    pos_inf = [f for f in features if f["_kind"] == "gadget_inflated"]
    ctrl_inf = [f for f in features if f["_kind"] == "control_gadget_inflated"]

    pos_inf_rates = {}
    for fam in POS:
        for k in (1, 2, 4):
            for g in ("alt", "noise"):
                sel = [f for f in pos_inf if f["_family"] == fam and f["_k"] == k and f["_gadget"] == g]
                acc = sum(1 for f in sel if f["_cert"])
                pos_inf_rates[f"{fam}|k={k}|{g}"] = {"n": len(sel), "accepted": acc}

    ctrl_inf_rates = {}
    for fam in CTRL:
        for k in (1, 2, 4):
            sel = [f for f in ctrl_inf if f["_family"] == fam and f["_k"] == k]
            acc = sum(1 for f in sel if f["_cert"])
            ctrl_inf_rates[f"{fam}|k={k}"] = {"n": len(sel), "accepted": acc}

    # mean axis change vs matched main positive seeds
    main_by_key = {(f["_family"], f["_seed"]): f for f in pos_main}
    axis_deltas = {}
    max_mean_delta = -1e9
    for label, akey in AXES:
        deltas = []
        for f in pos_inf:
            base_val = main_by_key[(f["_family"], f["_seed"])][akey]
            deltas.append(f[akey] - base_val)
        md = mean(deltas)
        axis_deltas[akey] = {"mean_delta": md, "max_record_delta": max(deltas), "min_record_delta": min(deltas)}
        max_mean_delta = max(max_mean_delta, md)

    b7_conditions = {
        "sterile_gadget_only_le_2_of_40": g_only_acc <= 2,
        "inflated_positives_ge_18_of_20_each": all(
            v["accepted"] >= 18 for v in pos_inf_rates.values()
        ),
        "inflated_controls_le_2_of_40_each_family_k": all(
            v["accepted"] <= 2 for v in ctrl_inf_rates.values()
        ),
        "max_mean_axis_increase_le_0.05": max_mean_delta <= 0.05,
    }
    b7 = all(b7_conditions.values())

    bands = {
        "B1_positives": {"passed": b1, "conditions": b1_conditions,
                         "observed": {"positives_accepted": pos_acc, "of": n_pos}},
        "B2_sterile_controls": {"passed": b2, "conditions": b2_conditions,
                                "observed": {"controls_accepted": ctrl_acc, "of": n_ctrl}},
        "B3_observer_relative_G2": {"passed": b3, "conditions": b3_conditions},
        "B4_non_scalar_insufficiency": {"passed": b4, "conditions": b4_conditions,
                                        "single_axis_full_separators": single_separator},
        "B5_blinding": {"passed": b5, "conditions": b5_conditions, "observed": blinding},
        "B6_baselines": {"passed": b6, "conditions": b6_conditions,
                         "observed": {"balanced_accuracy": ba, "pooled_accuracy": pooled_acc,
                                      "wilson_lower": pooled_wilson[0], "wilson_upper": pooled_wilson[1],
                                      "permutation_p": perm_p,
                                      "fair_coin_false_accept_rate": coin_rate,
                                      "fair_coin_wilson_upper": coin_ci[1],
                                      "majority_class_baseline_ba": 0.50}},
        "B7_gadget_inflation": {"passed": b7, "conditions": b7_conditions,
                                "sterile_gadget_only_accepted": g_only_acc,
                                "inflated_positive_rates": pos_inf_rates,
                                "inflated_control_rates": ctrl_inf_rates,
                                "axis_mean_deltas": axis_deltas},
    }

    # ---- misses ----
    misses = []
    for bname, bd in bands.items():
        if not bd["passed"]:
            failed = [c for c, ok in bd["conditions"].items() if not ok]
            for c in failed:
                obs = bd.get("observed", {})
                extra = ""
                if bname == "B3_observer_relative_G2":
                    extra = "; learner_G2=" + str({f: fam_summary[f]["learner_G2_pass"] for f in POS + CTRL}) + \
                            "; ideal_G2=" + str({f: fam_summary[f]["ideal_G2_pass"] for f in POS + CTRL}) + \
                            "; disagreement=" + str({f: fam_summary[f]["disagreement_ideal_fail_learner_pass"] for f in POS + CTRL}) + \
                            "; state_growth=" + str(sum(1 for f in main if f["state_growth"])) + "/" + str(len(main))
                elif bname == "B4_non_scalar_insufficiency":
                    extra = "; scalar_table=" + str({k: (round(v["balanced_accuracy"], 3), v["control_accept_rate"], v["tower_accepted"]) for k, v in scalars.items()})
                elif bname == "B7_gadget_inflation":
                    extra = "; inflated_pos_rates=" + str({k: v["accepted"] for k, v in pos_inf_rates.items()}) + \
                            "; inflated_ctrl_rates=" + str({k: v["accepted"] for k, v in ctrl_inf_rates.items()}) + \
                            "; axis_mean_deltas=" + str({k: round(v["mean_delta"], 4) for k, v in axis_deltas.items()})
                misses.append(f"{bname}.{c}: FAILED{('; observed=' + str(obs)) if obs else ''}{extra}")

    return {
        "n_records": len(features),
        "n_main": len(main),
        "n_positive_main": n_pos,
        "n_control_main": n_ctrl,
        "family_summary": fam_summary,
        "certificate": {
            "positive_accepted": pos_acc,
            "control_accepted": ctrl_acc,
            "balanced_accuracy": ba,
            "pooled_accuracy": pooled_acc,
            "wilson_95": list(pooled_wilson),
            "permutation_p": perm_p,
        },
        "scalar_table": scalars,
        "random_baselines": {
            "fair_coin_n": n_random,
            "fair_coin_false_accept": coin_acc,
            "fair_coin_rate": coin_rate,
            "fair_coin_wilson_95": list(coin_ci),
            "majority_class_ba": 0.50,
            "analytic_uniform_chance": 0.50,
        },
        "bands": bands,
        "misses": misses,
        "all_bands_passed": all(b["passed"] for b in bands.values()),
    }
