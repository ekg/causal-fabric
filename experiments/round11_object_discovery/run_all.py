"""Generate ``data/results.json`` and ``manifest.json`` for Round-11 lane A2."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from . import boundary
from . import ca
from . import discovery

LANE = "round11-object-discovery-general"
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round11_object_discovery/__init__.py",
    "experiments/round11_object_discovery/ca.py",
    "experiments/round11_object_discovery/discovery.py",
    "experiments/round11_object_discovery/boundary.py",
    "experiments/round11_object_discovery/run_all.py",
    "experiments/round11_object_discovery/notes.md",
    "experiments/round11_object_discovery/claims.tsv",
    "tests/test_round11_object_discovery.py",
]

PRIMARY_RULES = [110, 54, 184, 106]
NEGATIVE_RULES = [30, 45, 22, 90]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_rule_pipeline(
    rule: int,
    obs_caps: Dict[str, Any],
    object_caps: Dict[str, Any],
    cert_caps: Dict[str, Any],
) -> Dict[str, Any]:
    census = discovery.enumerate_background_cycles(
        rule, obs_caps["p_max"], obs_caps["L_max"]
    )
    fit = discovery.fit_background_from_observations(rule, census, obs_caps)
    background = fit["selected_background"]
    objects = discovery.discover_objects(rule, background, object_caps)
    certificate = None
    if objects["species"]:
        certificate = boundary.build_object_certificate(
            rule, background, objects["species"][0], cert_caps, object_caps
        )
    return {
        "census": census,
        "fit": fit,
        "background": background,
        "object_discovery": objects,
        "certificate": certificate,
    }


def rule90_zero_background_control(
    obs_caps: Dict[str, Any], object_caps: Dict[str, Any]
) -> Dict[str, Any]:
    census = discovery.enumerate_background_cycles(90, obs_caps["p_max"], obs_caps["L_max"])
    zero = next(
        c
        for c in census["candidates"]
        if c["p"] == 1
        and c["L"] == 1
        and c["pure_shift"]
        and c["s_raw"] == 0
        and c["sequence_words"] == ["0"]
    )
    seed = {"seed_len": 1, "seed_offset": 0, "seed_bits_int": 1}
    naive = discovery.naive_rigid_window_scan(90, zero, seed)
    localized = discovery.discover_objects(90, zero, object_caps)
    return {
        "rule": 90,
        "zero_background_candidate": zero,
        "seed": seed,
        "naive_window_rigidity_without_localization": naive,
        "localized_pipeline": localized,
    }


def run_all() -> Dict[str, Any]:
    obs_caps = dict(discovery.OBSERVATION_CAPS)
    object_caps = dict(discovery.OBJECT_CAPS)
    cert_caps = dict(discovery.CERT_CAPS)

    primary: Dict[str, Any] = {}
    for rule in PRIMARY_RULES:
        primary[str(rule)] = run_rule_pipeline(rule, obs_caps, object_caps, cert_caps)

    negative: Dict[str, Any] = {}
    for rule in NEGATIVE_RULES:
        negative[str(rule)] = run_rule_pipeline(
            rule, obs_caps, object_caps, cert_caps
        )

    rule90_control = rule90_zero_background_control(obs_caps, object_caps)

    # Aggregate exact failure counters across every certificate and search.
    failures: Dict[str, int] = {
        "background_census_failures": 0,
        "object_discovery_accepted_translation_failures": 0,
        "object_discovery_localization_failures": 0,
        "certificate_defect_translation_failures": 0,
        "certificate_localization_failures": 0,
        "certificate_window_repeat_failures": 0,
        "certificate_block_transition_failures": 0,
        "certificate_observed_mode_failures": 0,
        "certificate_quotient_not_equivalent": 0,
    }
    checks: Dict[str, int] = {
        "background_census_checks": 0,
        "object_discovery_accepted_translation_checks": 0,
        "object_discovery_localization_checks": 0,
        "certificate_defect_translation_checks": 0,
        "certificate_localization_checks": 0,
        "certificate_window_repeat_checks": 0,
        "certificate_block_transition_checks": 0,
        "certificate_observed_mode_checks": 0,
    }
    for section in (primary, negative):
        for rule_key, rec in section.items():
            checks["background_census_checks"] += rec["census"]["checks"]
            failures["background_census_failures"] += rec["census"]["failures"]
            od = rec["object_discovery"]
            checks["object_discovery_accepted_translation_checks"] += od[
                "accepted_translation_checks"
            ]
            failures["object_discovery_accepted_translation_failures"] += od[
                "accepted_translation_failures"
            ]
            checks["object_discovery_localization_checks"] += od[
                "localization_certificate_checks"
            ]
            failures["object_discovery_localization_failures"] += od[
                "localization_certificate_failures"
            ]
            cert = rec.get("certificate")
            if cert:
                obj = cert["object"]
                tr = cert["boundary_transducer"]["natural_block_trajectory"]
                checks["certificate_defect_translation_checks"] += obj[
                    "defect_translation_checks"
                ]
                failures["certificate_defect_translation_failures"] += obj[
                    "defect_translation_failures"
                ]
                checks["certificate_localization_checks"] += obj[
                    "localization_certificate_checks"
                ]
                failures["certificate_localization_failures"] += obj[
                    "localization_certificate_failures"
                ]
                checks["certificate_window_repeat_checks"] += obj[
                    "window_cycle_repeat_checks"
                ]
                failures["certificate_window_repeat_failures"] += obj[
                    "window_cycle_repeat_failures"
                ]
                checks["certificate_block_transition_checks"] += tr[
                    "block_transition_checks"
                ]
                failures["certificate_block_transition_failures"] += tr[
                    "block_transition_failures"
                ]
                checks["certificate_observed_mode_checks"] += tr[
                    "observed_mode_transition_checks"
                ]
                failures["certificate_observed_mode_failures"] += tr[
                    "observed_mode_transition_failures"
                ]
                if not cert["boundary_transducer"]["summary"][
                    "quotient_behaviorally_equivalent"
                ]:
                    failures["certificate_quotient_not_equivalent"] += 1

    return {
        "lane": LANE,
        "scope": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring_convention": (
                "cell i is bit i of an integer, cell 0 leftmost; synchronous "
                "radius-one update; shift_s(w)[i] = w[(i-s) mod p]"
            ),
            "arithmetic": "exact integer/boolean/rational; SHA-256 over exact serializations; no floating point",
            "boundary_model": (
                "periodic ring of width smallest multiple of background p >= target_ring_width; "
                "black-box defect supports relative to declared background cycle phases"
            ),
            "caps": {
                "observation": obs_caps,
                "object_discovery": object_caps,
                "certificate": cert_caps,
            },
            "primary_rules": PRIMARY_RULES,
            "negative_rules": NEGATIVE_RULES,
            "labels": [
                "proved (exact finite arithmetic/certificate inside declared caps)",
                "numerically supported not used",
                "bounded negative (not a nonexistence proof)",
            ],
        },
        "model": {
            "rules": {
                str(r): {
                    "truth_table": ca.rule_truth_table(r),
                    "algebraic_degree": ca.rule_algebraic_degree(r),
                    "nonlinear": ca.is_nonlinear_rule(r),
                }
                for r in sorted(set(PRIMARY_RULES + NEGATIVE_RULES))
            }
        },
        "primary_rules": primary,
        "negative_rules": negative,
        "rule90_naive_window_control": rule90_control,
        "checks_summary": {"checks": checks, "failures": failures},
    }


def main() -> None:
    results = run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        source_hashes[rel] = sha256_file(p)
    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round11_object_discovery.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": results["scope"]["caps"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    counts = {
        str(r): {
            "background": res["background"]["candidate_id"],
            "objects": res["object_discovery"]["seeds_accepted"],
            "species": res["object_discovery"]["species_count"],
            "certificate": bool(res["certificate"]),
        }
        for r, res in {
            **results["primary_rules"],
            **results["negative_rules"],
        }.items()
    }
    print(
        "round11_object_discovery",
        json.dumps(counts, sort_keys=True),
        "checks_failures=",
        sum(results["checks_summary"]["failures"].values()),
        "results_sha256=",
        manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
