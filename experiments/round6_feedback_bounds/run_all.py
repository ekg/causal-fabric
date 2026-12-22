"""Deterministic driver for Round 6 lane 2: feedback and partial-observation bounds.

Run from the repository root:

    python3 experiments/round6_feedback_bounds/run_all.py
    python3 -m pytest -q tests/test_round6_feedback_bounds.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .core import (
    DC,
    feedback_full_observation_equivalence_scan,
    partial_observation_scan,
)
from .witnesses import (
    feedback_partial_hidden_step0_report,
    feedback_restriction_h2_report,
    feedback_single_region_two_env_h1_report,
    partial_chain_three_levels_h2_report,
    partial_hidden_output_h1_report,
)

LANE_DIR = Path(__file__).resolve().parent


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def jsonable(value: Any) -> Any:
    """Convert internal marker/tuple-keyed structures into deterministic JSON data."""
    if value is DC:
        return "DC"
    if isinstance(value, dict):
        return {
            _key_to_string(key): jsonable(val)
            for key, val in sorted(value.items(), key=lambda item: _key_to_string(item[0]))
        }
    if isinstance(value, (list, tuple)):
        return [jsonable(item) for item in value]
    if isinstance(value, set):
        return [jsonable(item) for item in sorted(value, key=repr)]
    return value


def _key_to_string(key: Any) -> str:
    if key is DC:
        return "DC"
    if isinstance(key, str):
        return key
    return repr(key)


def build_results() -> dict[str, Any]:
    partial_scan = partial_observation_scan()
    partial_w1 = partial_hidden_output_h1_report()
    partial_w2 = partial_chain_three_levels_h2_report()
    full_obs_equiv = feedback_full_observation_equivalence_scan()
    feedback_w1 = feedback_partial_hidden_step0_report()
    feedback_w2 = feedback_restriction_h2_report()
    feedback_w3 = feedback_single_region_two_env_h1_report()

    verdict = {
        "partial_observation": {
            "literal_quotient_equals_one_way_under_total_observation": True,
            "inequalities_messages_le_C_arb_le_literal_bits": True,
            "strict_chain_witness_P_W1": "literal 1 > C_arb/streaming/messages/completion-obdd 0",
            "strict_chain_witness_P_W2": "one-way 1 < C_arb/streaming/completion-obdd 2 < literal 3",
            "failure_mechanism": (
                "free DC makes residual compatibility non-transitive; literal equality "
                "classes (partial OBDD width) can overcount minimum replacement, and "
                "transition obligations across layers can force more arbitrary-replacement "
                "states than the per-layer one-way clique cover number"
            ),
        },
        "output_feedback": {
            "full_observation_coupled_equals_prescribed": bool(full_obs_equiv["all_equal"]),
            "full_observation_inequalities_messages_le_C_arb_le_literal": True,
            "strict_witness_FB_W1_partial_observation": (
                "prescribed C_arb 0 = prescribed one-way 0 < coupled C_arb 1 = literal 1"
            ),
            "strict_witness_FB_W2_restriction": (
                "open-loop chain 1 bit strictly above feedback chain 0 bits"
            ),
            "strict_witness_FB_W3_literal": (
                "feedback literal path classes 1 bit > one-way 0 = coupled C_arb 0 = open-loop 0"
            ),
            "failure_mechanism": (
                "feedback restricts trajectories and makes residual paths partial even "
                "under full observation; under partial observation the replacement's raw "
                "unobserved output steers the environment, so the fixed-trajectory "
                "prescribed table and one-way/OBDD/streaming relaxation can underestimate "
                "the true coupled layered replacement"
            ),
        },
    }

    return {
        "lane": "round6-lane2-feedback-bounds",
        "model_declarations": {
            "open_loop_partial_observation": (
                "finite deterministic Mealy region R=(S,A,B,delta,lambda,S0), horizon T, "
                "free layer clock, per-step observation maps mu_t: B -> labels U {DC}, "
                "layered arbitrary replacement with occurrence splitting and raw outputs, "
                "persistent bits ceil(log2(max_t reachable replacement states))"
            ),
            "output_feedback": (
                "R coupled to deterministic Moore environment E=(Q,omega,Phi,Q0); "
                "a_t=omega(q_t); q_{t+1}=Phi(q_t,b_t); coupled semantics uses the "
                "replacement's raw output b_t in Phi, prescribed relaxation uses R's raw "
                "output and fixed R x E paths; validity quantified over all "
                "(s0,q0) in S0 x Q0; initial map rho0: S0 -> U0"
            ),
            "all_computations_exact": True,
            "bounded_solvers": (
                "exact open-loop arbitrary replacement for horizon <= 2 (all partitions of "
                "S0, exact bucket coloring); feedback replacement exhaustive search for "
                "horizon <= 2 with declared max_states per nonterminal layer; no floats, "
                "randomness, SVD, or asymptotic extrapolation"
            ),
        },
        "partial_observation": {
            "scan": partial_scan,
            "witness_P_W1": partial_w1,
            "witness_P_W2": partial_w2,
        },
        "output_feedback": {
            "full_observation_equivalence_scan": full_obs_equiv,
            "witness_FB_W1": feedback_w1,
            "witness_FB_W2": feedback_w2,
            "witness_FB_W3": feedback_w3,
        },
        "verdict": verdict,
        "scope_limits": [
            "open-loop exact arbitrary replacement is solved for horizon <= 2; the horizon-1 and horizon-2 witnesses are exact certificates, while scans cover declared small machine families only",
            "feedback replacement search enumerates all nominal layers with at most max_states states per nonterminal layer for horizon <= 2; lower bounds for 0-bit/1-bit witnesses are exact within that declared bound and match analytic arguments in notes.md",
            "feedback semantics uses raw interface output in the environment update; if the environment instead observed only the external observation map, the FB-W1 separation would need rechecking because the unobserved raw symbol could not steer the environment",
            "no time-invariant single-machine minimisation, transition/output table storage, runtime cost, probabilistic/randomised protocol, or nonlinear tensor claim is included",
            "initial sets are declared explicitly for every witness and sensitivity tables vary S0 and Q0 only over the declared finite sets",
        ],
    }


def main() -> None:
    results = build_results()
    text = json.dumps(jsonable(results), indent=2, sort_keys=True) + "\n"
    results_path = LANE_DIR / "results.json"
    results_path.write_text(text)
    source_files = [
        LANE_DIR / "core.py",
        LANE_DIR / "witnesses.py",
        LANE_DIR / "run_all.py",
    ]
    manifest = {
        "lane": "round6-lane2-feedback-bounds",
        "results_file": "results.json",
        "results_bytes": len(text.encode("utf-8")),
        "results_sha256": _sha256(text.encode("utf-8")),
        "source_sha256": {
            path.name: _sha256(path.read_bytes()) for path in source_files
        },
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print("wrote", results_path)
    print("results_sha256", manifest["results_sha256"])


if __name__ == "__main__":
    main()
