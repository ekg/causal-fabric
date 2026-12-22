"""Finite ring atlas: case generation, screened details, and linear scaling."""

import hashlib
import json
import math
import time

import numpy as np

from .gf2 import poly_gcd, ring_pow
from .rules import (
    SCREEN_RULES,
    AFFINE_RULES,
    LINEAR_RULES,
    affine_operator,
    evolve_tables,
    rule_kind,
    shift_poly_record,
    time_poly,
)
from .classical import classical_stats_affine, classical_stats_from_table
from .tensors import (
    MODULAR_PRIME,
    TOL_SWEEP,
    finer_port_profile,
    flatten_cut_profile,
    linear_cut_log2_rank,
    linear_graph_code_basis,
    linear_party_cut_profile,
    make_blocks,
    mpo_bond_dimensions_linear,
    mpo_bond_dimensions_nonlinear,
    nonlinear_stabilizer_unavailable,
    party_coords,
    stabilizer_counts,
    tensor_rank_cost_interval,
)


def balanced_sizes(n):
    q, r = divmod(n, 3)
    sizes = [q, q, q]
    for i in range(r):
        sizes[i] += 1
    return tuple(sizes)


def _is_power_of_two(t):
    return t > 0 and (t & (t - 1)) == 0


def case_families(n, t, sizes, offset, reflection):
    labels = []
    if _is_power_of_two(t):
        labels.append("t_power_of_two")
    else:
        labels.append("t_nonpower")
    pm1 = None
    if _is_power_of_two(t + 1):
        pm1 = f"2^{int(math.log2(t + 1))}-1"
    elif t >= 3 and _is_power_of_two(t - 1):
        pm1 = f"2^{int(math.log2(t - 1))}+1"
    if pm1 is not None:
        labels.append("t_power_of_two_pm1")
    if n > 3 * t:
        labels.append("pre_wraparound_N_gt_3t")
    if n == 3 * t:
        labels.append("N_eq_3t")
    elif abs(n - 3 * t) <= 2:
        labels.append("N_near_3t")
    if t == n:
        labels.append("t_eq_N")
    if len(set(sizes)) > 1:
        labels.append("unequal_blocks")
    else:
        labels.append("balanced_blocks")
    if offset % n != 0:
        labels.append("output_offset")
    if reflection:
        labels.append("reflection")
    ratio = n / float(t)
    if ratio >= 3:
        labels.append("aspect_ge_3")
    elif ratio >= 2:
        labels.append("aspect_2_to_3")
    elif ratio >= 1:
        labels.append("aspect_1_to_2")
    else:
        labels.append("aspect_lt_1")
    return labels, ratio


def stable_hash_json(obj):
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def _round_list(vals, digits=10):
    return [round(float(v), digits) for v in vals]


def _compact_spectrum(prof, digits=10):
    spec = prof.get("spectrum")
    if not spec:
        return None
    return {
        k: v
        for k, v in spec.items()
        if k
        in (
            "spectrum_evidence",
            "flat",
            "flat_deviation",
            "rank",
            "exact_squared_value",
            "tolerances",
            "ranks_at_tolerances",
            "rank_stable_across_tolerances",
            "matches_exact_rank",
            "trace_normalized",
        )
    } | {
        "normalized_squared_spectrum": (
            _round_list(spec["normalized_squared_spectrum"], digits)
            if spec.get("normalized_squared_spectrum") is not None
            else None
        )
    }


def run_case(
    rule,
    n,
    t,
    sizes,
    offset=0,
    reflection=0,
    ys=None,
    exact=True,
    compute_spectra=True,
    max_exact_active=64,
    mpo_exact=True,
    mpo_max_exact_active=None,
    compute_mpo=True,
    compute_finer=False,
    finer_full=False,
    seed=20241222,
    include_shift_poly=True,
    include_stabilizer=True,
):
    """Compute one atlas row for (rule, N, t, blocks, frame).

    For affine rules uses exact packed GF(2) linear algebra (poly(N,log t);
    suitable for N beyond enumeration).  For nonlinear rules uses sparse 2^N
    table enumeration and flattened Gram matrices; dense 4^N is never built.
    """
    kind = rule_kind(rule)
    sizes = tuple(int(s) for s in sizes)
    in_blocks, out_blocks = make_blocks(n, sizes, offset=offset, reflection=reflection)
    families, aspect_ratio = case_families(n, t, sizes, offset, reflection)
    case_id = (
        f"N{n}_t{t}_b{sizes[0]}-{sizes[1]}-{sizes[2]}_"
        f"off{offset}_ref{int(reflection)}_r{int(rule)}"
    )
    row = {
        "case_id": case_id,
        "rule": int(rule),
        "rule_class": kind["class"],
        "rule_params": kind["params"],
        "N": int(n),
        "t": int(t),
        "t_binary": bin(int(t))[2:],
        "popcount_t": int(bin(int(t)).count("1")),
        "blocks": list(sizes),
        "output_offset": int(offset),
        "output_reflection": int(reflection),
        "aspect_ratio_N_over_t": float(aspect_ratio),
        "families": families,
        "input_blocks": in_blocks,
        "output_blocks": out_blocks,
    }

    if kind["affine"]:
        f_rows, shift_mask = affine_operator(rule, n, t)
        c_rows = linear_graph_code_basis(f_rows, n)
        party_cuts = []
        for p in range(3):
            prof = linear_party_cut_profile(
                f_rows, n, in_blocks, out_blocks, p, c_rows=c_rows
            )
            if compute_spectra:
                prof["spectrum"] = _compact_spectrum(prof, digits=10)
            else:
                prof["spectrum"] = None
                prof["normalized_squared_spectrum"] = None
            party_cuts.append(prof)
        classical = classical_stats_affine(f_rows, n, in_blocks, out_blocks)
        stab = (
            stabilizer_counts(f_rows, n, in_blocks, out_blocks, c_rows=c_rows)
            if include_stabilizer
            else {"defined": False, "reason": "stabilizer counts not requested"}
        )
        if compute_mpo:
            mpo = mpo_bond_dimensions_linear(f_rows, n)
        else:
            mpo = {"bond_dimensions": None, "cuts": [], "evidence": "not_computed"}
        shift_rec = (
            shift_poly_record(rule, n, t, seed=seed)
            if include_shift_poly
            else {"defined": False, "reason": "not requested"}
        )
        # For linear/affine maps the shift polynomial record is exact; for
        # affine constant rules the linear part drives entropy/rank counts.
        shift_rec["defined"] = True
        row["method"] = {
            "kind": "packed_gf2_linear_algebra",
            "table_enumerated": bool(ys is not None),
            "sparse_table_terms_if_enumerated": int(1 << n),
            "affine_shift_hex": hex(shift_mask),
            "f_rows_hex": [hex(v) for v in f_rows],
            "f_rows_sha256": stable_hash_json(f_rows),
        }
        row["memory"] = {
            "method": "packed GF(2) bitsets; no 2^N table required",
            "enumeration_terms_exponent": int(n),
            "dense_4N_entries_exponent": int(2 * n),
            "max_active_gram_bytes": 0,
        }
    else:
        if ys is None:
            ys = evolve_tables(rule, n, t)[t]
    if not kind["affine"]:
        ys = np.asarray(ys, dtype=np.int64)
        party_cuts = []
        max_gram_bytes = 0
        max_basis_dim = 0
        for p in range(3):
            coords = party_coords(in_blocks, out_blocks, p, n)
            prof = flatten_cut_profile(
                ys,
                n,
                coords,
                exact=exact,
                max_exact_active=max_exact_active,
                compute_spectrum=compute_spectra,
                prime=MODULAR_PRIME,
            )
            prof["party"] = ("A", "B", "C")[p]
            prof["coords"] = coords
            mem = prof.get("memory", {})
            max_gram_bytes = max(
                max_gram_bytes,
                int(mem.get("active_gram_bytes", mem.get("gram_bytes_estimate", 0))),
            )
            max_basis_dim = max(max_basis_dim, int(mem.get("basis_dim_smaller_side", 0)))
            if "spectrum" in prof:
                prof["spectrum"] = _compact_spectrum(prof, digits=10)
            party_cuts.append(prof)
        classical = classical_stats_from_table(ys, n, in_blocks, out_blocks)
        stab = (
            nonlinear_stabilizer_unavailable(rule)
            if include_stabilizer
            else {"defined": False, "reason": "not requested"}
        )
        if compute_mpo:
            mpo = mpo_bond_dimensions_nonlinear(
                ys,
                n,
                exact=mpo_exact,
                max_exact_active=(
                    max_exact_active
                    if mpo_max_exact_active is None
                    else mpo_max_exact_active
                ),
                compute_spectrum=False,
                prime=MODULAR_PRIME,
            )
            for cut in mpo["cuts"]:
                max_gram_bytes = max(
                    max_gram_bytes,
                    int(cut.get("memory", {}).get("active_gram_bytes", 0)),
                )
                max_basis_dim = max(
                    max_basis_dim,
                    int(cut.get("memory", {}).get("basis_dim_smaller_side", 0)),
                )
        else:
            mpo = {"bond_dimensions": None, "cuts": [], "evidence": "not_computed"}
        shift_rec = {
            "defined": False,
            "reason": "rule is nonlinear; no GF(2) shift polynomial",
        }
        row["method"] = {
            "kind": "sparse_2^N_table_instance",
            "table_enumerated": True,
            "sparse_table_terms": int(1 << n),
            "ys_sha256": hashlib.sha256(np.asarray(ys, dtype=np.int64).tobytes()).hexdigest(),
        }
        row["memory"] = {
            "method": "sparse 2^N coordinates; compressed active Gram matrices only",
            "sparse_terms": int(1 << n),
            "dense_4N_entries_exponent": int(2 * n),
            "max_basis_dim_smaller_side": int(max_basis_dim),
            "max_active_gram_bytes": int(max_gram_bytes),
        }

    cost = tensor_rank_cost_interval(n, party_cuts, mpo, stab)
    row["party_cuts"] = party_cuts
    row["classical"] = classical
    row["mpo"] = mpo
    row["stabilizer"] = stab
    row["cost_interval"] = cost
    row["shift_poly"] = shift_rec
    if compute_finer:
        if kind["affine"]:
            row["finer_ports"] = finer_port_profile(
                None,
                n,
                in_blocks,
                out_blocks,
                f_rows=f_rows,
                affine=True,
                full=finer_full,
            )
        else:
            row["finer_ports"] = finer_port_profile(
                ys,
                n,
                in_blocks,
                out_blocks,
                f_rows=None,
                affine=False,
                full=finer_full or (2 * n <= 8),
                exact=exact,
            )
    return row


# ---------------------------------------------------------------------------
# Curated case families
# ---------------------------------------------------------------------------


def detailed_specs():
    """Return sorted unique (N,t,sizes,offset,reflection) specs for screened atlas."""
    specs = set()

    def add(n, t, sizes=None, offset=0, reflection=0):
        if sizes is None:
            sizes = balanced_sizes(n)
        specs.add((int(n), int(t), tuple(sizes), int(offset) % int(n), int(reflection) % 2))

    # Small exact core: N=3,6,9 and t=1..N.
    for n in (3, 6, 9):
        for t in range(1, n + 1):
            add(n, t)
    # Output offsets and reflections (frame ablation).
    for t in (1,):
        for off in range(3):
            add(3, t, offset=off)
            add(3, t, offset=off, reflection=1)
    for t in (1, 2, 3, 6):
        for off in (1, 2, 3):
            add(6, t, offset=off)
        for off in (0, 1, 2):
            add(6, t, offset=off, reflection=1)
    for t in (1, 3, 6):
        for off in (1, 3):
            add(9, t, offset=off)
        for off in (0, 1):
            add(9, t, offset=off, reflection=1)
    # Unequal contiguous blocks.
    for t in (1, 2, 3, 6):
        add(6, t, sizes=(1, 2, 3))
    for t in (1, 2):
        add(6, t, sizes=(1, 1, 4))
    for t in (1, 3, 4):
        add(9, t, sizes=(2, 3, 4))
    add(9, 3, sizes=(1, 4, 4))
    for t in (1, 2):
        add(9, t, sizes=(1, 1, 7))
    add(9, 3, sizes=(2, 3, 4), offset=1)

    # Non-multiple-of-three sizes, pre-wraparound, aspect ratios.
    for t in (1, 2, 3):
        add(7, t)
    for t in (1, 2, 3, 4, 8):
        add(8, t)
    for t in (1, 2, 3, 4, 5):
        add(10, t)
    for t in (1, 2, 3, 4, 5, 6, 7, 8):
        add(12, t)
    add(12, 3, sizes=(3, 4, 5))
    add(12, 4, sizes=(3, 4, 5))
    for off in (1, 2, 4):
        add(12, 4, offset=off)
    add(12, 4, offset=1, reflection=1)
    return sorted(specs)


def linear_scaling_specs():
    """Curated (N,t,offset,reflection) grid for exact linear-rule scaling."""
    specs = set()

    def add(n, t, offset=0, reflection=0):
        specs.add((int(n), int(t), int(offset) % int(n), int(reflection) % 2))

    # N = 3t with t a power of two, up to N = 48 (2^48 cannot be enumerated).
    for t in (1, 2, 4, 8, 16):
        add(3 * t, t)
    # Full t=1..N sweep at N=9; selected t at N=12,15,24,33,48.
    for t in range(1, 10):
        add(9, t)
    for t in (1, 2, 3, 4, 5, 7, 8):
        add(12, t)
    for t in (3, 5, 7, 15):
        add(15, t)
    for t in (4, 6, 7, 8, 12, 15, 16, 24):
        add(24, t)
    for t in (9, 11, 15, 16, 17, 33):
        add(33, t)
    for t in (8, 12, 15, 16, 17, 24, 32, 48):
        add(48, t)
    # Output frame variants at N=12,t=4 (N=3t).
    for off in (1, 2, 3, 6):
        add(12, 4, offset=off)
    add(12, 4, offset=1, reflection=1)
    return sorted(specs)


def run_detailed_atlas(rules=SCREEN_RULES, seed=20241222, progress=False):
    """Run curated detailed atlas for the supplied rules."""
    specs = detailed_specs()
    rows = []
    for rule in rules:
        # Group by N to reuse sparse evolution tables for nonlinear rules.
        kind = rule_kind(rule)
        ns = sorted({s[0] for s in specs})
        for n in ns:
            max_t = max(s[1] for s in specs if s[0] == n)
            tabs = None if kind["affine"] else evolve_tables(rule, n, max_t)
            for t in sorted({s[1] for s in specs if s[0] == n}):
                ys = None if kind["affine"] else tabs[t]
                for spec in sorted(s for s in specs if s[0] == n and s[1] == t):
                    n2, t2, sizes, off, ref = spec
                    row = run_case(
                        rule,
                        n2,
                        t2,
                        sizes,
                        offset=off,
                        reflection=ref,
                        ys=ys,
                        exact=True,
                        compute_spectra=True,
                        max_exact_active=64,
                        mpo_exact=True,
                        compute_mpo=True,
                        compute_finer=False,
                        seed=seed,
                    )
                    rows.append(row)
                    if progress:
                        print(
                            f"  detailed {row['case_id']} "
                            f"img={row['classical']['image_size']} "
                            f"cuts={[p['rank'] for p in row['party_cuts']]}",
                            flush=True,
                        )
    return rows


def run_all256_enumeration(
    ns=(3, 6, 9),
    rules=tuple(range(256)),
    exact_party=True,
    compute_spectra=True,
    compute_mpo=True,
    mpo_exact_mode="auto",
    seed=20241222,
    progress=False,
):
    """Enumerate all 256 elementary rules on N=3,6,9, t=1..N (equal blocks)."""
    rows = []
    for n in ns:
        sizes = balanced_sizes(n)
        max_t = n
        for rule in rules:
            kind = rule_kind(rule)
            tabs = None if kind["affine"] else evolve_tables(rule, n, max_t)
            for t in range(1, max_t + 1):
                ys = None if kind["affine"] else tabs[t]
                row = run_case(
                    rule,
                    n,
                    t,
                    sizes,
                    offset=0,
                    reflection=0,
                    ys=ys,
                    exact=exact_party,
                    compute_spectra=compute_spectra,
                    max_exact_active=64,
                    mpo_exact=(mpo_exact_mode != "modular"),
                    mpo_max_exact_active=64,
                    compute_mpo=compute_mpo,
                    compute_finer=False,
                    seed=seed,
                    include_shift_poly=True,
                )
                rows.append(row)
            if progress and rule % 32 == 31:
                print(f"  enumerate N={n} rules through {rule}", flush=True)
    return rows


def run_linear_scaling(
    rules=LINEAR_RULES,
    specs=None,
    seed=20241222,
    progress=False,
):
    """Exact packed GF(2) atlas for linear rules far beyond 2^N enumeration."""
    if specs is None:
        specs = linear_scaling_specs()
    rows = []
    factor_cache = {}

    def cached_factor_record(poly):
        key = (int(poly), int(seed))
        if key not in factor_cache:
            # factor_poly imported lazily via shift record helper structure
            from .gf2 import factor_poly
            factor_cache[key] = (
                []
                if poly == 0
                else [
                    {
                        "poly_hex": hex(int(p)),
                        "degree": int(p).bit_length() - 1,
                        "multiplicity": int(m),
                    }
                    for p, m in factor_poly(poly, seed=seed)
                ]
            )
        return factor_cache[key]

    from .rules import one_step_poly
    for rule in rules:
        for n, t, off, ref in specs:
            sizes = balanced_sizes(n)
            in_blocks, out_blocks = make_blocks(n, sizes, offset=off, reflection=ref)
            families, aspect_ratio = case_families(n, t, sizes, off, ref)
            f_rows, shift_mask = affine_operator(rule, n, t)
            c_rows = linear_graph_code_basis(f_rows, n)
            party_cuts = [
                linear_party_cut_profile(
                    f_rows, n, in_blocks, out_blocks, p, c_rows=c_rows
                )
                for p in range(3)
            ]
            classical = classical_stats_affine(f_rows, n, in_blocks, out_blocks)
            stab = stabilizer_counts(f_rows, n, in_blocks, out_blocks, c_rows=c_rows)
            mpo = mpo_bond_dimensions_linear(f_rows, n)
            cost = tensor_rank_cost_interval(n, party_cuts, mpo, stab)
            p1 = time_poly(rule, n, t)[0]
            modulus = (1 << n) | 1
            gcd_poly = poly_gcd(p1, modulus)
            gcd_degree = int(gcd_poly.bit_length() - 1) if gcd_poly else 0
            shift_rec = {
                "defined": True,
                "one_step_poly_hex": hex(one_step_poly(rule, n)),
                "time_poly_hex": hex(p1),
                "time_binary": bin(int(t))[2:],
                "popcount_time": int(bin(int(t)).count("1")),
                "gcd_with_modulus_degree": gcd_degree,
                "output_rank_gf2": int(n - gcd_degree),
                "modulus_factors": cached_factor_record(modulus),
                "time_poly_factors": cached_factor_record(p1),
                "time_poly_zero": p1 == 0,
            }
            case_id = (
                f"linear_N{n}_t{t}_b{sizes[0]}-{sizes[1]}-{sizes[2]}_"
                f"off{off}_ref{ref}_r{int(rule)}"
            )
            row = {
                "case_id": case_id,
                "rule": int(rule),
                "rule_class": "linear",
                "rule_params": rule_kind(rule)["params"],
                "N": int(n),
                "t": int(t),
                "t_binary": shift_rec["time_binary"],
                "popcount_t": shift_rec["popcount_time"],
                "blocks": list(sizes),
                "output_offset": int(off),
                "output_reflection": int(ref),
                "aspect_ratio_N_over_t": float(aspect_ratio),
                "families": families,
                "input_blocks": in_blocks,
                "output_blocks": out_blocks,
                "method": {
                    "kind": "packed_gf2_polynomial_linear_algebra",
                    "table_enumerated": False,
                    "enumeration_terms_exponent": int(n),
                    "affine_shift_hex": hex(shift_mask),
                    "f_rows_sha256": stable_hash_json(f_rows),
                },
                "party_cuts": party_cuts,
                "classical": classical,
                "mpo": mpo,
                "stabilizer": stab,
                "cost_interval": cost,
                "shift_poly": shift_rec,
                "memory": {
                    "method": "O(N^2) packed GF(2) bitsets; no 2^N enumeration",
                    "enumeration_terms_exponent": int(n),
                    "dense_4N_entries_exponent": int(2 * n),
                    "max_active_gram_bytes": 0,
                },
            }
            rows.append(row)
            if progress:
                print(
                    f"  linear {case_id} cutlog2={[p['log2_rank_exact'] for p in party_cuts]} "
                    f"g={stab['g']} sum_e={stab['e_AB']+stab['e_BC']+stab['e_CA']}",
                    flush=True,
                )
    return rows


# ---------------------------------------------------------------------------
# Top-level workers for deterministic parallel generation.
# ---------------------------------------------------------------------------


def detailed_rule_worker(args):
    rule, seed = args
    return run_detailed_atlas(rules=(rule,), seed=seed, progress=False)


def enum_rule_worker(args):
    rule, ns, seed = args
    rows = []
    for n in ns:
        sizes = balanced_sizes(n)
        kind = rule_kind(rule)
        tabs = None if kind["affine"] else evolve_tables(rule, n, n)
        for t in range(1, n + 1):
            ys = None if kind["affine"] else tabs[t]
            rows.append(
                run_case(
                    rule,
                    n,
                    t,
                    sizes,
                    offset=0,
                    reflection=0,
                    ys=ys,
                    exact=True,
                    compute_spectra=True,
                    max_exact_active=64,
                    mpo_exact=True,
                    mpo_max_exact_active=64,
                    compute_mpo=True,
                    compute_finer=False,
                    seed=seed,
                    include_shift_poly=True,
                )
            )
    return rows


def linear_rule_worker(args):
    rule, specs, seed = args
    return run_linear_scaling(rules=(rule,), specs=specs, seed=seed, progress=False)
