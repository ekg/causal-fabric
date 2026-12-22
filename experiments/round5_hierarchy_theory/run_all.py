"""Run every Round-5 lane-5 exact check and write data/results.json."""

from __future__ import annotations

import json
from pathlib import Path

from . import checks as c
from . import examples as ex

ROOT = Path(__file__).resolve().parent


def collect() -> dict:
    return {
        "lane": "round5_hierarchy_theory",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "cost_units": (
            "DAG node counts and declared bit encodings; raw/reachable/minimal state "
            "counts; unfolded tree/atom occurrence counts; exact atom/node work counters; "
            "table-entry and table-bit counts; no floating point; no runtime wall-clock claims"
        ),
        "parity_cascade": ex.parity_cascade_examples(8),
        "parity_linear_rank": ex.parity_linear_rank_check(16),
        "parity_circuit": ex.parity_circuit_examples(16),
        "parity_update": ex.parity_update_example(8),
        "shared_input_cse": ex.shared_input_cse_example(),
        "ca_rule30": ex.ca_examples(),
        "rule90_linear_shortcut": ex.rule90_linear_shortcut_note(),
        "parameter_bank": ex.parameter_bank_example(k=8, n_max=160),
        "wiring_table_interface": ex.wiring_table_interface_example(),
        "feedback": ex.feedback_example(),
        "slp_doubling_family": ex.slp_doubling_family(6),
        "checks": {
            "dag_bounds_enumeration": c.dag_bounds_enumeration(max_size=4, cap_size4=800),
            "closure_battery": c.closure_battery(),
            "ca_cone_bounded_checks": c.ca_cone_bounded_checks(),
            "feedback_total_check": c.feedback_total_check(),
        },
    }


def main() -> None:
    results = collect()
    out = ROOT / "data" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
