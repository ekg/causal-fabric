"""Run Round-11 lane A1 (vacuum/background discovery); write results + manifest.

Usage (from repo root)::

    python3 -m experiments.round11_vacuum_discovery.run_all

The discovery scan takes only the ECA rule number, a declared panel and explicit
finite caps.  Expected background words appear only in the post-hoc
``WITNESSES`` verification of Round-9 conventions; they never enter the
enumeration or selection code.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Tuple

from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

LANE = "round11_vacuum_discovery"
COMMAND = "python3 -m experiments.round11_vacuum_discovery.run_all"

SOURCE_FILES = [
    f"experiments/{LANE}/__init__.py",
    f"experiments/{LANE}/core.py",
    f"experiments/{LANE}/run_all.py",
    f"experiments/{LANE}/notes.md",
    f"experiments/{LANE}/claims.tsv",
    "tests/test_round11_vacuum_discovery.py",
]

# Declared panel: the nine required rules plus three cheap controls.  Rules 170
# and 204 have huge background counts (every primitive word is a background),
# so their certificates are explicitly capped and reported as truncated.
PANEL: List[Dict] = [
    {"rule": 110, "role": "required_primary_ether", "certificate_cap": 1024},
    {"rule": 54, "role": "required_ether_temporal_cycle", "certificate_cap": 1024},
    {"rule": 184, "role": "required_shift_ether_rich", "certificate_cap": 1024},
    {"rule": 30, "role": "required_chaotic", "certificate_cap": 1024},
    {"rule": 45, "role": "required_chaotic", "certificate_cap": 1024},
    {"rule": 22, "role": "required_chaotic", "certificate_cap": 1024},
    {"rule": 90, "role": "required_additive", "certificate_cap": 1024},
    {"rule": 0, "role": "negative_trivial_fixed_0", "certificate_cap": 1024},
    {"rule": 255, "role": "negative_trivial_fixed_1", "certificate_cap": 1024},
    {"rule": 8, "role": "negative_trivial_fixed_0", "certificate_cap": 1024},
    {"rule": 170, "role": "control_all_primitive_shift", "certificate_cap": 32},
    {"rule": 204, "role": "control_all_primitive_fixed", "certificate_cap": 32},
]

CAPS = {
    "p_max": 16,
    "certificate_cap_required": 1024,
    "certificate_cap_control": 32,
    "basin_ring_sizes": list(core.DEFAULT_CAPS["basin_ring_sizes"]),
    "basin_top_entries": core.DEFAULT_CAPS["basin_top_entries"],
    "lcg_ring_size": core.DEFAULT_CAPS["lcg_ring_size"],
    "lcg_trials": core.DEFAULT_CAPS["lcg_trials"],
    "lcg_horizon": core.DEFAULT_CAPS["lcg_horizon"],
    "lcg_seed": core.DEFAULT_CAPS["lcg_seed"],
    "lcg_trial_stride": core.DEFAULT_CAPS["lcg_trial_stride"],
    "lcg_periodic_return_cap": core.DEFAULT_CAPS["lcg_periodic_return_cap"],
}

# Post-hoc witness verification of Round-9 conventions (never used by discovery).
WITNESSES: List[Dict] = [
    {
        "name": "rule110_ether",
        "rule": 110,
        "word": "00010011011111",
        "expected": {
            "p": 14,
            "kind": "shift_ether",
            "s_raw": 10,
            "s_signed": -4,
            "L": 7,
            "q": 1,
            "d": 10,
            "F_word": "00110111110001",
        },
    },
    {
        "name": "rule54_ether_orbit",
        "rule": 54,
        "word": "0001",
        "expected": {
            "p": 4,
            "kind": "general_temporal_cycle",
            "s_raw": None,
            "s_signed": None,
            "L": 4,
            "q": 2,
            "d": 2,
            "cycle_words_from_witness": ["0001", "1011", "0100", "1110"],
            "orbit_words": [
                "0001",
                "0010",
                "0100",
                "0111",
                "1000",
                "1011",
                "1101",
                "1110",
            ],
        },
    },
    {
        "name": "rule184_zero_background",
        "rule": 184,
        "word": "0",
        "expected": {
            "p": 1,
            "kind": "fixed_point",
            "s_raw": 0,
            "s_signed": 0,
            "L": 1,
            "q": 1,
            "d": 0,
        },
    },
    {
        "name": "rule184_one_background",
        "rule": 184,
        "word": "1",
        "expected": {
            "p": 1,
            "kind": "fixed_point",
            "s_raw": 0,
            "s_signed": 0,
            "L": 1,
            "q": 1,
            "d": 0,
        },
    },
    {
        "name": "rule184_particle_shift_ether",
        "rule": 184,
        "word": "01",
        "expected": {
            "p": 2,
            "kind": "shift_ether",
            "s_raw": 1,
            "s_signed": 1,
            "L": 2,
            "q": 1,
            "d": 1,
            "F_word": "10",
        },
    },
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_witnesses(
    index_by_rule: Dict[int, Dict[Tuple[int, str], Dict]]
) -> Dict:
    """Verify declared Round-9 witness words against the discovery output."""
    results: List[Dict] = []
    total_checks = 0
    total_failures = 0
    for spec in WITNESSES:
        rule = int(spec["rule"])
        word = str(spec["word"])
        expected = dict(spec["expected"])
        p_len = len(word)
        x = core.word_to_int(word)
        failures = 0
        checks = 0

        checks += 1
        if core.minimal_period_int(x, p_len) != p_len:
            failures += 1

        # Exact temporal cycle of the witness word under the local rule.
        cycle = [x]
        cur = x
        closed = False
        for _ in range(4096):
            cur = core.ring_step_int(cur, rule, p_len)
            if cur == x:
                closed = True
                break
            cycle.append(cur)
        checks += 1
        if not closed:
            failures += 1
        rev = core.build_reverse_table(p_len)
        _key, _ci, canonical_word = core.canonicalize_cycle(cycle, p_len, rev)
        q, d = core.cycle_shift_return(cycle, p_len)
        L = len(cycle)

        found = index_by_rule.get(rule, {}).get((p_len, canonical_word))
        checks += 1
        if found is None:
            failures += 1

        # Compare discovered fields with the declared witness expectations.
        for field, want in expected.items():
            if field in ("cycle_words_from_witness", "orbit_words", "F_word"):
                continue
            checks += 1
            got = found.get(field) if found is not None else None
            if got != want:
                failures += 1

        # Exact direct phase formula / orbit checks on the witness word itself.
        phase_cell_checks = 0
        if found is not None:
            s_raw = found["s_raw"]
            if s_raw is not None:
                checks += 1
                if core.ring_step_int(x, rule, p_len) != core.rotate_int(
                    x, s_raw, p_len
                ):
                    failures += 1
                cur = x
                for t in range(L):
                    pred = core.rotate_int(x, (t * s_raw) % p_len, p_len)
                    for i in range(p_len):
                        phase_cell_checks += 1
                        if ((cur >> i) & 1) != ((pred >> i) & 1):
                            failures += 1
                    cur = core.ring_step_int(cur, rule, p_len)
            else:
                # Generalized shift return: F^(q k + r)(x) = shift_(k d)(F^r(x)).
                base = [x]
                for _ in range(q - 1):
                    base.append(core.ring_step_int(base[-1], rule, p_len))
                checks += 1
                if core.ring_step_int(base[-1], rule, p_len) != core.rotate_int(
                    x, d, p_len
                ):
                    failures += 1
                cur = x
                for t in range(L):
                    pred = core.rotate_int(
                        base[t % q], (((t // q) * d) % p_len), p_len
                    )
                    for i in range(p_len):
                        phase_cell_checks += 1
                        if ((cur >> i) & 1) != ((pred >> i) & 1):
                            failures += 1
                    cur = core.ring_step_int(cur, rule, p_len)

        cycle_words = [core.int_to_word(y, p_len) for y in cycle]
        orbit = sorted(
            {
                core.int_to_word(core.rotate_int(y, s, p_len), p_len)
                for y in cycle
                for s in range(p_len)
            }
        )
        if "cycle_words_from_witness" in expected:
            checks += 1
            if cycle_words != expected["cycle_words_from_witness"]:
                failures += 1
        if "orbit_words" in expected:
            checks += 1
            if orbit != expected["orbit_words"]:
                failures += 1
        if "F_word" in expected:
            checks += 1
            f_word = core.int_to_word(core.ring_step_int(x, rule, p_len), p_len)
            if f_word != expected["F_word"]:
                failures += 1

        results.append(
            {
                "name": spec["name"],
                "rule": rule,
                "witness_word": word,
                "canonical_class_word": canonical_word,
                "recovered": found is not None,
                "discovered_p": found["p"] if found else None,
                "discovered_kind": found["kind"] if found else None,
                "discovered_s_raw": found["s_raw"] if found else None,
                "discovered_s_signed": found["s_signed"] if found else None,
                "discovered_L": found["L"] if found else None,
                "discovered_shift_return_q": found["q"] if found else None,
                "discovered_shift_return_d": found["d"] if found else None,
                "witness_cycle_length": L,
                "witness_cycle_words": cycle_words,
                "witness_orbit_words": orbit,
                "witness_shift_return_q": q,
                "witness_shift_return_d": d,
                "phase_formula_cell_checks": phase_cell_checks,
                "checks": checks + phase_cell_checks,
                "failures": failures,
            }
        )
        total_checks += checks + phase_cell_checks
        total_failures += failures
    return {
        "witnesses": results,
        "checks": total_checks,
        "failures": total_failures,
    }


def control_and_negative_checks(scans: Dict[int, Dict]) -> Dict:
    """Explicit checks on trivial negative controls and high-multiplicity controls."""
    checks = 0
    failures = 0
    trivial: Dict[str, Dict] = {}
    for rule, word in ((0, "0"), (255, "1"), (8, "0")):
        scan = scans[rule]
        ok = (
            scan["classes_total"] == 1
            and scan["class_counts"]["by_kind"]["fixed_point"] == 1
            and scan["classes"][0]["word"] == word
            and scan["classes"][0]["p"] == 1
            and scan["classes"][0]["s_raw"] == 0
        )
        checks += 1
        if not ok:
            failures += 1
        trivial[str(rule)] = {
            "classes_total": scan["classes_total"],
            "word": scan["classes"][0]["word"] if scan["classes"] else None,
            "p": scan["classes"][0]["p"] if scan["classes"] else None,
            "kind": scan["classes"][0]["kind"] if scan["classes"] else None,
            "only_trivial_fixed_point": ok,
        }

    necklace_total = core.primitive_necklace_count_total(CAPS["p_max"])
    controls: Dict[str, Dict] = {}
    for rule in (170, 204):
        scan = scans[rule]
        checks += 1
        count_ok = scan["classes_total"] == necklace_total
        if not count_ok:
            failures += 1
        if rule == 170:
            kind_ok = (
                scan["class_counts"]["by_kind"]["general_temporal_cycle"] == 0
                and scan["class_counts"]["by_kind"]["fixed_point"] == 2
            )
        else:
            kind_ok = (
                scan["class_counts"]["by_kind"]["fixed_point"] == scan["classes_total"]
            )
        checks += 1
        if not kind_ok:
            failures += 1
        controls[str(rule)] = {
            "classes_total": scan["classes_total"],
            "expected_primitive_necklaces_total": necklace_total,
            "count_matches_all_primitive_necklaces": count_ok,
            "kind_ok": kind_ok,
            "truncated": scan["truncated"],
            "classes_certified": scan["classes_certified"],
        }
    return {
        "trivial_negative_controls": trivial,
        "high_multiplicity_controls": controls,
        "primitive_necklaces_total_p_max": necklace_total,
        "checks": checks,
        "failures": failures,
    }


def collect() -> Dict:
    scans: Dict[int, Dict] = {}
    index_by_rule: Dict[int, Dict[Tuple[int, str], Dict]] = {}
    panel_records: List[Dict] = []
    for entry in PANEL:
        rule = int(entry["rule"])
        scan = core.enumerate_rule_backgrounds(
            rule, p_max=CAPS["p_max"], certificate_cap=entry["certificate_cap"]
        )
        scans[rule] = scan
        index_by_rule[rule] = {
            (e["p"], e["word"]): e for e in scan["class_index"]
        }

    witnesses = verify_witnesses(index_by_rule)
    controls = control_and_negative_checks(scans)

    # Bounded basin / dominance evidence on declared finite rings.
    basin_by_rule: Dict[str, List[Dict]] = {}
    basin_checks = 0
    basin_failures = 0
    for entry in PANEL:
        rule = int(entry["rule"])
        known = {(e["p"], e["word"]): e["kind"] for e in scans[rule]["class_index"]}
        rows = []
        for n in CAPS["basin_ring_sizes"]:
            census = core.ring_attractor_census(rule, n, known)
            rows.append(census)
            basin_checks += census["ring_size"]
            basin_failures += census["unmatched_basin_states"]
            basin_failures += census["spatial_period_cycle_failures"]
        basin_by_rule[str(rule)] = rows

    # Deterministic LCG ring probe (bounded, numerically supported only).
    lcg_by_rule: Dict[str, Dict] = {}
    for entry in PANEL:
        rule = int(entry["rule"])
        known = {(e["p"], e["word"]): e["kind"] for e in scans[rule]["class_index"]}
        lcg_by_rule[str(rule)] = core.lcg_ring_probe(
            rule,
            known,
            size=CAPS["lcg_ring_size"],
            trials=CAPS["lcg_trials"],
            horizon=CAPS["lcg_horizon"],
            seed=CAPS["lcg_seed"],
            stride=CAPS["lcg_trial_stride"],
            periodic_return_cap=CAPS["lcg_periodic_return_cap"],
        )

    # Public scan records (drop the internal class index; keep digest + counts).
    for entry in PANEL:
        rule = int(entry["rule"])
        scan = scans[rule]
        record = {
            "rule": rule,
            "role": entry["role"],
            "p_max": scan["p_max"],
            "classes_total": scan["classes_total"],
            "classes_certified": scan["classes_certified"],
            "certificate_cap": scan["certificate_cap"],
            "truncated": scan["truncated"],
            "class_counts": scan["class_counts"],
            "classes_by_p": scan["classes_by_p"],
            "temporal_period_histogram": scan["temporal_period_histogram"],
            "all_classes_sha256": scan["all_classes_sha256"],
            "classes": scan["classes"],
            "checks": scan["checks"],
        }
        panel_records.append(record)

    checks_summary = {
        "enumeration_cycles_scanned": sum(s["checks"]["cycles_scanned"] for s in scans.values()),
        "enumeration_primitive_cycles": sum(s["checks"]["primitive_cycles"] for s in scans.values()),
        "enumeration_class_consistency_failures": sum(
            s["checks"]["class_consistency_failures"] for s in scans.values()
        ),
        "certificate_checks": sum(s["checks"]["certificate_checks"] for s in scans.values()),
        "certificate_failures": sum(s["checks"]["certificate_failures"] for s in scans.values()),
        "witness_checks": witnesses["checks"],
        "witness_failures": witnesses["failures"],
        "negative_control_checks": controls["checks"],
        "negative_control_failures": controls["failures"],
        "basin_ring_state_checks": basin_checks,
        "basin_failures": basin_failures,
    }
    checks_summary["exact_failures_total"] = (
        checks_summary["enumeration_class_consistency_failures"]
        + checks_summary["certificate_failures"]
        + checks_summary["witness_failures"]
        + checks_summary["negative_control_failures"]
        + checks_summary["basin_failures"]
    )

    model = {
        "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1; R in 0..255",
        "ring_boundary": (
            "synchronous radius-one ring of length p, cell i neighbours i-1 and i+1 mod p"
        ),
        "bit_encoding": "cell i = bit i of an integer; cell 0 leftmost; shift_s[i] = x[(i-s) mod p]",
        "periodic_background_class": (
            "shift equivalence class of a temporal cycle of F_R on primitive words of "
            "minimal spatial period p <= p_max; representative = lexicographically "
            "minimal rotation over all rotations of all states in the cycle"
        ),
        "classification": (
            "shift return (q,d) = least q>=1 with F_R^q(w)=shift_d(w); q=1,d=0 fixed_point; "
            "q=1,d!=0 shift_ether; q>1 general_temporal_cycle (d!=0 generalized shift wave, "
            "d=0 plain temporal cycle); temporal period L = q*p/gcd(p,d)"
        ),
        "phase_formulas": {
            "shift_ether": "F_R^t(w)[i] = w[(i - s*t) mod p] for t = 0..L-1",
            "generalized": "F_R^(q*k+r)(w) = shift_(k*d)(F_R^r(w)) for 0<=r<q, 0<=k<p/gcd(p,d)",
            "fixed_point": "F_R(w) = w",
        },
        "dedup": "shift orbits only (no reflection, no time reversal)",
        "evidence_type": (
            "exact integer / boolean enumeration and SHA-256 certificates; basin census exact "
            "on declared finite rings; LCG ring probe is bounded numerical evidence only"
        ),
        "labels": (
            "proved, independently reproduced, numerically supported, conjectural, refuted"
        ),
    }

    return {
        "lane": LANE,
        "status_labels": model["labels"],
        "evidence_type": model["evidence_type"],
        "model": model,
        "caps": CAPS,
        "panel": PANEL,
        "background_scan": panel_records,
        "negative_and_control_checks": controls,
        "witness_recovery": witnesses,
        "basin_evidence": {
            "label": "bounded_exact_finite_ring_census",
            "note": (
                "Exact exhaustive attractor/basin census on the declared rings; bounded to "
                "rings n <= 14 and not an asymptotic or probability claim. Top entries are "
                "listed; all_basin_sha256 commits to the full class-to-basin mapping."
            ),
            "rings": CAPS["basin_ring_sizes"],
            "by_rule": basin_by_rule,
        },
        "lcg_ring_probe": {
            "label": "numerically_supported_bounded_horizon_sample",
            "note": (
                "Deterministic LCG initial rows on one declared large ring, evolved for a "
                "declared finite horizon; a hit means the row landed on the orbit of a "
                "discovered background class. No probability or ergodic claim."
            ),
            "by_rule": lcg_by_rule,
        },
        "checks_summary": checks_summary,
    }


def main() -> None:
    results = collect()
    out = BASE / "data" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")

    sources: Dict[str, str] = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            sources[rel] = sha256_file(path)
    manifest = {
        "lane": LANE,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": sha256_file(out),
        "source_sha256": sources,
        "parameters": {
            "caps": CAPS,
            "panel": PANEL,
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    cs = results["checks_summary"]
    print(
        "wrote",
        out,
        "| rules",
        len(PANEL),
        "| classes",
        sum(r["classes_total"] for r in results["background_scan"]),
        "| certs",
        sum(r["classes_certified"] for r in results["background_scan"]),
        "| exact failure total",
        cs["exact_failures_total"],
    )


if __name__ == "__main__":
    main()
