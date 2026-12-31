"""Assemble the Lane-E exact finite study result object."""
from __future__ import annotations

from typing import Dict, List

from . import controls, model, observers

SCHEMA = "spontaneous_organization_lane_e_cumulative_v1"


def build_study() -> Dict[str, object]:
    n5, K4 = 5, 4
    n6, K5 = 6, 5
    s0_5 = (model.RAW,) * n5
    s0_6 = (model.RAW,) * n6

    # --- generator summaries and exact core ---------------------------------
    modes_5 = model.mode_summary(n5, K4)
    modes_6 = model.mode_summary(n6, K5)

    cumulative_chain_rows = []
    for k in range(1, n5):
        ch = model.chain_state(k, n5)
        cp = model.copies_state(k, n5)
        d0 = model.bfs(s0_5, n5, K4, "cumulative")
        cumulative_chain_rows.append(
            {
                "k": k,
                "chain_state": list(ch),
                "chain_cost_from_raw": d0[ch],
                "chain_effect": sorted(model.effect_values(ch, n5, K4, "cumulative")),
                "chain_novel_outcomes": sorted(
                    model.novel_outcomes(ch, n5, K4, "cumulative")
                ),
                "copies_state": list(cp),
                "copies_cost_from_raw": d0[cp],
                "copies_effect": sorted(model.effect_values(cp, n5, K4, "cumulative")),
                "copies_novel_outcomes": sorted(
                    model.novel_outcomes(cp, n5, K4, "cumulative")
                ),
            }
        )

    matched_count = []
    for k in (2, 3):
        ch = model.chain_state(k, n5)
        cp = model.copies_state(k, n5)
        matched_count.append(
            {
                "k": k,
                "chain_state": list(ch),
                "copies_state": list(cp),
                "cost_from_raw_equal": model.bfs(s0_5, n5, K4, "cumulative")[ch]
                == model.bfs(s0_5, n5, K4, "cumulative")[cp],
                "behavior_b1": observers.behavior_expansion(
                    ch, cp, 1, n5, K4, "cumulative"
                ),
                "behavior_b2_types_only": observers.behavior_expansion(
                    ch, cp, 2, n5, K4, "cumulative", observers=["types"]
                ),
                "cost_profile": observers.cost_profile_vs_raw(
                    ch, n5, K4, "cumulative"
                ),
                "frontier_capacity_b1": observers.frontier_capacity_gain(
                    ch, 1, n5, K4, "cumulative"
                ),
                "sustained_novel_b1_chain": observers.sustained_novel_outcomes(
                    ch, 1, n5, K4, "cumulative"
                ),
                "sustained_novel_b1_copies": observers.sustained_novel_outcomes(
                    cp, 1, n5, K4, "cumulative"
                ),
            }
        )

    # --- signature rows ------------------------------------------------------
    signatures = {
        "accumulation_cumulative": controls.cumulative_signature(n6, K5, k=3),
        "replication": controls.replication_signature(n6, K5, k=3),
        "computation": controls.mealy_control(max_trace_length=10),
        "differentiation": controls.differentiation_signature(n6, K5, k=3),
        "open_ended_generativity": controls.open_ended_signature(d=4),
    }

    # --- controls/shuffles/ablations ----------------------------------------
    dependency_stats = {str(K): controls.dependency_orbit_stats(K) for K in (3, 4, 5, 6)}
    placement = controls.same_multiset_effect_variation(n5, K4, "cumulative")
    reflection = controls.reflection_invariance_check(n5, K4, "cumulative")
    retention = controls.retention_ablation_study(n6, K5)
    open_family = controls.open_ended_family(d_max=6)
    saturation = controls.fixed_saturation(n6, K5)

    random_schedules = []
    for n, K in ((4, 4), (5, 4), (5, 5)):
        for weight in ("event_instances", "successor_states"):
            random_schedules.append(
                model.random_constructive_schedule(n, K, "cumulative", weight)
            )

    # --- counterexamples / boundaries ---------------------------------------
    mealy = signatures["computation"]
    cum_sig = signatures["accumulation_cumulative"]
    rep_sig = signatures["replication"]
    diff_sig = signatures["differentiation"]
    ret_rows = retention["single_product_vs_chain"]
    breadth = retention["breadth_and_repair"]

    counterexamples: List[Dict[str, object]] = [
        {
            "id": "replication_counts_are_not_cumulation",
            "statement": (
                "Unbounded copy number / filled sites can occur with zero new "
                "outcomes, zero capacity gain and zero cost reduction for new types."
            ),
            "witness": {
                "n": n6,
                "K": K5,
                "mode": "replication",
                "reachable_states_from_raw": rep_sig["reachable_states_from_raw"],
                "max_copies_observable": n6,
                "max_distinct_types": rep_sig["max_distinct_types"],
                "novel_outcomes": rep_sig["effect"]["novel_outcomes"],
                "frontier_capacity_b1": rep_sig["frontier_capacity_b1"],
            },
        },
        {
            "id": "differentiation_diversity_is_not_accumulation",
            "statement": (
                "Independent primitive rules can supply maximal type diversity "
                "and 1-step repair without cross-type dependency, cost reduction "
                "or novel non-primitive outcomes."
            ),
            "witness": {
                "n": n6,
                "K": K5,
                "mode": "differentiation",
                "reachable_states_from_raw": diff_sig["reachable_states_from_raw"],
                "max_distinct_types_reachable": diff_sig["max_distinct_types_reachable"],
                "primitive_outcomes": diff_sig["effect"]["primitive_outcomes"],
                "novel_outcomes": diff_sig["effect"]["novel_outcomes"],
                "cost_profile": diff_sig["cost_profile_from_state"],
            },
        },
        {
            "id": "raw_reachability_is_tautological_at_matched_total_work",
            "statement": (
                "If organized state s is reachable from raw in c events, every "
                "state/profile reachable from s in b more constructive events is "
                "already reachable from raw in c+b events; moreover in the finite "
                "cumulative ladder all K types are reachable from raw. Expanded "
                "reach must therefore be budgeted/matched-resource marginal reach "
                "or cost-normalised frontier capacity, not raw set inclusion."
            ),
            "witness": {
                "cumulative_K_types_all_reachable_from_raw": True,
                "behavior_b1_chain_vs_copies": matched_count[1]["behavior_b1"]["observers"],
                "note": (
                    "chain(3) and copies(3) both cost 3 from raw; chain b1 max "
                    "level 4 vs copies 2 vs raw 1"
                ),
            },
        },
        {
            "id": "computation_trace_growth_is_not_capacity",
            "statement": (
                "A supplied 4-state Mealy machine yields unboundedly many distinct "
                "I/O traces with input length while its residual-function capacity "
                "stays 4 and no output symbol or construction cost changes."
            ),
            "witness": {
                "distinct_residual_functions": mealy["distinct_residual_functions"],
                "residual_capacity_by_start_state": mealy[
                    "residual_capacity_by_start_state"
                ],
                "distinct_io_traces_by_input_length": mealy[
                    "distinct_io_traces_by_input_length"
                ],
                "output_alphabet": mealy["output_alphabet"],
            },
        },
        {
            "id": "consumed_catalyst_mimics_one_step_gain_but_not_breadth_or_repair",
            "statement": (
                "A single retained product in the consumption ablation has the "
                "same next-step cost gain and even the same one-step novel outcome "
                "as an accumulated chain, but sustained novelty, simultaneous "
                "breadth cost and recovery separate them."
            ),
            "witness": {
                "single_product_vs_chain": ret_rows,
                "breadth_and_repair": breadth,
                "capacity_by_budget": retention["capacity_by_construction_budget"],
            },
        },
        {
            "id": "dependency_shuffle_full_chain_is_rare",
            "statement": (
                "Holding type count, lift-rule count, one output per rule and "
                "seed type 1 fixed, random rewiring rarely yields full depth: "
                "full-coverage maps are (K-2)! out of K^(K-1)."
            ),
            "witness": {
                "K3": dependency_stats["3"],
                "K4": dependency_stats["4"],
                "K5": dependency_stats["5"],
                "K6": dependency_stats["6"],
            },
        },
        {
            "id": "same_multiset_different_placement_changes_effect_repertoire",
            "statement": (
                "Two reachable states with the same type multiset and same cost "
                "can differ in the number of one-step transformation effects, "
                "because path adjacency/placement (not raw counts) determines "
                "which raw sites are exposed to which catalysts."
            ),
            "witness": placement,
        },
        {
            "id": "schedule_workspace_dead_ends_and_typicality",
            "statement": (
                "Every constructive-only terminal state is site-full, so filling "
                "the workspace with seeds/copies blocks further accumulation; "
                "uniform random enabled-event play reaches the top type with low "
                "probability even though an existential schedule reaches it."
            ),
            "witness": {
                "mode_summary_n5_K4": modes_5["cumulative"],
                "mode_summary_n6_K5": modes_6["cumulative"],
                "random_schedules": random_schedules,
            },
        },
        {
            "id": "fixed_finite_world_saturates",
            "statement": (
                "Any fixed finite (n,K) cumulative world has finite reachable "
                "state/profile/effect sets and saturates at the declared top type; "
                "open-endedness in this prototype is domain-relative across a "
                "growing family (supplied lift schema + growing alphabet/sites), "
                "not a finite-world emergence claim."
            ),
            "witness": {
                "scale_bounds": {
                    "n5_K4": model.scale_state_space_bound(n5, K4),
                    "n6_K5": model.scale_state_space_bound(n6, K5),
                },
                "fixed_saturation": saturation,
            },
        },
    ]

    claims = [
        {
            "id": "E-C1_chain_cost_and_gain",
            "statement": (
                "In the cumulative world with n>=d+1 sites, K>=d+1, the chain "
                "1..d is reachable from all-raw in d constructive events and no "
                "shorter path exists (each event seeds at most one type-1 or "
                "increases the maximum type by at most one).  From that chain, "
                "type d+1 costs 1 event (a lift at an adjacent raw site) versus "
                "d+1 from raw, giving exact gain d."
            ),
            "scope": "finite path; declared uniform lift schema; exact BFS verified for d<=6 in open_ended_family",
        },
        {
            "id": "E-C2_dependency_rewire_count",
            "statement": (
                "For K>=3, among the K^(K-1) one-output lift maps from domain "
                "{1..K-1} to range {1..K} with seed type 1, exactly (K-2)! maps "
                "give full type coverage from seed 1; fraction (K-2)!/K^(K-1)."
            ),
            "scope": "exact combinatorial count; verified exhaustively K=3..6",
        },
        {
            "id": "E-C3_consumption_breadth_boundary",
            "statement": (
                "In the consumption ablation every constructive event (seed or "
                "burn_lift) increases the sum of site labels by exactly 1, so "
                "minimum cost from all-raw to any state is its label sum. Hence "
                "minimum cost to contain types 1..k is at least sum(1..k)= "
                "k(k+1)/2, achieved by the packed witness: 1,3,6,10,15 for "
                "k=1..5 and n=6,K=5, versus 1..5 in cumulative; exact single-site "
                "recovery costs are 1 for cumulative chains and up to k for the "
                "ablation witness."
            ),
            "scope": "exact potential-function theorem plus BFS verification for n=6,K=5",
        },
        {
            "id": "E-C4_schedule_typicality",
            "statement": (
                "Under exact uniform constructive event selection from all-raw "
                "in cumulative n=5,K=4: all terminal states are full; "
                "P(max level=4)=299/9000, E[max level]~2.196, P(all type1)=6431/81000; "
                "for n=5,K=5, P(max level=5)=1/300."
            ),
            "scope": "exact rational DAG probability for two small worlds; dynamics unspecified beyond uniform event choice",
        },
        {
            "id": "E-C5_mealy_residual_capacity",
            "statement": (
                "The supplied 4-state Mealy machine has 4 distinct residual "
                "output functions (single-input distinguished), capacity 4 from "
                "every state, fixed 2-symbol output alphabet, while distinct "
                "I/O traces grow with input length (L=10 exact count in data)."
            ),
            "scope": "supplied finite transducer control; no construction events",
        },
        {
            "id": "E-C6_finite_state_ceiling",
            "statement": (
                "For fixed finite n,K every constructive reachable state/profile/"
                "effect/capacity measure is bounded by (K+1)^n; unbounded "
                "event-sequence/trace counts in a finite world do not witness "
                "unbounded outcome capacity."
            ),
            "scope": "trivial finite-state bound; consequence for operational definitions",
        },
    ]

    literature_anchors = [
        {
            "key": "TennieCallTomasello2009",
            "citation": (
                "Tennie, C., Call, J. & Tomasello, M. (2009). Ratcheting up the "
                "ratchet: on the evolution of cumulative culture. Phil. Trans. R. "
                "Soc. B 364(1528), 2405-2415. doi:10.1098/rstb.2009.0052"
            ),
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC2865079/",
            "evidence": (
                "p. 2405 Sec. 1 defines the ratchet effect: modifications/"
                "improvements persist with relatively little loss/backsliding "
                "until further changes ratchet things up; apes' traditions lie "
                "in a zone of latent solutions without cumulative modification."
            ),
        },
        {
            "key": "LewisLaland2012",
            "citation": (
                "Lewis, H. M. & Laland, K. N. (2012). Transmission fidelity is "
                "the key to the build-up of cumulative culture. Phil. Trans. R. "
                "Soc. B 367(1599), 2171-2180. doi:10.1098/rstb.2012.0119"
            ),
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3385684/",
            "evidence": (
                "Table 1 defines trait complexity as number of steps required "
                "to produce the trait; their measures include counts, lineage "
                "complexities and utility.  Motivation for moving beyond count "
                "and complexity proxies."
            ),
        },
        {
            "key": "MesoudiThornton2018",
            "citation": (
                "Mesoudi, A. & Thornton, A. (2018). What is cumulative cultural "
                "evolution? Proc. R. Soc. B 285(1880), 20180712. "
                "doi:10.1098/rspb.2018.0712"
            ),
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6015846/",
            "evidence": (
                "Sec. 2 core criteria (i)-(iv); Sec. 3 extended criteria: "
                "functional dependence, diversification, recombination, "
                "exaptation, niche construction; open-ended human CCE likely "
                "relies on extended criteria, contrasted with single-trait "
                "fixed-optimum improvements."
            ),
        },
        {
            "key": "KempeLycettMesoudi2014",
            "citation": (
                "Kempe, M., Lycett, S. J. & Mesoudi, A. (2014). From cultural "
                "traditions to cumulative culture: parameterizing the differences "
                "between human and nonhuman culture. J. Theor. Biol. 359, 29-36. "
                "doi:10.1016/j.jtbi.2014.05.046"
            ),
            "url": "https://www.alexmesoudi.com/publication/kempe-cultural-2014/Kempe_Lycett_Mesoudi_JTB_2014.pdf",
            "evidence": (
                "Model 2: trait has an infinite number of complexity levels; "
                "learning level depends on previous levels (p. 32); condition "
                "an>1 for maintaining cumulative trait level; threshold/"
                "unbounded-level formal precedent."
            ),
        },
        {
            "key": "BanzhafEtAl2016",
            "citation": (
                "Banzhaf, W., Baumgaertner, B., Beslon, G., Doursat, R., Foster, "
                "J. A., McMullin, B., de Melo, V. V., Miconi, T., Spector, L., "
                "Stepney, S. & White, R. (2016). Defining and simulating "
                "open-ended novelty: requirements, guidelines, and challenges. "
                "Theory in Biosciences 135(3), 131-161. "
                "doi:10.1007/s12064-016-0229-7"
            ),
            "url": "http://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf",
            "evidence": (
                "pp. 141-142 define Type-0 variation (state-space values), "
                "Type-1 innovation (model/type/relationship change), Type-2 "
                "emergence (meta-model/level change); OE = continual generation "
                "of novelty; distinguishes novelty from counts/complexity."
            ),
        },
        {
            "key": "BedauSnyderPackard1998",
            "citation": (
                "Bedau, M. A., Snyder, E. & Packard, N. H. (1998). A "
                "Classification of Long-Term Evolutionary Dynamics. In Artificial "
                "Life VI, MIT Press, pp. 189-198."
            ),
            "url": "https://people.reed.edu/~mab/publications/papers/alife6.pdf",
            "evidence": (
                "Eqs. (1)-(8) define diversity D, total/mean cumulative "
                "evolutionary activity and new activity; Classes 1-3: no, "
                "bounded, unbounded adaptive activity; neutral-shadow control "
                "method; classification not logically exhaustive."
            ),
        },
        {
            "key": "SharmaEtAl2023",
            "citation": (
                "Sharma, A., Czegel, D., Lachmann, M., Kempes, C. P., Walker, S. "
                "I. & Cronin, L. (2023). Assembly theory explains and quantifies "
                "selection and evolution. Nature 622(7982), 321-328. "
                "doi:10.1038/s41586-023-06600-9"
            ),
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10567559/",
            "evidence": (
                "Assembly index ai = shortest number of recursive construction "
                "steps from basic building blocks, with reuse of previously "
                "built objects; assembly possible/contingent/observed; eq. (1) "
                "assembly A combines index and copy number.  Direct precedent "
                "for construction cost and recursive reuse."
            ),
        },
        {
            "key": "HordijkSteel2018",
            "citation": (
                "Hordijk, W. & Steel, M. (2018). Autocatalytic Networks at the "
                "Basis of Life's Origin and Organization. Life 8(4), 62. "
                "doi:10.3390/life8040062"
            ),
            "url": "https://www.mdpi.com/2075-1729/8/4/62",
            "evidence": (
                "Sec. 4 defines RAF: each reaction catalysed by a product/food "
                "molecule and all reactants food-generated; Sec. 5: if any RAF "
                "then unique maximal RAF, poset of subRAFs, closed RAFs and "
                "hierarchical catalytic closure relevant to evolvability."
            ),
            "qualification": (
                "Unique-maxRAF result originates in Hordijk & Steel (2004), "
                "J. Theor. Biol. 227(4):451-461; primary PDF returned HTTP 503 "
                "here, so theorem number not independently checked."
            ),
        },
        {
            "key": "LehmanStanley2011",
            "citation": (
                "Lehman, J. & Stanley, K. O. (2011). Abandoning objectives: "
                "evolution through the search for novelty alone. Evolutionary "
                "Computation 19(2), 189-223. doi:10.1162/EVCO_a_00025"
            ),
            "url": "https://gwern.net/doc/reinforcement-learning/exploration/2011-lehman.pdf",
            "evidence": (
                "Defines behavior characterization (BC) as chosen observable "
                "behaviour coordinates and novelty relative to archived BCs; "
                "precedent for explicit observer-defined behavior spaces."
            ),
        },
        {
            "key": "SayamaNehaniv2025_MooreCriterion",
            "citation": (
                "Sayama, H. & Nehaniv, C. L. (2025). Self-Reproduction and "
                "Evolution in Cellular Automata: 25 Years After Evoloops. "
                "Artificial Life 31(1), 81; arXiv:2402.03961v2.  Moore, E. F. "
                "(1962). Machine Models of Self-Reproduction. Proc. Symp. Appl. "
                "Math. 14, 17-33 (criterion quoted from Sayama & Nehaniv)."
            ),
            "url": "https://arxiv.org/html/2402.03961v2",
            "evidence": (
                "Sec. 2.1 Moore criterion: C in quiescent cellular space is "
                "self-replicating iff for every N>=1 some time has at least N "
                "copies of C.  Sec. 2.2 lists trivial unbounded replicators "
                "(crystals, spreading activation, modulo-prime CA).  Sec. 2.3 "
                "self-replication = exact copies vs self-reproduction; Sec. "
                "2.6 von Neumann requires capacity for inheritable mutation."
            ),
            "qualification": (
                "Moore 1962 primary was not fetched; criterion quoted from the "
                "fetched Sayama & Nehaniv review."
            ),
        },
    ]

    signature_summary = [
        {
            "phenomenon": "accumulation (finite cumulative ladder)",
            "reachable_behavior": (
                "budget b=1 chain(3) vs matched copies(3): bundle profiles "
                "4 vs 2, organized-only 4; type-repertoire count ties 2 vs 2"
            ),
            "cost_reduction": (
                "target 4 costs 1 from chain vs 4 from raw (gain 3); target 5 "
                "costs 2 vs 5 (gain 3)"
            ),
            "novel_transformations": "one-step novel outcome {4}; sustained novel b1 [4]",
            "capacity": (
                "frontier b1 max level 4 vs raw 1 (gain 3) vs copies 2 (gain 2); "
                "max distinct types within b1 = 4; 4 types breadth cost 4"
            ),
            "maintenance": "each single-site disruption of chain(3) repaired exactly in 1 event",
            "classification": "positive accumulation (finite ladder)",
        },
        {
            "phenomenon": "replication (copy only)",
            "reachable_behavior": "reachable states 64; only type 1 grows to 6 copies; no new type profile",
            "cost_reduction": "targets 2..5 unreachable; no new-type gain",
            "novel_transformations": "effect {1}; novel outcomes 0; sustained novelty 0",
            "capacity": "max distinct types 1; frontier gain 0",
            "maintenance": "copy number persists; no capacity for new organization",
            "classification": "replication only; not accumulation",
        },
        {
            "phenomenon": "computation (supplied Mealy machine)",
            "reachable_behavior": (
                "distinct residual output functions 4 from every state; "
                "distinct I/O traces grow 1,2,3,5,9,16,29,52,93,166,296 for L=0..10"
            ),
            "cost_reduction": "0; no construction event or reusable tool",
            "novel_transformations": "output alphabet fixed {0,1}; novel outcomes 0",
            "capacity": "residual-function capacity fixed 4; capacity gain 0",
            "maintenance": "supplied transducer; no self-maintenance claim",
            "classification": "computation present; not cumulative organization",
        },
        {
            "phenomenon": "differentiation (independent types)",
            "reachable_behavior": {
                "reachable_states": 46656,
                "max_distinct_types": 5,
                "note": "the primitive rule menu already supplies all 5 types",
            },
            "cost_reduction": "new targets 4,5 cost 1 from raw and 1 from state: gain 0",
            "novel_transformations": "primitive outcomes [1,2,3,4,5]; novel outcomes 0",
            "capacity": "organization-enabled frontier gain 0; diversity is supplied",
            "maintenance": "each type directly reseedable in 1 event (supplied, not accumulated)",
            "classification": "differentiation/diversity without accumulation",
        },
        {
            "phenomenon": "open-ended generativity (declared growing family)",
            "reachable_behavior": (
                "depth d=4: new targets within b1 [5], b2 [5,6]; "
                "row values grow linearly in d for d=1..6"
            ),
            "cost_reduction": "d=4: next type 1 vs raw 5, gain 4; general gain d",
            "novel_transformations": "d=4: one-step novel {5}, sustained [5]; new outcome each depth",
            "capacity": "d=4: frontier b1 max 5 vs raw 1, gain 4; general gain d",
            "maintenance": "chain repair in 1 event at each depth (verified d<=6)",
            "classification": "domain-relative unbounded generativity; supplied lift schema",
        },
        {
            "phenomenon": "bounded accumulation (fixed K saturation)",
            "reachable_behavior": "K=5,n=6: types 1..5 reachable; effect expansion stops at type 5",
            "cost_reduction": "linear gains through depth 4; no target beyond 5",
            "novel_transformations": "novel outcomes [2],[3],[4],[5], then [] at depth 5",
            "capacity": "max level ceiling 5; saturates true",
            "maintenance": "chain repair 1 throughout",
            "classification": "finite bounded accumulation; not open-ended",
        },
        {
            "phenomenon": "retention ablation (consumed catalyst)",
            "reachable_behavior": (
                "reachable states 42560; one retained product extends next step "
                "with same gain k; sustained novelty 0 at b=1"
            ),
            "cost_reduction": (
                "breadth cost 1,3,6,10,15 (triangular) vs cumulative 1,2,3,4,5"
            ),
            "novel_transformations": (
                "unchanged one-step output but sustained_novel_b1 [] vs [k+1] "
                "for cumulative"
            ),
            "capacity": (
                "max distinct types within budget k: <=2 for k<=5 vs cumulative k; "
                "recovery max cost up to 5 vs 1"
            ),
            "maintenance": "single-site recovery cost up to k; cumulative 1",
            "classification": "boundary: one-step gain insufficient; breadth/retention/repair separate",
        },
    ]

    return {
        "schema": SCHEMA,
        "lane": "E_cumulative",
        "signature_summary": signature_summary,
        "team": "team1",
        "scope": {
            "model_class": "finite path, finite declared type alphabet, local constructive events + separate disruption",
            "declared_specialisations": [
                "finite path interaction graph",
                "finite declared ordered type alphabet 1..K with 0=raw",
                "uniform one-index lift schema (cumulative family)",
                "event instances are single steps; no global clock",
                "constructor/evaluator/observer separated in code",
            ],
            "not_claimed": [
                "no physical/quantum/gravity lift",
                "no universal open-endedness claim from a finite world",
                "no claim that the supplied lift schema is itself emergent",
                "no claim that one scalar measures organization",
            ],
        },
        "literature_anchors": literature_anchors,
        "generator": {
            "rules": model.rule_table(K5),
            "modes": list(model.MODES),
            "path_edges_n6": model.path_edges(n6),
            "mode_summary_n5_K4": modes_5,
            "mode_summary_n6_K5": modes_6,
            "scale_bounds": {
                "n5_K4": model.scale_state_space_bound(n5, K4),
                "n6_K5": model.scale_state_space_bound(n6, K5),
            },
        },
        "exact_core": {
            "cumulative_chain_rows_n5_K4": cumulative_chain_rows,
            "matched_count_chain_vs_copies": matched_count,
            "placement_effect_variation": placement,
            "reflection_invariance": reflection,
            "retention_ablation": retention,
        },
        "signatures": signatures,
        "open_ended_family": open_family,
        "fixed_saturation": saturation,
        "dependency_shuffle": dependency_stats,
        "random_schedules": random_schedules,
        "counterexamples": counterexamples,
        "claims": claims,
    }
