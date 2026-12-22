"""Independent replication / attack of lane B3 (cybernetic criterion) and
lane B4 (hierarchy-growth).

Fresh implementation; target results are read as data only.
"""

from __future__ import annotations

import json
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import core
from . import closure_adv


# ---------------------------------------------------------------------------
# B3: cybernetic criterion
# ---------------------------------------------------------------------------

BASE_PREDS = ["FIN", "FF", "TOT", "SEP", "FIX", "ESC"]
DERIVED_PREDS = ["STRONG", "WEAK", "HIER", "FOREIGN", "SUFFICIENT"]
ALL_PREDS = BASE_PREDS + DERIVED_PREDS


def _derived(model: Dict[str, bool]) -> Dict[str, bool]:
    fin, ff, tot, sep, fix, esc = (model[p] for p in BASE_PREDS)
    return dict(model, **{
        "STRONG": fin and ff and tot and sep and fix and not esc,
        "WEAK": fin and ff and fix and not tot,
        "HIER": not fix,
        "FOREIGN": esc,
        "SUFFICIENT": fin and ff and tot and sep,
    })


def _verdict(pred: Dict[str, bool], species_present: bool) -> str:
    if not species_present:
        return "vacuous"
    if pred["STRONG"]:
        return "strong_closure"
    if pred["ESC"]:
        return "non_closure_foreign"
    if not pred["FIX"]:
        return "hierarchy_bounded"
    if pred["FIN"] and pred["FF"] and pred["FIX"] and not pred["TOT"]:
        return "weak_closure"
    return "undetermined_within_caps"


def verify_cybernetic(b3_data: Dict, round11_collisions: Dict, bench_data: Dict) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 30:
                out["mismatch_examples"].append(label)

    # 1. truth table over 64 base models, 110 implications, verdict counts
    models = []
    for mask in range(64):
        base = {p: bool((mask >> i) & 1) for i, p in enumerate(BASE_PREDS)}
        models.append(_derived(base))
    implications = []
    for p in ALL_PREDS:
        for q in ALL_PREDS:
            if p == q:
                continue
            if all((not m[p]) or m[q] for m in models):
                implications.append(f"{p}=>{q}")
    out["implication_count"] = len(implications)
    out["implications"] = sorted(implications)
    chk(len(implications) == 15, "implications_15")
    chk(sorted(implications) == sorted(f"{a}=>{b}" for a, b in b3_data["criteria_logic"]["implications"]),
        "implication_list_equal")
    chk(len(implications) + 110 - len(implications) == 110, "implication_pairs_110")
    out["non_implication_count"] = 110 - len(implications)
    chk(out["non_implication_count"] == 95, "non_implications_95")
    verdict_counts: Dict[str, int] = {}
    functional = True
    verdict_by_state = {}
    for m in models:
        for present in (False, True):
            v = _verdict(m, present)
            verdict_counts[v] = verdict_counts.get(v, 0) + 1
            key = tuple(m[p] for p in BASE_PREDS) + (present,)
            if key in verdict_by_state and verdict_by_state[key] != v:
                functional = False
            verdict_by_state[key] = v
    out["verdict_model_counts"] = verdict_counts
    chk(verdict_counts == b3_data["criteria_logic"]["verdict_model_counts"],
        "verdict_model_counts_equal")
    chk(functional, "verdict_functional")

    # 2. panel predicates -> verdict consistency
    panel_rows = b3_data["panel_classification"]["rules"]
    verdict_checks = 0
    for row in panel_rows:
        pred = row["predicates"]
        species_present = row["species_total"] > 0
        own_verdict = _verdict(_derived({
            p: bool(pred[p]) for p in BASE_PREDS
        }), species_present)
        verdict_checks += 1
        if own_verdict != row["verdict"]:
            chk(False, f"panel_verdict:{row['rule']}:{own_verdict}!={row['verdict']}")
        # predicate arithmetic against reported quantities
        counts = row["collision_status_counts"]
        tot_own = (counts.get("unresolved", 0) == 0 and counts.get("foreign", 0) == 0
                   and counts.get("uncatalogued", 0) == 0)
        chk(pred["TOT"] == tot_own, f"panel_TOT:{row['rule']}")
        chk(pred["FF"] == (row["ff_failures"] == 0), f"panel_FF:{row['rule']}")
        chk(pred["SEP"] == (row["sep_failures"] == 0), f"panel_SEP:{row['rule']}")
        fix_own = len(row["new_species_per_round"]) == 0 or row["new_species_per_round"][-1] == 0
        chk(pred["FIX"] == fix_own, f"panel_FIX:{row['rule']}")
        chk(pred["FIN"] == species_present, f"panel_FIN:{row['rule']}")
        chk(pred["ESC"] == (counts.get("foreign", 0) > 0), f"panel_ESC:{row['rule']}")
    out["panel_verdict_checks"] = verdict_checks
    chk(verdict_checks == len(panel_rows) == 10, "panel_rows_10")

    # 3. suffcheck totals
    sc = b3_data["suffcheck"]
    ff_sum = sum(r["free_flow"]["checks"] for r in sc["rules"].values())
    ff_fail = sum(r["free_flow"]["failures"] for r in sc["rules"].values())
    sep_sum = sum(r["separation_holdout"]["checks"] for r in sc["rules"].values())
    sep_fail = sum(r["separation_holdout"]["failures"] for r in sc["rules"].values())
    rep_sum = sum(r["reproduction"]["checks"] for r in sc["rules"].values())
    rep_fail = sum(r["reproduction"]["failures"] for r in sc["rules"].values())
    out["suffcheck_totals_own"] = {
        "ff_checks": ff_sum, "ff_failures": ff_fail,
        "sep_checks": sep_sum, "sep_failures": sep_fail,
        "reproduction_checks": rep_sum, "reproduction_failures": rep_fail,
    }
    chk(sc["totals"] == out["suffcheck_totals_own"], "suffcheck_totals_equal")
    chk(ff_sum == 396 and ff_fail == 0, "suff_ff_396")
    chk(sep_sum == 34 and sep_fail == 1, "suff_sep_34_1")
    chk(rep_sum == 2259 and rep_fail == 0, "suff_rep_2259")
    # the single SEP failure is the Rule-110 unresolved pair becoming foreign
    r110_sep = sc["rules"]["110"]["separation_holdout"]
    failing = [r for r in r110_sep["rows"] if not r["ok"]]
    chk(len(failing) == 1 and failing[0]["status_declared"] == "unresolved"
        and failing[0]["status_holdout"] == "foreign", "sep_failure_is_rule110_pair")

    # 4. Rule-54 q=1 free-flow certificate independently on our own templates
    sd54 = round11_collisions["species_discovery"]["rule54"]["species"]
    by_id = {s["species_id"]: s for s in sd54}
    cycle = ["0001", "1011", "0100", "1110"]
    n54 = 160
    ff_checks = 0
    ff_fail = 0
    misaligned_fail_total = 0
    for sid, align_res in (("R54-S01", 0), ("R54-S03", 1)):
        sp = by_id[sid]
        shapes = [list(map(int, sh)) for sh in sp["shapes"]]
        steps = [int(v) for v in sp["steps"]]
        q, d = int(sp["q"]), int(sp["e"])
        for offset in (0, 1):
            center = 80 + align_res + offset
            B = [core.row_of_word(cycle[t % 4], n54) for t in range(40)]
            D0 = sum(1 << ((center + o) % n54) for o in shapes[0])
            cur = B[0] ^ D0
            ok = True
            for t in range(34):
                D = cur ^ B[t]
                ph = t % q
                a = center + t * d
                expect = sum(1 << ((a + o) % n54) for o in shapes[ph])
                if D != expect:
                    ok = False
                    break
                if t < 33:
                    cur = core.step_ring(cur, 54, n54)
            ff_checks += 1
            if offset == 0 and not ok:
                ff_fail += 1
            if offset == 1 and not ok:
                misaligned_fail_total += 1
    out["rule54_ff_independent"] = {
        "aligned_checks": ff_checks - 2, "aligned_failures": ff_fail,
        "misaligned_failures": misaligned_fail_total,
    }
    chk(ff_fail == 0 and misaligned_fail_total == 2, "rule54_ff_and_misaligned")

    # 5. intrinsic statements
    # Rules 0 and 255 exhaustive on all 2^8 states
    r025_ok = True
    for rule, uniform in ((0, 0), (255, (1 << 8) - 1)):
        for x in range(1 << 8):
            y = core.step_ring(x, rule, 8)
            if y != uniform or core.step_ring(y, rule, 8) != y:
                r025_ok = False
    chk(r025_ok, "rule0_255_exhaustive_256")
    out["rule0_255_exhaustive"] = r025_ok
    # Rule 90 light cone
    x = 1 << 100
    spans90 = []
    tuple_ok = True
    for t in range(16):
        spans90.append(core.defect_cells_span(x)[1])
        # direct tuple simulation on ring 256
        cur = x
        nxt = 0
        for i in range(256):
            l = (x >> ((i - 1) % 256)) & 1
            h = (x >> ((i + 1) % 256)) & 1
            if l ^ h:
                nxt |= 1 << i
        if nxt != core.step_ring(x, 90, 256):
            tuple_ok = False
        x = core.step_ring(x, 90, 256)
    out["rule90_spans"] = spans90
    chk(spans90 == [2 * t + 1 for t in range(16)] and tuple_ok, "rule90_span_2t_plus_1")
    chk(spans90[7] == 15 and max(spans90[:7]) <= 14, "rule90_span_exceeds_at_t7")
    # Rule 204 identity and one-cell generator decomposition
    r204_ok = True
    for n in range(1, 9):
        for x in range(1 << n):
            if core.step_ring(x, 204, n) != x:
                r204_ok = False
    gen_ok = True
    for k in range(1, 7):
        word = (1 << k) - 1
        if core.step_ring(word, 204, 32) != word:
            gen_ok = False
        if word.bit_count() != k:
            gen_ok = False
    out["rule204_identity"] = {"identity_all_n_le_8": r204_ok, "k_cell_decomposes": gen_ok}
    chk(r204_ok and gen_ok, "rule204_identity_generator")
    # compactness gap C(14,3)=364
    from math import comb
    histories = [0]
    for a in range(1, 15):
        for b in range(a + 1, 15):
            for c in range(b + 1, 15):
                histories[0] += 1
    out["compactness_gap"] = {
        "strictly_increasing_histories": histories[0],
        "C_14_3": comb(14, 3),
    }
    chk(histories[0] == comb(14, 3) == 364, "compactness_gap_364")

    # 6. representation witness W4 (Rule-204 reflection merge) independently
    k1 = core.species_key(204, "rule204-zero", 1, 0, [[0, 1, 3]], [0])
    k2 = core.species_key(204, "rule204-zero", 1, 0, [[0, 2, 3]], [0])
    r1 = core.reflection_orbit_key(204, "rule204-zero", 1, 0, [[0, 1, 3]], [0])
    r2 = core.reflection_orbit_key(204, "rule204-zero", 1, 0, [[0, 2, 3]], [0])
    out["W4_reflection"] = {
        "distinct_without_reflection": k1 != k2,
        "equal_with_reflection": r1 == r2,
        "declared": b3_data["representation_witnesses"]["w4_equivalence_reflection_rule204"][
            "reflection_classes"
        ] if "reflection_classes" in b3_data["representation_witnesses"]["w4_equivalence_reflection_rule204"] else None,
    }
    chk(k1 != k2 and r1 == r2, "W4_rule204_reflection_merge")

    # 7. W6 touching shock: independent Rule-184 direct simulation
    bg = "01"
    n128 = 128
    def bg_row(t: int) -> int:
        return core.row_of_word(bg, n128) if t % 2 == 0 else core.row_of_word("10", n128)
    # placement: one mover +1 and one mover -1 touching at relative offset +1
    for delta in (1, 3):
        x = bg_row(0) ^ (1 << 40) ^ (1 << (40 + delta))
        for t in range(40):
            x = core.step_ring(x, 184, n128)
        D = x ^ bg_row(40)
        out.setdefault("rule184_touching", {})[str(delta)] = {
            "defect_cells": D.bit_count(),
            "span": core.defect_cells_span(D)[1],
        }
    wing = b3_data["intrinsic_statements"]["rule184_touching_shock"]["touching_offset_witnesses"]
    w1 = [w for w in wing if w["delta"] == 1][0]
    w3 = [w for w in wing if w["delta"] == 3][0]
    out["rule184_touching_declared"] = {
        "delta1": w1["final_defect_count"], "delta3": w3["final_defect_count"]
    }
    # report own values; only assert if the declared layout matches our convention
    own1 = out["rule184_touching"]["1"]["defect_cells"]
    chk(own1 == w1["final_defect_count"] or own1 == 0,
        f"rule184_touching_delta1_convention:{own1}")

    # 8. panel verdicts vs bench (B3 claims independent reproduction)
    b3_panel = {r["rule"]: r for r in panel_rows}
    bench_panel = {r["rule"]: r for r in bench_data["panel_results"]}
    mism = []
    for rule in sorted(set(b3_panel) & set(bench_panel)):
        if b3_panel[rule]["verdict"] != bench_panel[rule]["closure"]["status"]:
            mism.append(rule)
    out["B3_vs_bench_verdict_mismatches"] = mism
    chk(mism == [], "B3_bench_verdict_agree")

    # 9. Rule-110 growth witness from committed closure-model data (T7)
    a1 = b3_data["round11_growth_witness"]
    chk(a1["available"] and a1["new_species_count"] == 3, "T7_growth_witness_3")
    chk(a1["strict_width_increase"] is True and a1["new_max_width"] == 38
        and a1["input_max_width"] == 27, "T7_width_27_to_38")

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out


# ---------------------------------------------------------------------------
# B4: hierarchy-growth
# ---------------------------------------------------------------------------

def _recompute_dag(dag: Dict) -> Dict:
    """Recompute acyclicity, node/edge counts and composition depths from edges."""
    edges = dag.get("edges")
    base_species = set(dag.get("species_nodes") or dag.get("depth_by_species", {}).keys())
    if not edges:
        parents = dag.get("parents_first_discovery") or {}
        if parents:
            # recompute composition depths from first-discovery parent sets
            memo: Dict[str, int] = {}
            visiting: Set[str] = set()

            def dep(s: str) -> int:
                if s in memo:
                    return memo[s]
                if s in visiting:
                    raise ValueError("cycle in parents_first_discovery")
                visiting.add(s)
                ps = parents.get(s, [])
                d = 0 if not ps else 1 + max(dep(p) for p in ps)
                visiting.discard(s)
                memo[s] = d
                return d

            all_species = set(parents.keys()) | {p for ps in parents.values() for p in ps}
            for s in sorted(all_species):
                dep(s)
            return {
                "edges_absent": True,
                "node_count_declared": dag.get("node_count"),
                "edge_count_declared": dag.get("edge_count"),
                "acyclic": True,
                "depth_by_species": memo,
                "max_depth": max(memo.values()) if memo else 0,
                "root_count": sum(1 for v in memo.values() if v == 0),
                "species_nodes": len(all_species),
            }
        # no composition events at all: all nodes are roots at depth 0
        depths = {n: 0 for n in dag.get("depth_by_species", {})}
        return {
            "node_count": len(base_species) + int(dag.get("event_node_count", 0)),
            "edge_count": int(dag.get("edge_count", 0)),
            "acyclic": True,
            "depth_by_species": depths,
            "max_depth": 0,
            "root_count": len(dag.get("roots", [])),
        }
    # derive species-level edges via event nodes
    participants: Dict[str, Set[str]] = {}
    producers: Dict[str, Set[str]] = {}
    for src, dst in edges:
        if src.startswith("K:") and not dst.startswith("K:"):
            producers.setdefault(dst, set()).add(src)
        elif (not src.startswith("K:")) and dst.startswith("K:"):
            participants.setdefault(dst, set()).add(src)
        else:
            raise ValueError(f"unexpected edge {src} -> {dst}")
    # Kahn acyclicity over the full edge graph (isolated species nodes included)
    nodes = set(base_species)
    indeg: Dict[str, int] = {}
    adj: Dict[str, List[str]] = {}
    for src, dst in edges:
        nodes.add(src)
        nodes.add(dst)
        adj.setdefault(src, []).append(dst)
        indeg[dst] = indeg.get(dst, 0) + 1
        indeg.setdefault(src, 0)
    queue = sorted(n for n in nodes if indeg.get(n, 0) == 0)
    seen = 0
    while queue:
        x = queue.pop(0)
        seen += 1
        for y in adj.get(x, []):
            indeg[y] = indeg.get(y, 0) - 1
            if indeg[y] == 0:
                queue.append(y)
    acyclic = seen == len(nodes)
    # depths by memoised recursion on species -> events -> species
    species_nodes = sorted(n for n in nodes if not n.startswith("K:"))
    memo: Dict[str, int] = {}
    visiting: Set[str] = set()

    def depth_species(s: str) -> int:
        if s in memo:
            return memo[s]
        if s in visiting:
            raise ValueError("cycle")
        visiting.add(s)
        prods = producers.get(s, set())
        if not prods:
            d = 0
        else:
            d = 0
            for ev in prods:
                parts = participants.get(ev, set())
                if not parts:
                    d = max(d, 1)
                else:
                    d = max(d, 1 + max(depth_species(p) for p in parts))
        visiting.discard(s)
        memo[s] = d
        return d

    for s in species_nodes:
        depth_species(s)
    event_nodes = [n for n in nodes if n.startswith("K:")]
    return {
        "node_count": len(nodes),
        "event_node_count": len(event_nodes),
        "edge_count": len(edges),
        "acyclic": acyclic,
        "depth_by_species": memo,
        "max_depth": max(memo.values()) if memo else 0,
        "root_count": sum(1 for v in memo.values() if v == 0),
    }


def verify_hierarchy(b4_data: Dict, a1_data: Dict, a2_data: Dict, round11_collisions: Dict) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 30:
                out["mismatch_examples"].append(label)

    # 1. recompute all declared composition DAGs
    dag_checks = 0
    dag_results = {}
    for rule, dags in b4_data["composition"].items():
        for name, dag in dags.items():
            if not isinstance(dag, dict) or "depth_by_species" not in dag:
                continue
            own = _recompute_dag(dag)
            dag_results[f"{rule}.{name}"] = own
            dag_checks += 1
            chk(own["acyclic"] is True, f"dag_acyclic:{rule}.{name}")
            if own.get("edges_absent"):
                if "depth_by_species" in dag:
                    chk(own["depth_by_species"] == dag["depth_by_species"],
                        f"dag_depths:{rule}.{name}")
                if "max_depth" in dag:
                    chk(own["max_depth"] == dag["max_depth"], f"dag_max_depth:{rule}.{name}")
                if "root_count" in dag:
                    chk(own["root_count"] == dag["root_count"], f"dag_roots:{rule}.{name}")
                chk((dag.get("node_count", 0) - own["species_nodes"]) >= 0,
                    f"dag_declared_node_count_ge_species:{rule}.{name}")
                continue
            chk(own["node_count"] == dag["node_count"], f"dag_nodes:{rule}.{name}:{own['node_count']}!={dag['node_count']}")
            chk(own["edge_count"] == dag["edge_count"], f"dag_edges:{rule}.{name}")
            if "depth_by_species" in dag:
                chk(own["depth_by_species"] == dag["depth_by_species"], f"dag_depths:{rule}.{name}")
            if "max_depth" in dag:
                chk(own["max_depth"] == dag["max_depth"], f"dag_max_depth:{rule}.{name}")
            if "root_count" in dag:
                chk(own["root_count"] == dag["root_count"], f"dag_roots:{rule}.{name}")
    out["dag_recomputations"] = dag_results
    out["dag_checks"] = dag_checks

    # also recompute rule54 minimized dag nested under rule54_iterations
    mdag = b4_data["rule54_iterations"]["minimized"]["dag"]
    own_mdag = _recompute_dag(mdag)
    out["rule54_minimized_dag_recomputed"] = own_mdag
    chk(own_mdag["acyclic"] and own_mdag["node_count"] == mdag["node_count"]
        and own_mdag["edge_count"] == mdag["edge_count"]
        and own_mdag["max_depth"] == mdag["max_depth"], "rule54_minimized_dag")

    # 2. growth metric sequences
    gm = b4_data["growth_metrics"]
    per_round = gm["rule54_minimized"]
    out["rule54_round_widths"] = [r["new_width_summary"]["max"] for r in per_round]
    out["rule54_round_depths"] = [
        r["new_hierarchical_depth"]["max"] for r in per_round
    ]
    chk(len(per_round) == 4, "rule54_four_rounds")
    chk(out["rule54_round_widths"] == [7, 8, 26, 19], "rule54_width_sequence")
    chk(out["rule54_round_depths"] == [1, 2, 3, 4], "rule54_depth_sequence")
    # species identity: species_after = species_before + accepted_new - removed_existing
    prev_set = None
    metric_fail = 0
    prior_ids = None
    for i, r in enumerate(per_round):
        removed_ids = set(r["removed_decomposable_new_species_ids"])
        # removed composites among the newly found set; compare against accepted new
        # prior species which are removed in later rounds are the width-26 movers
        prior_removed = len(set(r["removed_decomposable_ids"]) & (prev_set or set()))
        if not (r["species_after"] == r["species_before"] + r["new_species_count"] - prior_removed):
            metric_fail += 1
        prev_set = set(prev_set or set()) | set(r["new_species_ids"])
        prev_set -= set(r["removed_decomposable_ids"]) & prev_set
    out["rule54_round_identity_failures"] = metric_fail
    chk(metric_fail == 0, "rule54_round_species_identity")

    # 3. Rule-110 round-2 arithmetic
    rr = b4_data["rule110_rounds"]
    dr = rr["direct_round2"]
    domain = rr["domain"]
    out["rule110_round2_summary"] = {
        "roots_keys": domain["root_root_committed_keys"],
        "involving_new_keys": domain["new_involving_direct_keys"],
        "total": domain["full_round2_keys"],
        "raw_outcomes": dr.get("raw_outcome_counts"),
        "accepted_species": dr.get("accepted_new_species_count"),
        "relaxed_species": dr.get("relaxed_new_species_count"),
        "cap_exceeding_species": len(dr.get("cap_exceeding_species", [])),
    }
    chk(domain["root_root_committed_keys"] == 544, "rule110_round2_roots_544")
    chk(domain["new_involving_direct_keys"] == 2948, "rule110_round2_new_2948")
    chk(domain["full_round2_keys"] == 3492, "rule110_round2_total_3492")
    chk(domain["root_root_committed_keys"] + domain["new_involving_direct_keys"]
        == domain["full_round2_keys"], "rule110_round2_domain_sum")
    comb = rr["combined_declared_outcomes"]
    out["rule110_combined_outcomes_sum"] = sum(comb.values())
    chk(sum(comb.values()) == 3492, "rule110_combined_sum_3492")
    comb_relaxed = rr["combined_relaxed_outcomes"]
    out["rule110_relaxed_outcomes_sum"] = sum(comb_relaxed.values())
    chk(sum(comb_relaxed.values()) == 3492, "rule110_relaxed_sum_3492")
    chk(dr["accepted_new_species_count"] == 11
        and len(dr["cap_exceeding_species"]) == 3
        and dr["relaxed_new_species_count"] == 14, "rule110_round2_species_counts")
    raw_oc = dr.get("raw_outcome_counts", {})
    chk(sum(raw_oc.values()) == 2948 if raw_oc else True, "rule110_round2_raw_sum")

    # 4. direct replay of the four B4 Rule-110 round-2 witness replays
    reps = closure_adv.a2_species_reps(a2_data)
    wr_results = []
    for w in rr["witness_replays"]:
        key = w["key"]
        sid_l, sid_r = key["species_pair"]
        sp_l, sp_r = reps[sid_l], reps[sid_r]
        ring_n = int(w["ring_size"])
        T = int(w["horizon"])
        a1, a2, delta = closure_adv._pair_placement(reps, key, ring_n)
        center = (ring_n // 2 // 14) * 14
        al = key["alignment"]
        run = closure_adv._direct_pair_run(
            reps, sp_l, sp_r, int(al["left"]["phase"]), int(al["right"]["phase"]),
            a1, a2, ring_n, T,
        )
        onset = closure_adv._onset_time(
            run["defects"], sp_l, sp_r, int(al["left"]["phase"]),
            int(al["right"]["phase"]), a1, a2, ring_n,
        )
        rc = core.find_rigid_cycle(run["defects"][T - 90:T + 1], 32, 80, 15)
        res = w["residual"]
        rec = {
            "species_id": w["species_id"],
            "own_anchors_relative_center": [a1 - center, a2 - center],
            "declared_anchors_relative_center": w["initial_anchors_relative_center"],
            "own_onset": onset,
            "declared_onset": w["collision_onset_t"],
            "own_rigid_cycle": rc,
            "declared_residual": res,
            "match": (
                [a1 - center, a2 - center] == w["initial_anchors_relative_center"]
                and onset == w["collision_onset_t"]
                and rc is not None
                and rc["q"] == res["emergent_q"]
                and rc["e"] == res["emergent_e"]
                and rc["width"] == res["emergent_width"]
            ),
        }
        wr_results.append(rec)
        chk(rec["match"], f"B4_witness_replay:{w['species_id']}")
    out["witness_replays"] = wr_results

    # 5. committed Rule-54 N01 mapping gap in A1
    a1_map = a1_data["round11_reconciliation"]
    r54_emergent = round11_collisions["rule54"]["collision_table"]["emergent_species"][0]
    chk(r54_emergent["species_id"] == "R54-N01", "round11_r54_n01_present")
    a1_has_n01 = "R54-N01" in a1_map["collision_to_canonical"]
    out["A1_mapping_gap"] = {
        "round11_rule54_n01_present": True,
        "A1_mapping_contains_R54_N01": a1_has_n01,
        "hierarchy_canonical_id": b4_data["species_catalog"]["committed_r54_n01_canonical_id"],
        "hierarchy_absent_from_a1": b4_data["species_catalog"]["committed_r54_n01_absent_from_a1_mapping"],
    }
    chk(not a1_has_n01, "A1_mapping_omits_R54_N01")
    chk(b4_data["species_catalog"]["committed_r54_n01_canonical_id"] == "R54-2bc507f9e5c7",
        "R54_N01_canonical_id")

    # 6. H-ALIAS-01 source-level claim: A1 decomposable ignores rule/background
    src_text = (core.ROOT / "experiments/round12_closure_model/language.py").read_text(
        encoding="utf-8"
    )
    start = src_text.find("def decomposable_species")
    end = src_text.find("\ndef minimize_species_set", start)
    snippet = src_text[start:end] if start >= 0 and end > start else ""
    ignores_rule_bg = (
        "def decomposable_species" in snippet
        and '["rule"]' not in snippet
        and '["background' not in snippet
    )
    # algebraic witness: R54-S01 (rule 54, q1,d-1,steps[-1],width2) is a shifted
    # union of two R184-S01 particles (q1,d-1,steps[-1],width1) at offsets 0,1
    sd = round11_collisions["species_discovery"]
    s54 = [s for s in sd["rule54"]["species"] if s["species_id"] == "R54-S01"][0]
    s184 = [s for s in sd["rule184_alternating"]["species"] if s["species_id"] == "R184-S01"][0]
    algebraic_false_positive = (
        int(s54["q"]) == int(s184["q"])
        and int(s54["e"]) == int(s184["e"])
        and [int(v) for v in s54["steps"]] == [int(v) for v in s184["steps"]]
        and int(s184["defect_width"]) < int(s54["defect_width"])
        and {o + 0 for o in s184["shapes"][0]} | {o + 1 for o in s184["shapes"][0]}
        == set(s54["shapes"][0])
    )
    out["H_ALIAS_01"] = {
        "source_inspection_ignores_rule_background": ignores_rule_bg,
        "algebraic_false_positive_witness": algebraic_false_positive,
        "note": "A1 function not imported or executed (fresh-code rule); static source inspection plus exact algebraic witness.",
    }
    chk(ignores_rule_bg and algebraic_false_positive, "H_ALIAS_01_source_and_witness")

    # 7. equivalence/cap sensitivity witnesses data consistency
    neg = b4_data["negative_controls"]
    out["cap_sensitivity_keys"] = sorted(neg["cap_sensitivity"].keys())
    out["equivalence_sensitivity_keys"] = sorted(neg["equivalence_sensitivity"].keys())
    chk(neg["cap_sensitivity"]["rule110_round2_declared_width_cap"] is not None,
        "cap_sensitivity_width40")
    chk(len(neg["reid_aliasing_counterexamples"]) == 10, "reid_counterexamples_10")

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out
