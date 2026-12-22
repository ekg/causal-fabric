"""Run all Round-7 lane-4 exact examples/checks and write results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as c
from . import examples as ex

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def collect() -> dict:
    return {
        "lane": "round7_compressed_theory",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "boundary": "infinite line, zero-padded initial row of length N",
            "initial_row": "binary-concatenation SLP of g nodes (terminals included)",
            "query": "single cell i at time T (binary), output-only bit",
            "target": "poly(g, log N, log T)",
            "coefficient_field": "GF(2)",
        },
        "examples": {
            "rule_classification": ex.rule_classification_table(),
            "trivial_rules": ex.trivial_rule_table(),
            "and_or_rules": ex.and_or_rule_table(),
            "nilpotent_two_rules": ex.nilpotent_two_table(),
            "affine_rules": ex.affine_rule_table(),
            "linear_rule_samples": ex.linear_rule_sample_table(),
            "rule150_block": ex.rule150_block_table(),
            "rule150_pow2": ex.rule150_power_of_two_table(),
            "query_complexity": ex.query_complexity_table(),
            "degree_sequences": ex.degree_sequence_table(),
            "slp_fixtures": ex.slp_fixture_table(),
            "boundary_witnesses": ex.boundary_witness_table(),
        },
        "checks": c.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round7_compressed_theory.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "truth_table_all_t_max": 4,
            "degree_selected_t_max": 6,
            "additive_digit_dp_t_max": 127,
            "rule150_block_k_max": 12,
            "slp_doubling_g_max": 10,
            "huge_T_values": [10**18 + 7, (1 << 60) - 1, (1 << 61) + 12345],
        },
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
