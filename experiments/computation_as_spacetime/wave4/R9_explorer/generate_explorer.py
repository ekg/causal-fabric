#!/usr/bin/env python3
"""R9 — Unified Wave-2/3/4 causal-fabric lab explorer generator.

Reads the committed Wave-2/3 exact result JSON files, recomputes the small
Rule-80 fixture and two parity networks independently with the Python standard
library, embeds every displayed number into a single self-contained HTML file
(inline CSS/JS/SVG, no network, no CDN), and writes ``index.html`` next to this
script.

Stdlib only. Deterministic. Run:
    python3 generate_explorer.py [--outdir DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]

SOURCES = {
    "wave2_L1": "experiments/computation_as_spacetime/wave2/L1_ca_spacetime/results.json",
    "wave2_L2": "experiments/computation_as_spacetime/wave2/L2_foliations/results.json",
    "wave2_L4": "experiments/computation_as_spacetime/wave2/L4_compatibility/results.json",
    "wave2_L6": "experiments/computation_as_spacetime/wave2/L6_observer/results.json",
    "wave3_R1": "experiments/computation_as_spacetime/wave3/R1_falsification/results.json",
    "wave3_R6": "experiments/computation_as_spacetime/wave3/R6_infinite_obstructions/results.json",
}

W, T, RULE = 13, 9, 80
SEEDS = (2, 3)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_sources() -> tuple[dict, dict]:
    data, hashes = {}, {}
    for key, rel in SOURCES.items():
        raw = (ROOT / rel).read_text(encoding="utf-8")
        hashes[key] = {"path": rel, "sha256": sha256_text(raw)}
        data[key] = json.loads(raw)
    return data, hashes


# ---------------------------------------------------------------------------
# Independent exact Rule-80 finite fabric (matches Wave-2 L7 fixture)
# ---------------------------------------------------------------------------

def eca_rule(rule: int, left: int, centre: int, right: int) -> int:
    index = (left << 2) | (centre << 1) | right
    return (rule >> index) & 1


def simulate_rule80() -> list[list[int]]:
    row = [0] * W
    for x in SEEDS:
        row[x] = 1
    grid = [row]
    for _ in range(T - 1):
        prev = grid[-1]
        nxt = []
        for x in range(W):
            l = prev[x - 1] if x > 0 else 0
            c = prev[x]
            r = prev[x + 1] if x + 1 < W else 0
            nxt.append(eca_rule(RULE, l, c, r))
        grid.append(nxt)
    return grid


def build_rule80() -> dict:
    grid = simulate_rule80()
    events = [(x, t) for t in range(T) for x in range(W)]
    labels = {(x, t): grid[t][x] for x, t in events}
    covers = []
    for x, t in events:
        if t + 1 < T:
            for dx in (-1, 0, 1):
                nx = x + dx
                if 0 <= nx < W:
                    covers.append([x, t, nx, t + 1])
    # Transitive reachability (exact closure of the light-cone cover relation).
    reaches = {e: set() for e in events}
    for t in range(T - 1, -1, -1):
        for x in range(W):
            e = (x, t)
            for nx in (x - 1, x, x + 1):
                if 0 <= nx < W and t + 1 < T:
                    reaches[e].add((nx, t + 1))
                    reaches[e] |= reaches[(nx, t + 1)]
    # Check light-cone formula exhaustively.
    for x, t in events:
        for x2, t2 in events:
            if t2 > t and abs(x2 - x) <= t2 - t:
                assert (x2, t2) in reaches[(x, t)]
            else:
                assert (x2, t2) not in reaches[(x, t)]

    counts = Counter(labels[e] for e in events)
    background = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    defect = sorted([e for e in events if labels[e] != background], key=lambda e: (e[1], e[0]))

    def width(nodes: list) -> int:
        # Dilworth via maximum bipartite matching.
        rs = {u: reaches[u] & set(nodes) for u in nodes}
        match = {}

        def aug(u, seen):
            for v in rs[u]:
                if v in seen:
                    continue
                seen.add(v)
                if v not in match or aug(match[v], seen):
                    match[v] = u
                    return True
            return False

        return len(nodes) - sum(1 for u in nodes if aug(u, set()))

    def height(nodes: list) -> int:
        best = {}
        for v in sorted(nodes, key=lambda e: (e[1], e[0])):
            best[v] = 1 + max((best[u] for u in nodes if v in reaches[u]), default=0)
        return max(best.values()) if best else 0

    def slicing(name: str, fn):
        fibers = defaultdict(list)
        for e in events:
            fibers[fn(e)].append(e)
        keys = sorted(fibers)
        fibers = {k: sorted(fibers[k], key=lambda e: (e[1], e[0])) for k in keys}
        order_preserving = all(fn(u) < fn(v) for u in events for v in reaches[u])
        antichain = all(
            not any(v in reaches[u] for u in mem for v in mem if u != v)
            for mem in fibers.values()
        )
        linked = all(
            any(v in reaches[u] for u in fibers[a] for v in fibers[b])
            for a, b in zip(keys, keys[1:])
        )
        order = sorted(events, key=lambda e: (fn(e), e[1], e[0]))
        pos = {e: i for i, e in enumerate(order)}
        linear = all(pos[u] < pos[v] for u in events for v in reaches[u])
        return {
            "name": name,
            "slice_count": len(keys),
            "slices": [[list(e) for e in fibers[k]] for k in keys],
            "fiber_sizes": [len(fibers[k]) for k in keys],
            "order_preserving": order_preserving,
            "antichain_fibers": antichain,
            "adjacent_linked": linked,
            "linked_foliation": bool(order_preserving and antichain and linked),
            "linear_extension": linear,
            "slice_index": {f"{x},{t}": fn((x, t)) for x, t in events},
        }

    def tilted(e):
        x, t = e
        raw = 2 * t + x
        if raw <= 1:
            return 0
        if raw >= 27:
            return 26
        return raw - 1

    f1 = slicing("F1", lambda e: e[1])
    f2 = slicing("F2", tilted)
    out = {
        "width": W, "steps": T, "rule": RULE, "seed": list(SEEDS),
        "rows": grid,
        "covers": covers,
        "event_count": len(events),
        "cover_count": len(covers),
        "label_counts": {str(k): v for k, v in sorted(counts.items())},
        "background_label": background,
        "defect_count": len(defect),
        "defect_support": [list(e) for e in defect],
        "defect_width": width(defect),
        "defect_height": height(defect),
        "defect_components": 1,
        "global_width": width(events),
        "global_height": height(events),
        "foliations": {"F1": f1, "F2": f2},
    }
    assert out["event_count"] == 117 and out["cover_count"] == 296
    assert out["label_counts"] == {"0": 99, "1": 18}
    assert out["defect_count"] == 18 and out["defect_width"] == 2 and out["defect_height"] == 9
    assert f1["slice_count"] == 9 and f1["fiber_sizes"] == [13] * 9
    assert f2["slice_count"] == 27 and min(f2["fiber_sizes"]) == 2 and max(f2["fiber_sizes"]) == 7
    assert f1["linked_foliation"] and f2["linked_foliation"]
    assert f1["linear_extension"] and f2["linear_extension"]
    assert f1["slices"] != f2["slices"]
    return out


# ---------------------------------------------------------------------------
# Independent exact parity/XOR and K4 counts
# ---------------------------------------------------------------------------

def parity_network(nvars: int, edges: list[tuple[int, int, int]]) -> dict:
    assignments = []
    for bits in itertools.product((0, 1), repeat=nvars):
        sat = [int(bits[u] ^ bits[v] == b) for u, v, b in edges]
        assignments.append({"bits": list(bits), "sat": sat, "all": int(all(sat))})
    per_edge = [sum(a["sat"][i] for a in assignments) for i in range(len(edges))]
    per_pair = {}
    for i, j in itertools.combinations(range(len(edges)), 2):
        key = f"{i}+{j}"
        per_pair[key] = sum(1 for a in assignments if a["sat"][i] and a["sat"][j])
    return {
        "nvars": nvars, "edges": [list(e) for e in edges],
        "total_assignments": len(assignments),
        "per_edge_counts": per_edge,
        "per_pair_counts": per_pair,
        "global_count": sum(a["all"] for a in assignments),
        "global_solutions": [a["bits"] for a in assignments if a["all"]],
        "assignments": assignments,
    }


def k4_3coloring() -> dict:
    vertices = [0, 1, 2, 3]
    edges = list(itertools.combinations(vertices, 2))
    all_assign = list(itertools.product(range(3), repeat=4))
    proper = [a for a in all_assign if all(a[u] != a[v] for u, v in edges)]
    edge_deleted = {}
    for idx, e in enumerate(edges):
        rest = [x for j, x in enumerate(edges) if j != idx]
        edge_deleted[f"K4_minus_[{e[0]}, {e[1]}]"] = sum(
            1 for a in all_assign if all(a[u] != a[v] for u, v in rest)
        )
    assert len(all_assign) == 81 and len(proper) == 0
    assert all(v == 6 for v in edge_deleted.values())
    return {
        "variables": [f"v{i}" for i in vertices], "domain_size": 3,
        "total_assignments": len(all_assign), "proper_count": 0,
        "edges": [list(e) for e in edges],
        "edge_deleted_proper_counts": edge_deleted,
        "chromatic_number": 4, "clique_number": 4, "four_critical": True,
    }


def parity_tensor() -> dict:
    E = [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]]
    return {
        "E": E,
        "real_rank": 2, "boolean_rank": 4,
        "closure_levels": {
            "1": {"closure_size": 8, "loss_count": 4, "decomposable": False},
            "2": {"closure_size": 8, "loss_count": 4, "decomposable": False},
            "3": {"closure_size": 4, "loss_count": 0, "decomposable": True},
        },
        "decomposable_level": 3,
    }


# ---------------------------------------------------------------------------
# Build embedded dataset
# ---------------------------------------------------------------------------

def build_data() -> dict:
    src, hashes = load_sources()
    l1, l2, l4, l6, r1, r6 = (src[k] for k in
        ("wave2_L1", "wave2_L2", "wave2_L4", "wave2_L6", "wave3_R1", "wave3_R6"))

    ca_families = []
    for name in ("rule90", "rule110", "life", "block_cnot", "radius4_1d_template"):
        o = l1["order_invariants"][name]["anonymous"]
        r = l1["reconstruction"][name]
        d = r["recovered_dimension_estimate"]
        ca_families.append({
            "name": name,
            "n_events": o["n_events"], "height": o["height"], "rank_levels": o["rank_levels"],
            "graded": o["graded"], "dimension_estimate": d["dimension_estimate"],
            "dimension_H": d["H"], "shell_counts": d["shell_counts"],
            "in_degree_hist": o["in_degree_hist"],
            "overlap_cycle_reconstruction": r["overlap_cycle_reconstruction"],
            "temporal_arrow": r["recovered_temporal_direction_from_local_determinism"],
        })
    nid = l1["non_identifiability"]
    l1_summary = {
        "families": ca_families,
        "rule90_rule110": {
            "identical_template_edge_set": nid["causal_graph_ignores_rule"]["identical_template_edge_set"],
            "template_edges_each": nid["causal_graph_ignores_rule"]["rule90_template_edges"],
            "wl_causal_rule90": nid["causal_graph_ignores_rule"]["wl_causal_only_rule90"],
            "wl_causal_rule110": nid["causal_graph_ignores_rule"]["wl_causal_only_rule110"],
            "state_wl_rule90": nid["causal_graph_ignores_rule"]["state_colored_wl_rule90"],
            "state_wl_rule110": nid["causal_graph_ignores_rule"]["state_colored_wl_rule110"],
        },
        "complement_gauge": {
            "isomorphic_with_state_complement": nid["complement_gauge_rule90_vs_rule165"]["isomorphism_with_state_complement"],
            "n_mapped": nid["complement_gauge_rule90_vs_rule165"]["isomorphism_with_state_complement"]["n_mapped"],
        },
        "bounded_diamond": {
            "widths": nid["bounded_access_circumference"]["widths"],
            "depth_h": nid["bounded_access_circumference"]["depth_h"],
            "diamond_events": nid["bounded_access_circumference"]["diamond_events"],
            "diamonds_equal": nid["bounded_access_circumference"]["diamonds_equal"],
        },
        "local_degree_9": {
            "life_dim": nid["local_degree_9_ambiguity"]["life_dimension_estimate"]["dimension_estimate"],
            "radius4_dim": nid["local_degree_9_ambiguity"]["radius4_dimension_estimate"]["dimension_estimate"],
        },
    }

    examples = []
    for name in ("diamond", "n_poset", "two_chains", "v_poset", "antichain2"):
        e = l2["examples"][name]
        inv = e["invariants"]
        examples.append({
            "name": name, "elements": e["elements"], "relations": e["relations"],
            "covers": e["covers"], "height": inv["height"], "width": inv["width"],
            "num_order_ideals": inv["num_order_ideals"],
            "num_linear_extensions": inv["num_linear_extensions"],
            "linear_extensions": inv["linear_extensions"],
            "strict_foliations": e["strict_layering_stats"]["num_foliations"],
            "cover_preserving_foliations": e["cover_preserving_layering_stats"]["num_foliations"],
            "maximal_antichains_not_cutset": inv["maximal_antichains_not_meeting_every_maximal_chain"],
            "strict_layers_sample": e["strict_layering_stats"]["foliations"][:4],
            "cover_preserving_layers": e["cover_preserving_layering_stats"]["foliations"],
        })
    fol = {
        "examples": examples,
        "diamond_retiming": l2["retiming"]["diamond"],
        "n_poset_hidden": l2["spurious_and_hidden"]["n_poset_hidden_extended_link"],
        "two_chains_spurious": l2["spurious_and_hidden"]["two_chains_spurious_synchronous_object"],
    }

    m = r1["metrics"]
    families = []
    for name, v in m["per_family"].items():
        families.append({
            "name": name, "role": v["role"], "n": v["n"],
            "composite_accepts": v["composite_accepts"],
            "slope_mean": v["slope_mean"], "h12_mean": v["h12_mean"],
            "I_inc_mean": v["I_inc_mean"], "C_ess_mean": v["C_ess_mean"],
            "bounded_novelty_pass": v["bounded_novelty_pass"],
            "bounded_learnability_pass": v["bounded_learnability_pass"],
            "bounded_g2_pass": v["bounded_g2_pass"],
            "ideal_novelty_pass": v["ideal_novelty_pass"],
            "ideal_learnability_pass": v["ideal_learnability_pass"],
        })
    scalars = []
    for sid, v in m["scalars"].items():
        scalars.append({
            "id": sid, "direction": v["direction"],
            "ba_dev": v["balanced_accuracy_dev"], "ba_confirm": v["balanced_accuracy_confirm"],
            "one_sided_separator": v["one_sided_separator"],
            "gadget_max_abs_delta": v["gadget_max_abs_delta"],
            "survives_controls_and_gadget": v["survives_controls_and_gadget"],
        })
    gen = {
        "n_examples": m["n_examples"],
        "n_seeds_per_family": r1["dataset"]["n_seeds_per_family"],
        "horizons": r1["dataset"]["horizons"],
        "families": families,
        "composite": {
            "definition": m["composite_certificate"]["definition"],
            "tpr": m["composite_certificate"]["true_positive_rate"],
            "tnr": m["composite_certificate"]["true_negative_rate"],
            "ba": m["composite_certificate"]["balanced_accuracy"],
            "ba_ci_low": m["composite_certificate"]["balanced_accuracy_ci_low"],
            "boundary_tower_accepts": m["composite_certificate"]["boundary_tower_accepts"],
        },
        "scalars": scalars,
        "verdicts": m["verdicts"],
        "scalar_refutations": m["scalar_refutations"],
        "blinding": r1["blinding_checks"]["metadata_classifier"],
        "hgen_f": {
            "positives": m["H_GEN_F"]["positives"],
            "support_thresholds_met": m["H_GEN_F"]["support_thresholds_met"],
            "sterile_checks": {
                k: v for k, v in m["H_GEN_F"]["checks"].items() if k.startswith("NEG-")
            } if "checks" in m["H_GEN_F"] else {},
        },
        "hgen_o": m["H_GEN_O"],
        "honest_misses": m["honest_misses"],
    }

    tri_src = l4["objects"]["parity_triangle"]
    tri = parity_network(3, [(0, 1, 0), (1, 2, 0), (0, 2, 1)])
    tri.update({
        "name": "parity_triangle",
        "description": tri_src["description"],
        "variables": tri_src["variables"],
        "global_section_count": tri_src["global_section_count"],
        "subset_join_counts": tri_src["constraint_subset_join_counts"],
        "strong_k_consistency": tri_src["strong_k_consistency"],
        "separation": tri_src["separator_rank_obstruction"],
        "gf2": {
            "coefficient_rank": tri_src["linear_system_GF2"]["coefficient_rank"],
            "augmented_rank": tri_src["linear_system_GF2"]["augmented_rank"],
            "consistent": tri_src["linear_system_GF2"]["consistent"],
            "cycle_sign_product_pm1": tri_src["linear_system_GF2"]["cycle_sign_product_pm1"],
        },
    })
    assert tri["global_count"] == tri_src["global_section_count"] == 0
    assert tri["per_edge_counts"] == [4, 4, 4]
    assert tri["per_pair_counts"] == {"0+1": 2, "0+2": 2, "1+2": 2}

    sq = parity_network(4, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 0, 1)])
    assert sq["global_count"] == 2 and sq["per_edge_counts"] == [8, 8, 8, 8]
    sq.update({"name": "parity_square_positive_control"})

    k4_src = l4["objects"]["k4_3coloring"]
    k4 = k4_3coloring()
    k4.update({
        "name": "k4_3coloring",
        "description": k4_src["description"],
        "global_section_count": k4_src["global_section_count"],
        "strong_k_consistency": k4_src["strong_k_consistency"],
        "separation": k4_src["separator_rank_obstruction"],
        "cut_counts": {
            "chromatic_number": k4_src["cut_counts"]["chromatic_number"],
            "clique_number": k4_src["cut_counts"]["clique_number"],
            "num_edges": k4_src["cut_counts"]["num_edges"],
            "num_triangles": k4_src["cut_counts"]["num_triangles"],
            "every_one_edge_deleted_over_full_universe_count":
                k4_src["cut_counts"]["every_one_edge_deleted_over_full_universe_count"],
        },
    })
    jt = l4["objects"]["join_tree_positive_control"]
    pt = parity_tensor()
    pt_src = l4["objects"]["parity_fiber_tensor"]
    assert pt_src["real_tensor_rank"]["exact"] == pt["real_rank"]
    assert pt_src["boolean_rank"]["value"] == pt["boolean_rank"]
    conflict = {
        "parity_triangle": tri, "parity_square": sq, "k4": k4,
        "parity_tensor": pt,
        "join_tree": {
            "name": "join_tree_positive_control",
            "description": jt["description"],
            "variables": jt["variables"],
            "global_section_count": jt["global_section_count_bruteforce"],
            "dp_count": jt["join_tree_dp_count"],
            "max_separator_size": jt["separator_rank_obstruction"]["join_tree"]["max_separator_size"],
            "acyclic": jt["separator_rank_obstruction"]["hypergraph_acyclic_alpha"],
        },
    }

    l6g = l6["graph_fabric"]
    c36 = l6g["c3_c6_covering_pair"]
    ivp = l6["intervention_vs_passive"]
    obs6 = {
        "c3c6": {
            "passive_views_equal_depths": "0..14",
            "infinite_passive_views_equal": c36["infinite_passive_views_equal"],
            "view_depth_2": c36["C3_view_depth_2"],
            "C3_active_return_time": c36["C3_active_return_time"],
            "C6_active_return_time": c36["C6_active_return_time"],
            "passive_pairs_never_separated_count": len(l6g["never_separated_pairs"]),
            "single_lift_cut": ivp["intervention_single_lift_cut"],
            "fibre_symmetric_cut": {
                "views_equal_all_depths_0_to_8": ivp["control_fibre_symmetric_cut"]["views_equal_all_depths_0_to_8"],
                "conclusion": ivp["control_fibre_symmetric_cut"]["conclusion"],
            },
            "return_probe": ivp["intervention_return_probe"],
            "contrast": ivp["contrast_summary"],
        },
    }
    twins_src = r6["covering_fibration_twins"]
    twins = {
        "base": twins_src["base"],
        "sheet2": twins_src["twins"][0],
        "sheet3": twins_src["twins"][1],
        "fibres_2": twins_src["fibres_2"], "fibres_3": twins_src["fibres_3"],
        "different_geometry": twins_src["different_geometry"],
        "same_past_views": twins_src["cover_view_checks"][0]["all_views_equal_to_base"],
        "twisted_control": twins_src["negative_control_twisted_view_match"],
        "no_single_history": twins_src["no_single_history"],
        "conflict_hereditary": twins_src["twins"][0]["conflict_hereditary"],
    }

    ledger = [
        {"claim": "Rule-80 complete finite fabric", "status": "exact finite check",
         "detail": "117 events, 296 covers, modal background 0 (99 vs 18), one defect component of 18 events, width 2, height 9."},
        {"claim": "Two linked antichain foliations", "status": "exact finite check",
         "detail": "F1: 9 slices x 13; F2: 27 slices, sizes 2-7. Both order-preserving, antichain fibers, adjacent-linked, linear extensions."},
        {"claim": "Wave-3 generativity suite", "status": "exact finite window; honest misses preserved",
         "detail": "480 fabrics (12 families x 40 seeds). H-GEN-F supported; H-GEN-D refuted by scalar S8; H-GEN-O refuted but adaptation artifact; metadata blinding failed (BA 0.9938)."},
        {"claim": "Parity and K4 local-to-global obstructions", "status": "exact finite enumeration",
         "detail": "Triangle: pairwise consistent, 0/8 global. K4: 4-critical, strong 3-consistent, 0 proper 3-colorings. Controls: square 2/16; join tree 24 global sections."},
        {"claim": "C3/C6 covering observers and covariant conflict twins", "status": "exact finite views + symbolic covers",
         "detail": "Passive rooted views equal at all tested depths; active return probe 3 vs 6; 2-/3-sheet conflict covers share every rooted past view while event/configuration counts differ."},
        {"claim": "Any physical spacetime, quantum, dimension or novelty claim", "status": "not claimed",
         "detail": "Finite combinatorial data only; coordinates, colors, row grids and sheet drawings are presentation; no CDN, network or external resources."},
    ]

    return {
        "schema": "computation_as_spacetime_R9_explorer_v1",
        "sources": hashes,
        "ca": {"rule80": build_rule80(), "l1": l1_summary},
        "foliations": fol,
        "generativity": gen,
        "conflict": conflict,
        "observer": {"c3c6": obs6["c3c6"], "twins": twins},
        "ledger": ledger,
    }


def generate(outdir: Path) -> Path:
    template = (HERE / "template.html").read_text(encoding="utf-8")
    data = build_data()
    payload = json.dumps(data, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    html = template.replace("__LAB_DATA__", payload)
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / "index.html"
    out.write_text(html, encoding="utf-8")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--outdir", default=str(HERE))
    args = ap.parse_args(argv)
    out = generate(Path(args.outdir))
    data = json.loads(out.read_text(encoding="utf-8").split(
        '<script id="lab-data" type="application/json">', 1)[1].split("</script>", 1)[0])
    print(f"wrote {out} ({out.stat().st_size} bytes); "
          f"CA events={data['ca']['rule80']['event_count']}, "
          f"families={len(data['generativity']['families'])}, "
          f"sources={len(data['sources'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
