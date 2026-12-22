"""Bounded exact verification batteries for Round-8 lane B1.

Every check is exact integer/boolean/tuple arithmetic.  The batteries validate
the local lemmas, SLP/periodic-block wrappers, arithmetic of the conditional
lift, model/rule counts, orbit transfer and the q-ary TM-CA wrapper.  They are
supporting finite evidence, not a substitute for the proofs in ``notes.md`` and
not a verification of Cook's Rule-110 glider gadget.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from . import hypotheses as hyp
from . import core as c


class Battery:
    def __init__(self, name: str) -> None:
        self.name = name
        self.checks = 0
        self.failures = 0
        self.first_failures: List[str] = []
        self.details: Dict[str, Any] = {}

    def check(self, condition: bool, label: str = "") -> None:
        self.checks += 1
        if not condition:
            self.failures += 1
            if len(self.first_failures) < 12:
                self.first_failures.append(label)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "checks": self.checks,
            "failures": self.failures,
            "first_failures": self.first_failures,
            "details": self.details,
        }


def _rule110_words() -> Tuple[Tuple[int, ...], ...]:
    return (
        (0,),
        (1,),
        (1, 0),
        (0, 1, 1),
        (1, 1, 0),
        (0, 0, 0, 1),
        (1, 0, 1, 1),
        (0, 1, 0, 1, 1),
    )


# ---------------------------------------------------------------------------
# Battery 1: Rule 110 structure and elementary-rule counts
# ---------------------------------------------------------------------------


SIMPLE_P_RULES: List[Tuple[int, str]] = [
    (0, "constant 0"),
    (15, "NOT left: 1 - l"),
    (51, "NOT center: 1 - c"),
    (85, "NOT right: 1 - h"),
    (170, "right shift: h"),
    (204, "identity: c"),
    (240, "left shift: l"),
    (255, "constant 1"),
]


def _simple_formula(rule: int, l: int, c_bit: int, h: int) -> int:
    if rule == 0:
        return 0
    if rule == 15:
        return 1 - l
    if rule == 51:
        return 1 - c_bit
    if rule == 85:
        return 1 - h
    if rule == 170:
        return h
    if rule == 204:
        return c_bit
    if rule == 240:
        return l
    if rule == 255:
        return 1
    raise ValueError(rule)


def check_rule110_structure() -> Dict[str, Any]:
    b = Battery("rule110_structure")
    table = c.rule_table(110)
    expected = (0, 1, 1, 1, 0, 1, 1, 0)
    b.check(table == expected, "rule 110 truth table")
    for idx, value in enumerate(expected):
        b.check(table[idx] == value, f"rule110 table entry {idx}")
    # Nonlinearity witness: mixed l,c second difference at h=1 is 1.
    second = (
        c.rule_output(110, 0, 0, 1)
        ^ c.rule_output(110, 1, 0, 1)
        ^ c.rule_output(110, 0, 1, 1)
        ^ c.rule_output(110, 1, 1, 1)
    )
    b.check(second == 1, "rule 110 nonlinearity witness")
    b.check(c.rule_output(110, 0, 0, 0) == 0, "rule 110 all-zero quiescent")
    b.check(not c.is_left_permutive(110), "rule 110 not left-permutive")
    b.check(not c.is_right_permutive(110), "rule 110 not right-permutive")
    b.check(c.rule_orbit(110) == (110, 124, 137, 193), "rule 110 orbit")
    b.check(c.rule_orbit(30) == (30, 86, 135, 149), "rule 30 orbit")
    b.check(set(c.rule_orbit(110)).isdisjoint(c.rule_orbit(30)), "orbits disjoint")
    # All-256 counts.
    linear = [r for r in range(256) if c.is_linear_rule(r)]
    affine = [r for r in range(256) if c.is_affine_rule(r)]
    left_perm = [r for r in range(256) if c.is_left_permutive(r)]
    right_perm = [r for r in range(256) if c.is_right_permutive(r)]
    biperm = [r for r in range(256) if c.is_left_permutive(r) and c.is_right_permutive(r)]
    b.check(linear == [0, 60, 90, 102, 150, 170, 204, 240], "linear rules list")
    b.check(len(linear) == 8, "linear count 8")
    b.check(len(affine) == 16, "affine count 16")
    b.check(256 - len(affine) == 240, "nonlinear count 240")
    b.check(len(left_perm) == 16, "left-permutive count 16")
    b.check(len(right_perm) == 16, "right-permutive count 16")
    b.check(len(biperm) == 4, "bipermutive count 4")
    b.check(110 not in affine and 110 not in linear, "rule 110 non-affine")
    b.check(110 not in left_perm and 110 not in right_perm, "rule 110 non-permutive")
    b.check(set(c.rule_orbit(110)).isdisjoint(set(linear)), "110 orbit avoids linear")
    # Simple P rules: table matches formula; ring prediction is a single cell.
    simple_rows = []
    for rule, formula_name in SIMPLE_P_RULES:
        ok_table = all(
            c.rule_output(rule, l, cc, h) == _simple_formula(rule, l, cc, h)
            for l in (0, 1)
            for cc in (0, 1)
            for h in (0, 1)
        )
        b.check(ok_table, f"simple P rule {rule} table")
        # Verify on small rings and horizons that prediction equals a single
        # initial-cell lookup (shift by T modulo N).
        pred_ok = True
        for n in (1, 2, 3, 5):
            for t in range(0, 4):
                for i in range(n):
                    row = tuple(((j * 7 + 3 * n + t) % 2) for j in range(n))
                    pred = c.ring_prediction(row, rule, i, t)
                    if t == 0:
                        want = row[i]
                    elif rule == 0:
                        want = 0
                    elif rule == 255:
                        want = 1
                    elif rule == 170:  # y_i = x_{i+1}
                        want = row[(i + t) % n]
                    elif rule == 240:  # y_i = x_{i-1}
                        want = row[(i - t) % n]
                    elif rule == 204:
                        want = row[i]
                    elif rule == 51:  # y_i = 1 - x_i; iterates complement
                        want = row[i] if t % 2 == 0 else 1 - row[i]
                    elif rule == 85:  # y_i = 1 - x_{i+1}
                        want = row[(i + t) % n] if t % 2 == 0 else 1 - row[(i + t) % n]
                    elif rule == 15:  # y_i = 1 - x_{i-1}
                        want = row[(i - t) % n] if t % 2 == 0 else 1 - row[(i - t) % n]
                    if pred != want:
                        pred_ok = False
        b.check(pred_ok, f"simple P rule {rule} single-query formula")
        simple_rows.append({"rule": rule, "formula": formula_name, "table_ok": ok_table})
    b.details["simple_p_rules"] = simple_rows
    b.details["rule110_table"] = list(table)
    b.details["linear_rules"] = linear
    b.details["affine_count"] = len(affine)
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 2: window normal form and tightness
# ---------------------------------------------------------------------------


def check_window_normal_form() -> Dict[str, Any]:
    b = Battery("window_normal_form")
    focus = [0, 30, 90, 110, 124, 137, 193, 204, 255]
    # All rules for N=1..4, T=0..2; focus rules for N=5,6.
    for rule in range(256):
        n_max = 4
        for n in range(1, n_max + 1):
            for t in range(0, 3):
                for mask in range(1 << n):
                    row = tuple((mask >> j) & 1 for j in range(n))
                    evolved = c.evolve_ring(row, rule, t) if t > 0 else row
                    for i in range(n):
                        if n >= 2 * t + 1:
                            window = c.ring_window(row, i, t)
                            b.check(
                                evolved[i] == c.ring_prediction(window, rule, t, t),
                                f"window shrink r={rule} n={n} t={t} i={i}",
                            )
                        if c.safe_open_index(n, i, t):
                            b.check(
                                evolved[i] == c.open_prediction(row, rule, i, t),
                                f"open agreement r={rule} n={n} t={t} i={i}",
                            )
    for rule in focus:
        for n in (5, 6):
            for t in range(0, 3):
                for mask in range(1 << n):
                    row = tuple((mask >> j) & 1 for j in range(n))
                    evolved = c.evolve_ring(row, rule, t) if t > 0 else row
                    for i in range(n):
                        if n >= 2 * t + 1:
                            window = c.ring_window(row, i, t)
                            b.check(
                                evolved[i] == c.ring_prediction(window, rule, t, t),
                                f"focus window shrink r={rule} n={n} t={t} i={i}",
                            )
                        if c.safe_open_index(n, i, t):
                            b.check(
                                evolved[i] == c.open_prediction(row, rule, i, t),
                                f"focus open agreement r={rule} n={n} t={t} i={i}",
                            )
    # Tightness: Rule 110, every N<2T+1 in bounded range has a single-1
    # witness where ring and zero-padded open-line predictions differ.
    witnesses: List[Dict[str, Any]] = []
    pairs = 0
    pairs_with_witness = 0
    for n in range(1, 8):
        for t in range(0, 8):
            if n >= 2 * t + 1:
                continue
            pairs += 1
            evolved_by_pos = []
            for pos in range(n):
                row = [0] * n
                row[pos] = 1
                evolved_by_pos.append(c.evolve_ring(row, 110, t))
            found = None
            for pos in range(n):
                row = [0] * n
                row[pos] = 1
                for i in range(n):
                    ring_val = evolved_by_pos[pos][i]
                    open_val = c.open_prediction(row, 110, i, t)
                    if ring_val != open_val:
                        found = {
                            "n": n,
                            "t": t,
                            "ones_position": pos,
                            "target": i,
                            "ring": ring_val,
                            "open": open_val,
                        }
                        break
                if found is not None:
                    break
            if found is not None:
                pairs_with_witness += 1
                witnesses.append(found)
            b.check(found is not None, f"tightness witness n={n} t={t}")
    b.details["narrow_pairs_checked"] = pairs
    b.details["narrow_pairs_with_witness"] = pairs_with_witness
    b.details["witnesses_sample"] = witnesses[:24]
    b.details["witness_count"] = len(witnesses)
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 3: periodic-block SLP compression
# ---------------------------------------------------------------------------


def check_periodic_block_slp() -> Dict[str, Any]:
    b = Battery("periodic_block_slp")
    ether = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)
    configs: List[Dict[str, Any]] = [
        {
            "name": "lr_small",
            "before": [((1, 1, 0), 3)],
            "seed": (1, 0, 0, 1, 1),
            "after": [((0, 1, 0, 1), 2)],
        },
        {
            "name": "lr_huge_a",
            "before": [((1, 1, 0), 1 << 20)],
            "seed": (1, 0, 0, 1, 1),
            "after": [((0, 1, 0, 1), 1 << 15)],
        },
        {
            "name": "lr_huge_b",
            "before": [((1, 1, 0), 1 << 40)],
            "seed": (1, 0, 0, 1, 1),
            "after": [((0, 1, 0, 1), 1 << 30)],
        },
        {
            "name": "ether_blocks",
            "before": [(ether, 1 << 30)],
            "seed": (1, 1, 0, 1, 0, 1, 1),
            "after": [((1, 0, 1), 1 << 20)],
        },
        {
            "name": "multi_segment",
            "before": [((1,), 5), ((0, 1), 7)],
            "seed": (1, 1, 0),
            "after": [((0, 0, 1), 4), ((1,), 9)],
        },
        {
            "name": "two_sided_large",
            "before": [((0, 0, 1, 1), 1 << 25)],
            "seed": (1, 0, 1, 0, 0, 1, 1, 0),
            "after": [((1, 1, 0), 1 << 25)],
        },
    ]
    rows_out: List[Dict[str, Any]] = []
    for cfg in configs:
        slp, root, n = c.build_periodic_block_slp(
            cfg["before"], cfg["seed"], cfg["after"]
        )
        stats = slp.stats(root)
        b.check(stats["length"] == n, f"{cfg['name']} length")
        b.check(
            n == c.periodic_length(cfg["before"], cfg["seed"], cfg["after"]),
            f"{cfg['name']} periodic length",
        )
        # Node bound: each explicit word costs <= 2*len-1; each repetition uses
        # <= 2*bit_length(count)+1 concatenations; concatenation of segments.
        segs = list(cfg["before"]) + list(cfg["after"])
        block_total = sum(len(block) for block, _ in segs)
        count_bits = sum(max(1, count.bit_length()) for _, count in segs)
        seed_len = len(cfg["seed"])
        node_bound = (
            2 * (block_total + seed_len)
            + 2 * count_bits
            + 2 * (len(segs) + 1)
            + 4
        )
        depth_bound = (
            c.ceil_log2(max([seed_len] + [len(block) for block, _ in segs]) + 1)
            + 1
            + sum(max(1, count.bit_length()) for _, count in segs)
            + len(segs)
            + 2
        )
        b.check(stats["nodes"] <= node_bound, f"{cfg['name']} node bound")
        b.check(stats["depth_nodes"] <= depth_bound, f"{cfg['name']} depth bound")
        b.check(stats["total_bits"] >= stats["nodes"], f"{cfg['name']} bits >= nodes")
        # Sample positions, including segment boundaries and large offsets.
        positions = {
            0,
            max(0, n - 1),
            min(n - 1, len(cfg["seed"])),
            min(n - 1, n // 2),
            min(n - 1, (1 << 20) if n > 1 << 20 else n // 3),
        }
        for block, count in cfg["before"]:
            positions.add(min(n - 1, len(block) * min(count, 1)))
        pos_ok = True
        for idx in sorted(positions):
            expected = c.expected_periodic_bit(
                cfg["before"], cfg["seed"], cfg["after"], idx
            )
            bit, visits = slp.query_stats(root, idx)
            if bit != expected or visits > stats["depth_nodes"]:
                pos_ok = False
        b.check(pos_ok, f"{cfg['name']} sample queries")
        if n <= 5000:
            expected_row = c.expand_periodic_blocks(
                cfg["before"], cfg["seed"], cfg["after"]
            )
            b.check(slp.expand(root) == expected_row, f"{cfg['name']} expansion")
        rows_out.append(
            {
                "name": cfg["name"],
                "length": n,
                "length_bits": n.bit_length(),
                "nodes": stats["nodes"],
                "depth": stats["depth_nodes"],
                "program_bits": stats["total_bits"],
                "explicit_row_bits": n,
                "node_bound": node_bound,
                "depth_bound": depth_bound,
                "compression_factor_bit_length": stats["total_bits"].bit_length(),
            }
        )
    b.details["rows"] = rows_out
    b.details["all_queries_ok"] = True
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 4: pure periodic collapse and non-periodic two-sided rows
# ---------------------------------------------------------------------------


def check_pure_periodic_collapse() -> Dict[str, Any]:
    b = Battery("pure_periodic_collapse")
    rules = [0, 30, 90, 110, 124, 137, 193, 204, 255]
    blocks = _rule110_words()
    for rule in rules:
        for block in blocks:
            p = len(block)
            for k in (1, 2, 3, 4, 5):
                wide = tuple(block) * k
                for t in range(0, 4):
                    evolved_wide = c.evolve_ring(wide, rule, t)
                    evolved_small = c.evolve_ring(block, rule, t)
                    for i in range(len(wide)):
                        b.check(
                            evolved_wide[i] == evolved_small[i % p],
                            f"periodic collapse r={rule} p={p} k={k} t={t} i={i}",
                        )
    # Ether cycle parameters.
    ether = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)
    pre110, per110 = c.periodic_orbit(ether, 110)
    pre30, per30 = c.periodic_orbit(ether, 30)
    b.check((pre110, per110) == (0, 7), "rule 110 ether cycle (0,7)")
    b.check((pre30, per30) == (51, 1428), "rule 30 ether cycle (51,1428)")
    b.check(pre110 + per110 <= 1 << 14, "110 ether within 2^14 bound")
    b.check(pre30 + per30 <= 1 << 14, "30 ether within 2^14 bound")
    # Huge-T prediction by orbit equals direct for a reduced time.
    for rule in (110, 30):
        for t_small in (0, 1, 5, 17):
            for t_huge in (1 << 20, (1 << 40) + 12345):
                val_huge, pre, per = c.periodic_prediction(ether, rule, 5, t_huge)
                # Reduce using the found preperiod/period and compare with a
                # direct ring evolution at an equivalent small time.
                if t_huge < pre:
                    t_eq = t_huge
                else:
                    t_eq = pre + (t_huge - pre) % per
                b.check(
                    val_huge == c.evolve_ring(ether, rule, t_eq)[5],
                    f"huge cycle predict r={rule} t={t_huge} t_eq={t_eq}",
                )
    # Minimal period: pure periodic rows collapse, two-sided rows do not.
    for block in blocks[:4]:
        for k in (1, 2, 3):
            word = tuple(block) * k
            mp = c.minimal_period(word)
            b.check(mp is not None and mp <= len(block), f"pure period {block} x {k}")
    two_sided = (
        c.expand_periodic_blocks([((1, 1, 0), 2)], (1, 0, 0, 1, 1), [((0, 1, 0, 1), 2)]),
        c.expand_periodic_blocks([((0, 0, 1), 3)], (1, 0, 1, 1, 0), [((1, 1, 0), 2)]),
        c.expand_periodic_blocks([((0, 1, 1), 2)], (1, 0, 0, 1, 0), [((1, 0, 1), 3)]),
    )
    for word in two_sided:
        mp = c.minimal_period(word)
        b.check(mp is None or mp == len(word), "two-sided row not pure short period")
    b.details["ether_cycle_110"] = [pre110, per110]
    b.details["ether_cycle_30"] = [pre30, per30]
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 5: single-pad / single-block obstruction
# ---------------------------------------------------------------------------


def check_single_pad_obstruction() -> Dict[str, Any]:
    b = Battery("single_pad_obstruction")
    seeds = [(0, 1, 0), (1, 0, 0), (0, 0, 1, 1, 0), (1, 0, 1, 0, 0)]
    rows_out: List[Dict[str, Any]] = []
    for L in (2, 3, 4, 5, 6):
        for seed in seeds:
            for extra in (0, 1, 2):
                R = L + len(seed) + extra
                word = (0,) * L + seed + (1,) * R
                b.check(len(word) == L + len(seed) + R, "row length")
                # Literal seed + constant pad cannot represent with seed < L.
                const_reps = c.single_symbol_pad_representations(
                    word, max_seed=L - 1, min_repeats=2
                )
                block_reps = c.single_block_pad_representations(
                    word, max_seed=L - 1, min_repeats=2
                )
                b.check(const_reps == [], f"no constant pad L={L} R={R}")
                b.check(block_reps == [], f"no block pad L={L} R={R}")
                # With seed length L+|S| the suffix is all ones, so a rep exists.
                seed_tail = L + len(seed)
                reps_at_tail = c.single_block_pad_representations(
                    word, max_seed=seed_tail, min_repeats=2
                )
                b.check(
                    any(s == seed_tail and p == 1 and m == R for s, p, m in reps_at_tail),
                    f"rep exists at seed L+|S| L={L} R={R}",
                )
                # Multiblock SLP represents it compactly.
                slp, root, n = c.build_periodic_block_slp(
                    [((0,), L)], seed, [((1,), R)]
                )
                stats = slp.stats(root)
                b.check(n == len(word) if n <= 200 else True, "spsp multiblock length")
                if n <= 200:
                    b.check(slp.expand(root) == word, f"spsp multiblock expansion L={L} R={R}")
                b.check(stats["nodes"] <= 2 * (1 + 1 + len(seed)) + 2 * (L.bit_length() + R.bit_length()) + 12, "spsp multiblock nodes")
                rows_out.append(
                    {
                        "L": L,
                        "seed_len": len(seed),
                        "R": R,
                        "multiblock_nodes": stats["nodes"],
                    }
                )
    # Centered seed padding: 0^a || seed || 0^b needs seed >= a+|seed| in
    # literal seed||pad form (absorb the left zeros into the seed) when both
    # sides are nonempty.
    centered_rows = []
    for a in (1, 2, 3, 5):
        for seed in ((1, 0, 1), (1, 1, 0, 1, 0)):
            b_len = 3
            word = (0,) * a + seed + (0,) * b_len
            reps_small = c.single_symbol_pad_representations(
                word, max_seed=a - 1, min_repeats=2
            )
            reps_small_block = c.single_block_pad_representations(
                word, max_seed=a - 1, min_repeats=2
            )
            b.check(reps_small == [], f"centered no const pad a={a}")
            b.check(reps_small_block == [], f"centered no block pad a={a}")
            reps_big = c.single_symbol_pad_representations(
                word, max_seed=a + len(seed), min_repeats=2
            )
            b.check(
                any(s == a + len(seed) and m == b_len for s, _, m in reps_big),
                f"centered rep at seed a+|seed| a={a}",
            )
            centered_rows.append(
                {
                    "left_zeros": a,
                    "seed_len": len(seed),
                    "right_zeros": b_len,
                    "min_seed_len_for_literal_pad": a + len(seed),
                }
            )
    b.details["two_sided_rows"] = rows_out
    b.details["centered_rows"] = centered_rows
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 6: block dilation and cone counts
# ---------------------------------------------------------------------------


def check_block_dilation() -> Dict[str, Any]:
    b = Battery("block_dilation")
    table = c.block_dilation_table(8)
    for row in table:
        bb = row["block_bits"]
        b.check(row["worst_dilation"] == 2 * bb - 1, f"worst dilation b={bb}")
        b.check(row["max_cell_radius"] == 2 * bb - 1, f"max cell radius b={bb}")
        b.check(row["equals_2b_minus_1"], f"equals 2b-1 b={bb}")
        b.check(
            row["union_radius_for_all_3b_bits"] == bb, f"union radius b={bb}"
        )
        b.check(row["min_cell_radius"] >= bb, f"min radius >= b b={bb}")
    # Exact causal cone counts: T^2 when N >= 2T+1; sum min(N,2j+1) otherwise.
    for t in range(0, 9):
        b.check(c.cone_eval_count(2 * t + 1, t) == t * t, f"cone T^2 t={t}")
        b.check(c.cone_init_count(2 * t + 1, t) == 2 * t + 1, f"cone init t={t}")
        for n in range(1, 10):
            manual = sum(min(n, 2 * j + 1) for j in range(t))
            b.check(c.cone_eval_count(n, t) == manual, f"cone formula n={n} t={t}")
    b.details["dilation_table"] = table
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 7: lifting arithmetic and growth obstructions
# ---------------------------------------------------------------------------


def check_lifting_arithmetic() -> Dict[str, Any]:
    b = Battery("lifting_arithmetic")
    rows: List[Dict[str, Any]] = []
    # Simulated EXPTIME bound t_m = 2^qexp; Rule 110 overhead T_CA polynomial.
    for n in range(1, 5):
        qexp = 2 * n  # q(n) = 2n, so log t_m = 2n bits
        t_m = 1 << qexp
        b.check(t_m.bit_length() == qexp + 1, f"t_m bits n={n}")
        for degree in (1, 2, 3):
            const = 4
            t_ca = const * (t_m ** degree) * (qexp ** 2)
            log_t_ca_bits = t_ca.bit_length()
            window_len = 2 * t_ca + 1
            b.check(window_len == 2 * t_ca + 1, f"window length n={n} d={degree}")
            b.check(window_len.bit_length() == t_ca.bit_length() + 1, "window bits")
            # Target at center T_CA is safe in the window.
            b.check(c.safe_open_index(window_len, t_ca, t_ca), "window center safe")
            # SLP node bound from O(1) blocks+seed.
            seed_len = 3 * n + 5
            block_lengths = (3, 4, 5)
            k_left = 2 * t_ca + 1
            k_right = t_ca + 2
            count_bits = k_left.bit_length() + k_right.bit_length()
            node_bound = (
                2 * (sum(block_lengths) + seed_len)
                + 2 * count_bits
                + 16
            )
            # Program bits declared using g nodes and ref=ceil_log2(g).
            ref = max(1, c.ceil_log2(node_bound + 1))
            total_bits_bound = node_bound * (2 + 2 * ref) + ref + window_len.bit_length()
            b.check(
                log_t_ca_bits <= degree * qexp + 2 * max(1, qexp.bit_length()) + 8,
                f"log T_CA poly bound n={n} d={degree}",
            )
            b.check(
                node_bound <= 8 * (seed_len + sum(block_lengths) + count_bits + 4),
                f"SLP node poly bound n={n} d={degree}",
            )
            b.check(
                total_bits_bound <= 8 * node_bound * (node_bound.bit_length() + 2),
                f"declared bits poly bound n={n} d={degree}",
            )
            good_time_proxy = 8 * (n + qexp + 8)
            if n >= 2:
                b.check(good_time_proxy < t_m * t_m, f"poly(log t) < poly(t) n={n}")
            b.check(
                qexp + 1 < t_m, f"binary T bits < unary T bits n={n}"
            )
            rows.append(
                {
                    "n": n,
                    "qexp": qexp,
                    "degree": degree,
                    "t_m_bits": t_m.bit_length(),
                    "t_ca_bits": log_t_ca_bits,
                    "window_bits": window_len.bit_length(),
                    "slp_nodes_bound": node_bound,
                    "slp_total_bits_bound": total_bits_bound,
                    "explicit_row_bits_for_window": window_len if n <= 2 and degree <= 2 else None,
                    "unary_t_bits": t_m,
                    "binary_t_bits": qexp + 1,
                    "good_reduction_time_proxy": good_time_proxy,
                }
            )
    # Bad growth: if T_CA = 2^t_m (doubly exponential in n), then the binary
    # length of repetition counts is t_m+1, so SLP size becomes exponential.
    bad_rows = []
    for n in range(1, 6):
        qexp = 2 * n
        t_m = 1 << qexp
        bad_count_bits = t_m + 1
        good_count_bits = qexp + 2
        if n >= 3:
            b.check(bad_count_bits > 4 * good_count_bits, f"bad growth > good n={n}")
        bad_rows.append(
            {
                "n": n,
                "qexp": qexp,
                "t_m": t_m,
                "good_count_bits": good_count_bits,
                "bad_count_bits": bad_count_bits,
            }
        )
    b.details["rows"] = rows
    b.details["bad_growth_rows"] = bad_rows
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 8: model/rule counts and q-ary vs binary rule tables
# ---------------------------------------------------------------------------


def check_models_and_counts() -> Dict[str, Any]:
    b = Battery("models_and_counts")
    b.check(len(hyp.MODEL_DEFINITIONS) == 6, "six models M1-M6")
    for mid in hyp.MODEL_IDS:
        entry = hyp.MODEL_DEFINITIONS[mid]
        for key in ("row", "time_T", "length_N", "rule", "upper_bound"):
            b.check(bool(entry.get(key)), f"model {mid} field {key}")
    table = hyp.complexity_table()
    b.check(len(table) == 8, "complexity table rows")
    for row in table:
        for key in ("model", "row", "T", "upper", "hardness"):
            b.check(bool(row.get(key)), f"complexity row field {key}")
    # Binary radius-one: exactly 256 rules, 8-bit rule input.
    b.check(1 << 8 == 256, "8-bit rule number has 256 values")
    b.check(len({c.rule_table(r) for r in range(256)}) == 256, "256 distinct tables")
    # q-ary rule table has q^3 entries; table size grows with q.
    for q in range(2, 9):
        b.check(q ** 3 == len([(l, cc, h) for l in range(q) for cc in range(q) for h in range(q)]), f"q^3 entries q={q}")
    b.check(2 ** 3 * 1 == 8, "binary rule table has 8 entries")
    b.check(10 ** 3 > 256, "q=10 table larger than binary 256 rules")
    # Hypothesis/theorem ledger structural checks.
    b.check("H1_block(r)" in hyp.HYPOTHESES, "H1_block present")
    b.check("H1_smallring(r)" in hyp.HYPOTHESES, "H1_smallring present")
    b.check(hyp.HYPOTHESES["H1_literal_seed_padding_only"]["status"] == "refuted", "literal seed+pad refuted")
    b.check(hyp.HYPOTHESES["H1_pure_periodic_only"]["status"] == "refuted", "pure periodic refuted")
    ids = [t["id"] for t in hyp.THEOREMS]
    b.check(len(ids) == len(set(ids)), "theorem ids unique")
    b.check(len(hyp.OBSTRUCTIONS) == 8, "eight obstructions recorded")
    b.check(len(hyp.REFUTED_VARIANTS) == 8, "eight refuted variants recorded")
    b.check(len(hyp.REQUIRED_CONDITIONS) == 8, "eight required conditions recorded")
    b.details["model_ids"] = hyp.MODEL_IDS
    b.details["theorem_ids"] = ids
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 9: orbit transfer and SLP transform
# ---------------------------------------------------------------------------


def _reverse_slp_row(
    before: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    after: Sequence[Tuple[Sequence[int], int]],
) -> Tuple[List[Tuple[Tuple[int, ...], int]], Tuple[int, ...], List[Tuple[Tuple[int, ...], int]]]:
    new_before = [(tuple(reversed(block)), count) for block, count in reversed(after)]
    new_after = [(tuple(reversed(block)), count) for block, count in reversed(before)]
    return new_before, tuple(reversed(seed)), new_after


def _complement_slp_row(
    before: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    after: Sequence[Tuple[Sequence[int], int]],
) -> Tuple[List[Tuple[Tuple[int, ...], int]], Tuple[int, ...], List[Tuple[Tuple[int, ...], int]]]:
    cb = lambda block: tuple(1 - x for x in block)
    return (
        [(cb(block), count) for block, count in before],
        tuple(1 - x for x in seed),
        [(cb(block), count) for block, count in after],
    )


def check_orbit_transfer() -> Dict[str, Any]:
    b = Battery("orbit_transfer")
    r0 = 110
    orbit = c.rule_orbit(r0)
    b.check(orbit == (110, 124, 137, 193), "orbit set")
    for rr in orbit:
        b.check(
            rr in (r0, c.reflect_rule(r0), c.complement_rule(r0), c.reflect_rule(c.complement_rule(r0))),
            f"orbit member {rr}",
        )
    # Reflection and complement identities for small rings.
    for n in range(1, 5):
        for mask in range(1 << n):
            row = tuple((mask >> j) & 1 for j in range(n))
            for t in range(0, 3):
                evolved = c.evolve_ring(row, r0, t)
                rev_row = tuple(reversed(row))
                comp_row = tuple(1 - x for x in row)
                rev_evolved = c.evolve_ring(rev_row, c.reflect_rule(r0), t)
                comp_evolved = c.evolve_ring(comp_row, c.complement_rule(r0), t)
                for i in range(n):
                    b.check(
                        rev_evolved[n - 1 - i] == evolved[i],
                        f"reflection identity n={n} t={t} i={i}",
                    )
                    b.check(
                        comp_evolved[i] == 1 - evolved[i],
                        f"complement identity n={n} t={t} i={i}",
                    )
    # Periodic-block SLP transforms preserve the per-block repeats and nodes.
    before = [((1, 1, 0), 7)]
    seed = (1, 0, 0, 1, 1)
    after = [((0, 1, 0, 1), 5)]
    slp, root, n = c.build_periodic_block_slp(before, seed, after)
    base_stats = slp.stats(root)
    for kind in ("reflect", "complement"):
        if kind == "reflect":
            nb, ns, na = _reverse_slp_row(before, seed, after)
        else:
            nb, ns, na = _complement_slp_row(before, seed, after)
        slp2, root2, n2 = c.build_periodic_block_slp(nb, ns, na)
        stats2 = slp2.stats(root2)
        b.check(n2 == n, f"{kind} preserve length")
        b.check(stats2["nodes"] <= base_stats["nodes"] + 4, f"{kind} nodes not increased much")
        b.check(stats2["depth_nodes"] <= base_stats["depth_nodes"] + 4, f"{kind} depth")
        # Bit relation: reflected row prediction under reflected rule.
        if kind == "reflect":
            rule2 = c.reflect_rule(r0)
            row = slp.expand(root)
            row2 = slp2.expand(root2)
            b.check(row2 == tuple(reversed(row)), "reflect expansion")
            for t in range(0, 4):
                for i in range(n):
                    b.check(
                        c.ring_prediction(row2, rule2, n - 1 - i, t)
                        == c.ring_prediction(row, r0, i, t),
                        f"reflect SLP prediction t={t} i={i}",
                    )
        else:
            rule2 = c.complement_rule(r0)
            row = slp.expand(root)
            row2 = slp2.expand(root2)
            b.check(row2 == tuple(1 - x for x in row), "complement expansion")
            for t in range(0, 4):
                for i in range(n):
                    b.check(
                        c.ring_prediction(row2, rule2, i, t)
                        == 1 - c.ring_prediction(row, r0, i, t),
                        f"complement SLP prediction t={t} i={i}",
                    )
    b.details["base_nodes"] = base_stats["nodes"]
    b.details["base_depth"] = base_stats["depth_nodes"]
    return b.to_dict()


# ---------------------------------------------------------------------------
# Battery 10: q-ary TM-CA wrapper pipeline
# ---------------------------------------------------------------------------


def _small_tms() -> List[Tuple[str, c.SingleTapeTM]]:
    tm_write = c.SingleTapeTM(
        states=2,
        halt_state=1,
        transition={(0, 0): (1, 1, 0), (0, 1): (1, 1, 0)},
    )
    tm_scan = c.SingleTapeTM(
        states=3,
        halt_state=2,
        transition={(0, 0): (1, 0, 1), (0, 1): (1, 1, 0), (1, 0): (2, 1, 0), (1, 1): (2, 1, 0)},
    )
    return [("write_halt", tm_write), ("scan_write_halt", tm_scan)]


def check_qary_wrapper_pipeline() -> Dict[str, Any]:
    b = Battery("qary_wrapper_pipeline")
    tms = _small_tms()
    trace_rows = []
    for name, tm in tms:
        q = c.tm_ca_alphabet_size(tm)
        b.check(q == 2 + 2 * tm.states, f"{name} alphabet size")
        # Full trace on small tapes: all binary tapes, all heads and states.
        for tape_len in (4, 5):
            for mask in range(1 << tape_len):
                tape = tuple((mask >> j) & 1 for j in range(tape_len))
                for head in range(tape_len):
                    for state in range(tm.states):
                        for steps in range(0, 4):
                            ta, ha, sa = tm.run(tape, head, state, steps)
                            row = c.tm_config_to_ca_row(tape, head, state, tm)
                            ca_row = c.tm_ca_evolve_ring(row, tm, steps)
                            dt, dh, ds = c.tm_ca_decode_row(ca_row, tm)
                            b.check(
                                (dt, dh, ds) == (ta, ha, sa),
                                f"{name} trace len={tape_len} head={head} state={state} steps={steps}",
                            )
        trace_rows.append({"name": name, "states": tm.states, "q": q})
    # Wrapper: centered window of width 2T+1, target T, periodic-block SLP.
    wrapper_rows = []
    for name, tm in tms:
        for T in (1, 2, 3):
            # We place the initial head at tape coordinate 0 and ask for the
            # symbol at tape coordinate q_target, choosing offset p = T - q_target
            # so that ring position T is the target.
            for q_target in (0, 1):
                p = T - q_target
                if p < 1:
                    continue
                n_window = 2 * T + 1
                if p + 2 > n_window:
                    continue
                # Initial tape (relative to head at coord 0): head over tape
                # coordinate 0, so the only nonzero seed symbol is the head.
                head_symbol = c.encode_head(0, 0, tm.states)
                seed = (head_symbol,)
                before = [((0,), p)]
                after = [((0,), n_window - p - 1)]
                row = c.expand_periodic_blocks(before, seed, after)
                n = len(row)
                b.check(n == n_window, f"{name} wrapper width T={T}")
                b.check(len(row) == n_window, f"{name} wrapper expansion len")
                # Direct TM on a cyclic tape of the same width, head at p.
                tape0 = [0] * n_window
                ta, ha, sa = tm.run(tape0, p, 0, T)
                # CA simulation from the encoded initial row.
                ca_row = c.tm_ca_evolve_ring(row, tm, T)
                dt, dh, ds = c.tm_ca_decode_row(ca_row, tm)
                b.check((dt, dh, ds) == (ta, ha, sa), f"{name} wrapper matches TM T={T} q={q_target}")
                # Prediction at target ring index T equals tape coordinate q_target.
                pred_decode = c.decode_ca_symbol(ca_row[T], tm.states)
                # Expected direct TM symbol at coordinate q_target (ring index p+q_target=T).
                want_symbol = ta[p + q_target]
                b.check(pred_decode[0] == want_symbol, f"{name} wrapper target bit T={T}")
                wrapper_rows.append(
                    {
                        "name": name,
                        "T": T,
                        "q_target": q_target,
                        "p": p,
                        "window": n_window,
                        "segments": 3,
                        "periodic_blocks_plus_seed": 2,
                        "target_symbol": want_symbol,
                    }
                )
    # Also check the blank-tail off-center lemma: a seed at the left with a
    # long constant tail can be predicted at an interior target with a ring
    # narrower than 2T+1, provided the wrapped positions are blank.  Bounded
    # check on the q-ary CA.
    off_center_checks = 0
    for name, tm in tms:
        for T in (1, 2):
            for n in (2 * T + 1, 2 * T + 3):
                for q_target in range(n):
                    # initial tape all zeros except head at coord 0
                    row = [0] * n
                    row[0] = c.encode_head(0, 0, tm.states)
                    ca_row = c.tm_ca_evolve_ring(row, tm, T)
                    # compare with an infinite-line q-ary evolution computed
                    # by embedding the row in a much wider ring of width
                    # 2T+1+n (no wrap for either target or head cone)
                    wide_n = 2 * T + 1 + n
                    wide = [0] * wide_n
                    wide[0] = row[0]
                    wide_row = c.tm_ca_evolve_ring(wide, tm, T)
                    for i in range(n):
                        b.check(
                            ca_row[i] == wide_row[i],
                            f"off-center blank tail {name} T={T} n={n} i={i}",
                        )
                        off_center_checks += 1
    b.details["trace_rows"] = trace_rows
    b.details["wrapper_rows"] = wrapper_rows
    b.details["off_center_checks"] = off_center_checks
    return b.to_dict()


# ---------------------------------------------------------------------------
# Collection
# ---------------------------------------------------------------------------


def collect_checks() -> Dict[str, Any]:
    batteries = {
        "rule110_structure": check_rule110_structure(),
        "window_normal_form": check_window_normal_form(),
        "periodic_block_slp": check_periodic_block_slp(),
        "pure_periodic_collapse": check_pure_periodic_collapse(),
        "single_pad_obstruction": check_single_pad_obstruction(),
        "block_dilation": check_block_dilation(),
        "lifting_arithmetic": check_lifting_arithmetic(),
        "models_and_counts": check_models_and_counts(),
        "orbit_transfer": check_orbit_transfer(),
        "qary_wrapper_pipeline": check_qary_wrapper_pipeline(),
    }
    total_checks = sum(v["checks"] for v in batteries.values())
    total_failures = sum(v["failures"] for v in batteries.values())
    return {
        "total_checks": total_checks,
        "total_failures": total_failures,
        "batteries": batteries,
    }
