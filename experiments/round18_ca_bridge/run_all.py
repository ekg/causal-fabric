"""Deterministic runner for Round-18 lane `round18_ca_bridge`.

Usage (from repo root):
    python3 -m experiments.round18_ca_bridge.run_all

Writes ``data/results.json`` in canonical JSON (sorted keys, 2-space indent,
trailing newline).  No floating point, randomness, wall clock or sibling-lane
import.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import core


def build_results() -> dict:
    return core.build_all()


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    out_path = out_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    cs = results["check_summary"]
    print(f"wrote {out_path} ({len(text.encode('utf-8'))} bytes)")
    print(f"all_checks_pass={cs['all_checks_pass']}")
    print(f"dependence bound failures={cs['dependence_bound_failures']} "
          f"additive={cs['additive_all_checks_pass']} asymptotic_failures={cs['asymptotic_failures']}")
    print(f"fiber={cs['fiber_all_checks_pass']} reversible_failures={cs['reversible_failures']} "
          f"partitioned={cs['partitioned_all_checks_pass']} transducer={cs['transducer_all_checks_pass']}")
    print(f"composition={cs['composition_all_checks_pass']} nogo={cs['nogo_all_checks_pass']} "
          f"nonlinear={cs['nonlinear_all_checks_pass']}")
    asym = results["asymptotic_separation"]["rows"]
    for rec in asym:
        print(f"  m={rec['m']} N={rec['N']} d={rec['d']} rho_B={rec['rho_P_inverse']} "
              f"W_A={rec['costs']['W_R_min_A']} W_B={rec['costs']['W_R_min_B']} ok={rec['ok']}")


if __name__ == "__main__":
    main()
