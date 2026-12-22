"""Run every Round-6 lane-5 exact check and write data/results.json."""

from __future__ import annotations

import json
from pathlib import Path

from . import checks as ch
from . import examples as ex

ROOT = Path(__file__).resolve().parent


def collect() -> dict:
    return {
        "lane": "round6_linear_grammar",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "cost_units": (
            "exact DAG node counts and declared bit encodings; exact dense/sparse "
            "table bits; exact arithmetic-shift big-integer operation counts and "
            "operand widths; exact point-query node/bbox-test counters; exact "
            "unfolded tree/Delta occurrence counts; no floating point, no timing"
        ),
        "dyadic_rule90": ex.dyadic_rule90_table(k_max=16, verify_k=8),
        "row_rule90": ex.row_rule90_table(verify_max=255),
        "linear_elementary_rules": ex.linear_rule_summary(k=5),
        "proof_witnesses": ex.proof_witnesses(),
        "checks": {
            "frobenius_identity": ch.check_frobenius_identity(4),
            "dyadic_product_identity": ch.check_dyadic_product_identity(4),
            "dyadic_rule90": ch.verify_dyadic_rule90(8),
            "general_additive_rules": ch.verify_general_additive_rules(5),
            "row_program": ch.verify_row_program(255),
            "cell_queries": ch.verify_cell_queries(127),
            "dyadic_point_queries": ch.verify_dyadic_point_queries(5),
            "program_bit_accounting": ch.verify_program_bit_accounting(),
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
