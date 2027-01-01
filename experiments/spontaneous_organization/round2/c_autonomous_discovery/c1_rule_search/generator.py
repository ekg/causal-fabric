"""Role G (Generator) -- Round 2 Program C blinded homogeneous-world rule search.

Builds the exhaustive H360 swap-equivariant binary pair-kernel class, selects a
pre-registered outcome-independent held-out query split, and writes anonymous
public world cards (local kernels, n, interaction kind, event law only).  No
initial configuration target, root, role, shape, rule name, or outcome label
appears in the public data.  The generator does not compute any long-run
behavior or score any world.

Public outputs : data/public/worlds.json, data/public/calibration.json
Private output : data/private/hidden.json, data/private/generator_validation.json
"""
from __future__ import annotations

import hashlib
import itertools
import json
import random
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PUBLIC = DATA / "public"
PRIVATE = DATA / "private"

HOLDOUT_SEED = "round2-c1-holdout-v1"
QUERY_RULE_COUNT = 90
TRAIN_SIZES = (4, 5)
QUERY_SIZES = (4, 5, 6)
CONTROL_SIZES = (4, 5, 6)
FABRICS = ("complete", "cycle")
Q = (0, 1)

Pair = Tuple[int, int]
Kernel = Dict[Pair, Dict[Pair, Fraction]]


def frac_s(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


# ---------------------------------------------------------------------------
# H360 syntactic enumeration
# ---------------------------------------------------------------------------

def equal_options(a: int) -> List[Dict[Pair, Fraction]]:
    """Six symmetric outcome distributions for an equal input pair (a,a).

    Unordered outcome categories: same=(a,a), other=(b,b), split={(a,b),(b,a)}
    with total split probability spread equally over the two ordered outputs.
    """
    b = 1 - a
    same = (a, a)
    other = (b, b)
    split_ordered = ((a, b), (b, a))
    h = Fraction(1, 2)

    def dist(same_w=Fraction(0), other_w=Fraction(0), split_w=Fraction(0)):
        d: Dict[Pair, Fraction] = {}
        if same_w:
            d[same] = same_w
        if other_w:
            d[other] = other_w
        if split_w:
            d[split_ordered[0]] = split_w * h
            d[split_ordered[1]] = split_w * h
        return d

    return [
        dist(same_w=Fraction(1)),
        dist(other_w=Fraction(1)),
        dist(split_w=Fraction(1)),
        dist(same_w=h, other_w=h),
        dist(same_w=h, split_w=h),
        dist(other_w=h, split_w=h),
    ]


def mixed_options() -> List[Dict[Pair, Fraction]]:
    """Ten outcome distributions for ordered mixed input (0,1)."""
    outcomes = [(0, 0), (1, 1), (0, 1), (1, 0)]  # 00, 11, stay, swap
    h = Fraction(1, 2)
    out: List[Dict[Pair, Fraction]] = []
    for o in outcomes:
        out.append({o: Fraction(1)})
    for i in range(4):
        for j in range(i + 1, 4):
            out.append({outcomes[i]: h, outcomes[j]: h})
    return out


EQ0 = equal_options(0)
EQ1 = equal_options(1)
MIX = mixed_options()
assert len(EQ0) == 6 and len(EQ1) == 6 and len(MIX) == 10


def make_kernel(e0: int, e1: int, m: int) -> Kernel:
    K: Kernel = {
        (0, 0): dict(EQ0[e0]),
        (1, 1): dict(EQ1[e1]),
        (0, 1): dict(MIX[m]),
    }
    # Swap equivariance: K((1,0),(c,d)) = K((0,1),(d,c)).
    K[(1, 0)] = {(d, c): p for (c, d), p in MIX[m].items()}
    return K


def rule_id(e0: int, e1: int, m: int) -> str:
    return f"H360:e0={e0}:e1={e1}:mix={m}"


def is_g36(e0: int, e1: int, m: int) -> bool:
    # G36: equal actions S=same:1 (0), F=other:1 (1), X=split:1 (2);
    # mixed actions copy0=00:1 (0), copy1=11:1 (1), stay (2), swap (3).
    return e0 in (0, 1, 2) and e1 in (0, 1, 2) and m in (0, 1, 2, 3)


def all_rules() -> List[Dict]:
    rules = []
    idx = 0
    for e0 in range(6):
        for e1 in range(6):
            for m in range(10):
                K = make_kernel(e0, e1, m)
                rules.append(
                    {
                        "index": idx,
                        "rule_id": rule_id(e0, e1, m),
                        "params": {"eq0": e0, "eq1": e1, "mix": m},
                        "kernel": K,
                        "is_g36": is_g36(e0, e1, m),
                    }
                )
                idx += 1
    assert len(rules) == 360
    assert sum(r["is_g36"] for r in rules) == 36
    return rules


# ---------------------------------------------------------------------------
# Controls
# ---------------------------------------------------------------------------

def control_kernels() -> Dict[str, Tuple[Kernel, str]]:
    h = Fraction(1, 2)
    q = Fraction(1, 4)
    reset_row = {(0, 0): q, (0, 1): q, (1, 0): q, (1, 1): q}
    reset = {(a, b): dict(reset_row) for a in Q for b in Q}
    return {
        "identity": (make_kernel(0, 0, 2), "static identity pair kernel (H360)"),
        "random_reset": (reset, "pure pair-reset noise, input-independent uniform outputs (outside H360)"),
        "voter": (make_kernel(0, 0, 4), "voter/consensus pair kernel (H360 outside G36)"),
        "split_anti": (make_kernel(2, 2, 2), "G36 XX-stay local split anti-alignment rule"),
        "flipboth": (make_kernel(1, 1, 2), "G36 FF-stay deterministic equal-pair flip"),
        "constant0": (make_kernel(0, 1, 0), "deterministic consensus-to-0 extinction kernel (H360)"),
    }


# ---------------------------------------------------------------------------
# Serialization and basic syntax validation (no dynamics)
# ---------------------------------------------------------------------------

def kernel_json(K: Kernel) -> Dict[str, Dict[str, str]]:
    out: Dict[str, Dict[str, str]] = {}
    for a in Q:
        for b in Q:
            row = K[(a, b)]
            out[f"{a},{b}"] = {
                f"{c},{d}": frac_s(p)
                for (c, d), p in sorted(row.items())
                if p != 0
            }
    return out


def validate_kernel_syntax(K: Kernel) -> Dict[str, int]:
    row_bad = 0
    swap_bad = 0
    for a in Q:
        for b in Q:
            row = K[(a, b)]
            if sum(row.values()) != 1 or any(p < 0 for p in row.values()):
                row_bad += 1
            for (c, d), p in row.items():
                if K[(b, a)].get((d, c), Fraction(0)) != p:
                    swap_bad += 1
    return {"row_sum_violations": row_bad, "swap_equivariance_violations": swap_bad}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def public_card(n: int, fabric: str, K: Kernel) -> Dict:
    return {
        "n": n,
        "interaction": fabric,
        "event_law": "uniform_edges",
        "alphabet": [0, 1],
        "local_kernel": kernel_json(K),
    }


def generate() -> Dict:
    PUBLIC.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)

    rules = all_rules()

    # Outcome-independent held-out split: sort by SHA256(seed|rule_id).
    ranked = sorted(
        rules,
        key=lambda r: (
            sha256_text(HOLDOUT_SEED + "|" + r["rule_id"]),
            r["rule_id"],
        ),
    )
    query_ids = {r["rule_id"] for r in ranked[:QUERY_RULE_COUNT]}
    for r in rules:
        r["split"] = "query" if r["rule_id"] in query_ids else "train"

    controls = control_kernels()

    cards: List[Dict] = []

    # Train rule cards: n in {4,5}, both fabrics.  No labels/outcomes.
    for r in rules:
        if r["split"] != "train":
            continue
        for fabric in FABRICS:
            for n in TRAIN_SIZES:
                cards.append(
                    {
                        "split": "train",
                        "kind": "train_rule",
                        "rule_id": r["rule_id"],
                        "n": n,
                        "interaction": fabric,
                        "card": public_card(n, fabric, r["kernel"]),
                    }
                )

    # Held-out query rule cards: n in {4,5,6}, both fabrics.
    for r in rules:
        if r["split"] != "query":
            continue
        for fabric in FABRICS:
            for n in QUERY_SIZES:
                cards.append(
                    {
                        "split": "query",
                        "kind": "heldout_rule",
                        "rule_id": r["rule_id"],
                        "n": n,
                        "interaction": fabric,
                        "card": public_card(n, fabric, r["kernel"]),
                    }
                )

    # Control cards are mixed into query split, unlabeled publicly.
    for cname, (K, _desc) in controls.items():
        for fabric in FABRICS:
            for n in CONTROL_SIZES:
                cards.append(
                    {
                        "split": "query",
                        "kind": "control",
                        "control": cname,
                        "n": n,
                        "interaction": fabric,
                        "card": public_card(n, fabric, K),
                    }
                )

    # Shuffle cards deterministically into anonymous world ids.
    rng = random.Random(int(hashlib.sha256(("shuffle-v1|" + HOLDOUT_SEED).encode()).hexdigest()[:16], 16))
    rng.shuffle(cards)
    public_worlds = []
    hidden_worlds = []
    control_world_ids: Dict[str, List[str]] = {name: [] for name in controls}
    for i, c in enumerate(cards):
        wid = f"w{i:04d}"
        card = dict(c["card"])
        card["id"] = wid
        card["split"] = c["split"]
        public_worlds.append(card)
        entry = {
            "id": wid,
            "split": c["split"],
            "kind": c["kind"],
            "n": c["n"],
            "interaction": c["interaction"],
        }
        if "rule_id" in c:
            entry["rule_id"] = c["rule_id"]
        if "control" in c:
            entry["control"] = c["control"]
            control_world_ids[c["control"]].append(wid)
        hidden_worlds.append(entry)

    worlds_payload = {
        "protocol": "round2_c1_blinded_homogeneous_rule_search",
        "description": "Anonymous public world cards. Local kernel, n and declared supplied interaction kind only; no rule names, no target shapes, no outcome labels.",
        "n_world_cards": len(public_worlds),
        "train_card_count": sum(1 for w in public_worlds if w["split"] == "train"),
        "query_card_count": sum(1 for w in public_worlds if w["split"] == "query"),
        "worlds": public_worlds,
    }
    (PUBLIC / "worlds.json").write_text(
        json.dumps(worlds_payload, indent=2, sort_keys=True) + "\n"
    )

    # Public calibration pair: hand-designed known controls for instrument check.
    K_id = controls["identity"][0]
    K_reset = controls["random_reset"][0]
    calibration = {
        "description": "Two hand-designed calibration worlds for instrument validation only; they are not scored as held-out discoveries.",
        "worlds": [
            {
                "id": "cal_identity",
                "n": 4,
                "interaction": "complete",
                "event_law": "uniform_edges",
                "alphabet": [0, 1],
                "local_kernel": kernel_json(K_id),
                "calibration_label": "static_identity",
                "expected_coarse": {
                    "iid_uniform": {
                        "frozen_only": True,
                        "micro_active_positive": False,
                        "sink_scc_count": 3,
                    },
                    "all0": {
                        "frozen_only": True,
                        "micro_active_positive": False,
                        "sink_scc_count": 3,
                    },
                },
            },
            {
                "id": "cal_random_reset",
                "n": 4,
                "interaction": "complete",
                "event_law": "uniform_edges",
                "alphabet": [0, 1],
                "local_kernel": kernel_json(K_reset),
                "calibration_label": "pure_pair_reset_noise",
                "expected_coarse": {
                    "iid_uniform": {
                        "frozen_only": False,
                        "micro_active_positive": True,
                        "uniform_stationary": True,
                        "expected_spatial_order": "0/1",
                    },
                    "all0": {
                        "frozen_only": False,
                        "micro_active_positive": True,
                        "uniform_stationary": True,
                        "expected_spatial_order": "0/1",
                    },
                },
            },
        ],
    }
    (PUBLIC / "calibration.json").write_text(
        json.dumps(calibration, indent=2, sort_keys=True) + "\n"
    )

    # Private truth/hidden specification; no outcome profiles precomputed.
    hidden = {
        "protocol": "round2_c1_blinded_homogeneous_rule_search",
        "holdout_seed": HOLDOUT_SEED,
        "query_rule_count": QUERY_RULE_COUNT,
        "train_sizes": list(TRAIN_SIZES),
        "query_sizes": list(QUERY_SIZES),
        "control_sizes": list(CONTROL_SIZES),
        "rules": [
            {
                "index": r["index"],
                "rule_id": r["rule_id"],
                "params": r["params"],
                "kernel": kernel_json(r["kernel"]),
                "is_g36": r["is_g36"],
                "split": r["split"],
            }
            for r in rules
        ],
        "controls": {
            name: {"kernel": kernel_json(K), "description": desc}
            for name, (K, desc) in controls.items()
        },
        "worlds": hidden_worlds,
        "query_world_ids": [w["id"] for w in hidden_worlds if w["split"] == "query"],
        "control_world_ids": control_world_ids,
    }
    (PRIVATE / "hidden.json").write_text(
        json.dumps(hidden, indent=2, sort_keys=True) + "\n"
    )

    # Syntax-only validation; no dynamical outcomes are computed by Generator.
    syntax = {"row_sum_violations": 0, "swap_equivariance_violations": 0}
    for r in rules:
        v = validate_kernel_syntax(r["kernel"])
        syntax["row_sum_violations"] += v["row_sum_violations"]
        syntax["swap_equivariance_violations"] += v["swap_equivariance_violations"]
    for K, _ in controls.values():
        v = validate_kernel_syntax(K)
        syntax["row_sum_violations"] += v["row_sum_violations"]
        syntax["swap_equivariance_violations"] += v["swap_equivariance_violations"]

    validation = {
        "role": "generator",
        "rule_count": len(rules),
        "g36_subset_count": sum(r["is_g36"] for r in rules),
        "query_rule_count": len(query_ids),
        "train_rule_count": len(rules) - len(query_ids),
        "control_kernel_count": len(controls),
        "world_card_count": len(public_worlds),
        "train_card_count": worlds_payload["train_card_count"],
        "query_card_count": worlds_payload["query_card_count"],
        "syntax_checks": syntax,
        "dynamical_outcomes_computed_by_generator": False,
        "public_worlds_sha256": sha256_file(PUBLIC / "worlds.json"),
        "public_calibration_sha256": sha256_file(PUBLIC / "calibration.json"),
        "private_hidden_sha256": sha256_file(PRIVATE / "hidden.json"),
    }
    (PRIVATE / "generator_validation.json").write_text(
        json.dumps(validation, indent=2, sort_keys=True) + "\n"
    )
    return validation


if __name__ == "__main__":
    print(json.dumps(generate(), indent=2, sort_keys=True))
