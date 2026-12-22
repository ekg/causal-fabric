"""Independent structural screening of all 256 elementary cellular automata.

Exact bounded computations:
  * algebraic normal form degree, affine/linear classes, essential variables;
  * left/right/center permutivity;
  * bijectivity on periodic rings N=3..8 vs permutivity (periodic-wrap caveat);
  * additive-ring GF(2) polynomial gcd invertibility and minimal nilpotence
    exponent (including minimal T for Rule 90 on width 8: T=4, not 8);
  * bounded ring dynamics for N=5,6 (periods, attractors, eventual zero);
  * global parity conservation on N=3..5;
  * the 88-class ECA symmetry partition under reflection and global color
    inversion, with member lists for Rules 30 and 110.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Sequence

from .core import (
    additive_rules,
    affine_constant,
    affine_rules,
    algebraic_degree,
    anf_coefficients,
    evolve_ring,
    frobenius_poly_pow_ring,
    is_affine_rule,
    is_linear_rule,
    linear_taps,
    rule_bit,
    rule_truth_table,
)


def essential_variables(rule: int) -> tuple[bool, bool, bool]:
    """Whether l, c, h respectively are essential variables of f_r."""
    t = rule_truth_table(rule)
    out = []
    for mask in (4, 2, 1):
        essential = False
        for m in range(8):
            if (m & mask) == 0 and t[m] != t[m | mask]:
                essential = True
                break
        out.append(essential)
    return tuple(out)  # type: ignore[return-value]


def left_permutive(rule: int) -> bool:
    return all(rule_bit(rule, 1, c, h) != rule_bit(rule, 0, c, h) for c in (0, 1) for h in (0, 1))


def right_permutive(rule: int) -> bool:
    return all(rule_bit(rule, l, c, 1) != rule_bit(rule, l, c, 0) for l in (0, 1) for c in (0, 1))


def center_permutive(rule: int) -> bool:
    return all(rule_bit(rule, l, 1, h) != rule_bit(rule, l, 0, h) for l in (0, 1) for h in (0, 1))


def is_bijective_on_ring(rule: int, width: int) -> bool:
    seen = set()
    for x in range(1 << width):
        y = evolve_ring(rule, x, width, 1)
        if y in seen:
            return False
        seen.add(y)
    return True


def permutivity_table(widths: Sequence[int] = (3, 4, 5, 6, 7, 8)) -> dict[str, Any]:
    by_width = {N: sorted(r for r in range(256) if is_bijective_on_ring(r, N)) for N in widths}
    all_bij = sorted(set.intersection(*(set(v) for v in by_width.values())))
    lp = sorted(r for r in range(256) if left_permutive(r))
    rp = sorted(r for r in range(256) if right_permutive(r))
    cp = sorted(r for r in range(256) if center_permutive(r))
    union = sorted(set(lp) | set(rp) | set(cp))
    nontrivial_all_bij = sorted(set(all_bij) - {15, 51, 85, 170, 204, 240})
    return {
        "widths": list(widths),
        "bijective_by_width": {str(N): v for N, v in by_width.items()},
        "counts_by_width": {str(N): len(v) for N, v in by_width.items()},
        "bijective_all_widths": all_bij,
        "bijective_all_widths_count": len(all_bij),
        "left_permutive": lp,
        "right_permutive": rp,
        "center_permutive": cp,
        "lp_rp_cp_counts": [len(lp), len(rp), len(cp)],
        "both_left_right": sorted(set(lp) & set(rp)),
        "union_lp_rp_cp": union,
        "union_count": len(union),
        "permutive_union_equals_all_bij": union == all_bij,
        "nonpermutive_bijective_all_widths": sorted(set(all_bij) - set(union)),
        "nontrivial_all_widths_bijective": nontrivial_all_bij,
        "lp_not_bijective_examples": sorted(set(lp) - set(all_bij))[:10],
        "rule30_bijective_widths": [N for N in widths if is_bijective_on_ring(30, N)],
    }


def _poly_deg(mask: int) -> int:
    return mask.bit_length() - 1 if mask else -1


def _poly_mod(a: int, b: int) -> int:
    db = _poly_deg(b)
    while _poly_deg(a) >= db:
        a ^= b << (_poly_deg(a) - db)
    return a


def _poly_gcd(a: int, b: int) -> int:
    while b:
        a, b = b, _poly_mod(a, b)
    return a


def _ring_map_matrix_masks(rule: int, width: int) -> list[int]:
    """Row masks of F (one step) for a linear rule on a ring."""
    taps = linear_taps(rule)
    rows = []
    for i in range(width):
        mask = 0
        for tap in taps:
            mask ^= 1 << ((i + tap) % width)
        rows.append(mask)
    return rows


def gf2_rank(rows: Sequence[int]) -> int:
    basis: list[int] = []
    for v in rows:
        w = v
        for b in basis:
            pb = b.bit_length() - 1
            if (w >> pb) & 1:
                w ^= b
        if w:
            basis.append(w)
            basis.sort(reverse=True)
    return len(basis)


def additive_ring_audit(widths: Sequence[int] = tuple(range(1, 17))) -> dict[str, Any]:
    rows = []
    for rule in additive_rules():
        taps = linear_taps(rule)
        for N in widths:
            # polynomial p(z) = sum tap z^(tap mod N) in GF(2)[z], gcd with z^N+1
            p_mask = 0
            for tap in taps:
                p_mask ^= 1 << (tap % N)
            gcd = _poly_gcd(p_mask, (1 << N) | 1)
            gcd_size = bin(gcd).count("1")
            rows_masks = _ring_map_matrix_masks(rule, N)
            rank = gf2_rank(rows_masks)
            # Minimal nilpotence exponent T >= 1 with p^T = 0 in GF(2)[z]/(z^N-1).
            min_nil = None
            for T in range(1, N + 1):
                if not frobenius_poly_pow_ring(rule, T, N):
                    min_nil = T
                    break
            rows.append(
                {
                    "rule": rule,
                    "N": N,
                    "p_mask": p_mask,
                    "gcd_mask": gcd,
                    "gcd_is_one": gcd == 1,
                    "gcd_degree": gcd.bit_length() - 1 if gcd else -1,
                    "matrix_rank": rank,
                    "invertible": rank == N,
                    "criterion_matches": (gcd == 1) == (rank == N),
                    "min_nilpotence_exponent": min_nil,
                }
            )
    # Summaries.
    mismatches = [r for r in rows if not r["criterion_matches"]]
    nil_examples = [
        r
        for r in rows
        if r["min_nilpotence_exponent"] is not None and r["rule"] in (60, 90, 102, 150)
    ]
    rule90_pow2 = [
        r for r in rows if r["rule"] == 90 and r["N"] in (1, 2, 4, 8, 16)
    ]
    rule150_any_nil = [r for r in rows if r["rule"] == 150 and r["min_nilpotence_exponent"] is not None]
    return {
        "rows": rows,
        "criterion_mismatches": mismatches,
        "nonzero_nilpotent_pairs": len([r for r in rows if r["min_nilpotence_exponent"] is not None]),
        "nil_examples_60_90_102_150": nil_examples,
        "rule90_power_of_two_widths": rule90_pow2,
        "rule150_nilpotent_pairs": rule150_any_nil,
    }


def ring_dynamics_audit(widths: Sequence[int] = (5, 6)) -> dict[str, Any]:
    """Bounded exact eventual-zero and cycle statistics for all 256 rules."""
    rows = []
    nilpotent_by_width: dict[str, list[int]] = {}
    for N in widths:
        nil_rules = []
        for rule in range(256):
            n_states = 1 << N
            # Detect whether every state reaches 0 (ring nilpotence).  A
            # nilpotent CA must have F(0)=0 and every orbit must enter 0.
            zero_fixed = evolve_ring(rule, 0, N, 1) == 0
            reaches_zero = zero_fixed
            max_period = 0
            for x in range(n_states):
                seen: dict[int, int] = {}
                cur = x
                while cur not in seen:
                    seen[cur] = len(seen)
                    cur = evolve_ring(rule, cur, N, 1)
                period = len(seen) - seen[cur]
                max_period = max(max_period, period)
                if reaches_zero and 0 not in seen:
                    reaches_zero = False
            if reaches_zero:
                nil_rules.append(rule)
            # Converges to fixed point iff every state's orbit enters a 1-cycle.
            fixed_only = True
            for x in range(n_states):
                seen = {}
                cur = x
                while cur not in seen:
                    seen[cur] = len(seen)
                    cur = evolve_ring(rule, cur, N, 1)
                period = len(seen) - seen[cur]
                if period != 1:
                    fixed_only = False
                    break
            rows.append(
                {
                    "N": N,
                    "rule": rule,
                    "all_orbits_reach_zero": reaches_zero,
                    "all_orbits_fixed_point": fixed_only,
                    "max_cycle_period": max_period,
                }
            )
        nilpotent_by_width[str(N)] = nil_rules
    return {
        "rows": rows,
        "nilpotent_rules_by_width": nilpotent_by_width,
        "counts": {k: len(v) for k, v in nilpotent_by_width.items()},
        "rule90_nilpotent_widths": [N for N in widths if 90 in nilpotent_by_width[str(N)]],
        "rule150_nilpotent_widths": [N for N in widths if 150 in nilpotent_by_width[str(N)]],
    }


def parity_conservation_audit(widths: Sequence[int] = (3, 4, 5)) -> dict[str, Any]:
    conserving = []
    detailed = []
    for rule in range(256):
        ok = True
        checks = 0
        for N in widths:
            for x in range(1 << N):
                checks += 1
                if evolve_ring(rule, x, N, 1).bit_count() % 2 != x.bit_count() % 2:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            conserving.append(rule)
        detailed.append({"rule": rule, "parity_conserving": ok, "checks": checks})
    return {
        "widths": list(widths),
        "conserving_rules": conserving,
        "count": len(conserving),
        "rules": detailed,
    }


def symmetry_transforms() -> dict[str, Any]:
    """ECA symmetry operations and orbit counts.

    M = left-right reflection, C = output complement, I = input complement,
    G = C o I = global color inversion (bit complement everywhere).  Standard
    reflection+global-complement symmetry has 88 classes.
    """

    def from_truth(bs: Sequence[int]) -> int:
        r = 0
        for i, b in enumerate(bs):
            r |= (b & 1) << i
        return r

    def M(r: int) -> int:
        return from_truth([rule_bit(r, h, c, l) for l in (0, 1) for c in (0, 1) for h in (0, 1)])

    def C(r: int) -> int:
        return 255 ^ r

    def I(r: int) -> int:
        return from_truth(
            [rule_bit(r, 1 - l, 1 - c, 1 - h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]
        )

    def G(r: int) -> int:
        return C(I(r))

    def orbits(gens: Sequence[Any]) -> list[list[int]]:
        seen: set[int] = set()
        out = []
        for r in range(256):
            if r in seen:
                continue
            orb = {r}
            stack = [r]
            while stack:
                x = stack.pop()
                for g in gens:
                    y = g(x)
                    if y not in orb:
                        orb.add(y)
                        stack.append(y)
            seen |= orb
            out.append(sorted(orb))
        return out

    configs = {
        "M,G": (orbits([M, G]), [M, G]),
        "M,C": (orbits([M, C]), [M, C]),
        "M,C,I": (orbits([M, C, I]), [M, C, I]),
        "M,I": (orbits([M, I]), [M, I]),
    }
    summary = {}
    for name, (orbs, _) in configs.items():
        sizes: dict[int, int] = {}
        for orb in orbs:
            sizes[len(orb)] = sizes.get(len(orb), 0) + 1
        summary[name] = {"orbit_count": len(orbs), "size_histogram": sizes}
    orbit_MG = configs["M,G"][0]

    def orbit_of(r: int) -> list[int]:
        for orb in orbit_MG:
            if r in orb:
                return orb
        raise KeyError(r)

    return {
        "summary": summary,
        "standard_88_classes": len(orbit_MG) == 88,
        "rule30_orbit_MG": orbit_of(30),
        "rule110_orbit_MG": orbit_of(110),
        "rule90_orbit_MG": orbit_of(90),
        "rule22_orbit_MG": orbit_of(22),
        "rule54_orbit_MG": orbit_of(54),
        "rule30_orbit_size": len(orbit_of(30)),
        "rule110_orbit_size": len(orbit_of(110)),
    }


def key_rule_screen(
    rules: Sequence[int] = (30, 110, 22, 54, 45, 51, 60, 90, 102, 128, 150, 170, 204, 240, 255)
) -> dict[str, Any]:
    out = []
    for r in rules:
        a = anf_coefficients(r)
        mono_terms = [
            "".join(ch for ch, bit in zip("lch", (4, 2, 1)) if m & bit)
            for m, v in enumerate(a)
            if v and m
        ]
        out.append(
            {
                "rule": r,
                "truth": list(rule_truth_table(r)),
                "anf_terms": mono_terms,
                "constant_term": affine_constant(r),
                "degree": algebraic_degree(r),
                "affine": is_affine_rule(r),
                "linear": is_linear_rule(r),
                "essential_vars": list(essential_variables(r)),
                "left_permutive": left_permutive(r),
                "right_permutive": right_permutive(r),
                "center_permutive": center_permutive(r),
                "bijective_widths_3_to_8": [N for N in range(3, 9) if is_bijective_on_ring(r, N)],
            }
        )
    return {"rules": out}


def is_monotone_rule(rule: int) -> bool:
    for l, c, h in product((0, 1), repeat=3):
        if l == 0 and rule_bit(rule, 0, c, h) > rule_bit(rule, 1, c, h):
            return False
        if c == 0 and rule_bit(rule, l, 0, h) > rule_bit(rule, l, 1, h):
            return False
        if h == 0 and rule_bit(rule, l, c, 0) > rule_bit(rule, l, c, 1):
            return False
    return True


def is_unate_rule(rule: int) -> bool:
    for var in range(3):
        diffs: list[int] = []
        for l, c, h in product((0, 1), repeat=3):
            if var == 0 and l == 0:
                diffs.append(rule_bit(rule, 1, c, h) - rule_bit(rule, 0, c, h))
            elif var == 1 and c == 0:
                diffs.append(rule_bit(rule, l, 1, h) - rule_bit(rule, l, 0, h))
            elif var == 2 and h == 0:
                diffs.append(rule_bit(rule, l, c, 1) - rule_bit(rule, l, c, 0))
        if any(d > 0 for d in diffs) and any(d < 0 for d in diffs):
            return False
    return True


def is_self_dual_rule(rule: int) -> bool:
    return all(
        rule_bit(rule, 1 - l, 1 - c, 1 - h) == 1 - rule_bit(rule, l, c, h)
        for l, c, h in product((0, 1), repeat=3)
    )


def decision_tree_depth(rule: int) -> int:
    """Exact minimum worst-case depth of a deterministic decision tree for f_r."""
    truth = rule_truth_table(rule)
    memo: dict[tuple[int, int], int] = {}

    def solve(fixed_mask: int, fixed_val: int) -> int:
        key = (fixed_mask, fixed_val)
        if key in memo:
            return memo[key]
        vals = {truth[m] for m in range(8) if (m & fixed_mask) == fixed_val}
        if len(vals) <= 1:
            memo[key] = 0
            return 0
        best = 3
        for bit in (4, 2, 1):
            if not (fixed_mask & bit):
                d0 = solve(fixed_mask | bit, fixed_val)
                d1 = solve(fixed_mask | bit, fixed_val | bit)
                best = min(best, 1 + max(d0, d1))
        memo[key] = best
        return best

    return solve(0, 0)


def local_map_becomes_constant(rule: int, T: int) -> int | None:
    """Value of (F^T x)_0 if it is a constant local function, else None."""
    first: int | None = None
    for mask in range(1 << (2 * T + 1)):
        arr = [(mask >> j) & 1 for j in range(2 * T + 1)]
        for _ in range(T):
            arr = [
                rule_bit(rule, arr[k - 1], arr[k], arr[k + 1])
                for k in range(1, len(arr) - 1)
            ]
        value = arr[0]
        if first is None:
            first = value
        elif value != first:
            return None
    return first


def spatial_constancy_audit() -> dict[str, Any]:
    """Local constant maps (infinite line) versus fixed small-ring artifacts."""
    local = {}
    for T in (1, 2, 3, 4):
        const0 = [r for r in range(256) if local_map_becomes_constant(r, T) == 0]
        const1 = [r for r in range(256) if local_map_becomes_constant(r, T) == 1]
        local[str(T)] = {"const0": const0, "const1": const1, "all": sorted(const0 + const1)}

    ring_sets = {}
    baseline = {0, 8, 64, 239, 253, 255}
    for N in (3, 4, 5, 6, 7):
        rules = []
        for r in range(256):
            ok = True
            for x in range(1 << N):
                y = evolve_ring(r, x, N, 2)
                if y not in (0, (1 << N) - 1):
                    ok = False
                    break
            if ok:
                rules.append(r)
        extras = sorted(set(rules) - baseline)
        ring_sets[str(N)] = {
            "count": len(rules),
            "rules": rules if len(rules) <= 20 else None,
            "extra_beyond_local_six": extras if len(extras) <= 20 else None,
            "extra_count": len(extras),
        }
    return {
        "T": 1,
        "local_constant_maps_by_T": local,
        "exactly_six_local_by_T2": local["2"]["all"] == [0, 8, 64, 239, 253, 255],
        "ring_spatial_constancy_T2": ring_sets,
        "small_ring_counterexamples": {
            "N4_extra": ring_sets["4"]["extra_beyond_local_six"],
            "N5_extra": ring_sets["5"]["extra_beyond_local_six"],
            "N6_extra": ring_sets["6"]["extra_beyond_local_six"],
        },
    }


def full_screen(widths: Sequence[int] = (3, 4, 5, 6, 7, 8)) -> dict[str, Any]:
    deg_hist: dict[str, int] = {}
    ess_hist: dict[str, int] = {}
    for r in range(256):
        d = str(algebraic_degree(r))
        deg_hist[d] = deg_hist.get(d, 0) + 1
        key = str(tuple(int(x) for x in essential_variables(r)))
        ess_hist[key] = ess_hist.get(key, 0) + 1
    return {
        "degree_histogram": deg_hist,
        "essential_variable_histogram": ess_hist,
        "affine_rules": affine_rules(),
        "affine_count": len(affine_rules()),
        "linear_rules": additive_rules(),
        "linear_count": len(additive_rules()),
        "nonlinear_count": 256 - len(affine_rules()),
        "permutivity": permutivity_table(widths),
        "additive_rings": additive_ring_audit(),
        "ring_dynamics": ring_dynamics_audit(),
        "parity_conservation": parity_conservation_audit(),
        "symmetry_classes": symmetry_transforms(),
        "key_rules": key_rule_screen(),
        "monotone_rules": [r for r in range(256) if is_monotone_rule(r)],
        "unate_count": sum(1 for r in range(256) if is_unate_rule(r)),
        "self_dual_rules": [r for r in range(256) if is_self_dual_rule(r)],
        "zero_preserving_count": sum(1 for r in range(256) if rule_bit(r, 0, 0, 0) == 0),
        "one_preserving_count": sum(1 for r in range(256) if rule_bit(r, 1, 1, 1) == 1),
        "decision_tree_depths": {
            str(d): [r for r in range(256) if decision_tree_depth(r) == d] for d in (0, 1, 2, 3)
        },
        "decision_tree_depth_histogram": {
            str(d): sum(1 for r in range(256) if decision_tree_depth(r) == d) for d in (0, 1, 2, 3)
        },
        "depth2_all3_essential": [
            r
            for r in range(256)
            if decision_tree_depth(r) == 2 and all(essential_variables(r))
        ],
        "spatial_constancy": spatial_constancy_audit(),
    }
