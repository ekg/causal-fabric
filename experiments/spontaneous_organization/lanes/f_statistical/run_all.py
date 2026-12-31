"""Recompute and write results.json for Lane F (exact/symbolic; no randomness)."""
from __future__ import annotations

import json
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import f_study


def serialize(obj: Any) -> Any:
    import sympy as sp
    if isinstance(obj, sp.Integer):
        return int(obj)
    if isinstance(obj, sp.Rational):
        return {"fraction": str(obj), "float": float(obj)}
    if isinstance(obj, sp.Basic):
        return str(obj)
    if isinstance(obj, Fraction):
        return {"fraction": str(obj), "float": float(obj)}
    if isinstance(obj, dict):
        return {str(k): serialize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [serialize(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(serialize(v) for v in obj)
    if isinstance(obj, float):
        # guard against NaN/inf; all values here are finite
        return obj
    return obj


def main() -> None:
    t0 = time.time()
    results = f_study.build_results()
    out = serialize(results)
    out["meta"] = {
        "deterministic": True,
        "randomness": "none (exact rational / symbolic / integer arithmetic)",
        "note": "runtime is printed to stdout only so results.json is byte-reproducible",
    }
    path = Path(__file__).resolve().parent / "results.json"
    path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    det = results["deterministic_family"]
    con = results["contact_family"]
    cal = 0
    for row in det["baseline_counts_n5_12"]["path_L5"]:
        if row["n"] == 6:
            cal = row["goal"]
    print(f"wrote {path}")
    print("path6 L=5 counts:", [(r['n'], r['total'], r['goal']) for r in det['baseline_counts_n5_12']['path_L5'] if r['n'] in (5, 6)])
    print("path6 L=6 counts:", [(r['n'], r['total'], r['goal']) for r in det['baseline_counts_n5_12']['path_L6'] if r['n'] in (6, 7)])
    print("star L=5 total poly:", det['scaling_polynomials']['star_L5']['total']['expr'])
    print("star L=5 goal poly:", det['scaling_polynomials']['star_L5']['goal']['expr'])
    print("terminal path6 L=6:", det['path6_L6_terminal'])
    print("path6 choice laws:", det['choice_laws']['path_n6_L5'])
    print("disturbance bracket:", det['disturbance_path4_reduced_goal']['half_probability_bracket'])
    print("complete c=2 n=120 logE/n:", [r for r in con['complete_extinction_time']['2']['rows'] if r['n'] == 120][0])
    print("star N=10 logE/N:", con['star_exact_lambda1']['rows'][-1])
    print("path n=7 exact:", con['path_exact_extinction_times']['7'])
    print(f"total runtime {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
