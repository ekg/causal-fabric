"""Deterministic driver for the Round-12 ``round12_sustained`` lane.

Produced certificates (all exact integer/Boolean arithmetic plus SHA-256 over
deterministic ASCII serialisations; no floats, no randomness):

* Rule 54 (temporal-cycle ether ``0001 -> 1011 -> 0100 -> 1110``, p=4, L=4):
  36-entry regenerative collision certificate over 8 declared species
  (L, R, P, Q, S12, S12m, CR, CL), plus a declared interacting long-horizon
  configuration on a 48000-cell ring with horizon 10000.  Prelude: one
  certified regenerative collision ``S12 + L -> L + R + R`` (t_onset..t_settle);
  afterwards three particles separate freely (no further collision within the
  declared horizon).  Direct microscopic verification through t_verify=300
  compares 213 rows outside the collision window (0 mismatches); direct spot
  checks at t=1000, 5000, 10000 match the event-driven prediction.
* Rule 110 (ether ``00010011011111``, p=14, s_raw=10, s_signed=-4, L=7): a
  read-only audit of the committed 544-entry Round-11 collision table and a
  bounded 10-species collision sample; and an independent reconstruction and
  certificate of the sustained seven-domain periodic interface recurrence on a
  1120-cell ring (7 interfaces, ``X_{t+4} = shift_{-2} X_t``, 0 collisions),
  predicted to T=100000 with direct verification through t_verify=2000 and
  direct spot hashes at t=3000, 10000, 50000, 100000.

Honest scope/obstruction: neither construction has a non-trivial periodic
schedule with >=2 collisions per recurrence block.  Rule 110's sustained
schedule is a collision-free periodic interface motion; Rule 54's interacting
trajectory has one certified regenerative collision followed by collision-free
separation.  Both certificate records say so explicitly
(``collision_recurrent: false`` / ``collisions_per_period: 0``).

Run from the repository root:
    python3 -m experiments.round12_sustained.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import rule54, rule110

LANE = "round12_sustained"
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round12_sustained/__init__.py",
    "experiments/round12_sustained/core.py",
    "experiments/round12_sustained/rule54.py",
    "experiments/round12_sustained/rule110.py",
    "experiments/round12_sustained/run_all.py",
    "experiments/round12_sustained/notes.md",
    "experiments/round12_sustained/claims.tsv",
    "tests/test_round12_sustained.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_results() -> Dict[str, Any]:
    rule54_out = rule54.run_rule54()
    rule110_obstruction = rule110.committed_rule110_table_obstruction()
    rule110_sample = rule110.rule110_extended_10species_sample()
    rule110_sustained = rule110.sustained_domain_interface_certificate(
        run_direct_horizon=True
    )
    return {
        "lane": LANE,
        "round": 12,
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "background": "temporal-cycle ether; B_t[i] = B_0[(i - s*t) mod p] modulo temporal period",
            "defect": "D_t = X_t XOR B_t",
            "species": "canonical (q,e,canonical_shape_rotation) signature; alignments (phase, anchor_residue)",
            "arithmetic": "exact integer/Boolean; SHA-256 over deterministic ASCII; no floats",
            "collision_schedule_requirement": "at least two collisions per recurrence block for a non-trivial periodic collision schedule",
        },
        "evidence_type": "exact finite certificates within declared caps; bounded scans are supporting evidence only",
        "rule54": rule54_out,
        "rule110": {
            "table_obstruction": rule110_obstruction,
            "extended_10species_sample": rule110_sample,
            "sustained_domain_interface": rule110_sustained,
        },
        "obstruction_summary": {
            "rule110": "collision-free sustained periodic interface schedule (0 events, collisions_per_period=0); no >=2-collision periodic schedule found within declared Rule-110 caps",
            "rule54": "one certified prelude regenerative collision S12+L -> L+R+R; thereafter collision-free free separation to T=10000; collision_recurrent=False",
            "periodic_collision_schedule": "not achieved in either declared construction; reported as explicit obstruction",
        },
    }


def main() -> None:
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results = build_results()
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")

    source_hashes: Dict[str, str] = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        source_hashes[rel] = sha256_file(p)

    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round12_sustained.run_all",
        "test_command": "python3 -m pytest -q tests/test_round12_sustained.py",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": {
            "rule54_long_horizon": rule54.LONG_HORIZON,
            "rule54_collision_caps": rule54.COLLISION_CAPS,
            "rule110_sustained": {
                "ring_n": rule110.SUSTAINED_N,
                "t_verify": rule110.SUSTAINED_T_VERIFY,
                "horizon": rule110.SUSTAINED_HORIZON,
                "spot_times": rule110.SUSTAINED_SPOT_TIMES,
            },
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    r54 = results["rule54"]
    L = r54["long_horizon"]
    s110 = results["rule110"]["sustained_domain_interface"]
    print(
        "round12_sustained:",
        "r54_cert_entries", r54["collision_certificate"]["entry_count"],
        "r54_kinds", r54["collision_certificate"]["kind_counts"],
        "r54_direct_exact", L["direct_verification"]["exact"],
        "r54_spot", [s["match"] for s in L["spot_checks"]],
        "r110_recurrence_failures", s110["recurrence"]["failures"],
        "r110_direct_exact", s110["direct_verification"]["exact"],
        "r110_spot", [s["match"] for s in s110["spot_checks"]],
        "results_sha256", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
