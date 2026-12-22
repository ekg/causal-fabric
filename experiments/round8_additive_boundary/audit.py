"""Bounded exact audit batteries for Round-8 lane A4 (additive boundaries).

Every battery is deterministic and uses exact integer/Boolean/GF(2)
arithmetic.  Caps and loop bounds are declared in the functions.  A
"minimal witness" is minimal in the explicit lexicographic order stated in
``collect_checks`` (typically N, then T, then rule, then word mask, then
target, with padding width inserted where applicable), over the declared
bounded box; no unbounded search is performed.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core as c


def _record(failures: List[Dict[str, Any]], rec: Dict[str, Any], limit: int = 25) -> None:
    if len(failures) < limit:
        failures.append(rec)


def _witness(
    N: int,
    T: int,
    rule: int,
    mask: int,
    target: int,
    **extra: Any,
) -> Dict[str, Any]:
    out = {
        "N": N,
        "T": T,
        "rule": rule,
        "mask": mask,
        "word": list(c.mask_to_word(mask, N)),
        "target": target,
    }
    out.update(extra)
    return out


def _block_infinite_row(mask: int, N: int, rule: int, T: int) -> Tuple[int, int]:
    """One infinite-line window sufficient for all targets 0..N-1."""
    lo = -T - 2
    hi = N - 1 + T + 2
    width = hi - lo + 1
    cur = (mask & ((1 << N) - 1)) << (-lo)
    cur &= (1 << width) - 1
    for _ in range(T):
        cur = c.mask_step(cur, rule, width, "open")
    return cur, lo


def _bit_from_window(row: int, lo: int, target: int) -> int:
    return (row >> (target - lo)) & 1


# ---------------------------------------------------------------------------
# 1. Rule classification, step semantics, affine constant accumulation
# ---------------------------------------------------------------------------


def check_rule_and_affine_accumulation() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_examples: List[Dict[str, Any]] = []

    # Exhaustive affine classification of all 256 elementary rules.
    detected_affine = []
    for rule in range(256):
        e = c.rule_bit(rule, 0, 0, 0)
        a = c.rule_bit(rule, 1, 0, 0) ^ e
        b = c.rule_bit(rule, 0, 1, 0) ^ e
        cc = c.rule_bit(rule, 0, 0, 1) ^ e
        mismatches = 0
        for l in (0, 1):
            for mid in (0, 1):
                for r in (0, 1):
                    if ((a * l) ^ (b * mid) ^ (cc * r) ^ e) != c.rule_bit(rule, l, mid, r):
                        mismatches += 1
        checks += 1
        is_aff = mismatches == 0
        if is_aff:
            detected_affine.append(rule)
            checks += 1
            if (a, b, cc, e) != c.AFFINE_COEFFICIENTS.get(rule):
                failures += 1
                _record(failure_examples, {"rule": rule, "coeff_mismatch": True})
        elif rule in c.AFFINE_COEFFICIENTS:
            failures += 1
            _record(failure_examples, {"rule": rule, "should_be_affine": True})
    checks += 2
    if sorted(detected_affine) != list(c.AFFINE_RULES):
        failures += 1
        _record(failure_examples, {"affine_list_mismatch": detected_affine})
    if list(c.ADDITIVE_RULES) != [0, 60, 90, 102, 150, 170, 204, 240]:
        failures += 1
        _record(failure_examples, {"additive_list_mismatch": list(c.ADDITIVE_RULES)})
    checks += 1
    if list(c.SYMMETRIC_LINEAR_D) != [0, 90, 150, 204]:
        failures += 1
        _record(failure_examples, {"symmetric_list_mismatch": list(c.SYMMETRIC_LINEAR_D)})
    for rule, d in sorted(c._KNOWN_D.items()):
        checks += 1
        if c.polynomial_terms(rule) != d:
            failures += 1
            _record(failure_examples, {"D_mismatch": rule, "got": c.polynomial_terms(rule)})

    # mask_step vs direct local rule evaluation for all affine rules, N<=4.
    for rule in c.AFFINE_RULES:
        for N in range(1, 5):
            for mask in range(1 << N):
                for boundary in ("ring", "open"):
                    got = c.mask_step(mask, rule, N, boundary)
                    want = 0
                    for i in range(N):
                        if boundary == "ring":
                            l = (mask >> ((i - 1) % N)) & 1
                            mid = (mask >> i) & 1
                            r = (mask >> ((i + 1) % N)) & 1
                        else:
                            l = (mask >> (i - 1)) & 1 if i > 0 else 0
                            mid = (mask >> i) & 1
                            r = (mask >> (i + 1)) & 1 if i + 1 < N else 0
                        if c.rule_bit(rule, l, mid, r):
                            want |= 1 << i
                    checks += 1
                    if got != want:
                        failures += 1
                        _record(
                            failure_examples,
                            {
                                "kind": "mask_step",
                                "rule": rule,
                                "N": N,
                                "mask": mask,
                                "boundary": boundary,
                                "got": got,
                                "want": want,
                            },
                        )

    # Uniform affine constant formula on ring and infinite line.
    ring_inf_checks = 0
    for rule in c.AFFINE_RULES:
        D = c.polynomial_terms(c.linear_part_rule(rule))
        e = c.rule_constant_term(rule)
        linear = c.linear_part_rule(rule)
        for N in range(1, 5):
            for mask in range(1 << N):
                for T in range(0, 5):
                    s = c.affine_accumulation(T, D) if e else 0
                    ring_rule = c.evolve_mask(mask, rule, N, T, "ring")
                    ring_lin = c.evolve_mask(mask, linear, N, T, "ring")
                    for i in range(N):
                        checks += 1
                        ring_inf_checks += 1
                        got = (ring_rule >> i) & 1
                        want = ((ring_lin >> i) & 1) ^ s
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                _witness(N, T, rule, mask, i, model="ring", got=got, want=want),
                            )
                    inf_row, lo = _block_infinite_row(mask, N, rule, T)
                    inf_lin, lo_lin = _block_infinite_row(mask, N, linear, T)
                    for i in range(-1, N + 1):
                        checks += 1
                        ring_inf_checks += 1
                        got = _bit_from_window(inf_row, lo, i)
                        want = _bit_from_window(inf_lin, lo_lin, i) ^ s
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                _witness(N, T, rule, mask, i, model="infinite", got=got, want=want),
                            )

    # Affine constant formula failure on the fixed-zero open block.
    open_s_mismatches = 0
    open_s_first: Optional[Dict[str, Any]] = None
    open_s_per_rule: Dict[str, Optional[Dict[str, Any]]] = {}
    for rule in c.AFFINE_RULES:
        D = c.polynomial_terms(c.linear_part_rule(rule))
        e = c.rule_constant_term(rule)
        linear = c.linear_part_rule(rule)
        first: Optional[Dict[str, Any]] = None
        if not e:
            open_s_per_rule[str(rule)] = None
            continue
        for N in range(1, 5):
            for mask in range(1 << N):
                for T in range(0, 5):
                    s = c.affine_accumulation(T, D)
                    open_rule = c.evolve_mask(mask, rule, N, T, "open")
                    open_lin = c.evolve_mask(mask, linear, N, T, "open")
                    for i in range(N):
                        checks += 1
                        got = (open_rule >> i) & 1
                        want = ((open_lin >> i) & 1) ^ s
                        if got != want:
                            open_s_mismatches += 1
                            w = _witness(
                                N, T, rule, mask, i,
                                model="open", got=got, want=want, s_T=s,
                            )
                            if first is None:
                                first = w
                            if open_s_first is None:
                                open_s_first = w
        open_s_per_rule[str(rule)] = first

    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_examples,
        "affine_rules": list(c.AFFINE_RULES),
        "additive_rules": list(c.ADDITIVE_RULES),
        "symmetric_linear_rules": list(c.SYMMETRIC_LINEAR_D),
        "ring_infinite_affine_constant_checks": ring_inf_checks,
        "open_affine_constant_mismatches": open_s_mismatches,
        "open_affine_constant_first_witness": open_s_first,
        "open_affine_constant_first_per_rule": open_s_per_rule,
    }


# ---------------------------------------------------------------------------
# 2. Boundary-model separations and padding encodings
# ---------------------------------------------------------------------------


def check_boundary_separations() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_examples: List[Dict[str, Any]] = []

    # 2a. Ring vs infinite: exhaustive small box.
    ring_inf_mismatches = 0
    ring_inf_first_all: Optional[Dict[str, Any]] = None
    ring_inf_first_additive: Optional[Dict[str, Any]] = None
    for N in range(1, 5):
        for T in range(0, 5):
            for rule in c.AFFINE_RULES:
                for mask in range(1 << N):
                    ring_row = c.evolve_mask(mask, rule, N, T, "ring")
                    inf_row, lo = _block_infinite_row(mask, N, rule, T)
                    for i in range(N):
                        checks += 1
                        want = (ring_row >> i) & 1
                        got = _bit_from_window(inf_row, lo, i)
                        if want != got:
                            ring_inf_mismatches += 1
                            w = _witness(
                                N, T, rule, mask, i,
                                ring=want, infinite=got,
                            )
                            if ring_inf_first_all is None:
                                ring_inf_first_all = w
                            if c.is_additive_rule(rule) and ring_inf_first_additive is None:
                                ring_inf_first_additive = w

    # 2b. N > 2T is not sufficient for ring == infinite on block targets.
    n_gt_2t_mismatches = 0
    n_gt_2t_first_all: Optional[Dict[str, Any]] = None
    n_gt_2t_first_additive: Optional[Dict[str, Any]] = None
    interior_mismatches = 0
    for N in range(1, 6):
        for T in range(0, 4):
            if N <= 2 * T:
                continue
            for rule in c.AFFINE_RULES:
                for mask in range(1 << N):
                    ring_row = c.evolve_mask(mask, rule, N, T, "ring")
                    inf_row, lo = _block_infinite_row(mask, N, rule, T)
                    for i in range(N):
                        ring_v = (ring_row >> i) & 1
                        inf_v = _bit_from_window(inf_row, lo, i)
                        checks += 1
                        if ring_v != inf_v:
                            n_gt_2t_mismatches += 1
                            w = _witness(N, T, rule, mask, i, ring=ring_v, infinite=inf_v)
                            if n_gt_2t_first_all is None:
                                n_gt_2t_first_all = w
                            if c.is_additive_rule(rule) and n_gt_2t_first_additive is None:
                                n_gt_2t_first_additive = w
                        # Interior cone condition T <= i <= N-1-T.
                        if T <= i <= N - 1 - T:
                            checks += 1
                            if ring_v != inf_v:
                                interior_mismatches += 1
                                if failures < 25:
                                    failures += 1
                                    _record(
                                        failure_examples,
                                        _witness(
                                            N, T, rule, mask, i,
                                            model="ring_vs_infinite_interior",
                                            ring=ring_v, infinite=inf_v,
                                        ),
                                    )

    # 2c. Open fixed-zero block vs infinite zero-background.
    open_inf_mismatches = 0
    open_inf_first_all: Optional[Dict[str, Any]] = None
    open_inf_first_additive: Optional[Dict[str, Any]] = None
    open_inf_first_per_rule: Dict[str, Optional[Dict[str, Any]]] = {}
    for rule in c.AFFINE_RULES:
        first: Optional[Dict[str, Any]] = None
        for N in range(1, 5):
            for T in range(0, 5):
                for mask in range(1 << N):
                    open_row = c.evolve_mask(mask, rule, N, T, "open")
                    inf_row, lo = _block_infinite_row(mask, N, rule, T)
                    for i in range(N):
                        checks += 1
                        got_open = (open_row >> i) & 1
                        got_inf = _bit_from_window(inf_row, lo, i)
                        if got_open != got_inf:
                            open_inf_mismatches += 1
                            w = _witness(
                                N, T, rule, mask, i,
                                open=got_open, infinite=got_inf,
                            )
                            if first is None:
                                first = w
                            if open_inf_first_all is None:
                                open_inf_first_all = w
                            if c.is_additive_rule(rule) and open_inf_first_additive is None:
                                open_inf_first_additive = w
        open_inf_first_per_rule[str(rule)] = first
    never_open_inf = [r for r in c.AFFINE_RULES if open_inf_first_per_rule[str(r)] is None]

    # 2d. Padding to the next power of two (dyadic-ring encoding).
    padded = {"vs_ring_N": {}, "vs_infinite": {}, "vs_open": {}}
    for key in ("vs_ring_N", "vs_infinite", "vs_open"):
        padded[key] = {
            "mismatches": 0,
            "first_all": None,
            "first_additive": None,
        }
    for N in range(2, 7):
        M = c.next_power_of_two(N)
        if M == N:
            continue
        for T in range(0, 4):
            for rule in c.AFFINE_RULES:
                for mask in range(1 << N):
                    p_ring = c.evolve_mask(mask, rule, M, T, "ring")
                    ring_row = c.evolve_mask(mask, rule, N, T, "ring")
                    open_row = c.evolve_mask(mask, rule, N, T, "open")
                    p_open = c.evolve_mask(mask, rule, M, T, "open")
                    inf_row, lo = _block_infinite_row(mask, N, rule, T)
                    for i in range(N):
                        vals = {
                            "vs_ring_N": ((p_ring >> i) & 1, (ring_row >> i) & 1),
                            "vs_infinite": ((p_ring >> i) & 1, _bit_from_window(inf_row, lo, i)),
                            "vs_open": ((p_ring >> i) & 1, (open_row >> i) & 1),
                        }
                        for key, (got, want) in vals.items():
                            checks += 1
                            if got != want:
                                padded[key]["mismatches"] += 1
                                w = _witness(
                                    N, T, rule, mask, i,
                                    M=M, padded=got, other=want, comparison=key,
                                )
                                if padded[key]["first_all"] is None:
                                    padded[key]["first_all"] = w
                                if c.is_additive_rule(rule) and padded[key]["first_additive"] is None:
                                    padded[key]["first_additive"] = w
                        # Padded open comparison.
                        checks += 1
                        if ((p_open >> i) & 1) != ((open_row >> i) & 1):
                            if "padded_open" not in padded:
                                padded["padded_open"] = {
                                    "mismatches": 0,
                                    "first_all": None,
                                    "first_additive": None,
                                }
                            padded["padded_open"]["mismatches"] += 1
                            w = _witness(
                                N, T, rule, mask, i,
                                M=M,
                                padded_open=(p_open >> i) & 1,
                                open=(open_row >> i) & 1,
                            )
                            if padded["padded_open"]["first_all"] is None:
                                padded["padded_open"]["first_all"] = w
                            if c.is_additive_rule(rule) and padded["padded_open"]["first_additive"] is None:
                                padded["padded_open"]["first_additive"] = w

    # Initialize padded_open if it never triggered (defensive).
    if "padded_open" not in padded:
        padded["padded_open"] = {
            "mismatches": 0,
            "first_all": None,
            "first_additive": None,
        }

    # 2e. Padding width M >= N + T is sufficient for padded ring == infinite.
    sufficient_checks = 0
    sufficient_failures = 0
    for N in range(1, 5):
        for T in range(0, 5):
            for M in (N + T, N + T + 1):
                for rule in c.AFFINE_RULES:
                    for mask in range(1 << N):
                        p_ring = c.evolve_mask(mask, rule, M, T, "ring")
                        inf_row, lo = _block_infinite_row(mask, N, rule, T)
                        for i in range(N):
                            checks += 1
                            sufficient_checks += 1
                            got = (p_ring >> i) & 1
                            want = _bit_from_window(inf_row, lo, i)
                            if got != want:
                                sufficient_failures += 1
                                failures += 1
                                _record(
                                    failure_examples,
                                    _witness(
                                        N, T, rule, mask, i,
                                        M=M, model="padding_sufficiency",
                                        padded=got, infinite=want,
                                    ),
                                )

    # 2f. Minimal padding M with N < M < N+T where padded ring != infinite.
    pad_violation_first: Optional[Dict[str, Any]] = None
    pad_violation_first_additive: Optional[Dict[str, Any]] = None
    for N in range(2, 5):
        for T in range(1, 5):
            for M in range(N + 1, N + T):
                for rule in c.AFFINE_RULES:
                    for mask in range(1 << N):
                        p_ring = c.evolve_mask(mask, rule, M, T, "ring")
                        inf_row, lo = _block_infinite_row(mask, N, rule, T)
                        for i in range(N):
                            checks += 1
                            got = (p_ring >> i) & 1
                            want = _bit_from_window(inf_row, lo, i)
                            if got != want:
                                w = _witness(
                                    N, T, rule, mask, i,
                                    M=M, padded=got, infinite=want,
                                )
                                if pad_violation_first is None:
                                    pad_violation_first = w
                                if c.is_additive_rule(rule) and pad_violation_first_additive is None:
                                    pad_violation_first_additive = w

    # 2g. Minimal arbitrary padding M > N where padded open != true open.
    pad_open_violation_first: Optional[Dict[str, Any]] = None
    pad_open_violation_first_additive: Optional[Dict[str, Any]] = None
    for N in range(2, 5):
        for T in range(1, 5):
            for M in range(N + 1, N + 2):
                for rule in c.AFFINE_RULES:
                    for mask in range(1 << N):
                        p_open = c.evolve_mask(mask, rule, M, T, "open")
                        open_row = c.evolve_mask(mask, rule, N, T, "open")
                        for i in range(N):
                            checks += 1
                            got = (p_open >> i) & 1
                            want = (open_row >> i) & 1
                            if got != want:
                                w = _witness(
                                    N, T, rule, mask, i,
                                    M=M, padded_open=got, open=want,
                                )
                                if pad_open_violation_first is None:
                                    pad_open_violation_first = w
                                if c.is_additive_rule(rule) and pad_open_violation_first_additive is None:
                                    pad_open_violation_first_additive = w

    # 2h. Query domain outside [0,N) at T=0.
    outside_first: Optional[Dict[str, Any]] = None
    outside_checks = 0
    for N in range(1, 4):
        for mask in range(1 << N):
            for i in list(range(-1, 0)) + list(range(N, N + 1)):
                checks += 1
                outside_checks += 1
                vals = (
                    c.ring_bit(mask, N, 90, 0, i),
                    c.infinite_bit(mask, N, 90, 0, i),
                    c.open_bit(mask, N, 90, 0, i),
                )
                if len(set(vals)) > 1 and outside_first is None:
                    outside_first = {
                        "N": N,
                        "T": 0,
                        "rule": 90,
                        "mask": mask,
                        "word": list(c.mask_to_word(mask, N)),
                        "target": i,
                        "ring": vals[0],
                        "infinite": vals[1],
                        "open": vals[2],
                    }

    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_examples,
        "ring_vs_infinite": {
            "mismatches": ring_inf_mismatches,
            "first_all": ring_inf_first_all,
            "first_additive": ring_inf_first_additive,
        },
        "ring_vs_infinite_N_gt_2T": {
            "mismatches": n_gt_2t_mismatches,
            "first_all": n_gt_2t_first_all,
            "first_additive": n_gt_2t_first_additive,
            "interior_mismatches": interior_mismatches,
        },
        "open_vs_infinite": {
            "mismatches": open_inf_mismatches,
            "first_all": open_inf_first_all,
            "first_additive": open_inf_first_additive,
            "first_per_rule": open_inf_first_per_rule,
            "never_differ_in_box": never_open_inf,
        },
        "padded_next_power_of_two": padded,
        "padding_sufficiency_M_ge_N_plus_T": {
            "checks": sufficient_checks,
            "failures": sufficient_failures,
            "condition": "M >= N + T",
        },
        "padding_violation_M_lt_N_plus_T": {
            "first_all": pad_violation_first,
            "first_additive": pad_violation_first_additive,
        },
        "padded_open_violation_M_gt_N": {
            "first_all": pad_open_violation_first,
            "first_additive": pad_open_violation_first_additive,
        },
        "outside_block_T0": {
            "checks": outside_checks,
            "first_witness": outside_first,
        },
    }


# ---------------------------------------------------------------------------
# 3. Reflection reduction and open-boundary exact algorithms
# ---------------------------------------------------------------------------


def check_reflection_and_open_algorithms() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_examples: List[Dict[str, Any]] = []

    # 3a. Reflection linear symmetric exactness (N=1..5 all words).
    linear_checks = 0
    for rule in c.SYMMETRIC_LINEAR_D:
        for N in range(1, 6):
            for mask in range(1 << N):
                for T in range(0, 6):
                    M = 2 * N + 2
                    block = c.reflected_block_mask(mask, N)
                    ref_row = c.evolve_mask(block, rule, M, T, "ring")
                    open_row = c.evolve_mask(mask, rule, N, T, "open")
                    for i in range(N):
                        checks += 1
                        linear_checks += 1
                        got = (ref_row >> i) & 1
                        want = (open_row >> i) & 1
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                _witness(
                                    N, T, rule, mask, i,
                                    model="reflection_linear", reflected=got, open=want,
                                ),
                            )

    # 3b. Reflection with nonuniform affine injection for symmetric D.
    affine_checks = 0
    for linear_rule in c.SYMMETRIC_LINEAR_D:
        for rule in (linear_rule, 255 - linear_rule):
            for N in range(1, 6):
                for mask in range(1 << N):
                    for T in range(0, 5):
                        # Use core reflection_bit directly on every target.
                        open_row = c.evolve_mask(mask, rule, N, T, "open")
                        for i in range(N):
                            checks += 1
                            affine_checks += 1
                            got = c.reflection_bit(mask, N, rule, T, i)
                            want = (open_row >> i) & 1
                            if got != want:
                                failures += 1
                                _record(
                                    failure_examples,
                                    _witness(
                                        N, T, rule, mask, i,
                                        model="reflection_affine_injection",
                                        reflected=got, open=want,
                                    ),
                                )

    # 3c. Reflection failure per rule (asymmetric linear/affine rules).
    reflection_fail_first_per_rule: Dict[str, Optional[Dict[str, Any]]] = {}
    reflection_failure_count = 0
    for rule in c.AFFINE_RULES:
        first: Optional[Dict[str, Any]] = None
        for N in range(1, 5):
            for T in range(1, 6):
                for mask in range(1 << N):
                    open_row = c.evolve_mask(mask, rule, N, T, "open")
                    for i in range(N):
                        checks += 1
                        got = c.reflection_bit(mask, N, rule, T, i)
                        want = (open_row >> i) & 1
                        if got != want:
                            reflection_failure_count += 1
                            w = _witness(
                                N, T, rule, mask, i,
                                reflection_plain=got, open=want,
                            )
                            if first is None:
                                first = w
        reflection_fail_first_per_rule[str(rule)] = first

    # 3d. Reflected SLP construction and ring-poly algorithm for symmetric linear.
    slp_checks = 0
    slp_failures = 0
    for N in range(1, 6):
        for mask in range(1 << N):
            word = c.mask_to_word(mask, N)
            slp = c.slp_from_word(word)
            ref_slp = c.reflected_extension_slp(slp)
            expanded = c.slp_expand(ref_slp, max_len=50000)
            checks += 1
            slp_checks += 1
            if expanded != c.reflected_block_word(word):
                slp_failures += 1
                failures += 1
                _record(
                    failure_examples,
                    {"kind": "reflected_slp_expand", "N": N, "mask": mask},
                )
            for rule in c.SYMMETRIC_LINEAR_D:
                for T in (0, 1, 2, 3, 5):
                    for i in range(N):
                        got = c.predict_ring_slp(ref_slp, rule, T, i)["bit"]
                        want = c.open_bit(mask, N, rule, T, i)
                        checks += 1
                        slp_checks += 1
                        if got != want:
                            slp_failures += 1
                            failures += 1
                            _record(
                                failure_examples,
                                _witness(
                                    N, T, rule, mask, i,
                                    model="reflected_slp_ring_poly",
                                    got=got, want=want,
                                ),
                            )

    # 3e. One-sided/identity linear rules: open == infinite on block targets.
    one_sided = [0, 60, 102, 170, 204, 240]
    one_sided_checks = 0
    for rule in one_sided:
        for N in range(1, 6):
            for mask in range(1 << N):
                for T in range(0, 6):
                    open_row = c.evolve_mask(mask, rule, N, T, "open")
                    inf_row, lo = _block_infinite_row(mask, N, rule, T)
                    for i in range(N):
                        checks += 1
                        one_sided_checks += 1
                        got = (open_row >> i) & 1
                        want = _bit_from_window(inf_row, lo, i)
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                _witness(
                                    N, T, rule, mask, i,
                                    model="open_vs_infinite_one_sided",
                                    open=got, infinite=want,
                                ),
                            )

    # 3f. Open augmented-matrix exact algorithm vs brute (N<=4).
    matrix_checks = 0
    for rule in c.AFFINE_RULES:
        for N in range(1, 5):
            for T in range(0, 7):
                Mdata = c.open_matrix_power(rule, N, T)
                for mask in range(1 << N):
                    v0 = (mask & ((1 << N) - 1)) | (1 << N)
                    out, _ = c.gf2_mat_vec(Mdata["rows"], v0, Mdata["size"])
                    brute = c.evolve_mask(mask, rule, N, T, "open")
                    checks += 1
                    matrix_checks += 1
                    if (out & ((1 << N) - 1)) != brute:
                        failures += 1
                        _record(
                            failure_examples,
                            {"kind": "open_matrix_brute", "rule": rule, "N": N,
                             "T": T, "mask": mask, "got": out, "want": brute},
                        )

    # 3g. Open matrix at huge binary T vs direct orbit reduction.
    def _reduce_open_state(x: int, N: int, rule: int, T: int) -> int:
        seen: Dict[int, int] = {}
        seq: List[int] = []
        cur = x & ((1 << N) - 1)
        t = 0
        while cur not in seen:
            seen[cur] = t
            seq.append(cur)
            cur = c.mask_step(cur, rule, N, "open")
            t += 1
        pre = seen[cur]
        per = t - pre
        if T < pre:
            return seq[T]
        return seq[pre + (T - pre) % per]

    huge_times = [1 << 20, (1 << 20) - 1, (1 << 20) + 1, (1 << 64) - 1]
    huge_checks = 0
    for rule in c.AFFINE_RULES:
        for N in range(1, 5):
            for T in huge_times:
                Mdata = c.open_matrix_power(rule, N, T)
                for mask in range(1 << N):
                    v0 = (mask & ((1 << N) - 1)) | (1 << N)
                    out, _ = c.gf2_mat_vec(Mdata["rows"], v0, Mdata["size"])
                    want_row = _reduce_open_state(mask, N, rule, T)
                    checks += 1
                    huge_checks += 1
                    if (out & ((1 << N) - 1)) != want_row:
                        failures += 1
                        _record(
                            failure_examples,
                            {"kind": "open_matrix_hugeT", "rule": rule, "N": N,
                             "T": str(T), "mask": mask, "got": out,
                             "want": want_row},
                        )

    # 3h. Open matrix vs SLP query for selected grammars.
    open_slp_checks = 0
    words = {
        3: (1, 0, 1),
        4: (0, 1, 1, 0),
        5: (1, 1, 0, 0, 1),
        8: (0, 0, 1, 0, 0, 1, 0, 1),
    }
    for n, word in sorted(words.items()):
        for builder in (c.slp_from_word, c.slp_left_fold):
            slp = builder(word)
            mask = c.word_to_mask(word)
            for rule in c.AFFINE_RULES:
                for T in (0, 1, 2, 3, 5, 17):
                    for i in range(n):
                        got = c.predict_open_matrix_slp(slp, rule, T, i)["bit"]
                        want = c.open_bit(mask, n, rule, T, i)
                        checks += 1
                        open_slp_checks += 1
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                {
                                    "kind": "open_matrix_slp",
                                    "builder": builder.__name__,
                                    "N": n,
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "got": got,
                                    "want": want,
                                },
                            )

    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_examples,
        "reflection_linear_checks": linear_checks,
        "reflection_affine_injection_checks": affine_checks,
        "reflection_failure_count": reflection_failure_count,
        "reflection_fail_first_per_rule": reflection_fail_first_per_rule,
        "reflected_slp_checks": slp_checks,
        "reflected_slp_failures": slp_failures,
        "one_sided_open_equals_infinite_checks": one_sided_checks,
        "open_matrix_brute_checks": matrix_checks,
        "open_matrix_hugeT_checks": huge_checks,
        "open_matrix_slp_checks": open_slp_checks,
    }


# ---------------------------------------------------------------------------
# 4. Cyclic wrap, cancellation, nilpotence, non-dyadic ring behavior
# ---------------------------------------------------------------------------


def _nilpotency_index(rule: int, N: int) -> Optional[int]:
    D = c.polynomial_terms(c.linear_part_rule(rule))
    for t in range(1, N + 1):
        info = c.ring_poly_power(D, t, N)
        if info["support_size"] == 0:
            return t
    return None


def check_ring_wrap_and_cancellation() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_examples: List[Dict[str, Any]] = []

    # 4a. Exact ring support vs brute evolution for all additive rules.
    small_checks = 0
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for N in range(1, 9):
            for T in range(0, 9):
                info = c.ring_poly_power(D, T, N)
                support = info["support"]
                for mask in range(1 << N):
                    got_row = 0
                    for i in range(N):
                        if c.ring_linear_bit_from_mask(mask, support, N, i):
                            got_row |= 1 << i
                    want_row = c.evolve_mask(mask, rule, N, T, "ring")
                    checks += 1
                    small_checks += 1
                    if got_row != want_row:
                        failures += 1
                        _record(
                            failure_examples,
                            {"kind": "ring_support_brute", "rule": rule, "N": N,
                             "T": T, "mask": mask, "got": got_row,
                             "want": want_row},
                        )

    # 4b. Wider structured rows N=9..12, T up to 20.
    wide_checks = 0
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for N in (9, 10, 11, 12):
            masks = {
                0,
                (1 << N) - 1,
                (1 << (N - 1)),
                sum(1 << i for i in range(0, N, 2)),
                0x5A5A5A5A5A5A5A5A & ((1 << N) - 1),
            }
            for T in (0, 1, 2, 3, 4, 5, 7, 8, 11, 15, 20):
                info = c.ring_poly_power(D, T, N)
                support = info["support"]
                for mask in masks:
                    got_row = 0
                    for i in range(N):
                        if c.ring_linear_bit_from_mask(mask, support, N, i):
                            got_row |= 1 << i
                    want_row = c.evolve_mask(mask, rule, N, T, "ring")
                    checks += 1
                    wide_checks += 1
                    if got_row != want_row:
                        failures += 1
                        _record(
                            failure_examples,
                            {"kind": "ring_support_wide", "rule": rule, "N": N,
                             "T": T, "mask": mask, "got": got_row,
                             "want": want_row},
                        )

    # 4c. Support tables in the stable and wrapping regimes.
    support_tables: Dict[str, Dict[str, List[int]]] = {}
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        per_n: Dict[str, List[int]] = {}
        for N in (1, 2, 3, 4, 5, 8, 12):
            per_n[str(N)] = [
                c.ring_poly_power(D, T, N)["support_size"] for T in range(0, 13)
            ]
        support_tables[str(rule)] = per_n

    # 4d. First cancellation examples (support < raw unfolded terms).
    first_cancel_n1: Optional[Dict[str, Any]] = None
    first_cancel_n2: Optional[Dict[str, Any]] = None
    first_cancel_nondyadic: Optional[Dict[str, Any]] = None
    for N in range(1, 8):
        for T in range(1, 8):
            for rule in c.ADDITIVE_RULES:
                D = c.polynomial_terms(rule)
                info = c.ring_poly_power(D, T, N)
                raw = info["raw_unfolded_terms"]
                if info["support_size"] < raw:
                    rec = {
                        "N": N,
                        "T": T,
                        "rule": rule,
                        "support": list(info["support"]),
                        "support_size": info["support_size"],
                        "raw_unfolded_terms": raw,
                    }
                    if N == 1 and first_cancel_n1 is None:
                        first_cancel_n1 = rec
                    if N == 2 and first_cancel_n2 is None:
                        first_cancel_n2 = rec
                    if (not c.is_power_of_two(N)) and first_cancel_nondyadic is None:
                        first_cancel_nondyadic = rec
                    checks += 1

    # 4e. Nilpotence table on rings N=1..12 (and dyadic 16).
    nilpotence: Dict[str, Dict[str, Optional[int]]] = {}
    for rule in c.ADDITIVE_RULES:
        per_n: Dict[str, Optional[int]] = {}
        for N in list(range(1, 13)) + [16]:
            per_n[str(N)] = _nilpotency_index(rule, N)
        nilpotence[str(rule)] = per_n

    # Verify dyadic-specific nilpotence/period claims.
    dyadic_formula_checks = 0
    dyadic_formula_failures = 0
    for N in (1, 2, 4, 8, 16):
        checks += 1
        dyadic_formula_checks += 1
        want_idx = max(1, N // 2)
        got_idx = _nilpotency_index(90, N)
        if got_idx != want_idx:
            dyadic_formula_failures += 1
            failures += 1
            _record(
                failure_examples,
                {"kind": "rule90_nilpotence_dyadic", "N": N, "got": got_idx, "want": want_idx},
            )
        checks += 1
        dyadic_formula_checks += 1
        got102 = _nilpotency_index(102, N)
        if got102 != N:
            dyadic_formula_failures += 1
            failures += 1
            _record(
                failure_examples,
                {"kind": "rule102_nilpotence_dyadic", "N": N, "got": got102, "want": N},
            )
    # Rule 150 periods on dyadic rings.
    for N in (2, 4, 8, 16):
        want_period = 1 if N == 2 else N // 2
        D150 = c.polynomial_terms(150)
        for T in range(0, 2 * N + 1):
            checks += 1
            dyadic_formula_checks += 1
            a = c.ring_poly_power(D150, T, N)["support"]
            b = c.ring_poly_power(D150, T % want_period, N)["support"]
            if a != b:
                dyadic_formula_failures += 1
                failures += 1
                _record(
                    failure_examples,
                    {"kind": "rule150_period_dyadic", "N": N, "T": T,
                     "got": list(a), "want": list(b)},
                )

    # 4f. Dyadic high-bit shortcut verification and non-dyadic counterexample.
    high_bit_checks = 0
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for H in range(0, 5):
            N = 1 << H
            for T in (1 << H, (1 << (H + 2)) | 1, (1 << (H + 3)) | ((1 << H) - 1)):
                if T == 0:
                    continue
                checks += 1
                high_bit_checks += 1
                eff = c.dyadic_high_bit_shortcut(D, T, N)
                got = c.ring_poly_power(D, T, N)["support"]
                want = () if eff is None else c.ring_poly_power(D, eff, N)["support"]
                if got != want:
                    failures += 1
                    _record(
                        failure_examples,
                        {"kind": "dyadic_high_bit_shortcut", "rule": rule,
                         "N": N, "T": T, "got": list(got), "want": list(want)},
                    )

    high_bit_nondyadic: Optional[Dict[str, Any]] = None
    for N in range(3, 10):
        if c.is_power_of_two(N):
            continue
        Hceil = c.ceil_log2(N)
        for T in range(1, 1 << (Hceil + 2)):
            for rule in c.ADDITIVE_RULES:
                D = c.polynomial_terms(rule)
                if len(D) % 2 != 0:
                    continue
                if (T >> Hceil) == 0:
                    continue
                info = c.ring_poly_power(D, T, N)
                checks += 1
                if info["support_size"] > 0:
                    high_bit_nondyadic = {
                        "N": N,
                        "T": T,
                        "rule": rule,
                        "ceil_log2_N": Hceil,
                        "support": list(info["support"]),
                        "note": "dyadic shortcut would predict the zero map",
                    }
                    break
            if high_bit_nondyadic:
                break
        if high_bit_nondyadic:
            break

    # 4g. Non-dyadic rule90/rule150 counterexamples to dyadic formulas.
    nondyadic_rule90 = None
    for N in (3, 5, 6, 7, 9, 10, 11, 12):
        for T in (2, 3, 4):
            info = c.ring_poly_power(c.polynomial_terms(90), T, N)
            if info["support_size"] > 0 and T >= (N / 2):
                nondyadic_rule90 = {
                    "N": N,
                    "T": T,
                    "support": list(info["support"]),
                    "note": "Rule 90 is not the zero map at T>=N/2",
                }
                break
        if nondyadic_rule90:
            break
    nondyadic_rule150 = {
        "N": 3,
        "T1_support": list(c.ring_poly_power(c.polynomial_terms(150), 1, 3)["support"]),
        "T2_support": list(c.ring_poly_power(c.polynomial_terms(150), 2, 3)["support"]),
        "T3_support": list(c.ring_poly_power(c.polynomial_terms(150), 3, 3)["support"]),
        "note": "Rule 150 is idempotent on ring N=3 from T=1, not identity/period N/2",
    }

    # Concrete non-dyadic witness at N=3,T=2 (Rule 90).
    witness_word = (1, 0, 0)
    witness_mask = c.word_to_mask(witness_word)
    nondyadic_witness = {
        "N": 3,
        "rule": 90,
        "T": 2,
        "word": list(witness_word),
        "target": 1,
        "ring_bit": c.ring_bit(witness_mask, 3, 90, 2, 1),
        "infinite_bit": c.infinite_bit(witness_mask, 3, 90, 2, 1),
        "padded_ring_N4_bit": c.padded_ring_bit(witness_mask, 3, 4, 90, 2, 1),
    }

    # 4h. Truncated-shift noncommutation certificate at N=2 (Rule 90 open).
    # L is the truncated left-neighbour shift and R the truncated right one:
    # (Lx)_i = x_{i-1} for i>=1 else 0; (Rx)_i = x_{i+1} for i<=N-2 else 0.
    L2 = (0b00, 0b01)  # row masks: row0=00, row1=01 (x0 -> y1)
    R2 = (0b10, 0b00)  # row0=10 (x1 -> y0), row1=00
    LR, _ = c.gf2_mat_mul(L2, R2, 2)
    RL, _ = c.gf2_mat_mul(R2, L2, 2)
    LR_plus_RL = tuple(LR[i] ^ RL[i] for i in range(2))
    L2sq, _ = c.gf2_mat_mul(L2, L2, 2)
    R2sq, _ = c.gf2_mat_mul(R2, R2, 2)
    sum_squares = tuple(L2sq[i] ^ R2sq[i] for i in range(2))
    A2 = tuple(L2[i] ^ R2[i] for i in range(2))
    op_sq, _ = c.gf2_mat_mul(A2, A2, 2)
    noncommutation = {
        "N": 2,
        "L_rows": list(L2),
        "R_rows": list(R2),
        "LR_rows": list(LR),
        "RL_rows": list(RL),
        "LR_plus_RL_rows": list(LR_plus_RL),
        "L2_plus_R2_rows": list(sum_squares),
        "L_plus_R_squared_rows": list(op_sq),
        "commutes": LR == RL,
        "open_rule90_T2_is_identity": op_sq == (1, 2),
        "naive_frobenius_square_rows": list(sum_squares),
    }
    checks += 5
    if LR == RL or LR_plus_RL != (1, 2) or op_sq != (1, 2) or sum_squares != (0, 0):
        failures += 1
        _record(failure_examples, {"kind": "truncated_shift_noncommutation", **noncommutation})

    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_examples,
        "small_map_checks": small_checks,
        "wide_map_checks": wide_checks,
        "support_tables": support_tables,
        "first_cancellation_N1": first_cancel_n1,
        "first_cancellation_N2": first_cancel_n2,
        "first_cancellation_nondyadic": first_cancel_nondyadic,
        "nilpotence_index": nilpotence,
        "dyadic_formula_checks": dyadic_formula_checks,
        "dyadic_formula_failures": dyadic_formula_failures,
        "dyadic_high_bit_checks": high_bit_checks,
        "high_bit_shortcut_nondyadic_witness": high_bit_nondyadic,
        "nondyadic_rule90_witness": nondyadic_rule90,
        "nondyadic_rule150_table": nondyadic_rule150,
        "nondyadic_concrete_witness": nondyadic_witness,
        "truncated_shift_noncommutation": noncommutation,
    }


# ---------------------------------------------------------------------------
# 5. Binary T vs unary T: huge-T exact algorithms and scaling
# ---------------------------------------------------------------------------


def check_time_encoding() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_examples: List[Dict[str, Any]] = []

    # 5a. Ring polynomial exponentiation vs direct orbit reduction at huge T.
    def _reduce_ring_state(x: int, N: int, rule: int, T: int) -> int:
        seen: Dict[int, int] = {}
        seq: List[int] = []
        cur = x & ((1 << N) - 1)
        t = 0
        while cur not in seen:
            seen[cur] = t
            seq.append(cur)
            cur = c.mask_step(cur, rule, N, "ring")
            t += 1
        pre = seen[cur]
        per = t - pre
        if T < pre:
            return seq[T]
        return seq[pre + (T - pre) % per]

    huge_times = [1 << 20, (1 << 20) - 1, (1 << 20) + 1, (1 << 64) - 1]
    ring_huge_checks = 0
    for rule in c.ADDITIVE_RULES:
        D = c.polynomial_terms(rule)
        for N in range(1, 6):
            for T in huge_times:
                info = c.ring_poly_power(D, T, N)
                support = info["support"]
                for mask in range(1 << N):
                    got = 0
                    for i in range(N):
                        if c.ring_linear_bit_from_mask(mask, support, N, i):
                            got |= 1 << i
                    want = _reduce_ring_state(mask, N, rule, T)
                    checks += 1
                    ring_huge_checks += 1
                    if got != want:
                        failures += 1
                        _record(
                            failure_examples,
                            {"kind": "ring_poly_hugeT", "rule": rule, "N": N,
                             "T": str(T), "mask": mask, "got": got, "want": want},
                        )

    # 5b. Support scaling for Rule 90 at T=2^L-1 and T=2^L on wide rings.
    scaling_rows = []
    scaling_checks = 0
    for L in range(1, 11):
        N = 1 << (L + 2)  # N = 4*2^L > 2T, no wrap collisions for T=2^L-1
        T = (1 << L) - 1
        info = c.ring_poly_power(c.polynomial_terms(90), T, N)
        row = {
            "L": L,
            "N": N,
            "T": str(T),
            "T_bits": T.bit_length(),
            "raw_unfolded_terms": info["raw_unfolded_terms"],
            "support_size": info["support_size"],
            "equals_T_plus_1": info["support_size"] == T + 1,
            "cyclotomic_multiplications": info["cyclotomic_multiplications"],
            "cyclic_xor_operations": info["cyclic_xor_operations"],
        }
        checks += 2
        scaling_checks += 2
        if not row["equals_T_plus_1"]:
            failures += 1
            _record(failure_examples, {"kind": "support_scaling", **row})
        if info["support_size"] != (1 << L):
            failures += 1
            _record(failure_examples, {"kind": "support_scaling_2powL", **row})
        scaling_rows.append(row)
        # T=2^L has popcount 1 -> support 2 on wide ring.
        Tpow = 1 << L
        info_pow = c.ring_poly_power(c.polynomial_terms(90), Tpow, N)
        checks += 1
        scaling_checks += 1
        if info_pow["support_size"] != 2:
            failures += 1
            _record(
                failure_examples,
                {"kind": "support_single_bit", "L": L, "N": N,
                 "T": str(Tpow), "support_size": info_pow["support_size"]},
            )

    # 5c. Infinite-line coefficient DP vs independent closed forms at huge T.
    huge_closed_checks = 0
    closed_rules = (0, 60, 90, 102, 170, 204, 240)
    huge_list = [
        (1 << 64) - 1,
        (1 << 70) + 12345,
        (1 << 80) | (1 << 17) | (1 << 3) | 1,
    ]
    for rule in closed_rules:
        D = c.polynomial_terms(rule)
        for T in huge_list:
            xs = {
                0, 1, -1, T, -T, T // 2, -(T // 2), T - 1, -T + 1,
                1 << 40, -(1 << 40), 123456789,
            }
            if rule == 90:
                s = T & ((1 << 30) - 1)
                xs.add(T - 2 * s)
            if rule == 60:
                xs.add(T & ((1 << 30) - 1))
            if rule == 102:
                xs.add(-(T & ((1 << 30) - 1)))
            for x in xs:
                got = c.coefficient_infinite(D, T, x)
                want = c.closed_form_infinite(rule, T, x)
                checks += 1
                huge_closed_checks += 1
                if got != want:
                    failures += 1
                    _record(
                        failure_examples,
                        {"kind": "huge_infinite_closed", "rule": rule,
                         "T": str(T), "x": str(x), "got": got, "want": want},
                    )

    # 5d. Canonical dyadic huge-N/T contraction vs coefficient formulas.
    huge_dyadic_rows = []
    huge_dyadic_checks = 0
    cases = [
        (32, 5, 60, (1 << 31) - 1),
        (32, 5, 90, (1 << 31) - 1),
        (32, 5, 150, (1 << 31) - 1),
        (32, 5, 170, (1 << 31) - 1),
        (64, 7, 90, (1 << 60) + 12345),
        (64, 7, 150, (1 << 60) + 12345),
        (128, 3, 90, (1 << 120) - (1 << 60) + 1),
        (128, 3, 150, (1 << 120) - (1 << 60) + 1),
    ]
    for H, pos, rule, T in cases:
        N = 1 << H
        slp = c.dyadic_delta(H, pos)
        D = c.polynomial_terms(c.linear_part_rule(rule))
        row = {
            "H": H,
            "rule": rule,
            "T": str(T),
            "T_bits": T.bit_length(),
            "nodes": c.slp_reachable_count(slp),
            "canonical": c.is_canonical_dyadic(slp),
            "checks": 0,
            "failures": 0,
        }
        for target in (0, pos, N // 2, N - 1):
            res = c.predict_dyadic(slp, rule, T, target, model="ring")
            want = c.coefficient_ring_dyadic(D, T, target - pos, N)
            checks += 1
            huge_dyadic_checks += 1
            row["checks"] += 1
            if res["bit"] != want:
                row["failures"] += 1
                failures += 1
                _record(
                    failure_examples,
                    {"kind": "huge_dyadic_ring", "H": H, "rule": rule,
                     "T": str(T), "target": target, "got": res["bit"],
                     "want": want},
                )
            if target == 0:
                row["node_evaluations"] = res["node_evaluations"]
                row["matrix_multiplications"] = res["matrix_multiplications"]
                row["declared_memory_bits"] = res["declared_memory_bits"]
        for target in (-1, 0, pos, N // 2, N, N + 7):
            res = c.predict_dyadic(slp, rule, T, target, model="infinite")
            want = c.coefficient_infinite(D, T, target - pos)
            # The affine constant is zero for these additive rules.
            checks += 1
            huge_dyadic_checks += 1
            row["checks"] += 1
            if res["bit"] != want:
                row["failures"] += 1
                failures += 1
                _record(
                    failure_examples,
                    {"kind": "huge_dyadic_infinite", "H": H, "rule": rule,
                     "T": str(T), "target": target, "got": res["bit"],
                     "want": want},
                )
        huge_dyadic_rows.append(row)

    # 5e. Operation-count comparison: direct T-step iteration vs log-T exponent.
    op_rows = []
    for N, rule, T in [(4, 90, 1 << 20), (6, 150, (1 << 20) - 1), (7, 60, 1 << 64)]:
        info_ring = c.ring_poly_power(c.polynomial_terms(rule), T, N)
        op_rows.append(
            {
                "N": N,
                "rule": rule,
                "T": str(T),
                "T_binary_bits": T.bit_length(),
                "direct_T_step_rule_evaluations": N * T,
                "fast_poly_multiplications": info_ring["cyclotomic_multiplications"],
                "fast_cyclic_xor_operations": info_ring["cyclic_xor_operations"],
                "support_size": info_ring["support_size"],
            }
        )
    # Open augmented matrix exact counts at huge T.
    for N, rule, T in [(4, 90, 1 << 20), (4, 150, (1 << 20) - 1), (6, 60, 1 << 64)]:
        mp = c.open_matrix_power(rule, N, T)
        op_rows.append(
            {
                "model": "open",
                "N": N,
                "rule": rule,
                "T": str(T),
                "T_binary_bits": T.bit_length(),
                "direct_T_step_rule_evaluations": N * T,
                "matrix_multiplications": mp["matrix_multiplications"],
                "row_xor_operations": mp["row_xor_operations"],
                "declared_matrix_bits": mp["declared_matrix_bits"],
            }
        )

    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_examples,
        "ring_hugeT_checks": ring_huge_checks,
        "support_scaling": scaling_rows,
        "support_scaling_checks": scaling_checks,
        "huge_infinite_closed_checks": huge_closed_checks,
        "huge_dyadic_rows": huge_dyadic_rows,
        "huge_dyadic_checks": huge_dyadic_checks,
        "encoding_operation_rows": op_rows,
    }


# ---------------------------------------------------------------------------
# 6. Periodic-row reduction (known period dividing N)
# ---------------------------------------------------------------------------


def check_periodic_reduction() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_examples: List[Dict[str, Any]] = []

    patterns = [(0,), (1,), (0, 1), (1, 1, 0), (0, 1, 1, 1), (1, 0, 1, 1, 0)]
    for pattern in patterns:
        for rule in c.AFFINE_RULES:
            for T in (0, 1, 2, 3, 5, 8, 12):
                brute = c.periodic_row_bruteforce(pattern, rule, T)
                for i in range(len(pattern)):
                    res = c.periodic_row_formula(pattern, rule, T, i)
                    checks += 1
                    if res["bit"] != brute[i]:
                        failures += 1
                        _record(
                            failure_examples,
                            {"kind": "periodic_brute", "pattern": list(pattern),
                             "rule": rule, "T": T, "target": i,
                             "got": res["bit"], "want": brute[i]},
                        )

    # Huge T and non-dyadic ring multiples of the period.
    huge_checks = 0
    huge_times = [1 << 20, (1 << 20) - 1, (1 << 64) - 1]
    for pattern in [(1,), (0, 1), (1, 1, 0), (1, 0, 1, 1, 0)]:
        p = len(pattern)
        for mult in (1, 2, 3):
            N = p * mult
            # Build the repeated word mask.
            word = tuple(pattern[i % p] for i in range(N))
            mask = c.word_to_mask(word)
            for rule in c.AFFINE_RULES:
                for T in huge_times:
                    poly_info = c.ring_poly_power(
                        c.polynomial_terms(c.linear_part_rule(rule)), T, N
                    )
                    affine_const = (
                        c.affine_accumulation(
                            T, c.polynomial_terms(c.linear_part_rule(rule))
                        )
                        if c.rule_constant_term(rule)
                        else 0
                    )
                    for i in range(N):
                        got = c.periodic_row_formula(pattern, rule, T, i)["bit"]
                        linear = c.ring_linear_bit_from_mask(
                            mask, poly_info["support"], N, i
                        )
                        want = linear ^ affine_const
                        checks += 1
                        huge_checks += 1
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                {"kind": "periodic_huge", "pattern": list(pattern),
                                 "N": N, "rule": rule, "T": str(T), "target": i,
                                 "got": got, "want": want},
                            )
    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_examples,
        "huge_checks": huge_checks,
    }


# ---------------------------------------------------------------------------
# 7. General SLP vs canonical dyadic: grammar sizes, scope, exact checks
# ---------------------------------------------------------------------------


def enumerate_canonical_slps(max_g: int) -> List[Tuple[int, Tuple[Tuple[Any, ...], ...]]]:
    """Canonical reachable hash-consed binary SLPs up to max_g nodes.

    Same declared grammar class as Round 7B: at most one terminal 0 and one
    terminal 1, terminals first where present, unique cat pairs, child ids
    smaller than parent, every node reachable from the last (root) node.
    """
    res: List[Tuple[int, Tuple[Tuple[Any, ...], ...]]] = []
    for term_choice in ((), (0,), (1,), (0, 1)):
        base: List[Tuple[Any, ...]] = [("bit", b) for b in term_choice]
        if len(base) > max_g:
            continue

        def rec(nodes: List[Tuple[Any, ...]]) -> None:
            g = len(nodes)
            if g > 0:
                seen = set()
                stack = [g - 1]
                while stack:
                    u = stack.pop()
                    if u in seen:
                        continue
                    seen.add(u)
                    if nodes[u][0] == "cat":
                        stack.append(nodes[u][1])
                        stack.append(nodes[u][2])
                if len(seen) == g:
                    res.append((g, tuple(nodes)))
            if g == max_g:
                return
            existing = {nodes[u] for u in range(g) if nodes[u][0] == "cat"}
            for a in range(g):
                for b in range(g):
                    key = ("cat", a, b)
                    if key in existing:
                        continue
                    existing.add(key)
                    rec(nodes + [key])

        rec(base)
    return res


def _expand_canonical_nodes(nodes: Sequence[Tuple[Any, ...]]) -> Tuple[int, ...]:
    memo: Dict[int, Tuple[int, ...]] = {}

    def rec(u: int) -> Tuple[int, ...]:
        if u in memo:
            return memo[u]
        nd = nodes[u]
        if nd[0] == "bit":
            out = (nd[1],)
        else:
            out = rec(nd[1]) + rec(nd[2])
        memo[u] = out
        return out

    return rec(len(nodes) - 1)


def check_dyadic_scope_and_grammar_shapes() -> Dict[str, Any]:
    checks = 0
    failures = 0
    failure_examples: List[Dict[str, Any]] = []

    # 7a. Exhaustive small canonical SLP enumeration and size separation.
    grammars = enumerate_canonical_slps(6)
    from collections import Counter

    counts_by_g = dict(sorted(Counter(g for g, _ in grammars).items()))
    checks += 1
    expected_counts = {1: 2, 2: 2, 3: 8, 4: 44, 5: 368, 6: 4468}
    if counts_by_g != expected_counts:
        failures += 1
        _record(
            failure_examples,
            {"kind": "slp_enum_counts", "got": counts_by_g, "want": expected_counts},
        )

    min_g_by_len: Dict[int, Dict[Tuple[int, ...], int]] = {4: {}, 8: {}}
    grammar_by_word: Dict[Tuple[int, ...], Tuple[Any, ...]] = {}
    for g, nodes in grammars:
        w = _expand_canonical_nodes(nodes)
        if len(w) in (4, 8):
            if w not in min_g_by_len[len(w)] or g < min_g_by_len[len(w)][w]:
                min_g_by_len[len(w)][w] = g
                grammar_by_word[w] = nodes

    # No separation at N=1,2,4 (N=1,2 trivially; N=4 checked over all words).
    n4_gaps = []
    for mask in range(16):
        w = c.mask_to_word(mask, 4)
        canon = c.slp_reachable_count(c.slp_from_word(w))
        if w in min_g_by_len[4] and canon > min_g_by_len[4][w]:
            n4_gaps.append(
                {"mask": mask, "word": list(w), "min_g": min_g_by_len[4][w], "canonical_nodes": canon}
            )
        checks += 1
        if canon < 1:
            failures += 1
            _record(failure_examples, {"kind": "n4_canonical_zero", "word": list(w)})
    checks += 1
    if n4_gaps:
        failures += 1
        _record(failure_examples, {"kind": "n4_gap", "examples": n4_gaps[:5]})

    n8_gaps = []
    for mask in range(256):
        w = c.mask_to_word(mask, 8)
        canon = c.slp_reachable_count(c.slp_from_word(w))
        if w in min_g_by_len[8] and canon > min_g_by_len[8][w]:
            n8_gaps.append(
                {
                    "mask": mask,
                    "word": list(w),
                    "min_g": min_g_by_len[8][w],
                    "canonical_nodes": canon,
                }
            )
    n8_sorted = sorted(n8_gaps, key=lambda r: (r["min_g"], r["canonical_nodes"], r["mask"]))
    min_gap_witness = None
    if n8_sorted:
        w0 = n8_sorted[0]
        min_gap_witness = {
            **w0,
            "arbitrary_nodes": [list(x) for x in grammar_by_word[tuple(w0["word"])]],
            "canonical_nodes_count": w0["canonical_nodes"],
        }
        checks += 1
        if not (w0["min_g"] < w0["canonical_nodes"]):
            failures += 1
            _record(failure_examples, {"kind": "gap_order", **w0})

    canonical_size_dist_N8 = Counter(
        c.slp_reachable_count(c.slp_from_word(c.mask_to_word(mask, 8)))
        for mask in range(256)
    )
    checks += 1
    if sum(canonical_size_dist_N8.values()) != 256:
        failures += 1
        _record(failure_examples, {"kind": "canonical_N8_total"})

    # 7b. Grammar shape witnesses (same g,N,word; non-dyadic padding).
    w4 = (0, 0, 0, 1)
    balanced4 = c.slp_from_word(w4)
    left4 = c.slp_left_fold(w4)
    shape_witnesses = {
        "same_g_same_N_same_word": {
            "word": list(w4),
            "balanced": {
                "nodes": c.slp_reachable_count(balanced4),
                "depth": c.slp_max_depth(balanced4),
                "canonical_dyadic": c.is_canonical_dyadic(balanced4),
            },
            "left_fold": {
                "nodes": c.slp_reachable_count(left4),
                "depth": c.slp_max_depth(left4),
                "canonical_dyadic": c.is_canonical_dyadic(left4),
            },
        },
        "non_dyadic_N3": {
            "balanced": {
                "nodes": c.slp_reachable_count(c.slp_from_word((1, 0, 1))),
                "depth": c.slp_max_depth(c.slp_from_word((1, 0, 1))),
                "canonical_dyadic": c.is_canonical_dyadic(c.slp_from_word((1, 0, 1))),
            },
            "padded_to_N4": {
                "nodes": c.slp_reachable_count(c.slp_padded_word((1, 0, 1), 4)),
                "depth": c.slp_max_depth(c.slp_padded_word((1, 0, 1), 4)),
                "canonical_dyadic": c.is_canonical_dyadic(c.slp_padded_word((1, 0, 1), 4)),
            },
        },
        "small_gap_N8": min_gap_witness,
    }
    # Verify shape witness values.
    checks += 2
    if not (
        c.slp_reachable_count(balanced4) == 5
        and c.slp_reachable_count(left4) == 5
        and c.slp_max_depth(balanced4) == 3
        and c.slp_max_depth(left4) == 4
        and c.is_canonical_dyadic(balanced4)
        and not c.is_canonical_dyadic(left4)
    ):
        failures += 1
        _record(failure_examples, {"kind": "shape_witness", "got": shape_witnesses})

    # 7c. Dyadic fast path rejects non-dyadic, non-canonical, open, non-affine.
    rejection_checks = 0
    rejection_failures = 0
    for word in [(1, 0, 1), (1, 0, 1, 1, 0), (0, 1, 1, 0, 1, 1, 0)]:
        slp = c.slp_from_word(word)
        checks += 1
        rejection_checks += 1
        if c.is_canonical_dyadic(slp):
            rejection_failures += 1
            failures += 1
            _record(failure_examples, {"kind": "non_dyadic_flagged_canonical", "word": list(word)})
        try:
            c.predict_dyadic(slp, 90, 1, 0, model="ring")
            failures += 1
            _record(failure_examples, {"kind": "non_dyadic_not_rejected", "word": list(word)})
        except ValueError:
            pass
    # non-canonical dyadic-length grammar
    checks += 1
    rejection_checks += 1
    if c.is_canonical_dyadic(c.slp_left_fold((1, 0, 1, 0))):
        rejection_failures += 1
        failures += 1
        _record(failure_examples, {"kind": "left_fold_flagged_canonical"})
    try:
        c.predict_dyadic(c.slp_left_fold((1, 0, 1, 0)), 90, 1, 0, model="ring")
        failures += 1
        _record(failure_examples, {"kind": "left_fold_not_rejected"})
    except ValueError:
        pass
    # open model rejected
    checks += 1
    rejection_checks += 1
    try:
        c.predict_dyadic(c.slp_from_word((1, 0, 1, 0)), 90, 1, 0, model="open")
        failures += 1
        _record(failure_examples, {"kind": "open_model_not_rejected"})
    except c.ModelError:
        pass
    # non-affine rejected
    for bad_rule in (30, 110, 1):
        checks += 1
        rejection_checks += 1
        try:
            c.predict_dyadic(c.slp_from_word((1, 0, 1, 0)), bad_rule, 1, 0, model="ring")
            failures += 1
            _record(failure_examples, {"kind": "non_affine_not_rejected", "rule": bad_rule})
        except c.NotAffineRuleError:
            pass

    # 7d. Dyadic contraction exactness vs brute (small exhaustive).
    dyadic_checks = 0
    sample_words8 = [
        (0, 0, 0, 0, 1, 0, 0, 1),
        (0, 0, 1, 0, 0, 1, 0, 1),
        (1, 0, 1, 1, 0, 0, 1, 0),
        (1, 1, 1, 1, 0, 0, 0, 0),
    ]
    for H in range(0, 4):
        N = 1 << H
        words = (
            [c.mask_to_word(m, N) for m in range(1 << N)]
            if H <= 2
            else sample_words8
        )
        for word in words:
            slp = c.slp_from_word(word)
            mask = c.word_to_mask(word)
            for rule in c.AFFINE_RULES:
                for T in (0, 1, 2, 3, 5, 6, 9, 17):
                    ring_row = c.evolve_mask(mask, rule, N, T, "ring")
                    for i in range(N):
                        got = c.predict_dyadic(slp, rule, T, i, model="ring")["bit"]
                        want = (ring_row >> i) & 1
                        checks += 1
                        dyadic_checks += 1
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                {"kind": "dyadic_ring_brute", "H": H, "rule": rule,
                                 "T": T, "i": i, "mask": mask, "got": got, "want": want},
                            )
                    inf_targets = sorted({0, 1, N - 1, N, -1, N // 2, -2, N + 1})
                    for i in inf_targets:
                        got = c.predict_dyadic(slp, rule, T, i, model="infinite")["bit"]
                        want = c.infinite_bit(mask, N, rule, T, i)
                        checks += 1
                        dyadic_checks += 1
                        if got != want:
                            failures += 1
                            _record(
                                failure_examples,
                                {"kind": "dyadic_infinite_brute", "H": H, "rule": rule,
                                 "T": T, "i": i, "mask": mask, "got": got, "want": want},
                            )

    # 7e. Padding non-dyadic word to dyadic grammar: infinite ok, ring not.
    padded_inf_failures = 0
    padded_ring_mismatches = 0
    padded_ring_first: Optional[Dict[str, Any]] = None
    for N in (3, 5, 6, 7):
        M = c.next_power_of_two(N)
        for word in [tuple((i * 5 + 1) & 1 for i in range(N)), (1,) + (0,) * (N - 1)]:
            slp = c.slp_padded_word(word, M)
            mask = c.word_to_mask(word)
            checks += 1
            if not c.is_canonical_dyadic(slp):
                failures += 1
                _record(failure_examples, {"kind": "padded_not_dyadic", "N": N})
            for rule in c.AFFINE_RULES:
                for T in (0, 1, 2, 3, 5):
                    for i in range(N):
                        got_inf = c.predict_dyadic(slp, rule, T, i, model="infinite")["bit"]
                        want_inf = c.infinite_bit(mask, N, rule, T, i)
                        checks += 1
                        if got_inf != want_inf:
                            padded_inf_failures += 1
                            failures += 1
                            _record(
                                failure_examples,
                                {"kind": "padded_dyadic_infinite", "N": N, "M": M,
                                 "rule": rule, "T": T, "i": i,
                                 "got": got_inf, "want": want_inf},
                            )
                        got_ring = c.predict_dyadic(slp, rule, T, i, model="ring")["bit"]
                        want_ring = c.ring_bit(mask, N, rule, T, i)
                        checks += 1
                        if got_ring != want_ring:
                            padded_ring_mismatches += 1
                            if padded_ring_first is None:
                                padded_ring_first = {
                                    "N": N,
                                    "M": M,
                                    "rule": rule,
                                    "T": T,
                                    "target": i,
                                    "word": list(word),
                                    "padded_ring": got_ring,
                                    "ring_N": want_ring,
                                }

    return {
        "checks": checks,
        "failures": failures,
        "failure_examples": failure_examples,
        "slp_enumeration": {
            "max_g": 6,
            "counts_by_g": counts_by_g,
            "total": len(grammars),
            "n4_gaps": n4_gaps,
            "n8_gaps_count": len(n8_gaps),
            "min_gap_witness": min_gap_witness,
            "canonical_size_distribution_N8": {
                str(k): v for k, v in sorted(canonical_size_dist_N8.items())
            },
        },
        "shape_witnesses": shape_witnesses,
        "rejection_checks": rejection_checks,
        "rejection_failures": rejection_failures,
        "dyadic_small_checks": dyadic_checks,
        "padded_dyadic_infinite_failures": padded_inf_failures,
        "padded_dyadic_ring_mismatches": padded_ring_mismatches,
        "padded_dyadic_ring_first_witness": padded_ring_first,
    }


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------


def collect_checks() -> Dict[str, Any]:
    batteries = {
        "rule_and_affine_accumulation": check_rule_and_affine_accumulation,
        "boundary_separations": check_boundary_separations,
        "reflection_and_open_algorithms": check_reflection_and_open_algorithms,
        "ring_wrap_and_cancellation": check_ring_wrap_and_cancellation,
        "time_encoding": check_time_encoding,
        "periodic_reduction": check_periodic_reduction,
        "dyadic_scope_and_grammar_shapes": check_dyadic_scope_and_grammar_shapes,
    }
    out: Dict[str, Any] = {}
    total_checks = 0
    total_failures = 0
    for name, fn in batteries.items():
        res = fn()
        out[name] = res
        total_checks += res["checks"]
        total_failures += res["failures"]
    out["total"] = {"checks": total_checks, "failures": total_failures}
    return out
