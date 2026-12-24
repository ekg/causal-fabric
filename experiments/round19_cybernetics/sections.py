"""Exact certificates and bounded enumerations for Round-19 cybernetics lane.

No floats, no RNG, no clock, no third-party or sibling imports.  Every
bounded scan records and respects its declared cap in ``CAPS``.
"""

from itertools import product

from . import core as C

# ---------------------------------------------------------------------------
# Declared caps (all enumerations run to completion inside these caps)
# ---------------------------------------------------------------------------

CAPS = {
    "one_shot_universes": {
        "D2_A2_Z2_boolean": {
            "tables": 16, "actions": 2, "outcomes": 2,
            "observation_partitions": 2,
        },
        "D3_A2_Z3": {
            "tables": 729, "actions": 2, "outcomes": 3,
            "goals": [[0], [1], [2]],
        },
        "D3_A3_Z3_full": {
            "tables": 19683, "actions": 3, "outcomes": 3,
            "column_injective_tables": 216,
            "goals": [[0], [0, 1]],
            "observation_partitions": 5,
        },
    },
    "interactive_frame_universe": {
        "T": 2, "X": 2, "D": 2, "A": 2, "Y": 2,
        "X0": [0], "h0_constant": True, "target": [0],
        "delta_functions": 256, "observation_functions": 16,
        "frames": 4096,
    },
    "controller_enumeration": {
        "memory_example": {"T": 3, "states": 2, "Y": 2, "A": 2,
                           "m1_controllers": 4, "m2_controllers": 256},
        "adaptation_example": {"T": 2, "states": 2, "Y": 2, "A": 3,
                               "m1_controllers": 9, "m2_controllers": 1296},
    },
    "adaptation_one_shot_family_universe": {
        "D": 2, "A": 2, "Y": 2, "models": 64,
        "ordered_distinct_pairs": 4032,
    },
    "one_shot_frame_equivalence": {
        "D2_A2_Z2": {"tables": 16, "partitions": 2, "checks": 64},
        "D3_A3_Z3_col_injective": {"tables": 216, "partitions": 5,
                                   "goals": 2, "checks": 2160},
    },
    "unrolling": {
        "omega_size_max": 16,
        "examples": ["probe_T2", "memory_T3", "adaptation_T2"],
    },
}

# ---------------------------------------------------------------------------
# Primary sources (exact URLs / DOIs / locators / quotes / caveats)
# ---------------------------------------------------------------------------

ASHBY_1956_QUOTE = (
    "Only variety in R can force down the variety due to D; "
    "variety can destroy variety."
)
ASHBY_1958_QUOTE = (
    "Consider now the case in which, given the table of outcomes "
    "(the pay-off matrix), the regulator R has the best opportunities for "
    "success."
)
ASHBY_1958_QUOTE_2 = (
    "in which each column has all its elements different"
)
ASHBY_1958_QUOTE_3 = (
    "If the varieties are measured logarithmically, this means that if the "
    "varieties of D, R, and actual outcomes are respectively Vd, Vr, and Vo "
    "then the minimal value of Vo is Vd - Vr."
)
CONANT_ASHBY_QUOTE = (
    "Theorem: The simplest optimal regulator R of a reguland S produces "
    "events R which are related to the events S by a mapping h : S -> R."
)
CONANT_ASHBY_CAVEAT_1 = (
    "First, it leaves open the possibility that there are regulators which "
    "are just as successful (just as 'optimal') as the simplest optimal "
    "regulator(s) but which are unnecessarily complex."
)
CONANT_ASHBY_CAVEAT_2 = (
    "Third, the proof of the theorem, by avoiding all mention of the inputs "
    "to the regulator R and its opponent S, leaves open the question of how "
    "R, S, and Z, are interrelated."
)
CONANT_ASHBY_CAVEAT_3 = (
    "We will assume that over the set S there exists a probability "
    "distribution p(S)"
)


def section_sources():
    items = [
        {
            "key": "ASHBY1956",
            "authors": "W. Ross Ashby",
            "year": 1956,
            "title": "An Introduction to Cybernetics",
            "publisher": "Chapman & Hall, London (second impression 1957)",
            "locator": "Chapter 11 'Requisite Variety', sections 11/5 and 11/7",
            "urls": [
                "https://www.inist.org/Library/1956.Ashby.Introduction%20to%20Cybernetics.Chapman%20and%20Hall.pdf",
                "https://physicsoflife.pl/bibliografia/books/Ashby-IntroToCybernetics.pdf",
            ],
            "fetch_response_ids": ["my1iysvdhsogqs", "my1iyykrr6t2aa"],
            "search_response_ids": ["my1iz23et38cl9"],
            "quotes": [ASHBY_1956_QUOTE],
            "quote_sha256_ascii": [C.sha256_ascii(ASHBY_1956_QUOTE)],
            "use": "primary statement of the Law of Requisite Variety and its "
                   "table/logarithmic form",
            "caveats": "The 1956 table argument assumes a fixed rectangular "
                       "pay-off table with distinct entries within each "
                       "column (stated explicitly in the 1958 paper, S.11/5). "
                       "It is a finite combinatorial bound, not a physical, "
                       "biological or universal law.",
        },
        {
            "key": "ASHBY1958",
            "authors": "W. Ross Ashby",
            "year": 1958,
            "title": "Requisite variety and its implications for the control "
                     "of complex systems",
            "venue": "Cybernetica 1(2), 83-99",
            "locator": "Sections 'Variety', 'Regulation and the pay-off "
                       "matrix', 'Requisite variety'",
            "urls": ["https://pespmc1.vub.ac.be/books/AshbyReqVar.pdf"],
            "fetch_response_ids": ["my1izjojsi7c9u"],
            "search_response_ids": ["my1iz23et38cl9"],
            "quotes": [ASHBY_1958_QUOTE, ASHBY_1958_QUOTE_2,
                       ASHBY_1958_QUOTE_3],
            "quote_sha256_ascii": [
                C.sha256_ascii(ASHBY_1958_QUOTE),
                C.sha256_ascii(ASHBY_1958_QUOTE_2),
                C.sha256_ascii(ASHBY_1958_QUOTE_3),
            ],
            "use": "explicit injective-column hypothesis, quotient bound "
                   "V_O >= V_D/V_R, logarithmic bound V_O >= V_D - V_R",
            "caveats": "Explicitly a finite set-theoretic table argument; "
                       "logarithms are base-2 bits in the source; the bound "
                       "is a lower bound on outcome variety, not a guarantee "
                       "that a regulator exists or is computable.",
        },
        {
            "key": "CONANT_ASHBY1970",
            "authors": "Roger C. Conant and W. Ross Ashby",
            "year": 1970,
            "title": "Every good regulator of a system must be a model of "
                     "that system",
            "venue": "International Journal of Systems Science 1(2), 89-97",
            "doi": "10.1080/00207727008920220",
            "urls": [
                "https://doi.org/10.1080/00207727008920220",
                "https://firstlaw.wordpress.com/wp-content/uploads/2011/10/goodregulator.pdf",
                "https://www.theisticscience.com/papers/tree/BioRegulation/Conant-IJSS1970.pdf",
            ],
            "fetch_response_ids": ["my1j42zm546cob", "my1iyrraoc8nad"],
            "search_response_ids": ["my1iyohfb0o28q", "my1j48uwvj243u"],
            "quotes": [CONANT_ASHBY_QUOTE, CONANT_ASHBY_CAVEAT_1,
                       CONANT_ASHBY_CAVEAT_2, CONANT_ASHBY_CAVEAT_3],
            "quote_sha256_ascii": [
                C.sha256_ascii(CONANT_ASHBY_QUOTE),
                C.sha256_ascii(CONANT_ASHBY_CAVEAT_1),
                C.sha256_ascii(CONANT_ASHBY_CAVEAT_2),
                C.sha256_ascii(CONANT_ASHBY_CAVEAT_3),
            ],
            "use": "primary theorem statement and caveats for the "
                   "good-regulator/model theorem",
            "caveats": "The paper's proof assumes a probability distribution "
                       "p(S), conditional distributions p(R|S), and minimises "
                       "outcome entropy H(Z); it explicitly leaves open "
                       "unnecessarily complex optimal regulators and the "
                       "interrelation of R,S,Z inputs. This lane proves a "
                       "separate exact deterministic combinatorial analogue, "
                       "not their entropy theorem.",
        },
        {
            "key": "KLC1998",
            "authors": "Leslie Pack Kaelbling, Michael L. Littman and "
                       "Anthony R. Cassandra",
            "year": 1998,
            "title": "Planning and acting in partially observable stochastic "
                     "domains",
            "venue": "Artificial Intelligence 101(1-2), 99-134",
            "doi": "10.1016/S0004-3702(98)00023-X",
            "urls": [
                "https://doi.org/10.1016/S0004-3702(98)00023-X",
                "https://people.smp.uq.edu.au/YoniNazarathy/Control4406_2014/resources/KaelblingLittmanCassandra1998.pdf",
            ],
            "fetch_response_ids": [],
            "search_response_ids": ["my1iylz39qpp7y"],
            "quotes": [],
            "quote_sha256_ascii": [],
            "use": "related primary literature on finite-state controllers "
                   "and belief states under partial observation",
            "caveats": "Stochastic POMDP setting with probabilities, "
                       "expected reward and infinite-horizon value; this lane "
                       "uses a deterministic adversarial finite-horizon "
                       "belief recursion and imports no stochastic result.",
        },
        {
            "key": "FW1976",
            "authors": "Bruce A. Francis and W. Murray Wonham",
            "year": 1976,
            "title": "The internal model principle of control theory",
            "venue": "Automatica 12(5), 457-465",
            "doi": "10.1016/0005-1098(76)90006-6",
            "urls": ["https://doi.org/10.1016/0005-1098(76)90006-6"],
            "fetch_response_ids": [],
            "search_response_ids": ["my1iylz39qpp7y"],
            "quotes": [],
            "quote_sha256_ascii": [],
            "use": "related primary literature for the phrase/internal-model "
                   "theme; cited only as background",
            "caveats": "Continuous/linear control, transfer functions, "
                       "asymptotic regulation and stability notions differ "
                       "from our finite deterministic set-theoretic models; "
                       "the internal model principle is not derived or "
                       "claimed here.",
        },
    ]
    return {
        "startup_web_search_response_ids": ["my1iyohfb0o28q",
                                             "my1iylz39qpp7y"],
        "additional_search_response_ids": ["my1iz23et38cl9",
                                            "my1j48uwvj243u"],
        "fetch_response_ids": ["my1iysvdhsogqs", "my1iyykrr6t2aa",
                               "my1iyrraoc8nad", "my1izjojsi7c9u",
                               "my1izhijkavd9y", "my1j42zm546cob"],
        "items": items,
        "quote_normalization": "Quotes are whitespace-normalized ASCII "
                               "transcriptions of the fetched primary text; "
                               "OCR ligatures/line breaks are normalized and "
                               "the stored quote string is hashed.",
        "no_primary_source_import": True,
    }


# ---------------------------------------------------------------------------
# Declared model and compatibility with the ROUND19_BRIEF base model
# ---------------------------------------------------------------------------


def section_conventions():
    return {
        "no_floats_no_rng_no_clock_no_sibling_import": True,
        "base_brief_model": {
            "reference": "ROUND19_BRIEF.md sections 1-3",
            "behavior": "finite map F: X -> Y or tuple of maps; finite "
                        "nonempty sets, deterministic",
            "finite_spacetime_network": "finite DAG G=(V,E), boundary input "
                                        "legs I_j, edge alphabet A_e, "
                                        "deterministic message m_e: X -> A_e, "
                                        "partition ker(m_e)",
            "local_condition": "at every vertex v, for every outgoing edge e, "
                               "there is a deterministic local map from joint "
                               "incoming messages iff intersection of incoming "
                               "kernels is contained in ker(m_e)",
            "source_condition": "boundary source message is a function of the "
                                "declared boundary input partition(s)",
            "output_condition": "output boundary behavior decodes from "
                                "joint incoming messages (kernel containment)",
            "capacity": "|image(m_e)| <= cap_e; class count is exact capacity, "
                        "ceil_log2(class count) is the declared integer bit "
                        "bound (no floating point log in evidence)",
        },
        "one_shot_table": {
            "D": "finite nonempty disturbance set",
            "A": "finite nonempty action/response set",
            "Z": "finite nonempty outcome set",
            "phi": "deterministic map phi: D x A -> Z",
            "goal": "G subset Z (or per-disturbance acceptance sets G_d)",
            "R_d": "admissible action list {a in A : phi(d,a) in G}",
            "observation": "declared observation map obs: D -> Y (or a "
                           "partition of D)",
        },
        "interactive_frame": {
            "T": "finite positive horizon",
            "finite_sets": "X plant states, D disturbances, A actions, "
                           "Y observations, Z outcomes; all finite nonempty",
            "initial_uncertainty": "declared nonempty X0 subset X and initial "
                                   "observation map h0: X -> Y",
            "plant_transition": "deterministic delta: X x D x A -> X, "
                                "x_{t+1} = delta(x_t, d_t, a_t)",
            "observation": "deterministic h: X x A -> Y, "
                           "y_{t+1} = h(x_{t+1}, a_t) for t+1 < T "
                           "(action-dependent observation allowed); y_0 = "
                           "h0(x_0)",
            "target": "declared final target G_X subset X (goal regulation), "
                      "or declared exact input-output behavior F: D^T -> Z "
                      "with output map o: X -> Z",
            "strategy": "finite-state controller (C, c0, alpha, beta), "
                        "alpha: C x Y -> A, beta: C x Y -> C; special case "
                        "|C|=1 is a memoryless observation policy sigma: Y -> A",
            "open_loop": "fixed action schedule (a_0,...,a_{T-1}) independent "
                         "of observations (declared clock/time resource)",
            "full_history": "arbitrary map from observation histories "
                            "(y_0,...,y_t) to A (subject to finite-horizon "
                            "controller implementation)",
            "feedback_loop": "closed loop resolved by time unrolling into a "
                             "layered finite DAG with boundary input "
                             "Omega = X0 x D^T; no cyclic graph is used",
        },
        "status_vocabulary": [
            "proved", "finite-checked", "independently reproduced",
            "conjectural", "refuted", "open",
        ],
        "scope_disclaimer": "All statements are finite deterministic exact "
                            "combinatorial/partition statements inside "
                            "declared caps; no biological, physical, agency, "
                            "asymptotic, general-intelligence or completed-"
                            "theory claim is made.",
        "caps": CAPS,
    }


# ---------------------------------------------------------------------------
# One-shot exact theory and exhaustive table universes
# ---------------------------------------------------------------------------


def _table_stats(phi, goal):
    good = C.good_matrix_from_goal(phi, goal)
    R = C.demand_lists(phi, good)
    an = C.analyze_demand_lists(R, len(phi[0]))
    scan = C.ashby_strategy_scan(phi, good, len(phi), len(phi[0]))
    return an, scan


def enumerate_one_shot():
    out = {}

    # universe D=2,A=2,Z=2, goal {0}, all 16 tables
    u2 = {
        "tables": 0, "column_injective_tables": 0,
        "ashby_strategy_cases": 0,
        "ashby_violations": 0, "ashby_equalities": 0,
        "tables_with_all_demand_lists_nonempty": 0,
        "tau_histogram": {}, "full_policy_count_sum": 0,
    }
    for vals in product(range(2), repeat=4):
        phi = [[vals[d * 2 + a] for a in range(2)] for d in range(2)]
        an, scan = _table_stats(phi, {0})
        u2["tables"] += 1
        u2["column_injective_tables"] += int(scan["column_injective"])
        u2["ashby_strategy_cases"] += scan["strategy_count"]
        u2["ashby_violations"] += scan["ashby_product_violations"]
        u2["ashby_equalities"] += scan["ashby_product_equalities"]
        if an["all_nonempty"]:
            u2["tables_with_all_demand_lists_nonempty"] += 1
        if an["tau"] is not None:
            key = str(an["tau"])
            u2["tau_histogram"][key] = u2["tau_histogram"].get(key, 0) + 1
        u2["full_policy_count_sum"] += an["full_policy_count"]
    out["D2_A2_Z2"] = u2

    # universe D=3,A=2,Z=3, all 729 tables, singleton goals
    u32 = {
        "tables": 0, "column_injective_tables": 0,
        "goals_scanned": 3,
        "column_injective_goal_cases": 0,
        "column_injective_all_demand_lists_nonempty": 0,
        "column_injective_ashby_strategy_cases": 0,
        "column_injective_ashby_violations": 0,
        "column_injective_ashby_equalities": 0,
    }
    for vals in product(range(3), repeat=6):
        phi = [[vals[d * 2 + a] for a in range(2)] for d in range(3)]
        u32["tables"] += 1
        col = C.column_injective(phi, 3, 2)
        u32["column_injective_tables"] += int(col)
        if not col:
            continue
        for z in range(3):
            an, scan = _table_stats(phi, {z})
            u32["column_injective_goal_cases"] += 1
            if an["all_nonempty"]:
                u32["column_injective_all_demand_lists_nonempty"] += 1
            u32["column_injective_ashby_strategy_cases"] += scan["strategy_count"]
            u32["column_injective_ashby_violations"] += scan["ashby_product_violations"]
            u32["column_injective_ashby_equalities"] += scan["ashby_product_equalities"]
    out["D3_A2_Z3"] = u32

    # universe D=3,A=3,Z=3, all 19683 tables; analyze column-injective 216
    u33 = {
        "tables_scanned": 19683, "column_injective_tables": 216,
        "goals": {},
    }
    goals = [("singleton_0", {0}), ("size2_01", {0, 1})]
    agg = {gname: {
        "all_demand_lists_nonempty": 0, "some_empty_demand_list": 0,
        "tau_histogram": {}, "admissible_partition_count_histogram": {},
        "pairwise_but_no_common_helly_failures": 0,
        "full_access_policy_exists": 0,
        "ashby_strategy_cases": 0, "ashby_violations": 0,
        "ashby_equalities": 0,
    } for gname, _ in goals}
    for vals in product(range(3), repeat=9):
        phi = [[vals[d * 3 + a] for a in range(3)] for d in range(3)]
        if not C.column_injective(phi, 3, 3):
            continue
        for gname, goal in goals:
            an, scan = _table_stats(phi, goal)
            a = agg[gname]
            if an["all_nonempty"]:
                a["all_demand_lists_nonempty"] += 1
                key = str(an["tau"])
                a["tau_histogram"][key] = a["tau_histogram"].get(key, 0) + 1
                key2 = str(an["admissible_partition_count"])
                a["admissible_partition_count_histogram"][key2] = \
                    a["admissible_partition_count_histogram"].get(key2, 0) + 1
                if an["pairwise_but_no_common_helly_failure"]:
                    a["pairwise_but_no_common_helly_failures"] += 1
                if an["full_policy_count"] > 0:
                    a["full_access_policy_exists"] += 1
            else:
                a["some_empty_demand_list"] += 1
            a["ashby_strategy_cases"] += scan["strategy_count"]
            a["ashby_violations"] += scan["ashby_product_violations"]
            a["ashby_equalities"] += scan["ashby_product_equalities"]
    for gname in agg:
        u33["goals"][gname] = agg[gname]
    out["D3_A3_Z3"] = u33
    return out


# ---------------------------------------------------------------------------
# Explicit one-shot examples and counterexamples
# ---------------------------------------------------------------------------


def one_shot_examples():
    ex = {}

    # Helly-failure demand family: D=3, A=3, G={0}
    phi_helly = [
        [0, 0, 2],  # d0 good actions {0,1}
        [2, 0, 0],  # d1 good actions {1,2}
        [0, 2, 0],  # d2 good actions {0,2}
    ]
    an, scan = _table_stats(phi_helly, {0})
    ex["helly_pairwise_compatible_no_common_action"] = {
        "phi": phi_helly, "goal": [0],
        "demand_lists": an["R"],
        "incompatibility_edges": an["incompatibility_edges"],
        "pairwise_compatible": an["pairwise_compatible"],
        "common_intersection": an["common_intersection"],
        "helly_failure": an["pairwise_but_no_common_helly_failure"],
        "tau": an["tau"], "min_response_variety": an["min_response_variety"],
        "full_policy_count": an["full_policy_count"],
        "admissible_partition_count": an["admissible_partition_count"],
        "note": "All pairs of demands share an action, but no action is "
                "admissible for all three; pairwise compatibility is not "
                "sufficient and the minimal admissible partition has 2 "
                "blocks (tau=2).",
    }

    # Ashby tight equality table: D=4,A=2,Z=4, goal {0,1}
    phi_tight = [
        [0, 3],
        [1, 2],
        [2, 0],
        [3, 1],
    ]
    an, scan = _table_stats(phi_tight, {0, 1})
    ex["ashby_tight_equality"] = {
        "phi": phi_tight, "goal": [0, 1],
        "demand_lists": an["R"], "tau": an["tau"],
        "min_response_variety": an["min_response_variety"],
        "full_policy_count": an["full_policy_count"],
        "column_injective": scan["column_injective"],
        "ashby_violations": scan["ashby_product_violations"],
        "ashby_equalities": scan["ashby_product_equalities"],
        "admissible_partitions": an["admissible_partitions"],
        "note": "D=4, |G|=2, column-injective; unique good policy uses 2 "
                "distinct actions and produces V_O=2 outcomes, so "
                "V_O*V_R_used = 2*2 = 4 = D (tight equality).",
    }

    # Ashby counterexample when column-injectivity fails
    phi_const = [[0, 0] for _ in range(4)]
    an, scan = _table_stats(phi_const, {0})
    ex["ashby_counterexample_noninjective_column"] = {
        "phi": phi_const, "goal": [0],
        "column_injective": scan["column_injective"],
        "demand_lists": an["R"], "min_outcome_variety": 1,
        "constant_strategy_outcomes": 1,
        "constant_strategy_used_actions": 1,
        "D": 4,
        "ashby_product_for_constant_strategy": 1,
        "ashby_bound_would_claim": 4,
        "violates_bound": True,
        "note": "With all cells equal, V_O=1 and V_R_used=1 although D=4; "
                "the column-injectivity hypothesis is essential.",
    }

    # Restricted / failed actuator: column-injective, |A|=|D|=2, one row
    # has empty demand list.
    phi_act = [[0, 1], [2, 3]]
    an, scan = _table_stats(phi_act, {0})
    ex["restricted_actuator_counterexample"] = {
        "phi": phi_act, "goal": [0],
        "column_injective": scan["column_injective"],
        "demand_lists": an["R"], "all_demand_lists_nonempty": an["all_nonempty"],
        "tau": an["tau"], "full_policy_count": an["full_policy_count"],
        "ashby_violations": scan["ashby_product_violations"],
        "ashby_equalities": scan["ashby_product_equalities"],
        "note": "Column-injective and |A|=|D|=2, the Ashby product bound is "
                "satisfied for every strategy, yet row d1 has no acceptable "
                "response, so no good regulator exists: the bound is a "
                "necessary not a sufficient condition.",
    }

    # Partial-observation counterexample: both demands nonempty and
    # column-injective, but trivial observation aliases incompatible rows.
    phi_po = [[0, 1], [1, 0]]
    good_po = C.good_matrix_from_goal(phi_po, {0})
    R_po = C.demand_lists(phi_po, good_po)
    an_po = C.analyze_demand_lists(R_po, 2)
    obs_trivial = (0, 0)
    obs_discrete = (0, 1)
    ok_triv, rep_triv = C.blockwise_regulator_condition(obs_trivial, R_po, 2)
    ok_disc, rep_disc = C.blockwise_regulator_condition(obs_discrete, R_po, 2)
    scan_po = C.ashby_strategy_scan(phi_po, good_po, 2, 2)
    ex["partial_observation_counterexample"] = {
        "phi": phi_po, "goal": [0],
        "demand_lists": [sorted(r) for r in R_po],
        "column_injective": scan_po["column_injective"],
        "full_access_policy_count": an_po["full_policy_count"],
        "obs_trivial": list(obs_trivial),
        "obs_trivial_ok": ok_triv,
        "obs_trivial_report": rep_triv,
        "obs_discrete": list(obs_discrete),
        "obs_discrete_ok": ok_disc,
        "obs_discrete_report": rep_disc,
        "admissible_partitions": an_po["admissible_partitions"],
        "note": "Full-information regulator exists (h=(0,1)), but the "
                "trivial observation partition has an empty common-action "
                "intersection; only the discrete observation partition is "
                "admissible.",
    }

    # Exact behavior corollary: F(d)=phi(d,h(d)) for tight table
    F = [0, 1, 0, 1]
    good_exact = C.good_matrix_from_behavior(phi_tight, F)
    R_exact = C.demand_lists(phi_tight, good_exact)
    an_exact = C.analyze_demand_lists(R_exact, 2)
    scan_exact = C.ashby_strategy_scan(phi_tight, good_exact, 4, 2)
    ex["exact_behavior_corollary"] = {
        "phi": phi_tight,
        "target_behavior_F": F,
        "image_F_variety": len(set(F)),
        "demand_lists": [sorted(r) for r in R_exact],
        "full_policy_count": an_exact["full_policy_count"],
        "tau": an_exact["tau"],
        "min_response_variety": an_exact["min_response_variety"],
        "ashby_strategy_scan": scan_exact,
        "necessary_product_image_F_times_used_actions_ge_D":
            scan_exact["ashby_product_violations"] == 0,
        "note": "For exact behavior F under column-injectivity, "
                "|image(F)| * |image(h)| >= |D| holds for every strategy; "
                "here 2*2 = 4. A rich injective F can be realized with "
                "fewer actions; a constant F with column-injective D=4 and "
                "|A|=2 cannot be realized because some row has empty demand.",
    }
    return ex


# ---------------------------------------------------------------------------
# Interactive examples (probe, memory, adaptation)
# ---------------------------------------------------------------------------


def _set_delta(arr, X, D, A, x, d, a, v):
    arr[((x * D) + d) * A + a] = v


def probe_frames():
    """T=2 probe frame: action-dependent observation reveals disturbance."""
    T, X, D, A, Y = 2, 4, 2, 2, 2
    target = (3,)
    delta = [0] * (X * D * A)
    for d in range(D):
        _set_delta(delta, X, D, A, 0, d, 0, 1 if d == 0 else 2)
        _set_delta(delta, X, D, A, 0, d, 1, 0)
        _set_delta(delta, X, D, A, 1, d, 0, 3)
        _set_delta(delta, X, D, A, 1, d, 1, 0)
        _set_delta(delta, X, D, A, 2, d, 0, 0)
        _set_delta(delta, X, D, A, 2, d, 1, 3)
        for a in range(A):
            _set_delta(delta, X, D, A, 3, d, a, 0)
    h_dep = [0] * (X * A)
    h_dep[1 * A + 0] = 0
    h_dep[2 * A + 0] = 1
    # for previous action 1 the observation channel is closed (all zero)
    h_const = [0] * (X * A)
    f_dep = C.make_frame(T, X, D, A, Y, (0,), (0,) * X,
                         tuple(delta), tuple(h_dep), target)
    f_const = C.make_frame(T, X, D, A, Y, (0,), (0,) * X,
                           tuple(delta), tuple(h_const), target)
    return f_dep, f_const


def memory_frame():
    """T=3 frame: history memory is necessary; current observation aliases."""
    T, X, D, A, Y = 3, 6, 2, 2, 2
    target = (5,)
    delta = [0] * (X * D * A)
    for d in range(D):
        _set_delta(delta, X, D, A, 0, d, 0, 1 if d == 0 else 2)
        _set_delta(delta, X, D, A, 0, d, 1, 0)
        for a in range(A):
            _set_delta(delta, X, D, A, 1, d, a, 3)
            _set_delta(delta, X, D, A, 2, d, a, 4)
        _set_delta(delta, X, D, A, 3, d, 0, 5)
        _set_delta(delta, X, D, A, 3, d, 1, 0)
        _set_delta(delta, X, D, A, 4, d, 0, 0)
        _set_delta(delta, X, D, A, 4, d, 1, 5)
        _set_delta(delta, X, D, A, 5, d, 0, 0)
        _set_delta(delta, X, D, A, 5, d, 1, 0)
    h = [0] * (X * A)
    for a in range(A):
        h[1 * A + a] = 0
        h[2 * A + a] = 1
    return C.make_frame(T, X, D, A, Y, (0,), (0,) * X,
                        tuple(delta), tuple(h), target)


def adaptation_frames():
    """Two-model adaptation family: no common open-loop/memoryless policy,
    one time-aware observation controller works for both models."""
    T, X, D, A, Y = 2, 4, 2, 3, 2
    target = (3,)
    frames = []
    for theta in (0, 1):
        delta = [0] * (X * D * A)
        for d in range(D):
            _set_delta(delta, X, D, A, 0, d, 0, 1 if theta == 0 else 2)
            _set_delta(delta, X, D, A, 0, d, 1, 0)
            _set_delta(delta, X, D, A, 0, d, 2, 0)
            _set_delta(delta, X, D, A, 1, d, 0, 0)
            _set_delta(delta, X, D, A, 1, d, 1, 3 if theta == 0 else 0)
            _set_delta(delta, X, D, A, 1, d, 2, 0)
            _set_delta(delta, X, D, A, 2, d, 0, 0)
            _set_delta(delta, X, D, A, 2, d, 1, 0)
            _set_delta(delta, X, D, A, 2, d, 2, 3 if theta == 1 else 0)
            for a in range(A):
                _set_delta(delta, X, D, A, 3, d, a, 0)
        h = [0] * (X * A)
        h[1 * A + 0] = 0
        h[2 * A + 0] = 1
        frames.append(C.make_frame(T, X, D, A, Y, (0,), (0,) * X,
                                   tuple(delta), tuple(h), target))
    return frames


def interactive_examples():
    ex = {}

    # ---- probe / action-dependent observation --------------------------
    f_dep, f_const = probe_frames()
    dp_dep = C.BeliefDP(f_dep).initial_report()
    dp_const = C.BeliefDP(f_const).initial_report()
    mem_dep = C.enumerate_memoryless_policies(f_dep)
    mem_const = C.enumerate_memoryless_policies(f_const)

    # open-loop sequences for probe (T=2): try all (a0,a1)
    open_sequences = []
    for a0 in range(2):
        for a1 in range(2):
            res = C.simulate_history_policy(
                f_dep, lambda hist, a0=a0, a1=a1:
                a0 if len(hist) == 1 else a1)
            if res["ok"]:
                open_sequences.append([a0, a1])

    # full history strategies for T=2: a0 and sigma1: Y->A
    hist_strategies = []
    for a0 in range(2):
        for s1 in product(range(2), repeat=2):
            res = C.simulate_history_policy(
                f_dep, lambda hist, a0=a0, s1=s1:
                a0 if len(hist) == 1 else s1[hist[-1]])
            if res["ok"]:
                hist_strategies.append([a0, list(s1)])

    # successful memoryless probe controller: sigma(y) = y? sigma=(0,1)
    probe_sigma = tuple(mem_dep["winning_policies"][0]) \
        if mem_dep["winning_policies"] else (0, 1)
    probe_unroll = C.unroll_and_certify(
        f_dep, 1, probe_sigma, (0, 0))
    probe_tree = C.interaction_tree_report(f_dep, 1, probe_sigma, (0, 0))
    ex["probe_action_dependent_observation"] = {
        "frame_parameters": {"T": 2, "X": 4, "D": 2, "A": 2, "Y": 2,
                             "X0": [0], "target": [3]},
        "open_loop_winning_sequences": open_sequences,
        "memoryless_winning_policies": mem_dep["winning_policies"],
        "history_strategies_T2": hist_strategies,
        "history_strategy_total": 8,
        "belief_dp_win": dp_dep["win"],
        "action_independent_constant_observation": {
            "memoryless_winning_policies": mem_const["winning_policies"],
            "belief_dp_win": dp_const["win"],
        },
        "static_pre_action_observation_partition_on_disturbances": [[0, 1]],
        "successful_controller": {"m": 1, "alpha": list(probe_sigma),
                                  "beta": [0, 0]},
        "interaction_tree": probe_tree,
        "unrolled_dag": probe_unroll,
        "note": "No open-loop action sequence works; one memoryless "
                "observation policy works using the action-dependent "
                "observation channel. With observation forced independent "
                "of the action (constant zero) the belief DP reports no "
                "winning strategy. A static one-shot partition argument "
                "uses the initial observation partition, which is trivial "
                "here, and would incorrectly reject the protocol.",
    }

    # ---- memory necessity ---------------------------------------------
    f_mem = memory_frame()
    dp_mem = C.BeliefDP(f_mem)
    dp_mem_report = dp_mem.initial_report()
    mem_pol = C.enumerate_memoryless_policies(f_mem)
    win1 = C.enumerate_fsm_winners(f_mem, 1)
    win2 = C.enumerate_fsm_winners(f_mem, 2)
    safe3 = sorted(dp_mem.safe(frozenset({3}), 1))
    safe4 = sorted(dp_mem.safe(frozenset({4}), 1))
    # full history winning count T=3: a0, s1(y), s2(y1,y2)
    full_hist_winners = 0
    for a0 in range(2):
        for s1 in product(range(2), repeat=2):
            for s2 in product(range(2), repeat=4):
                def pol(hist, a0=a0, s1=s1, s2=s2):
                    if len(hist) == 1:
                        return a0
                    if len(hist) == 2:
                        return s1[hist[-1]]
                    return s2[hist[-2] * 2 + hist[-1]]
                if C.simulate_history_policy(f_mem, pol)["ok"]:
                    full_hist_winners += 1
    first_m2 = win2["first_winner"]
    mem_unroll = C.unroll_and_certify(
        f_mem, 2, tuple(first_m2["alpha"]), tuple(first_m2["beta"]))
    mem_tree = C.interaction_tree_report(
        f_mem, 2, tuple(first_m2["alpha"]), tuple(first_m2["beta"]))
    ex["memory_necessity"] = {
        "frame_parameters": {"T": 3, "X": 6, "D": 2, "A": 2, "Y": 2,
                             "X0": [0], "target": [5]},
        "belief_dp": dp_mem_report,
        "memoryless_policy_count": mem_pol["policy_count"],
        "memoryless_winning_count": mem_pol["winning_count"],
        "full_history_winning_count": full_hist_winners,
        "m1_controller_enumeration": win1,
        "m2_controller_enumeration": win2,
        "first_winning_m2": {
            "alpha": first_m2["alpha"], "beta": first_m2["beta"]},
        "final_step_safe_sets": {
            "belief_state_3_remaining_1": safe3,
            "belief_state_4_remaining_1": safe4,
            "same_current_observation": 0,
            "safe_intersection": sorted(set(safe3) & set(safe4)),
        },
        "interaction_tree": mem_tree,
        "unrolled_dag": mem_unroll,
        "note": "At the final decision two reachable beliefs {3} and {4} "
                "both have current observation 0, with disjoint safe action "
                "sets {0} and {1}; a stationary memoryless policy or a "
                "controller sharing state with the same observation cannot "
                "win. Exhaustively 0/4 memoryless policies and 0/4 m=1 "
                "controllers (the four one-state controllers coincide with the four memoryless policies) win; "
                "24/256 two-state controllers win. Minimal memory is 2.",
    }

    # ---- adaptation family --------------------------------------------
    fa0, fa1 = adaptation_frames()
    # common open-loop schedules
    common_open = []
    for a0 in range(3):
        for a1 in range(3):
            def pol(hist, a0=a0, a1=a1):
                return a0 if len(hist) == 1 else a1
            if (C.simulate_history_policy(fa0, pol)["ok"]
                    and C.simulate_history_policy(fa1, pol)["ok"]):
                common_open.append([a0, a1])
    # common memoryless stationary policies
    common_mem = []
    for sig in product(range(3), repeat=2):
        def pol(hist, sig=sig):
            return sig[hist[-1]]
        if (C.simulate_history_policy(fa0, pol)["ok"]
                and C.simulate_history_policy(fa1, pol)["ok"]):
            common_mem.append(list(sig))
    # common time-aware trees a0, sigma1:Y->A
    common_trees = []
    for a0 in range(3):
        for s1 in product(range(3), repeat=2):
            def pol(hist, a0=a0, s1=s1):
                return a0 if len(hist) == 1 else s1[hist[-1]]
            if (C.simulate_history_policy(fa0, pol)["ok"]
                    and C.simulate_history_policy(fa1, pol)["ok"]):
                common_trees.append([a0, list(s1)])
    # joint 2-state controller enumeration over both models
    joint_m2 = 0
    first_joint = None
    for alpha in product(range(3), repeat=4):
        for beta in product(range(2), repeat=4):
            if (C.simulate_fsm(fa0, 2, alpha, beta)["ok"]
                    and C.simulate_fsm(fa1, 2, alpha, beta)["ok"]):
                joint_m2 += 1
                if first_joint is None:
                    first_joint = {"alpha": list(alpha), "beta": list(beta)}
    adapt_unroll0 = adapt_unroll1 = None
    if first_joint is not None:
        adapt_unroll0 = C.unroll_and_certify(
            fa0, 2, tuple(first_joint["alpha"]), tuple(first_joint["beta"]))
        adapt_unroll1 = C.unroll_and_certify(
            fa1, 2, tuple(first_joint["alpha"]), tuple(first_joint["beta"]))
    ex["adaptation_unknown_regime"] = {
        "frame_parameters_each": {"T": 2, "X": 4, "D": 2, "A": 3, "Y": 2,
                                  "X0": [0], "target": [3]},
        "models": 2,
        "common_open_loop_sequences": common_open,
        "common_memoryless_policies": common_mem,
        "common_time_aware_trees": common_trees,
        "joint_m2_controller_count": joint_m2,
        "joint_m2_total_controllers": 1296,
        "first_joint_m2": first_joint,
        "unrolled_dag_theta0": adapt_unroll0,
        "unrolled_dag_theta1": adapt_unroll1,
        "note": "Neither any open-loop schedule nor any stationary "
                "memoryless policy (0/9) works for both unknown regimes; "
                "exactly one time-aware tree (a0=0 probe, then action 1 on "
                "observation 0 and action 2 on observation 1) works for "
                "both. 24/1296 two-state controllers jointly work. Minimal "
                "controller states 2 and minimal action symbol usage 3.",
    }
    return ex


# ---------------------------------------------------------------------------
# Exhaustive small interactive frame universe + adaptation family universe
# ---------------------------------------------------------------------------


def enumerate_interactive_universe():
    """Exhaustive T=2, X=D=A=Y=2, X0={0}, h0 constant, target={0} frames."""
    frames = 0
    open_ok = 0
    mem_ok = 0
    hist_ok = 0
    cross = {}
    state_only_frames = 0
    state_only_solvable = 0
    action_dep_frames = 0
    action_dep_solvable = 0
    action_dep_solvable_no_state_only = 0
    belief_agree = 0
    belief_true = 0

    def eval_frame(delta, h):
        f = C.make_frame(2, 2, 2, 2, 2, (0,), (0, 0), delta, h, (0,))
        # open loop
        o = False
        for a0 in range(2):
            for a1 in range(2):
                if C.simulate_history_policy(
                        f, lambda hist, a0=a0, a1=a1:
                        a0 if len(hist) == 1 else a1)["ok"]:
                    o = True
                    break
            if o:
                break
        # memoryless stationary
        m = False
        for sig in product(range(2), repeat=2):
            if C.simulate_history_policy(
                    f, lambda hist, sig=sig: sig[hist[-1]])["ok"]:
                m = True
                break
        # full history (T=2: a0, sigma1)
        hi = False
        for a0 in range(2):
            for s1 in product(range(2), repeat=2):
                if C.simulate_history_policy(
                        f, lambda hist, a0=a0, s1=s1:
                        a0 if len(hist) == 1 else s1[hist[-1]])["ok"]:
                    hi = True
                    break
            if hi:
                break
        return o, m, hi

    for delta in product(range(2), repeat=8):
        for h in product(range(2), repeat=4):
            frames += 1
            o, m, hi = eval_frame(delta, h)
            open_ok += int(o)
            mem_ok += int(m)
            hist_ok += int(hi)
            key = "%d%d%d" % (int(o), int(m), int(hi))
            cross[key] = cross.get(key, 0) + 1
            f = C.make_frame(2, 2, 2, 2, 2, (0,), (0, 0), delta, h, (0,))
            dp = C.BeliefDP(f).initial_report()["win"]
            belief_agree += int(dp == hi)
            belief_true += int(dp)
            state_only = all(h[x * 2 + 0] == h[x * 2 + 1] for x in range(2))
            if state_only:
                state_only_frames += 1
                state_only_solvable += int(hi)
            else:
                action_dep_frames += 1
                if hi:
                    action_dep_solvable += 1
                    # is there any action-independent observation map h'
                    # (same delta) making the frame solvable?
                    any_so = False
                    for hx in product(range(2), repeat=2):
                        h2 = (hx[0], hx[0], hx[1], hx[1])
                        if eval_frame(delta, h2)[2]:
                            any_so = True
                            break
                    if not any_so:
                        action_dep_solvable_no_state_only += 1

    return {
        "frames": frames,
        "open_loop_solvable": open_ok,
        "memoryless_solvable": mem_ok,
        "full_history_solvable": hist_ok,
        "open_mem_hist_cross_table": cross,
        "open_loop_but_not_memoryless": hist_ok - mem_ok,
        "memoryless_but_not_open": cross.get("011", 0),
        "belief_dp_agrees_with_bruteforce": belief_agree,
        "belief_dp_win_true": belief_true,
        "state_only_observation_frames": state_only_frames,
        "state_only_observation_solvable": state_only_solvable,
        "action_dependent_observation_frames": action_dep_frames,
        "action_dependent_observation_solvable": action_dep_solvable,
        "action_dependent_solvable_with_no_state_only_h_prime":
            action_dep_solvable_no_state_only,
        "note": "Within this declared tiny X=2/2-symbol universe feedback gives "
                "no strict advantage over open-loop: 2352 open-loop = 2352 "
                "full-history, 0 history-not-open. Strict feedback " 
                "separation is witnessed separately by the explicit X=4 "
                "probe frame (T=2: 0 open-loop sequences, 1 memoryless "
                "winning policy).",
    }


def enumerate_adaptation_family_one_shot():
    """All ordered distinct pairs of 64 one-shot models (D=A=Y=2)."""
    models = []
    for obs in product(range(2), repeat=2):
        for good in product((0, 1), repeat=4):
            models.append((obs, good))

    def individual_ok(m):
        obs, good = m
        R = [frozenset(a for a in range(2) if good[d * 2 + a])
             for d in range(2)]
        for y in range(2):
            inter = set(range(2))
            present = False
            for d in range(2):
                if obs[d] == y:
                    inter &= set(R[d])
                    present = True
            if present and not inter:
                return False
        return True

    def common_ok(m0, m1):
        inter = {}
        for m in (m0, m1):
            obs, good = m
            R = [frozenset(a for a in range(2) if good[d * 2 + a])
                 for d in range(2)]
            for y in range(2):
                present = False
                for d in range(2):
                    if obs[d] == y:
                        if y not in inter:
                            inter[y] = set(range(2))
                        inter[y] &= set(R[d])
                        present = True
                if present and not inter.get(y, set()):
                    return False
        return True

    pairs = 0
    both_ind = 0
    common = 0
    both_ind_no_common = 0
    same_obs_no_common = 0
    both_ind_same_obs_no_common = 0
    witness = None
    for i, m0 in enumerate(models):
        for j, m1 in enumerate(models):
            if i == j:
                continue
            pairs += 1
            i0 = individual_ok(m0)
            i1 = individual_ok(m1)
            c = common_ok(m0, m1)
            if i0 and i1:
                both_ind += 1
            if c:
                common += 1
            if i0 and i1 and not c:
                both_ind_no_common += 1
                if witness is None:
                    witness = {"model0": {"obs": list(m0[0]),
                                          "good": [list(m0[1][d*2:(d+1)*2])
                                                   for d in range(2)]},
                               "model1": {"obs": list(m1[0]),
                                          "good": [list(m1[1][d*2:(d+1)*2])
                                                   for d in range(2)]}}
            if not c and m0[0] == m1[0]:
                same_obs_no_common += 1
                if i0 and i1:
                    both_ind_same_obs_no_common += 1
    return {
        "models": len(models),
        "ordered_distinct_model_pairs": pairs,
        "both_individually_regulable": both_ind,
        "common_policy_exists": common,
        "both_individually_regulable_but_no_common_policy":
            both_ind_no_common,
        "no_common_policy_with_identical_observation_map": same_obs_no_common,
        "both_individually_regulable_and_identical_obs_no_common":
            both_ind_same_obs_no_common,
        "witness": witness,
        "note": "One-shot unknown-regime families: 100 ordered pairs (50 "
                "unordered) are individually regulable with identical "
                "observation maps but have disjoint required actions; no "
                "observation-based policy (even with memory) can distinguish "
                "them without an additional probe/observation channel.",
    }


def enumerate_one_shot_frame_equivalence():
    """Verify belief DP on T=1 frame embedding matches blockwise condition."""
    checks = 0
    agree = 0
    win_true = 0

    def check_table(phi, obs, goal):
        f = C.one_shot_frame_from_table(phi, obs, goal)
        dp = C.BeliefDP(f).initial_report()["win"]
        good = C.good_matrix_from_goal(phi, goal)
        R = C.demand_lists(phi, good)
        ok, _ = C.blockwise_regulator_condition(obs, R, max(obs) + 1)
        return dp, ok

    # D=2,A=2,Z=2
    parts2 = list(C.set_partitions(range(2)))
    for vals in product(range(2), repeat=4):
        phi = [[vals[d * 2 + a] for a in range(2)] for d in range(2)]
        for goal in ({0}, {1}):
            for pi in parts2:
                obs = C.partition_to_obs(pi, 2)
                dp, ok = check_table(phi, obs, goal)
                checks += 1
                agree += int(dp == ok)
                win_true += int(dp)

    # D=3,A=3,Z=3 column-injective tables, both goals, 5 partitions each
    parts3 = list(C.set_partitions(range(3)))
    col_tables = 0
    for vals in product(range(3), repeat=9):
        phi = [[vals[d * 3 + a] for a in range(3)] for d in range(3)]
        if not C.column_injective(phi, 3, 3):
            continue
        col_tables += 1
        for goal in ({0}, {0, 1}):
            for pi in parts3:
                obs = C.partition_to_obs(pi, 3)
                dp, ok = check_table(phi, obs, goal)
                checks += 1
                agree += int(dp == ok)
                win_true += int(dp)
    return {
        "checks": checks,
        "agree": agree,
        "win_true": win_true,
        "column_injective_tables_D3": col_tables,
        "note": "T=1 belief DP exactly equals the blockwise common-action "
                "criterion on all declared small tables and partitions.",
    }


# ---------------------------------------------------------------------------
# Limits / open problems
# ---------------------------------------------------------------------------


def section_limits():
    return {
        "established_exact_scope": [
            "One-shot blockwise common-action partition condition "
            "(necessary and sufficient) for memoryless observation "
            "regulators under a declared deterministic table and goal.",
            "Exact integer Ashby variety inequality V_O * V_R_used >= V_D "
            "for every deterministic strategy under column injectivity; "
            "sharp/tight witness; failures when column injectivity, "
            "actuator availability, or observation separation is dropped.",
            "Deterministic good-regulator model statement: any good policy "
            "must separate every incompatible demand pair; if demand lists "
            "are pairwise disjoint the policy is injective on D; partial "
            "observation must refine incompatible-pair separation.",
            "Exact finite-horizon belief-state recursion: a strategy exists "
            "iff the initial belief wins; validated by exhaustive agreement "
            "with brute-force history strategies on all 4096 declared T=2 "
            "X=2 frames.",
            "Exact time-unrolling of a finite-state closed-loop protocol "
            "into a layered finite DAG in the BRIEF partition-network class, "
            "with verified local kernel containments, output decodability, "
            "capacity and acyclicity.",
            "Explicit finite witnesses: Helly failure of pairwise "
            "compatibility; column-noninjective Ashby counterexample; "
            "restricted actuator counterexample; partial-observation "
            "counterexample; action-dependent probe success vs open-loop "
            "failure; memory-necessity example (m_min=2); unknown-regime "
            "adaptation example (2 models, 24/1296 two-state joint "
            "controllers, exactly 1 time-aware tree).",
        ],
        "honest_limits": [
            "Every enumeration is bounded by CAPS; no finite scan is "
            "promoted to an asymptotic or all-n theorem.",
            "The Ashby inequality proved here is a one-shot deterministic "
            "table bound under column injectivity; it is not a universal "
            "law over all deterministic interactive systems. Multi-round "
            "outcome-variety lower bounds without column injectivity or "
            "with adaptive observations are not claimed.",
            "The Conant-Ashby entropy-optimality theorem is not re-proved "
            "and its probabilistic hypotheses are not imported; only a "
            "separate deterministic combinatorial model statement is proved.",
            "The Francis-Wonham internal model principle and POMDP "
            "finite-state-controller theory are cited as related literature "
            "with different (continuous/linear or stochastic) settings; no "
            "result of those frameworks is claimed as derived here.",
            "No floating-point entropy or log2 values are computed; class "
            "counts and exact ceil_log2 integer bit bounds are reported "
            "instead. A scalar real log2 is not evidence in this lane.",
            "Observation alphabets, controller memory bounds, horizons and "
            "plant-state caps are finite and small; minimal memory results "
            "are exact only for the declared examples or exhaustive caps.",
            "No biological, physical, agency, general-intelligence, "
            "P-vs-NP, omega-consistency or completed-theory-of-regulation "
            "claim is made.",
        ],
        "open_problems": [
            "General exact multi-round outcome-variety inequality when "
            "columns are not injective or observations are action-dependent; "
            "the exact object is a strategy-dependent list-coloring/hitting "
            "problem, whose complexity is not settled here.",
            "All-n characterization of minimal controller memory and "
            "minimal observation alphabet for a declared finite-horizon "
            "goal beyond the small exhaustive caps.",
            "Adaptive/stochastic variants with probabilities, expected cost, "
            "and non-stationary regimes: not covered (stochastic POMDP "
            "frameworks are a different model class).",
            "General partial-observation distributed/decentralized "
            "protocols where multiple regulators share plant interfaces: "
            "not covered by the single-controller frames here.",
            "Whether and how the finite deterministic demand-partition "
            "condition lifts to continuous or infinite state/action spaces: "
            "open and outside the exact finite theory.",
        ],
    }
