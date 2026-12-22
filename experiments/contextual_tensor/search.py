"""Bounded deterministic search summaries for lane-3 CA rectangles.

The exhaustive exact-spectrum computations for shapes (1,1) and (2,1) were
run during the lane and recorded in ``data/search_summary.json``.  This
module keeps the fast bounded parts reproducible by default; the expensive
exact-spectrum enumeration for (1,1) and (2,1) is available behind the
explicit ``--full-exact`` flag (about 5 s and 70 s respectively in this
worktree).

Search domain: all 256 elementary radius-one rules; shapes (1,1), (2,1),
(1,2); declared individual cut spectra are all seven four-party exact
flattening spectra and, separately, the full vector of ranks over all
individual-port bipartitions; environment family is the four right-wall
closures R_t = g(RT_t) and horizontal width-1 neighbor blocks.
"""

from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

from . import ca_blocks

DATA_DIR = Path(__file__).resolve().parent / "data"


def exact_spectrum_classes(shape):
    w, h = shape
    classes = defaultdict(list)
    for rule in range(256):
        spec = ca_blocks.all_seven_spectra(rule, w, h)
        key = json.dumps(spec, sort_keys=True)
        classes[key].append(rule)
    return [sorted(v) for v in classes.values()]


def rank_profile_classes(shape):
    w, h = shape
    classes = defaultdict(list)
    for rule in range(256):
        prof = ca_blocks.rank_profile(rule, w, h)
        key = tuple(prof[name] for name in ca_blocks.FOUR_PARTY_CUTS)
        classes[key].append(rule)
    return [sorted(v) for v in classes.values()]


def all_port_classes(shape):
    w, h = shape
    classes = defaultdict(list)
    for rule in range(256):
        key = ca_blocks.all_port_cut_rank_vector(rule, w, h)
        classes[key].append(rule)
    return [sorted(v) for v in classes.values()]


def basis_perm_audit(shape, exact_classes):
    """Exhaustive party-local basis-permutation check inside exact classes.

    Only supported when party dimensions are <= 4 (shapes (1,1) and (2,1)).
    """
    w, h = shape
    dims = [1 << (2 * h), 1 << (2 * h), 1 << w, 1 << w]
    if any(d > 4 for d in dims):
        raise ValueError("basis_perm_audit only for party dims <= 4")
    checked = 0
    bad = []
    for rs in exact_classes:
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                checked += 1
                if not ca_blocks.small_party_basis_perm_equiv(
                    ca_blocks.party_basis_support(rs[i], w, h),
                    ca_blocks.party_basis_support(rs[j], w, h),
                    dims,
                ):
                    bad.append([rs[i], rs[j]])
    return {"pairs_checked": checked, "non_perm_equiv_pairs": bad}


def closure_split_count(w, h, class_lists):
    split_classes = 0
    for rs in class_lists:
        if len(rs) < 2:
            continue
        found = False
        for fn in ca_blocks.CLOSURE_FNS:
            sigs = {
                r: (
                    tuple(sorted(ca_blocks.closure_profile(r, w, h, fn).items())),
                    ca_blocks.closure_behavior_signature(r, w, h, fn),
                )
                for r in rs
            }
            if len(set(sigs.values())) > 1:
                found = True
                break
        if found:
            split_classes += 1
    return split_classes


def bounded_summary(full_exact: bool = False) -> dict:
    result = {
        "domain": {
            "rules": "0..255",
            "closure_environments": list(ca_blocks.CLOSURE_FNS),
            "neighbor_rules_audited_in_certificates": [0, 51, 90, 170, 204],
            "declared_party_cuts": list(ca_blocks.FOUR_PARTY_CUTS),
        },
        "shapes": {},
    }
    for shape in [(1, 1), (2, 1), (1, 2)]:
        w, h = shape
        t0 = time.time()
        rank_classes = rank_profile_classes(shape)
        t_rank = time.time() - t0
        entry = {
            "rank_profile_class_count": len(rank_classes),
            "rank_profile_class_sizes": sorted(
                [len(v) for v in rank_classes if len(v) > 1], reverse=True
            )[:20],
            "rank_classes_split_by_closure": closure_split_count(w, h, rank_classes),
            "runtime_seconds": {"rank_profile": round(t_rank, 2)},
        }
        if shape != (1, 2):
            t0 = time.time()
            port_classes = all_port_classes(shape)
            entry["all_port_class_count"] = len(port_classes)
            entry["all_port_class_sizes"] = sorted(
                [len(v) for v in port_classes if len(v) > 1], reverse=True
            )[:20]
            entry["runtime_seconds"]["all_port_vectors"] = round(time.time() - t0, 2)
        if full_exact and shape in [(1, 1), (2, 1)]:
            t0 = time.time()
            exact_classes = exact_spectrum_classes(shape)
            t_spec = time.time() - t0
            t0 = time.time()
            audit = basis_perm_audit(shape, exact_classes)
            t_audit = time.time() - t0
            entry["exact_spectrum_class_count"] = len(exact_classes)
            entry["exact_spectrum_class_sizes"] = sorted(
                [len(v) for v in exact_classes if len(v) > 1], reverse=True
            )
            entry["exact_spectrum_classes_split_by_closure"] = closure_split_count(
                w, h, exact_classes
            )
            entry["exact_spectrum_basis_perm_audit"] = audit
            entry["runtime_seconds"]["exact_seven_spectra"] = round(t_spec, 2)
            entry["runtime_seconds"]["basis_perm_audit"] = round(t_audit, 2)
        result["shapes"][f"{w}x{h}"] = entry
    return result


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--full-exact",
        action="store_true",
        help="also recompute exhaustive exact seven-cut spectrum classes for (1,1),(2,1) (about 75 s)",
    )
    args = parser.parse_args(argv)
    out = bounded_summary(full_exact=args.full_exact)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / "search_summary.json"
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(path)


if __name__ == "__main__":
    main()
