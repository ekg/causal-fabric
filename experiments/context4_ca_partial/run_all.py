"""Deterministic generator for lane 3 (Round 4) CA partial-observation results."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.contextual_ca import core
from experiments.context4_ca_partial import replacement as rp

LANE_DIR = Path(__file__).resolve().parent
DATA_DIR = LANE_DIR / "data"
ALL_RULES = list(range(256))
CURATED_RULES = [0, 18, 30, 45, 54, 60, 90, 102, 110, 150, 170, 204, 240, 255]
OPEN_TRACE_MODES = ("pair", "left", "right", "parity", "none")
OPEN_FINAL_MODES = ("full", "parity", "site0", "siteR", "none")
RING_OBS_MODES = ("full", "parity", "site0", "ends", "none")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _scan_trajectory_context(
    name: str,
    description: dict,
    trajectories_by_rule: dict,
    w: int,
    h: int,
    mode_pairs: list,
    rules: list,
    *,
    ring_observation_fns: bool = False,
    store_bit_gap_rules: bool = True,
) -> dict:
    """Exact prescribed-trajectory scan of arbitrary vs contextual quotient."""
    by_mode = {}
    total_checks = 0
    total_any = 0
    total_bit = 0
    for tm, fm in mode_pairs:
        if ring_observation_fns:
            tf = lambda x, m, width=w: core.ring_observation(x, width, m)
            ff = tf
        else:
            tf = None
            ff = None
        mode_any = 0
        mode_bit = 0
        bit_rules = []
        any_rules = []
        sample = None
        bit_sample = None
        for r in rules:
            trajs = trajectories_by_rule[r]
            q = core.min_contextual_quotient(
                trajs, h, [tm] * h, fm, w,
                trace_label_fn=tf, final_label_fn=ff,
            )
            a = rp.prescribed_arbitrary_optimum(
                trajs, w, h, [tm] * h, fm,
                trace_label_fn=tf, final_label_fn=ff,
            )
            cmp = rp.compare_profiles(q, a)
            total_checks += 1
            if cmp["arbitrary_strictly_better"]:
                mode_any += 1
                any_rules.append(r)
            if cmp["persistent_bit_gap"]:
                mode_bit += 1
                bit_rules.append(r)
                if bit_sample is None:
                    bit_sample = {
                        "rule": r,
                        "quotient_profile": cmp["quotient_profile"],
                        "arbitrary_profile": cmp["arbitrary_profile"],
                        "quotient_persistent_bits": cmp["quotient_persistent_bits"],
                        "arbitrary_persistent_bits": cmp["arbitrary_persistent_bits"],
                    }
            if cmp["arbitrary_strictly_better"] and sample is None:
                sample = {
                    "rule": r,
                    "quotient_profile": cmp["quotient_profile"],
                    "arbitrary_profile": cmp["arbitrary_profile"],
                    "quotient_persistent_bits": cmp["quotient_persistent_bits"],
                    "arbitrary_persistent_bits": cmp["arbitrary_persistent_bits"],
                    "persistent_bit_gap": cmp["persistent_bit_gap"],
                }
        total_any += mode_any
        total_bit += mode_bit
        entry = {
            "any_gap_count": mode_any,
            "bit_gap_count": mode_bit,
            "example": sample,
            "bit_gap_example": bit_sample,
        }
        if store_bit_gap_rules:
            entry["bit_gap_rules"] = bit_rules
        if mode_any <= 5:
            entry["any_gap_rules"] = any_rules
        by_mode[f"{tm}/{fm}"] = entry
    return {
        "name": name,
        "description": description,
        "w": w,
        "h": h,
        "rule_count": len(rules),
        "mode_pair_count": len(mode_pairs),
        "checks": total_checks,
        "any_gap_count": total_any,
        "bit_gap_count": total_bit,
        "by_mode": by_mode,
    }


def build_results() -> dict:
    results = {
        "lane": "round4-lane3-ca-partial",
        "model": "exact finite CA block/ring contexts; prescribed and coupled layered replacements",
        "witness": rp.rule6_witness(),
        "spurious_prescribed_candidate": rp.rule207_prescribed_candidate(),
        "scans": {},
        "coverage_limits": [
            "w=3,h=2 not exhaustively scanned (bounded small domain; planned w=3,h=2 sweep cancelled to stay bounded)",
            "w=3,h=1 equality checked on 256 rules for one ring context only plus algebraic h=1 lemma",
            "closed ring N=3,h=2 checked on 14 curated rules x 4 observation modes only, plus autonomous-system lemma",
            "ring coupled rollout verification performed for the two explicit witnesses (rule 6 valid, rule 207 killed), not for every prescribed-scan candidate",
            "only homogeneous ring embeddings at pos=0 without frozen exterior; heterogeneous cell rules and nonzero pos not exhaustively tested",
            "no probabilistic/stochastic environment, asymptotic claim, or general NP-hardness proof in this lane",
        ],
    }

    # 1. Ring embedding w=2,h=2: all 256 rules and all 25 open observation modes.
    ring_specs = [
        ("ring_w2_h2_N4_all", dict(N=4, initial_mode="all")),
        ("ring_w2_h2_N4_ext_zero", dict(N=4, initial_mode="ext_zero")),
        ("ring_w2_h2_N5_all", dict(N=5, initial_mode="all")),
    ]
    mode_pairs_25 = [(tm, fm) for tm in OPEN_TRACE_MODES for fm in OPEN_FINAL_MODES]
    for name, kw in ring_specs:
        trajs_by_rule = {
            r: core.build_ring_env(r, 2, 2, kw["N"], initial_mode=kw["initial_mode"]).trajectories
            for r in ALL_RULES
        }
        results["scans"][name] = _scan_trajectory_context(
            name,
            {"kind": "periodic_ring", "w": 2, "h": 2, "N": kw["N"],
             "pos": 0, "initial_mode": kw["initial_mode"], "homogeneous": True,
             "observation_modes": "all 25 open trace/final combinations"},
            trajs_by_rule, 2, 2, mode_pairs_25, ALL_RULES,
        )

    # 2. Open block total-input baseline (Cartesian full boundary alphabet).
    open_trajs = {
        r: core.build_open_env(r, 2, 2, list(range(4)), [(0, 1, 2, 3)] * 2, "open", "open").trajectories
        for r in ALL_RULES
    }
    open_modes = [
        ("pair", "full"), ("pair", "parity"), ("left", "full"),
        ("none", "full"), ("none", "parity"), ("none", "site0"),
    ]
    results["scans"]["open_w2_h2_total_input"] = _scan_trajectory_context(
        "open_w2_h2_total_input",
        {"kind": "open_block", "w": 2, "h": 2, "initial_states": "all",
         "boundary_alphabet": [0, 1, 2, 3], "cartesian": True},
        open_trajs, 2, 2, open_modes, ALL_RULES,
    )

    # 3. Feedback contexts w=2,h=2 (prescribed-trajectory scan; selected modes).
    fb_modes = [("pair", "full"), ("none", "full"), ("none", "parity"), ("parity", "parity")]
    for env_name in core.FEEDBACK_ENV_NAMES:
        trajs_by_rule = {
            r: core.build_feedback_env(r, 2, 2, env_name, "all").trajectories
            for r in ALL_RULES
        }
        cname = f"feedback_w2_h2_{env_name}"
        results["scans"][cname] = _scan_trajectory_context(
            cname,
            {"kind": "simple_feedback", "w": 2, "h": 2,
             "env_name": env_name, "initial_mode": "all",
             "observation_modes": "selected 4 modes"},
            trajs_by_rule, 2, 2, fb_modes, ALL_RULES,
        )

    # 4. h=1 equality lemma checks (all 256 rules) at w=2 and w=3.
    h1_modes = [("left", "full"), ("none", "parity")]
    for w, N in ((2, 4), (3, 4)):
        trajs_by_rule = {
            r: core.build_ring_env(r, w, 1, N, initial_mode="all").trajectories
            for r in ALL_RULES
        }
        results["scans"][f"h1_ring_w{w}_N{N}_all"] = _scan_trajectory_context(
            f"h1_ring_w{w}_N{N}_all",
            {"kind": "periodic_ring", "w": w, "h": 1, "N": N,
             "initial_mode": "all", "observation_modes": "selected 2 modes"},
            trajs_by_rule, w, 1, h1_modes, ALL_RULES,
        )

    # 5. Closed ring autonomous N=3,h=2 curated rules, ring observation modes.
    closed_trajs = {
        r: core.build_closed_ring_trajectories(r, 3, 2, initial_mode="all")
        for r in CURATED_RULES
    }
    closed_modes = [
        ("ends", "full"), ("parity", "parity"),
        ("none", "full"), ("site0", "parity"),
    ]
    results["scans"]["closed_ring_N3_h2_curated"] = _scan_trajectory_context(
        "closed_ring_N3_h2_curated",
        {"kind": "closed_ring", "N": 3, "h": 2,
         "initial_mode": "all", "rules": "curated 14",
         "observation_modes": "ring modes selected 4"},
        closed_trajs, 3, 2, closed_modes, CURATED_RULES,
        ring_observation_fns=True,
    )

    return results


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results = build_results()
    results_text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path = DATA_DIR / "results.json"
    results_path.write_text(results_text)
    sources = [
        LANE_DIR / "replacement.py",
        LANE_DIR / "run_all.py",
    ]
    manifest = {
        "lane": "round4-lane3-ca-partial",
        "results_file": "results.json",
        "results_bytes": len(results_text.encode("utf-8")),
        "results_sha256": _sha256_bytes(results_text.encode("utf-8")),
        "source_sha256": {
            p.name: _sha256_file(p) for p in sources
        },
        "parameters": {
            "all_rules": [0, 255],
            "curated_rules": CURATED_RULES,
            "open_trace_modes": list(OPEN_TRACE_MODES),
            "open_final_modes": list(OPEN_FINAL_MODES),
            "ring_obs_modes": list(RING_OBS_MODES),
        },
    }
    manifest_text = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    (DATA_DIR / "manifest.json").write_text(manifest_text)


if __name__ == "__main__":
    main()
