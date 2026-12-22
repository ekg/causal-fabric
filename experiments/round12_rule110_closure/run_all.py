"""Deterministic driver for Round-12 lane A2 (rule110-closure).

Run from the repository root::

    python3 -m experiments.round12_rule110_closure.run_all

Writes ``data/results.json`` and ``manifest.json`` (SHA-256 of results and all
owned source/notes/claims/test files, command, lane and declared caps).
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence

from . import closure, collisions, conservation, core, discovery

LANE = "round12-rule110-closure"
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent

OWNED_SOURCE_FILES = [
    "experiments/round12_rule110_closure/__init__.py",
    "experiments/round12_rule110_closure/core.py",
    "experiments/round12_rule110_closure/discovery.py",
    "experiments/round12_rule110_closure/collisions.py",
    "experiments/round12_rule110_closure/conservation.py",
    "experiments/round12_rule110_closure/closure.py",
    "experiments/round12_rule110_closure/run_all.py",
    "experiments/round12_rule110_closure/notes.md",
    "experiments/round12_rule110_closure/claims.tsv",
    "tests/test_round12_rule110_closure.py",
]

CLOSURE_CAPS = {
    "pair_domain": "approaching_only",
    "separation_scales": [0, 1],
    "horizon": 220,
    "max_keys": 16000,
    "max_rounds": 3,
    "q_max": 32,
    "width_max": 40,
    "arity3_probe_policy": "distinct_velocity_triples_first_n",
    "arity3_probes_max": 6,
    "arity3_separation_scales": [0, 0],
    "ring_periods": 70,
    "initial_margin": 14,
    "verification_margin": 14,
    "backward_verify_steps": 6,
    "residual_window": 90,
    "residual_q_max": 30,
    "residual_min_checks": 15,
    "residual_span_max": 80,
    "alignment_ring_periods": 16,
    "alignment_min_ring": 160,
    "ether_p_max": 14,
    "seed_small": dict(discovery.SMALL_SCAN_CAPS),
    "seed_wide": dict(discovery.WIDE_SCAN_CAPS),
    "control_scan": dict(discovery.CONTROL_SCAN_CAPS),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def evaluator(state, key: Dict, caps: Dict) -> Dict:
    if int(key.get("arity", 2)) == 2:
        return collisions.evaluate_pair_collision(state, key, caps)
    return collisions.evaluate_multi_collision(state, key, caps)


def make_state(rule: int, bg: Dict, species: Dict[str, Dict], alignments: Dict[str, List[Dict]], caps: Dict) -> closure.LanguageState:
    return closure.LanguageState(
        rule=rule,
        backgrounds=[core.canonical_background_dict(bg)],
        species={sid: species[sid] for sid in sorted(species)},
        alignments={sid: list(alignments[sid]) for sid in sorted(alignments)},
        reaction_table={},
        conservation_basis={},
        caps=dict(caps),
        provenance={
            "species_origins": {
                sid: {"kind": "initial_seed", "source": "rule_only_seed_scan"}
                for sid in sorted(species)
            },
            "discovery_edges": [],
            "dag": {},
        },
    )


def matrix_rank(rows: Sequence[Sequence[Fraction]]) -> int:
    if not rows:
        return 0
    mat = [[Fraction(x) for x in row] for row in rows]
    n_rows = len(mat)
    n_cols = len(mat[0])
    r = 0
    for c in range(n_cols):
        piv = None
        for i in range(r, n_rows):
            if mat[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        pv = mat[r][c]
        mat[r] = [x / pv for x in mat[r]]
        for i in range(r + 1, n_rows):
            if mat[i][c] != 0:
                f = mat[i][c]
                mat[i] = [a - f * b for a, b in zip(mat[i], mat[r])]
        r += 1
        if r == n_rows:
            break
    return r


def round11_exact_reproduction(
    state: closure.LanguageState, caps: Dict, rec: Dict
) -> Dict:
    """Evaluate every Round-11 committed Rule-110 collision key with this lane."""
    coll, _meta = discovery.load_committed_json(discovery.COLLISIONS_PATH)
    entries = coll["rule110"]["collision_table"]["entries"]
    c2c = rec["coll_to_canonical"]
    rev = {v: k for k, v in c2c.items()}
    keymap: Dict[str, Dict] = {}
    for e in entries:
        al = e["alignment_pair"]
        pair = e["species_pair"]
        k = closure.make_pair_key(
            c2c[pair[0]],
            c2c[pair[1]],
            al["left"]["phase"],
            al["left"]["anchor_residue"],
            al["right"]["phase"],
            al["right"]["anchor_residue"],
            int(e["separation_scale"]),
            int(e["horizon"]),
        )
        keymap[closure.reaction_key_str(k)] = e
    our_keys = [
        k
        for k in closure.declared_collision_keys(state, caps)
        if int(k.get("arity", 2)) == 2
    ]
    match = 0
    mismatch = 0
    evaluated = 0
    kind_counts: Dict[str, int] = {}
    committed_counts: Dict[str, int] = {}
    mismatches: List[Dict] = []
    for k in our_keys:
        ks = closure.reaction_key_str(k)
        if ks not in keymap:
            continue
        e = keymap[ks]
        evaluated += 1
        r = collisions.evaluate_pair_collision(state, k, caps)
        okind = r["outcome_kind"]
        ckind = e["outcome_kind"]
        kind_counts[okind] = kind_counts.get(okind, 0) + 1
        committed_counts[ckind] = committed_counts.get(ckind, 0) + 1
        out_known = sorted(rev.get(x, x) for x in r["outgoing_known"])
        comm_known = sorted(
            c2c[x] for x in e.get("outgoing_known_species_multiset", [])
        )
        emergent_match = True
        if ckind == "emergent_resolved":
            comm_em = c2c[e["outgoing_emergent"]["species_id"]]
            emergent_match = (
                r.get("emergent") is not None and r["emergent"]["id"] == comm_em
            )
        if okind == ckind and out_known == comm_known and emergent_match:
            match += 1
        else:
            mismatch += 1
            if len(mismatches) < 5:
                mismatches.append(
                    {
                        "tag": e.get("tag"),
                        "our_outcome_kind": okind,
                        "committed_outcome_kind": ckind,
                        "our_outgoing_known": out_known,
                        "committed_outgoing_known": comm_known,
                        "emergent_match": emergent_match,
                    }
                )
    return {
        "source": discovery.COLLISIONS_PATH,
        "committed_entries": len(entries),
        "committed_unique_keys": len(keymap),
        "our_keys_matched_to_committed": evaluated,
        "exact_matches": match,
        "mismatches": mismatch,
        "mismatch_examples": mismatches,
        "our_outcome_counts": {k: kind_counts[k] for k in sorted(kind_counts)},
        "committed_outcome_counts": {
            k: committed_counts[k] for k in sorted(committed_counts)
        },
        "all_matched": mismatch == 0 and evaluated == len(keymap),
    }


def conservation_round11_comparison(
    round1_conservation: Dict, rec: Dict
) -> Dict:
    """Compare our round-1 rational conservation nullspace with Round-11 data."""
    conserved, _meta = discovery.load_committed_json(discovery.CONSERVED_PATH)
    committed = conserved["collision_table_linear_algebra"]["rule110"]
    count_system = committed["count_system"]
    c2c = rec["coll_to_canonical"]
    committed_order = conserved["collision_table_linear_algebra"]["rule110"][
        "species_order"
    ]
    committed_order_canonical = [c2c[x] for x in committed_order]
    our_vars = round1_conservation["variables"]
    if set(committed_order_canonical) != set(our_vars):
        return {
            "comparable": False,
            "reason": "species variable sets differ",
            "our_variables": our_vars,
            "committed_variables_canonical": committed_order_canonical,
        }
    perm = [committed_order_canonical.index(sid) for sid in our_vars]
    committed_basis = [
        [Fraction(int(vec[j])) for j in perm] for vec in count_system["basis_vectors"]
    ]
    our_basis = [
        [Fraction(x) for x in vec] for vec in round1_conservation["basis_vectors"]
    ]
    rank_ours = matrix_rank(our_basis)
    rank_committed = matrix_rank(committed_basis)
    rank_combined = matrix_rank(our_basis + committed_basis)
    return {
        "comparable": True,
        "our_variables": our_vars,
        "our_equations": round1_conservation["equations"],
        "our_rank": round1_conservation["rank"],
        "our_nullity": round1_conservation["nullity"],
        "committed_variables": 10,
        "committed_rank": int(count_system["rank"]),
        "committed_nullity": int(count_system["nullity"]),
        "committed_equations": int(count_system["equations"]),
        "committed_equations_note": (
            "Round-11 conserved lane used 353 equations = 334 collision rows + 19 negative controls; "
            "this lane uses the 334 collision rows only"
        ),
        "rank_ours": rank_ours,
        "rank_committed": rank_committed,
        "rank_combined": rank_combined,
        "basis_space_equal_to_committed": (
            rank_ours == rank_committed == rank_combined == len(our_basis)
        ),
        "rank_nullity_equal": (
            int(round1_conservation["rank"]) == int(count_system["rank"])
            and int(round1_conservation["nullity"]) == int(count_system["nullity"])
        ),
    }


def determinism_check(
    rule: int, bg: Dict, species: Dict[str, Dict], align: Dict[str, List[Dict]], caps: Dict
) -> Dict:
    """Exact repeat hash of one synchronous Phi round on the 7-species state."""
    state = make_state(rule, bg, species, align, caps)
    a = closure.phi(state, evaluator, caps=caps)
    b = closure.phi(state, evaluator, caps=caps)
    ha = closure.state_hash(a)
    hb = closure.state_hash(b)
    return {
        "repeat_equal": ha == hb,
        "state_hash_a": ha,
        "state_hash_b": hb,
        "projection_hash_a": closure.stabilized_projection_hash(a),
        "projection_hash_b": closure.stabilized_projection_hash(b),
    }


def compute_results() -> Dict:
    rule = 110
    ether = discovery.discover_ether(rule, CLOSURE_CAPS["ether_p_max"])
    bg = ether["background"]
    seed_discovery = discovery.discover_initial_species_rule_only(rule, bg)
    initial_species = seed_discovery["initial_species"]
    initial_alignments = {
        sid: collisions.find_alignments(rule, bg, rep)
        for sid, rep in initial_species.items()
    }
    refresh = discovery.refresh_and_reconcile_rule110(rule, bg)

    # Round-11 table seed subset: canonical IDs of committed table species.
    coll, _meta = discovery.load_committed_json(discovery.COLLISIONS_PATH)
    table_round11_ids = list(
        coll["species_discovery"]["rule110"]["table_species_ids"]
    )
    table_canonical_ids = {
        refresh["coll_to_canonical"][rid] for rid in table_round11_ids
    }
    secondary_species = {
        sid: initial_species[sid]
        for sid in initial_species
        if sid in table_canonical_ids
    }
    secondary_align = {sid: initial_alignments[sid] for sid in secondary_species}

    caps = dict(CLOSURE_CAPS)

    # Primary run: all rule-derived seed species (8 species).
    primary_state = make_state(
        rule, bg, initial_species, initial_alignments, caps
    )
    primary = closure.iterate_closure(
        primary_state, evaluator, caps=caps, max_rounds=int(caps["max_rounds"])
    )

    # Secondary run: Round-11 table subset (7 species) for direct comparison.
    secondary_state = make_state(
        rule, bg, secondary_species, secondary_align, caps
    )
    secondary_round1_phi = closure.phi(secondary_state, evaluator, caps=caps)
    secondary = closure.iterate_closure(
        secondary_state, evaluator, caps=caps, max_rounds=int(caps["max_rounds"])
    )

    reproduction = round11_exact_reproduction(secondary_state, caps, refresh)
    cons_cmp = conservation_round11_comparison(
        secondary_round1_phi.conservation_basis, refresh
    )
    determinism = determinism_check(
        rule, bg, secondary_species, secondary_align, caps
    )

    controls = discovery.negative_control_scans()

    # Collect all species reps for aliasing/re-ID checks.
    all_species: Dict[str, Dict] = {}
    for sid, rep in initial_species.items():
        all_species[sid] = rep
    for run in (primary, secondary):
        for sid, rep in run["final_state"].species.items():
            all_species[sid] = rep
    aliasing = discovery.aliasing_and_reid_checks(
        rule, bg, all_species, list(all_species.values())
    )

    def run_public(run: Dict) -> Dict:
        return {
            "rounds_run": run["rounds_run"],
            "termination": run["termination"],
            "domain_escape_witness": run["domain_escape_witness"],
            "status": run["status"],
            "history": run["history"],
            "final_species_ids": sorted(run["final_state"].species),
            "final_species_count": len(run["final_state"].species),
            "final_state_hash": closure.state_hash(run["final_state"]),
            "final_projection_hash": closure.stabilized_projection_hash(
                run["final_state"]
            ),
            "final_reaction_table_sha256": core.sha256_json(
                {
                    k: closure._outcome_projection(run["final_state"].reaction_table[k])
                    for k in sorted(run["final_state"].reaction_table)
                }
            ),
            "provenance_dag_summary": {
                k: v
                for k, v in run["final_state"].provenance.get("dag", {}).items()
                if k not in ("edges", "nodes")
            },
        }

    checks = {
        "ether_p14": ether["selected"]["p"] == 14,
        "ether_L7": ether["selected"]["L"] == 7,
        "ether_s_raw_10": ether["selected"]["shift_s_raw"] == 10,
        "ether_s_signed_minus4": ether["selected"]["shift_s_signed"] == -4,
        "ether_word": ether["selected"]["word"] == "00010011011111",
        "initial_species_rule_only_count_8": seed_discovery["initial_species_count"]
        == 8,
        "round11_reconciliation_failures": refresh["checks"]["failures"],
        "round11_reproduction_mismatches": reproduction["mismatches"],
        "round11_reproduction_all_matched": reproduction["all_matched"],
        "conservation_comparable": cons_cmp.get("comparable") is True,
        "conservation_basis_equal": cons_cmp.get("basis_space_equal_to_committed")
        is True,
        "conservation_rank_nullity_equal": cons_cmp.get("rank_nullity_equal")
        is True,
        "determinism_repeat_equal": determinism["repeat_equal"],
        "controls_vacuous_all": controls["vacuous_all"],
        "control_rule184_positive_non_vacuous": controls[
            "positive_control_non_vacuous"
        ],
        "aliasing_failures": aliasing["failures"],
    }
    failures = 0
    for key in (
        "ether_p14",
        "ether_L7",
        "ether_s_raw_10",
        "ether_s_signed_minus4",
        "ether_word",
        "initial_species_rule_only_count_8",
        "round11_reproduction_all_matched",
        "conservation_comparable",
        "conservation_basis_equal",
        "conservation_rank_nullity_equal",
        "determinism_repeat_equal",
        "controls_vacuous_all",
        "control_rule184_positive_non_vacuous",
    ):
        if not checks[key]:
            failures += 1
    failures += int(checks["round11_reconciliation_failures"])
    failures += int(checks["round11_reproduction_mismatches"])
    failures += int(checks["aliasing_failures"])
    checks["total_failures"] = failures
    checks["all_checks_passed"] = failures == 0

    results = {
        "lane": LANE,
        "round": 12,
        "evidence_type": (
            "exact integer/boolean/rational (Fraction) arithmetic and SHA-256 over "
            "finite rings; no floating point"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "ring": "cell i is bit i of integer; x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
            "shift": "shift_s(w)[i]=w[(i-s) mod p] (pattern moves right for s>0)",
            "background": "minimal temporal cycle of minimal-period spatial words; pure-shift F_R(B_t)=shift_s(B_t), L=p/gcd(p,s)",
            "defect": "D_t = X_t XOR B_t relative to declared background phase",
            "species": "rigid defect D_{t+q}=shift_d(D_t) with canonical shape/step cycle, minimal periodic window width and canonical ID R{rule}-{sha256[:12]}",
            "equivalence": "spatial translation (anchor), temporal phase shift, background-orbit phase/spatial rotation; reflection NOT quotiented (Rule 110 reflected rule is 124)",
            "closure_operator": "synchronous Phi: declared pair/arity-3 keys from S at round start; new persistent products added with certificates; conservation nullspace recomputed over resolved rows",
            "labels": [
                "proved",
                "independently reproduced",
                "numerically supported",
                "conjectural",
                "refuted",
            ],
        },
        "caps": caps,
        "ether_discovery": {
            k: v for k, v in ether.items() if k != "background"
        },
        "ether_background": core.canonical_background_dict(bg),
        "seed_discovery": seed_discovery,
        "round11_reconciliation": refresh,
        "round11_exact_reproduction": reproduction,
        "conservation_comparison_round11": cons_cmp,
        "primary_closure_run": run_public(primary),
        "secondary_round11_table_closure_run": run_public(secondary),
        "determinism_check": determinism,
        "negative_controls": controls,
        "aliasing_and_reid": aliasing,
        "checks_summary": checks,
    }
    return results


def write_manifest(results_sha256: str) -> Dict:
    source_hashes = {}
    for rel in OWNED_SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"owned source file missing: {rel}")
        source_hashes[rel] = sha256_file(path)
    manifest = {
        "command": "python3 -m experiments.round12_rule110_closure.run_all",
        "lane": LANE,
        "parameters": {"closure_caps": CLOSURE_CAPS},
        "results_file": "data/results.json",
        "results_sha256": results_sha256,
        "source_sha256": source_hashes,
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = compute_results()
    out_dir = LANE_DIR / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.json"
    results_path.write_text(
        json.dumps(results, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    results_sha = sha256_file(results_path)
    manifest = write_manifest(results_sha)
    cs = results["checks_summary"]
    print(
        f"lane={LANE} failures={cs['total_failures']} "
        f"all_checks_passed={cs['all_checks_passed']} "
        f"primary={results['primary_closure_run']['status']['primary']} "
        f"secondary={results['secondary_round11_table_closure_run']['status']['primary']} "
        f"results_sha256={manifest['results_sha256']}"
    )


if __name__ == "__main__":
    main()
