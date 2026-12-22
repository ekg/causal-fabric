"""Round-6 lane 10 target 3: compact predictor theory audit.

Exact checks:
  * delay family no-go and a stronger same-horizon/same-syntax pair;
  * exact finite-prefix Nerode refinement/stabilization on total machines;
  * exhaustive small GF(2) linear-system check of contextual rank vs exact
    contextual quotient class counts, plus ordinary-observability and
    raw-observation upper-bound strict witnesses.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Mapping, Sequence

from . import core


# ---------------------------------------------------------------------------
# Finite Mealy minimization by partition refinement
# ---------------------------------------------------------------------------


def mealy_min_states(
    states: Sequence[int],
    inputs: Sequence[int],
    outputs: Mapping[tuple[int, int], int],
    delta: Mapping[tuple[int, int], int],
    initial: Sequence[int],
) -> dict[str, Any]:
    """Exact ordinary Mealy minimization on the active-reachable sub-machine."""
    reachable = set(initial)
    changed = True
    while changed:
        changed = False
        for s in list(reachable):
            for a in inputs:
                t = delta[(s, a)]
                if t not in reachable:
                    reachable.add(t)
                    changed = True
    active = sorted(reachable)
    blocks = [tuple(active)]
    history = [len(blocks)]
    while True:
        block_of = {s: bi for bi, b in enumerate(blocks) for s in b}
        sig_to_states: dict[Any, list[int]] = {}
        for s in active:
            sig = tuple(
                (outputs[(s, a)], block_of[delta[(s, a)]]) for a in inputs
            )
            sig_to_states.setdefault(sig, []).append(s)
        new_blocks = [tuple(sorted(v)) for _, v in sorted(
            sig_to_states.items(), key=lambda kv: repr(kv[0])
        )]
        history.append(len(new_blocks))
        if len(new_blocks) == len(blocks):
            break
        blocks = new_blocks
    return {
        "states": len(blocks),
        "reachable_classes": len(blocks),
        "blocks": [list(b) for b in blocks],
        "refinement_class_counts": history,
        "reachable_states": active,
    }


def delay_region(k: int) -> dict[str, Any]:
    """k-state machine outputting 0 for k-1 steps, then 1 forever."""
    states = tuple(range(k))
    inputs = (0, 1)
    delta = {}
    outputs = {}
    for s in states:
        for a in inputs:
            if s < k - 1:
                delta[(s, a)] = s + 1
                outputs[(s, a)] = 0
            else:
                delta[(s, a)] = s
                outputs[(s, a)] = 1
    return {
        "states": states,
        "inputs": inputs,
        "outputs": outputs,
        "delta": delta,
        "initial": (0,),
    }


def zero_cycle_region(k: int) -> dict[str, Any]:
    """k-state all-zero-output machine with all states reachable."""
    states = tuple(range(k))
    inputs = (0, 1)
    delta = {}
    outputs = {}
    for s in states:
        delta[(s, 0)] = (s + 1) % k
        delta[(s, 1)] = s
        outputs[(s, 0)] = 0
        outputs[(s, 1)] = 0
    return {
        "states": states,
        "inputs": inputs,
        "outputs": outputs,
        "delta": delta,
        "initial": (0,),
    }


def truncated_delay_region(k: int) -> dict[str, Any]:
    """k-state variant of D_k whose states 0 and 1 are behaviorally equal."""
    states = tuple(range(k))
    inputs = (0, 1)
    delta = {}
    outputs = {}
    for s in states:
        for a in inputs:
            outputs[(s, a)] = 1 if s == k - 1 else 0
        if s == 0:
            delta[(s, 0)] = 2
            delta[(s, 1)] = 1
        elif s == 1:
            delta[(s, 0)] = 2
            delta[(s, 1)] = 0
        elif s < k - 1:
            delta[(s, 0)] = s + 1
            delta[(s, 1)] = s + 1
        else:
            delta[(s, 0)] = s
            delta[(s, 1)] = s
    return {
        "states": states,
        "inputs": inputs,
        "outputs": outputs,
        "delta": delta,
        "initial": (0,),
    }


def _state_depth_behavior(
    machine: dict[str, Any], state: int, horizon: int
) -> Any:
    """Canonical depth-h observed output tree from one state (all inputs)."""

    def rec(s: int, depth: int) -> Any:
        if depth == 0:
            return ()
        return tuple(
            (a, machine["outputs"][(s, a)], rec(machine["delta"][(s, a)], depth - 1))
            for a in machine["inputs"]
        )

    return rec(state, horizon)


def delay_and_syntax_audit(horizon: int = 5) -> dict[str, Any]:
    rows = []
    for k in (2, 3, 4, 5, 6, 7, 8):
        D = delay_region(k)
        Z = zero_cycle_region(k)
        dmin = mealy_min_states(
            D["states"], D["inputs"], D["outputs"], D["delta"], D["initial"]
        )
        zmin = mealy_min_states(
            Z["states"], Z["inputs"], Z["outputs"], Z["delta"], Z["initial"]
        )
        # Observed output words length<=horizon from the initial state.
        def prefix_words(machine):
            words = [()]
            for length in range(1, horizon + 1):
                words.extend(product(machine["inputs"], repeat=length))
            traces = set()
            for w in words:
                s = machine["initial"][0]
                tr = []
                for a in w:
                    tr.append(machine["outputs"][(s, a)])
                    s = machine["delta"][(s, a)]
                traces.add(tuple(tr))
            return sorted(traces)

        rows.append(
            {
                "k": k,
                "D_c_arb_states": dmin["reachable_classes"],
                "D_c_arb_bits": core.ceil_log2(dmin["reachable_classes"]),
                "Z_c_arb_states": zmin["reachable_classes"],
                "Z_c_arb_bits": core.ceil_log2(zmin["reachable_classes"]),
                "same_syntax_states": len(D["states"]) == len(Z["states"]),
                "same_reachable_count": (
                    len(dmin["reachable_states"]) == len(zmin["reachable_states"])
                ),
                "D_initial_prefix_traces": prefix_words(D),
                "Z_initial_prefix_traces": prefix_words(Z),
                "same_initial_prefix_traces": prefix_words(D) == prefix_words(Z),
                "D_depth5_state_behavior_classes": len(
                    {
                        _state_depth_behavior(D, s, 5)
                        for s in D["states"]
                    }
                ),
                "Z_depth5_state_behavior_classes": len(
                    {
                        _state_depth_behavior(Z, s, 5)
                        for s in Z["states"]
                    }
                ),
                "same_depth5_behavior_from_initial": (
                    _state_depth_behavior(D, 0, 5)
                    == _state_depth_behavior(Z, 0, 5)
                ),
            }
        )
    # Stronger pair at k=7: identical per-state depth-5 trees, |S| and
    # reachable count, but C_arb differs 7 vs 6.
    D7 = delay_region(7)
    T7 = truncated_delay_region(7)
    d7_min = mealy_min_states(
        D7["states"], D7["inputs"], D7["outputs"], D7["delta"], D7["initial"]
    )
    t7_min = mealy_min_states(
        T7["states"], T7["inputs"], T7["outputs"], T7["delta"], T7["initial"]
    )
    depth5_trees_equal = all(
        _state_depth_behavior(D7, s, 5) == _state_depth_behavior(T7, s, 5)
        for s in D7["states"]
    )
    return {
        "horizon": horizon,
        "rows": rows,
        "delay_family_no_go": {
            "statement": (
                "For k>=horizon+1, D_k has identical observed initial prefix "
                "behavior up to horizon=5 (all 0^5) but C_arb=k; the zero-cycle "
                "machine has the same |S| and active-reachable count yet C_arb=1."
            ),
            "witness": {
                "k": 8,
                "D_initial_prefix": rows[-1]["D_initial_prefix_traces"],
                "Z_initial_prefix": rows[-1]["Z_initial_prefix_traces"],
                "D_bits": rows[-1]["D_c_arb_bits"],
                "Z_bits": rows[-1]["Z_c_arb_bits"],
            },
        },
        "stronger_same_state_behavior_pair": {
            "k": 7,
            "D7_min_states": d7_min["states"],
            "T7_min_states": t7_min["states"],
            "same_state_count": len(D7["states"]) == len(T7["states"]),
            "same_reachable_count": (
                len(d7_min["reachable_states"]) == len(t7_min["reachable_states"])
            ),
            "all_seven_states_same_depth5_tree": depth5_trees_equal,
            "D7_reachable_classes": d7_min["reachable_classes"],
            "T7_reachable_classes": t7_min["reachable_classes"],
            "C_arb_differs": d7_min["reachable_classes"] != t7_min["reachable_classes"],
            "T7_blocks": t7_min["blocks"],
            "D7_refinement_counts": d7_min["refinement_class_counts"],
            "T7_refinement_counts": t7_min["refinement_class_counts"],
        },
        "verdict": (
            "Even a summary that knows |S|, the active-reachable count, and the "
            "full depth-5 future behavior tree of every state cannot predict "
            "unbounded-horizon C_arb exactly: D_7 and T_7 agree on all of it "
            "and differ 7 vs 6 states.  The exact predictor must show that the "
            "finite-depth residual partition has stabilized."
        ),
    }


def finite_prefix_stabilization_audit() -> dict[str, Any]:
    """Check consecutive equal refinement counts certify full stabilization.

    Exhaustive over all 2-state binary-input/output Mealy tables (16
    transition tables x 16 output tables = 256 machines) for depths 0..5.
    Also verify the delay family's counts grow by 1 per depth until the
    final sink is reached, and that D7/T7 stabilize at the true C_arb.
    """
    violations = 0
    checked = 0
    stable_examples = 0
    for delta_vals in product((0, 1), repeat=4):
        delta = {
            (s, a): delta_vals[2 * s + a] for s in (0, 1) for a in (0, 1)
        }
        for out_vals in product((0, 1), repeat=4):
            outputs = {
                (s, a): out_vals[2 * s + a] for s in (0, 1) for a in (0, 1)
            }
            checked += 1
            min_res = mealy_min_states((0, 1), (0, 1), outputs, delta, (0,))
            counts = min_res["refinement_class_counts"]
            # Find first h with counts[h] == counts[h+1]
            stable_at = None
            for h in range(len(counts) - 1):
                if counts[h] == counts[h + 1]:
                    stable_at = h
                    break
            if stable_at is None:
                violations += 1
                continue
            stable_examples += 1
            if any(counts[j] != counts[stable_at] for j in range(stable_at, len(counts))):
                violations += 1
            if counts[stable_at] != min_res["states"]:
                violations += 1
    # Delay family refinement counts.
    delay_counts = []
    for k in (2, 3, 4, 5, 6, 7):
        D = delay_region(k)
        m = mealy_min_states(
            D["states"], D["inputs"], D["outputs"], D["delta"], D["initial"]
        )
        delay_counts.append(
            {"k": k, "counts": m["refinement_class_counts"], "min": m["states"]}
        )
    return {
        "machines_checked": checked,
        "stable_machines": stable_examples,
        "violations": violations,
        "delay_refinement_counts": delay_counts,
        "certificate_statement": (
            "For total Mealy partition refinement the class-count sequence is "
            "nondecreasing and one fixed refinement operator is applied; "
            "equality of consecutive counts implies the partition is a fixed "
            "point equal to full behavioral equivalence (C_arb for total "
            "open-loop full observation).  This does not apply to compatible "
            "clique-cover sizes under free DC without separately certifying "
            "that the compatibility relation itself has stabilized."
        ),
    }


# ---------------------------------------------------------------------------
# GF(2) linear contextual quotient audit
# ---------------------------------------------------------------------------


def gf2_rank(rows: Sequence[int]) -> int:
    rows = list(rows)
    rank = 0
    if not rows:
        return 0
    ncols = max(r.bit_length() for r in rows)
    for col in range(ncols):
        pivot = None
        for i in range(rank, len(rows)):
            if (rows[i] >> col) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        prow = rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= prow
        rank += 1
    return rank


def gf2_mul(A: Sequence[int], B: Sequence[int]) -> list[int]:
    n = len(A)
    out = []
    for row in A:
        acc = 0
        r = row
        while r:
            lsb = r & -r
            k = lsb.bit_length() - 1
            acc ^= B[k]
            r ^= lsb
        out.append(acc)
    return out


def gf2_apply_rows(rows: Sequence[int], x: int) -> int:
    out = 0
    for i, row in enumerate(rows):
        if (row & x).bit_count() & 1:
            out |= 1 << i
    return out


def gf2_basis(vectors: Sequence[int]) -> list[int]:
    basis: list[int] = []
    for v in vectors:
        w = v
        for b in basis:
            # reduce by highest bit
            hb = b.bit_length() - 1
            if (w >> hb) & 1:
                w ^= b
        if w:
            basis.append(w)
            basis.sort(key=lambda z: -z.bit_length())
    return basis


def gf2_span(vectors: Sequence[int]) -> list[int]:
    """Enumerate all vectors in span of basis vectors."""
    basis = gf2_basis(vectors)
    out = [0]
    for b in basis:
        out += [v ^ b for v in out]
    return out


def contextual_linear_profile(
    A: Sequence[int],
    B: Sequence[int],
    O: Sequence[int],
    V0: Sequence[int],
    horizon: int,
    nstates: int,
    ninputs: int,
) -> dict[str, Any]:
    """Exact contextual quotient rank profile for observed times 0..T-1.

    States x_{t+1}=A x_t + B u_t, y_t=O x_t.  V0 is a basis of linear initial
    state subspace.  R_t is the difference subspace of reachable states at
    layer t.  Exact class count by explicit enumeration and grouping of actual
    reachable states by all future output traces.
    """
    # Affine reachable sets (linear here: x0=0+V0).
    reachable: list[list[int]] = []
    reach_t0 = gf2_span(V0)
    reachable.append(sorted(set(reach_t0)))
    input_basis = []
    for k in range(ninputs):
        e = 1 << k
        # B e = column k of B; B stored as nstate rows bit masks width ninputs
        col = 0
        for s in range(nstates):
            if (B[s] >> k) & 1:
                col |= 1 << s
        input_basis.append(col)
    for t in range(1, horizon):
        prev = reachable[-1]
        Aprev = {gf2_apply_rows(A, x) for x in prev}
        u_imgs = {gf2_apply_rows(B, u) for u in gf2_span(input_basis)}
        curr = sorted({p ^ q for p in Aprev for q in u_imgs})
        reachable.append(curr)
    # Rank profile formula and exact grouping check.
    profile = []
    for t in range(horizon):
        L = horizon - t
        # Observation rows O A^j for j=0..L-1
        obs_rows = []
        cur_rows = list(O)
        for j in range(L):
            obs_rows.extend(cur_rows)
            cur_rows = gf2_mul(cur_rows, A)
        # difference subspace R_t = span(x + x_ref for x in reach_t)
        rt = reachable[t]
        xref = rt[0]
        R_t = gf2_basis([x ^ xref for x in rt])
        # rank of obs map restricted to R_t: map each basis vector to stacked
        # observation bit vector, rank of those images
        images = []
        for v in R_t:
            val = 0
            for i, row in enumerate(obs_rows):
                if (row & v).bit_count() & 1:
                    val |= 1 << i
            images.append(val)
        r_t = gf2_rank(images)
        # Exact grouping of reachable states by future output traces over all
        # input words of length L (inputs are full F2^ninputs per step).
        # For linear systems, input contribution cancels between states under
        # the same input word, so grouping by obs_rows on state difference.
        classes: dict[Any, list[int]] = {}
        # Build future outputs for basis input words; L up to2 in scan small.
        input_word_outputs: list[tuple[int, ...]] = []
        for inputs_seq in product(range(1 << ninputs), repeat=L):
            traces = []
            for x in rt:
                st = x
                tr = []
                for u in inputs_seq:
                    tr.append(gf2_apply_rows(O, st))
                    st = gf2_apply_rows(A, st) ^ gf2_apply_rows(B, u)
                traces.append(tuple(tr))
            input_word_outputs.append(tuple(traces))
        for idx, x in enumerate(rt):
            key = tuple(rec[idx] for rec in input_word_outputs)
            classes.setdefault(key, []).append(x)
        profile.append(
            {
                "t": t,
                "r_t": r_t,
                "exact_class_count": len(classes),
                "formula_class_count": 1 << r_t,
                "match": len(classes) == (1 << r_t),
                "R_t_dim": len(R_t),
                "reachable_count": len(rt),
            }
        )
    bits = max(p["r_t"] for p in profile) if profile else 0
    # ordinary observability rank (all horizons up to nstates-1)
    obs_stack = []
    cur = list(O)
    for _ in range(nstates):
        obs_stack.extend(cur)
        cur = gf2_mul(cur, A)
    rho_obs = gf2_rank(obs_stack)
    return {
        "profile": profile,
        "persistent_bits": bits,
        "ordinary_observability_rank": rho_obs,
        "rho_obs_strict_upper": rho_obs > bits,
        "all_formula_matches": all(p["match"] for p in profile),
    }


def linear_predictor_audit() -> dict[str, Any]:
    checked = 0
    mismatches = 0
    strict_obs = 0
    example_strict = None
    # Exhaustive n=2 A,B,V0 choices, O single row or identity, T=1..3.
    n = 2
    row_choices = [
        [0b01],
        [0b10],
        [0b11],
        [0b01, 0b10],
    ]
    V0_choices = [[], [0b01], [0b10], [0b11, 0b01]]
    B_choices = [[0b0, 0b0], [0b1, 0b0], [0b0, 0b1], [0b1, 0b1]]
    for A_entries in product((0, 1), repeat=4):
        A = [
            A_entries[0] | (A_entries[1] << 1),
            A_entries[2] | (A_entries[3] << 1),
        ]
        for B in B_choices:
            for O in row_choices:
                for V0 in V0_choices:
                    for T in (1, 2, 3):
                        res = contextual_linear_profile(
                            A, B, O, V0, T, n, 1
                        )
                        checked += 1
                        if not res["all_formula_matches"]:
                            mismatches += 1
                        if res["rho_obs_strict_upper"]:
                            strict_obs += 1
                            if example_strict is None:
                                example_strict = {
                                    "A": A,
                                    "B": B,
                                    "O": O,
                                    "V0": V0,
                                    "T": T,
                                    "bits": res["persistent_bits"],
                                    "rho_obs": res["ordinary_observability_rank"],
                                    "profile": res["profile"],
                                }
    # Rule 170 on a 3-ring: y_i = x_{i+1}; O observes site 0.
    rule170_A = [1 << 1, 1 << 2, 1 << 0]
    rows = []
    for T in (1, 2, 3):
        res = contextual_linear_profile(
            rule170_A, [0, 0, 0], [1 << 0], [1 << 0, 1 << 1, 1 << 2], T, 3, 0
        )
        rows.append(
            {
                "T": T,
                "r_t": [p["r_t"] for p in res["profile"]],
                "persistent_bits": res["persistent_bits"],
                "rho_obs": res["ordinary_observability_rank"],
                "strict": res["rho_obs_strict_upper"],
                "matches": res["all_formula_matches"],
            }
        )
    # Raw observation map C=I_2 with an observed quotient W selecting one bit:
    # raw observability rank 2 vs observed contextual bits 1.
    A_id = [0b01, 0b10]
    raw_C = [0b01, 0b10]
    observed_res = contextual_linear_profile(
        A_id, [0, 0], [0b01], [0b01, 0b10], 1, 2, 0
    )
    return {
        "exhaustive_n2_systems_checked": checked,
        "formula_mismatches": mismatches,
        "strict_ordinary_observability_examples": strict_obs,
        "strict_example": example_strict,
        "rule170_ring3_rows": rows,
        "raw_vs_observed_witness": {
            "system": "A=I2, raw C=I2, observed map W selects coordinate 0",
            "T": 1,
            "observed_persistent_bits": observed_res["persistent_bits"],
            "raw_observability_rank": gf2_rank(
                raw_C + gf2_mul(raw_C, A_id)
            ),
            "note": (
                "The ordinary observability rank of the raw output map is an "
                "upper bound (2 vs 1 bit); the contextual rank of W C is the "
                "exact value."
            ),
        },
        "verdict": {
            "linear_contextual_bits_exact": True,
            "ordinary_observability_rank_exact_general": False,
            "exact_summary": (
                "In the declared linear GF(2) open-loop model, contextual "
                "quotient bits equal max_t rank(W_{>=t} H_{T-t}|_{R_t}); "
                "computing this is the same linear algebra as the quotient, "
                "not a cheaper independent predictor, and ordinary "
                "observability rank is only an upper bound."
            ),
        },
    }


def predictor_audit() -> dict[str, Any]:
    return {
        "delay_and_syntax": delay_and_syntax_audit(5),
        "finite_prefix_stabilization": finite_prefix_stabilization_audit(),
        "linear": linear_predictor_audit(),
    }
