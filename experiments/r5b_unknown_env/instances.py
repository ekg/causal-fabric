"""Deterministic finite instances for Round 5B lane 4.

Every instance is an exact finite family of layer-wise environments on a
declared finite region, with deterministic query outcomes and sensor readings.
No random choices are made here: all matrices and priors are explicit.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Tuple

from experiments.contextual_use import core as ca_core
from experiments.r5b_unknown_env import games, model


def abs_bits_region(d: int) -> model.LayeredRegion:
    """d-bit test region: each single-symbol environment tests one bit.

    X_0 = {0,...,2^d-1}; auxiliary states 2^d (output 0) and 2^d+1
    (output 1).  For a symbol b in 0..d-1 and x in X_0,
    delta(x,b) = 2^d + ((x >> b) & 1).  Initial outputs are constant 0.
    Horizon 2, final_interior=False.  Hence with environment schedule
    B_t={b} a layer-0 class remembers one bit (2 classes), while the union
    schedule over a k-symbol subset remembers a k-bit vector (2^k classes).
    """
    if d < 1:
        raise ValueError("d must be >= 1")
    n = (1 << d) + 2
    aux0 = 1 << d
    aux1 = aux0 + 1

    def delta(t: int, x: int, b: int) -> int:
        if x < aux0:
            return aux0 + ((x >> b) & 1)
        return aux0

    def out(t: int, x: int) -> int:
        return 1 if x == aux1 else 0

    return model.make_region(
        name=f"abs_bits_{d}",
        n_states=n,
        K=d,
        h=2,
        init_states=list(range(aux0)),
        delta=delta,
        out=out,
        output_bits=1,
        payload_bits=0,
        final_interior=False,
        full_state_eval_per_step=2,
        meta={"kind": "abstract_test_bit", "d": d},
    )


def family_abs_four_bit() -> Tuple[games.Family, dict]:
    region = abs_bits_region(4)
    envs = [model.make_env(f"E{e}", [[e], [e]], 4) for e in range(4)]
    queries = [
        games.Query("q_full", (0, 1, 2, 3)),
        games.Query("q_ab", (0, 0, 1, 1)),
        games.Query("q_cd", (0, 1, 0, 1)),
    ]
    sensors = [
        games.Sensor("s_bit0", (0, 1, 0, 1)),
        games.Sensor("s_bit1", (0, 0, 1, 1)),
        games.Sensor("s_hi", (0, 0, 1, 1)),
    ]
    fam = games.Family(
        name="abs_four_bit_uniform",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(1, 4),) * 4,
        queries=tuple(queries),
        sensors=tuple(sensors),
        description=(
            "Four single-symbol environments on the 18-state 4-bit test region, "
            "uniform prior.  Per-environment quotient has 2 layer-0 classes; "
            "the full union has 16 layer-0 classes (4 persistent bits)."
        ),
    )
    meta = {
        "timing": "pre-run queries/sensors; Moore output before boundary symbol",
        "expected_witness": (
            "Active query full identification (q_full, one query) reduces "
            "persistent bits (3 vs 4 with selector), active tables (24 vs 146) "
            "and library bits (129 vs 150) relative to robust, while robust "
            "has zero queries and fewer runtime ops; two sensors use less "
            "library storage (110) than the query protocol (129) but need two "
            "simultaneous sensor readings; partial pair query q_ab has lower "
            "library bits (123) than full query identification (129)."
        ),
    }
    return fam, meta


def family_abs_four_bit_minimax_expected() -> Tuple[games.Family, dict]:
    region = abs_bits_region(4)
    envs = [model.make_env(f"E{e}", [[e], [e]], 4) for e in range(4)]
    queries = [
        games.Query("q_bal1", (0, 0, 1, 1)),
        games.Query("q_bal2", (0, 1, 0, 1)),
        games.Query("q_unbal", (0, 1, 1, 1)),
    ]
    fam = games.Family(
        name="abs_four_bit_skewed_minimax_expected",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(4, 5), Fraction(1, 15), Fraction(1, 15), Fraction(1, 15)),
        queries=tuple(queries),
        sensors=(),
        description=(
            "Same 4-bit test region with skewed prior (4/5,1/15,1/15,1/15). "
            "Balanced orthogonal queries q_bal1,q_bal2 give a depth-2 full-"
            "identification tree; q_unbal first isolates E0 and uses depth 3 "
            "on the rare branch."
        ),
    )
    meta = {
        "timing": "pre-run queries; Moore output before boundary symbol",
        "expected_witness": (
            "Minimax-active objective picks the balanced depth-2 tree "
            "(queries_worst=2, active table=24); expected-active objective "
            "picks the unbalanced tree (queries_worst=3, queries_expected=4/3 "
            "vs 2), because both have identical per-environment leaf costs."
        ),
    }
    return fam, meta


def family_abs_two_bit_cross() -> Tuple[games.Family, dict]:
    region = abs_bits_region(2)
    envs = [
        model.make_env("E0", [[0], [0]], 2),
        model.make_env("E1", [[1], [1]], 2),
    ]
    queries = [games.Query("q_ident", (0, 1))]
    sensors = [games.Sensor("s_ident", (0, 1))]
    fam = games.Family(
        name="abs_two_bit_cross",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(1, 2), Fraction(1, 2)),
        queries=tuple(queries),
        sensors=tuple(sensors),
        description=(
            "Two crossing test-bit environments on the 6-state 2-bit region. "
            "Each singleton quotient has 2 classes (1 bit); the union has 4 "
            "classes (2 bits)."
        ),
    )
    meta = {
        "timing": "pre-run queries/sensors; Moore output before boundary symbol",
        "expected_witness": (
            "Robust library bits (24) are smaller than full-identification "
            "query (32) and sensor (27) libraries; adaptive ties persistent "
            "(2 bits with selector) but lowers active tables (11 vs 22). "
            "Identification saves per-run tables but costs compiled protocol/"
            "library bits and runtime actions."
        ),
    }
    return fam, meta


def family_abs_five_bit_sensor_greedy() -> Tuple[games.Family, dict]:
    region = abs_bits_region(5)
    envs = [model.make_env(f"E{e}", [[e], [e]], 5) for e in range(5)]
    sensors = [
        games.Sensor("sA", (2, 1, 1, 1, 0)),
        games.Sensor("sB", (2, 0, 0, 1, 0)),
        games.Sensor("sC", (0, 2, 0, 0, 1)),
        games.Sensor("sD", (0, 0, 1, 0, 2)),
        games.Sensor("sE", (0, 1, 1, 1, 2)),
        games.Sensor("sF", (0, 1, 1, 2, 1)),
    ]
    fam = games.Family(
        name="abs_five_bit_sensor_greedy",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(1, 5),) * 5,
        queries=(),
        sensors=tuple(sensors),
        description=(
            "Five test-bit environments on the 34-state 5-bit region with six "
            "3-valued sensors.  Every single sensor gives 3 signature classes; "
            "balanced split greedy chooses sA first and needs 3 sensors to "
            "fully identify, while exact masks {sB,sC} need 2."
        ),
    )
    meta = {
        "timing": "pre-run fixed sensor mask; readings available before layer 0",
        "expected_witness": (
            "Balanced greedy full identification uses 3 sensors (mask sA,sB,sC) "
            "while exact full identification uses 2 (e.g., sB,sC); greedy "
            "library returns a 2-sensor partial mask with library 229 < full "
            "identification 230; greedy active-table greedy uses 3 sensors "
            "where an exact 2-sensor mask reaches the same active-table value."
        ),
    }
    return fam, meta


def _ca_constant_family(rule: int, *, queries: bool = True) -> Tuple[games.Family, dict]:
    region = model.ca_region(
        [rule] * 3, 3, 3, [0], True, name=f"ca_rule{rule}_w3_h3_init0_final"
    )
    envs = [model.make_env(f"const{e}", [[e], [e], [e]], 4) for e in range(4)]
    qlist = (
        (
            games.Query("q_full", (0, 1, 2, 3)),
            games.Query("q_lo", (0, 1, 0, 1)),
            games.Query("q_hi", (0, 0, 1, 1)),
        )
        if queries
        else ()
    )
    sensors = [
        games.Sensor("L_bit", (0, 0, 1, 1)),
        games.Sensor("R_bit", (0, 1, 0, 1)),
    ]
    fam = games.Family(
        name=f"ca_rule{rule}_constant_unknown",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(1, 4),) * 4,
        queries=tuple(qlist),
        sensors=tuple(sensors),
        description=(
            f"CA rule {rule}, width 3, horizon 3, initial block state 0, "
            "final interior observed, four constant boundary environments "
            "(B_t={e}); uniform prior.  Per-environment realization has 0 "
            "persistent bits; robust union is the free layer-wise schedule."
        ),
    )
    return fam, {
        "timing": "pre-run queries/sensors; Moore output before boundary symbol",
        "ca_rule": rule,
    }


def family_ca_rule1_constant() -> Tuple[games.Family, dict]:
    fam, meta = _ca_constant_family(1)
    meta["expected_witness"] = (
        "Rule 1 robust takes 2 persistent bits, 40 active-table bits and "
        "library 42; full query identification ties persistent (selector 2) "
        "and lowers active tables to 11 but raises library bits to 76 and "
        "adds a query; full sensor identification lowers active tables to 11 "
        "with library 56, and partial query leaves have library 74/active 30. "
        "Every identification design has library >42, so robust wins total "
        "storage/library and query count while adaptive designs win active "
        "tables.  The belief-tagged online T2 machine is worse (persistent 2, "
        "active 62, library 64), a negative result for naive belief tracking."
    )
    return fam, meta


def family_ca_rule6_constant() -> Tuple[games.Family, dict]:
    fam, meta = _ca_constant_family(6)
    meta["expected_witness"] = (
        "Rule 6 robust takes 3 persistent bits, 100 active-table bits, "
        "library 103; full query identification lowers all three to 2, 11, "
        "76 (with selector) and sensor R partial identification gives "
        "library 53; partial query q_lo (two pair leaves) has library 61 < "
        "full identification 76 with expected persistent 3/2.  The belief-"
        "tagged online T2 machine with zero queries gets persistent 2, "
        "active 59, library 61 (strictly beating robust on all three under "
        "T2 timing).  Full-state on-the-fly still wins total storage (3 bits, "
        "no tables) with 9 cell evaluations per run."
    )
    return fam, meta


def family_ca_rule6_task_equivalent() -> Tuple[games.Family, dict]:
    region = model.ca_region([6] * 3, 3, 3, [0], True, name="ca_rule6_w3_h3")
    envs = [
        model.make_env("tag0_const0", [[0], [0], [0]], 4),
        model.make_env("tag1_const0", [[0], [0], [0]], 4),
    ]
    fam = games.Family(
        name="ca_rule6_task_equivalent_tags",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(1, 2), Fraction(1, 2)),
        queries=(games.Query("q_tag", (0, 1)),),
        sensors=(games.Sensor("s_tag", (0, 1)),),
        description=(
            "Two distinct environment tags inducing the same constant-0 "
            "layer-wise schedule on a rule-6 CA block.  Identification is "
            "possible but there is zero contextual realization saving."
        ),
    )
    meta = {
        "timing": "pre-run queries/sensors; Moore output before boundary symbol",
        "expected_witness": (
            "Robust and clairvoyant costs tie exactly (persistent 0, active "
            "11, library 11); every splitting query adds selector persistent "
            "1 bit, protocol bits and a query (library 20 after deduplicating "
            "identical leaf tables), and the sensor adds library 15; robust "
            "strictly dominates all nondegenerate pre-run identification "
            "designs except tying active tables.  The online T2 belief "
            "machine has identical schedules so it cannot separate tags and "
            "ties robust exactly (persistent 0, active 11, library 11)."
        ),
    }
    return fam, meta


def family_ca_rule6_observational_indistinguishability() -> Tuple[games.Family, dict]:
    region = model.ca_region([6] * 3, 3, 3, [0], True, name="ca_rule6_w3_h3")
    envs = [
        model.make_env("const0", [[0], [0], [0]], 4),
        model.make_env("const1", [[1], [1], [1]], 4),
    ]
    fam = games.Family(
        name="ca_rule6_uninformative_observations",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(1, 2), Fraction(1, 2)),
        queries=(games.Query("q_flat", (0, 0)),),
        sensors=(
            games.Sensor("s_flat_a", (0, 0)),
            games.Sensor("s_flat_b", (0, 0)),
        ),
        description=(
            "Environments const0 and const1 have clairvoyant persistent cost "
            "0 but different union schedule; every declared query and sensor "
            "has identical outcome on both environments."
        ),
    )
    meta = {
        "timing": (
            "T1 pre-run queries/sensors before layer 0 vs T2 online boundary-"
            "symbol observation at transition time; Moore output before "
            "current boundary symbol"
        ),
        "expected_witness": (
            "Clairvoyant T0 costs are 0 persistent/11 active per environment; "
            "robust union is 3 persistent/78 active/library 81.  Under T1 "
            "pre-run timing no query splits the pair and no sensor mask "
            "separates it: the only query policy is the robust leaf and every "
            "nonempty sensor mask has the same leaf with library 83 plus "
            "sensor count >0, so robust dominates all nondegenerate T1 "
            "designs.  Under T2 online observation the boundary symbol itself "
            "reveals the environment; the belief-adaptive machine gets "
            "persistent 1, active 26, library 27 with zero queries, beating "
            "robust but not clairvoyant.  Observational indistinguishability "
            "is thus timing/channel dependent."
        ),
    }
    return fam, meta


def family_ca_ring_sensor_partial() -> Tuple[games.Family, dict]:
    rule = 1
    N, w, h = 5, 2, 2
    qs = list(range(1 << (N - w)))  # 8 exterior initial states (m=3 cells)
    region = model.ca_region(
        [rule] * w, w, h, [0], True, name=f"ca_ring_r{rule}_N{N}_w{w}_h{h}"
    )
    envs = []
    ring_interface = {}
    for q in qs:
        renv = ca_core.ring_environment([rule] * N, list(range(w)), h, init_q_states={q})
        B = tuple(tuple(sorted(bt)) for bt in renv["B"])
        envs.append(model.make_env(f"q{q}", B, 4, env_state_bits=renv["env_state_bits"]))
        ring_interface[f"q{q}"] = int(renv["interface_table_bits"])
    ext_positions = list(range(w, N))
    sensors = [
        games.Sensor(
            f"cell{pos}_t0", tuple((q >> idx) & 1 for q in qs)
        )
        for idx, pos in enumerate(ext_positions)
    ]
    fam = games.Family(
        name="ca_ring_rule1_N5_w2_h2_sensor",
        region=region,
        envs=tuple(envs),
        prior=(Fraction(1, len(qs)),) * len(qs),
        queries=(),
        sensors=tuple(sensors),
        description=(
            "Ring N=5, block width 2, horizon 2, rule 1, fixed block initial "
            "state 0, final interior observed.  Environments are the 8 "
            "exterior initial states q in 0..7 with Round-4 robust boundary "
            "schedule B^q from ring reachability; sensors are the 3 exterior "
            "cells at time 0.  Policy leaf interface uses the declared "
            "schedule encoding; Round-4 full ring interface table bits are "
            "reported separately as metadata."
        ),
    )
    meta = {
        "timing": "fixed sensor mask before layer 0; readings at time 0",
        "ring_interface_table_bits_per_env": ring_interface,
        "expected_witness": (
            "Robust library is 60 (persistent 2, active 58); a single sensor "
            "(cell2 or cell4) gives library 56 and active 30 while raising "
            "persistent to 3 (selector + pair leaf); full 3-sensor "
            "identification costs library 122 (shared identical leaf tables); "
            "clairvoyant expected active "
            "is 53/4 bits with 0 persistent.  Exact enumeration finds a "
            "partial sensor strictly better on library than both robust and "
            "full identification."
        ),
    }
    return fam, meta


BUILDERS = [
    ("abs_four_bit_uniform", family_abs_four_bit),
    ("abs_four_bit_skewed_minimax_expected", family_abs_four_bit_minimax_expected),
    ("abs_two_bit_cross", family_abs_two_bit_cross),
    ("abs_five_bit_sensor_greedy", family_abs_five_bit_sensor_greedy),
    ("ca_rule1_constant_unknown", family_ca_rule1_constant),
    ("ca_rule6_constant_unknown", family_ca_rule6_constant),
    ("ca_rule6_task_equivalent_tags", family_ca_rule6_task_equivalent),
    ("ca_rule6_uninformative_observations", family_ca_rule6_observational_indistinguishability),
    ("ca_ring_rule1_N5_w2_h2_sensor", family_ca_ring_sensor_partial),
]
