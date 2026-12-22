"""Run the full Round-4 lane-8 adversarial audit and write results.json."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from . import (
    ca_rectangle_audit,
    collapse_audit,
    composition_audit,
    h2_response_audit,
    partial_audit,
    tensor_audit,
)


def jsonable(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((jsonable(v) for v in x), key=repr)
    if hasattr(x, "__dataclass_fields__"):
        return str(x)
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    return str(x)


def run_all() -> dict:
    t0 = time.time()
    out = {
        "lane": "round4-l8-adversarial",
        "sections": {},
        "elapsed_seconds": {},
    }
    for name, fn in [
        ("collapse", collapse_audit.run),
        ("partial_and_ca_partial", partial_audit.run),
        ("h2_response", h2_response_audit.run),
        ("ca_rectangles", ca_rectangle_audit.run),
        ("constrained_tensor", tensor_audit.run),
        ("composition", composition_audit.run),
    ]:
        t = time.time()
        out["sections"][name] = fn()
        out["elapsed_seconds"][name] = round(time.time() - t, 2)
    out["elapsed_seconds"]["total"] = round(time.time() - t0, 2)
    return out


def validate(out: dict) -> list:
    failures = []
    s = out["sections"]
    cs = s["collapse"]["exhaustive_small_scan"]
    if cs["collapse_violation_count"] != 0:
        failures.append("collapse scan violations")
    if cs["stationary_feasible_table_set_mismatch_count"] != 0:
        failures.append("feasible replacement tables do not collapse")
    pa = s["partial_and_ca_partial"]
    if pa["S3_witness"]["min_closed_cover"]["min_states"] != 2:
        failures.append("S3 cover")
    if pa["S3_witness"]["min_partition_quotient"]["min_states"] != 3:
        failures.append("S3 partition")
    if pa["S3_witness"]["bruteforce_one_state"]:
        failures.append("S3 one-state unexpectedly exists")
    if pa["exhaustive_n3_n2"]["n3_strict_gap_specs"] != 6:
        failures.append("n3 gap count")
    if not pa["exhaustive_n3_n2"]["n3_all_isomorphic_to_S3"]:
        failures.append("n3 not all S3")
    r56 = pa["rule56_feedback_prescribed_vs_coupled"]
    if not (r56["prescribed"]["cover_opt"]["persistent_bits"] < r56["prescribed"]["partition_opt"]["persistent_bits"]):
        failures.append("rule56 prescribed cover gap missing")
    if r56["coupled_valid_replacements_max_class_le_2"] != 0:
        failures.append("rule56 has coupled valid replacement")
    r6 = pa["rule6_ring4_witness"]
    if r6["quotient"]["class_counts"] != [4, 3, 2] or r6["quotient"]["persistent_bits"] != 2:
        failures.append("rule6 quotient mismatch")
    if not (r6["lane3_replacement_valid"] and r6["alternative_replacement_valid"]):
        failures.append("rule6 replacement invalid")
    if r6["alternative_accounting"]["conservative_compressed_iface"] >= 32:
        failures.append("alternative accounting did not beat 32")
    h2 = s["h2_response"]["open_w2_h2"]["signature_levels"]
    if h2["full_indexed"]["cost_mismatch_groups"] != 0:
        failures.append("h2 full indexed mismatch")
    if h2["tree_multiset"]["cost_mismatch_groups"] != 0:
        failures.append("h2 tree multiset mismatch")
    if h2["joint_stream_response_hist"]["cost_mismatch_groups"] == 0:
        failures.append("expected weak joint-hist model mismatch missing")
    ca = s["ca_rectangles"]
    if ca["2x2"]["exact_spectrum_collision_groups"] != 105 or ca["2x2"]["exact_spectrum_pairs"] != 220:
        failures.append("2x2 spectrum group counts")
    if ca["1x3"]["exact_spectrum_collision_groups"] != 26 or ca["1x3"]["exact_spectrum_pairs"] != 1964:
        failures.append("1x3 spectrum group counts")
    for shape in ("2x2", "1x3"):
        if not ca[shape]["party_local_perm_audit"]["all_pairs_basis_perm_equiv"]:
            failures.append(f"{shape} non-frame survivor")
        if not all(p["basis_perm_equiv"] for p in ca[shape]["audited_pairs"]):
            failures.append(f"{shape} audited pair not frame equiv")
    te = s["constrained_tensor"]
    if te["unrestricted_exhaustive_2x2"]["mismatch_count"] != 0:
        failures.append("unrestricted formula mismatch")
    if te["support_scan_2x2"]["strict_gap_cases"] != 72:
        failures.append("support scan gap count")
    if not te["support_scan_2x2"]["all_gaps_nullity_zero"]:
        failures.append("support scan free entry gap")
    if not te["support_scan_2x2"]["same_target_same_constrained_min"]:
        failures.append("fixed-class collapse failed")
    if not te["w_state_cp_witness"]["mps_chain_bond2"]["contraction_matches"]:
        failures.append("W MPS contraction")
    co = s["composition"]
    if tuple(co["minimal_quotient_witness"]["quotient_cost_region"]) != (2, 1):
        failures.append("composition quotient witness")
    if not co["minimal_quotient_witness"]["one_state_valid_coarse"]:
        failures.append("composition one-state replacement")
    if co["minimal_quotient_witness"]["raw_one_state_valid_count"] != 0:
        failures.append("composition raw gap did not vanish")
    if co["full_behavior_quotient_invariance_scan"]["mismatch_count"] != 0:
        failures.append("full-behavior quotient invariance scan mismatch")
    return failures


def main():
    out = run_all()
    path = Path(__file__).with_name("results.json")
    path.write_text(json.dumps(jsonable(out), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    failures = validate(out)
    print(json.dumps({"elapsed": out["elapsed_seconds"], "failures": failures}, indent=1))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
