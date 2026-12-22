"""Independent adversarial checks for partial-observation / don't-care minimization."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .core import block_step, ceil_log2, final_label, trace_label, ring_step


# ---------------------------------------------------------------------------
# Free-DC Mealy specification: total transitions, per-(state,input) output DC wildcard
# ---------------------------------------------------------------------------

DC = None


@dataclass(frozen=True)
class DCSpec:
    name: str
    states: Tuple[int, ...]
    inputs: Tuple[int, ...]
    outputs: Tuple[int, ...]
    transition: Dict[Tuple[int, int], int]
    output: Dict[Tuple[int, int], Optional[int]]
    initial: Tuple[int, ...]


def compatibility_matrix(spec: DCSpec) -> Dict[Tuple[int, int], bool]:
    n = len(spec.states)
    comp = {(p, q): True for p in range(n) for q in range(n)}
    changed = True
    while changed:
        changed = False
        for p in range(n):
            for q in range(p + 1, n):
                if not comp[(p, q)]:
                    continue
                ok = True
                for a in spec.inputs:
                    op = spec.output[(p, a)]
                    oq = spec.output[(q, a)]
                    if op is not None and oq is not None and op != oq:
                        ok = False
                        break
                    pn = spec.transition[(p, a)]
                    qn = spec.transition[(q, a)]
                    if not comp[(min(pn, qn), max(pn, qn))]:
                        ok = False
                        break
                if not ok:
                    comp[(p, q)] = comp[(q, p)] = False
                    changed = True
    return comp


def min_closed_cover(spec: DCSpec, collect_all: bool = False):
    n = len(spec.states)
    comp = compatibility_matrix(spec)
    subsets = []
    for mask in range(1, 1 << n):
        elems = [i for i in range(n) if (mask >> i) & 1]
        if all(comp[(p, q)] for p, q in combinations(elems, 2)):
            succ = []
            for a in spec.inputs:
                succ.append({spec.transition[(s, a)] for s in elems})
            subsets.append((mask, set(elems), succ))
    best_k = None
    covers = []
    for k in range(1, n + 1):
        found = []
        for choice in combinations(range(len(subsets)), k):
            sel = [subsets[i] for i in choice]
            union = 0
            for mask, _, _ in sel:
                union |= mask
            if union != (1 << n) - 1:
                continue
            ok = True
            for _, _, succs in sel:
                for nxt in succs:
                    if not nxt:
                        continue
                    if not any(nxt <= es2 for _, es2, _ in sel):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                found.append(tuple(s[0] for s in sel))
        if found:
            best_k = k
            covers = found
            break
    return {
        "min_states": best_k,
        "min_bits": ceil_log2(best_k) if best_k else None,
        "covers": covers if collect_all else covers[:1],
    }


def min_partition_quotient(spec: DCSpec):
    n = len(spec.states)
    comp = compatibility_matrix(spec)

    def partitions(n):
        arr = [0] * n

        def rec(i, m):
            if i == n:
                yield tuple(arr)
                return
            for v in range(m):
                arr[i] = v
                yield from rec(i + 1, m)
            arr[i] = m
            yield from rec(i + 1, m + 1)

        if n == 0:
            yield ()
        else:
            yield from rec(1, 1)

    best = n + 1
    best_parts = []
    failures = []
    for p in partitions(n):
        k = max(p) + 1
        if k > best:
            continue
        ok = True
        for s in range(n):
            for t in range(s + 1, n):
                if p[s] == p[t] and not comp[(s, t)]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            failures.append(p)
            continue
        for s in range(n):
            for t in range(s + 1, n):
                if p[s] != p[t]:
                    continue
                for a in spec.inputs:
                    if p[spec.transition[(s, a)]] != p[spec.transition[(t, a)]]:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            failures.append(p)
            continue
        if k < best:
            best = k
            best_parts = [p]
        elif k == best:
            best_parts.append(p)
    return {
        "min_states": best,
        "min_bits": ceil_log2(best),
        "best_partitions": best_parts,
        "small_failures": failures,
    }


def replacement_from_cover(spec: DCSpec, cover_blocks: Sequence[int]):
    """Build a deterministic Mealy observation table on cover blocks (choice of
    next block is resolved by deterministic closure; outputs are compatible)."""
    blocks = []
    for mask in cover_blocks:
        blocks.append([i for i in range(len(spec.states)) if (mask >> i) & 1])
    # For each block/input choose a successor block containing all successors.
    delta = {}
    lam = {}
    for bi, elems in enumerate(blocks):
        for a in spec.inputs:
            succ = {spec.transition[(s, a)] for s in elems}
            target = None
            for bj, elems2 in enumerate(blocks):
                if succ <= set(elems2):
                    target = bj
                    break
            if target is None:
                return None
            delta[(bi, a)] = target
            outs = {spec.output[(s, a)] for s in elems if spec.output[(s, a)] is not None}
            lam[(bi, a)] = next(iter(outs)) if outs else (spec.outputs[0] if spec.outputs else 0)
    return {"delta": delta, "lam": lam, "blocks": blocks}


def simulate_spec_match(
    spec: DCSpec,
    delta: Dict[Tuple[int, int], int],
    lam: Dict[Tuple[int, int], Optional[int]],
    init_map: Dict[int, int],
) -> bool:
    """Check all defined-output traces from initial states in the direct spec
    coincide with replacement outputs (DC replacement outputs are wildcards)."""
    # BFS over synchronized (spec_state, repl_state, input-word) is complex due
    # to branching; check all words up to bounded length using BFS of pairs and
    # remember any mismatch of defined outputs.  For our tiny specs depth <= 8.
    # A mismatch at a defined output is immediate; DC | defined is compatible.
    starts = [(s, init_map[s]) for s in spec.initial]
    seen = set(starts)
    stack = list(starts)
    while stack:
        s, r = stack.pop()
        for a in spec.inputs:
            os = spec.output[(s, a)]
            orr = lam[(r, a)]
            if os is not None and orr is not None and os != orr:
                return False
            nxt = (spec.transition[(s, a)], delta[(r, a)])
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return True


def brute_force_min_spec_replacement(spec: DCSpec, max_k: int = 2):
    for k in range(1, max_k + 1):
        cells = [(s, a) for s in range(k) for a in spec.inputs]
        for next_vals in product(range(k), repeat=len(cells)):
            delta = {cells[i]: next_vals[i] for i in range(len(cells))}
            for out_vals in product(list(spec.outputs), repeat=len(cells)):
                lam = {cells[i]: out_vals[i] for i in range(len(cells))}
                for init_vals in product(range(k), repeat=len(spec.initial)):
                    imap = {spec.initial[j]: init_vals[j] for j in range(len(spec.initial))}
                    if simulate_spec_match(spec, delta, lam, imap):
                        return {"min_states": k, "delta": delta, "lam": lam, "init_map": imap}
    return None


# ---------------------------------------------------------------------------
# Lane-2 S3 witness audit
# ---------------------------------------------------------------------------


def s3_direct_spec() -> DCSpec:
    return DCSpec(
        "S3",
        (0, 1, 2),
        ("a",),
        (0, 1),
        {(0, "a"): 0, (1, "a"): 2, (2, "a"): 1},
        {(0, "a"): None, (1, "a"): 0, (2, "a"): 1},
        (0, 1),
    )


def s3_audit() -> dict:
    spec = s3_direct_spec()
    comp = compatibility_matrix(spec)
    mcc = min_closed_cover(spec, collect_all=True)
    mpq = min_partition_quotient(spec)
    rep = replacement_from_cover(spec, mcc["covers"][0])
    ok = False
    if rep is not None:
        # initial states 0,1 both lie in block 0 = {0,1}; state 0 may choose block 0
        ok = simulate_spec_match(spec, rep["delta"], rep["lam"], {0: 0, 1: 0})
    bf = brute_force_min_spec_replacement(spec, max_k=2)
    one = brute_force_min_spec_replacement(spec, max_k=1)
    return {
        "compatibility": {f"{a}-{b}": comp[(a, b)] for a in range(3) for b in range(3)},
        "min_closed_cover": mcc,
        "min_partition_quotient": {k: mpq[k] for k in ["min_states", "min_bits", "best_partitions"]},
        "replacement_from_cover": rep,
        "replacement_valid": ok,
        "bruteforce_min_k2": bf is not None,
        "bruteforce_one_state": one is not None,
    }


def exhaustive_n3_one_input_audit() -> dict:
    # 3 states, 1 input, outputs per state in {DC,0,1}; total transitions
    specs = []
    for trans_vals in product(range(3), repeat=3):
        for out_vals in product([None, 0, 1], repeat=3):
            specs.append(
                DCSpec(
                    "s",
                    (0, 1, 2),
                    ("a",),
                    (0, 1),
                    {(s, "a"): trans_vals[s] for s in range(3)},
                    {(s, "a"): out_vals[s] for s in range(3)},
                    (0, 1, 2),
                )
            )
    gaps = []
    for spec in specs:
        mcc = min_closed_cover(spec)
        mpq = min_partition_quotient(spec)
        if mcc["min_states"] < mpq["min_states"]:
            gaps.append((spec, mcc["min_states"], mpq["min_states"]))
    # n=2 no gap (2 states, 1 input, outputs DC/0/1), all initial sets
    n2_specs = 0
    n2_gaps = 0
    for trans_vals in product(range(2), repeat=2):
        for out_vals in product([None, 0, 1], repeat=2):
            for init in ((0,), (1,), (0, 1)):
                spec = DCSpec(
                    "s2",
                    (0, 1),
                    ("a",),
                    (0, 1),
                    {(s, "a"): trans_vals[s] for s in range(2)},
                    {(s, "a"): out_vals[s] for s in range(2)},
                    init,
                )
                n2_specs += 1
                if min_closed_cover(spec)["min_states"] < min_partition_quotient(spec)["min_states"]:
                    n2_gaps += 1
    # canonical forms: verify every gap is state-relabeling isomorphic to S3
    s3 = s3_direct_spec()
    s3_iso = []
    for spec, kc, kp in gaps:
        isomorphic = False
        for perm in product(range(3), repeat=3):
            if len(set(perm)) != 3:
                continue
            ok = True
            for s in range(3):
                sn = spec.transition[(s, "a")]
                if s3.transition[(perm[s], "a")] != perm[sn]:
                    ok = False
                    break
                if s3.output[(perm[s], "a")] != spec.output[(s, "a")]:
                    ok = False
                    break
            if ok:
                isomorphic = True
                break
        s3_iso.append(isomorphic)
    return {
        "n3_total_transition_specs": len(specs),
        "n3_strict_gap_specs": len(gaps),
        "n3_gap_state_counts": [(kc, kp) for _, kc, kp in gaps],
        "n3_all_isomorphic_to_S3": all(s3_iso),
        "n2_specs": n2_specs,
        "n2_strict_gaps": n2_gaps,
    }


# ---------------------------------------------------------------------------
# CA prescribed trajectory cover/partition and coupled checks
# ---------------------------------------------------------------------------


def feedback_delay_trajectories(rule: int, w: int, h: int):
    trajs = []
    meta = {}
    for x0 in range(1 << w):
        for q0 in (0, 1):
            x = x0
            q = q0
            states = [x]
            inputs = []
            for _ in range(h):
                b = (q << 1) | 0
                q_next = (x >> (w - 1)) & 1
                x = block_step(rule, w, x, b)
                q = q_next
                inputs.append(b)
                states.append(x)
            trajs.append((tuple(states), tuple(inputs)))
            meta[(x0, q0)] = (tuple(states), tuple(inputs))
    # unique trajectories as in lane-2 trajectory-set contexts
    unique = tuple(sorted(set(trajs)))
    return unique, meta


def prescribed_quotient_and_cover(trajs, h, trace_modes, final_mode, w):
    S = [set() for _ in range(h + 1)]
    for states, _ in trajs:
        for t in range(h + 1):
            S[t].add(states[t])
    S = [sorted(s) for s in S]
    trans = [defaultdict(dict) for _ in range(h)]
    for states, inputs in trajs:
        for t in range(h):
            trans[t][(states[t], inputs[t])][states[t + 1]] = 1
    exercised = [sorted({(states[t], inputs[t]) for states, inputs in trajs}) for t in range(h)]
    labels = [
        {x: trace_label(x, w, trace_modes[t]) for x in S[t]} for t in range(h)
    ]
    final = {x: final_label(x, w, final_mode) for x in S[h]}

    def compat(t):
        C = {}
        if t == h:
            for x in S[t]:
                for y in S[t]:
                    C[(x, y)] = final[x] == final[y]
            return C
        alpha = sorted({b for (x, b) in exercised[t]})
        nxt = compat(t + 1)
        for x in S[t]:
            for y in S[t]:
                ok = labels[t][x] == labels[t][y]
                if ok:
                    for b in alpha:
                        d = trans[t].get((x, b), {})
                        d2 = trans[t].get((y, b), {})
                        xn = next(iter(d)) if d else None
                        yn = next(iter(d2)) if d2 else None
                        if xn is not None and yn is not None and not nxt[(xn, yn)]:
                            ok = False
                            break
                C[(x, y)] = ok
        return C

    C = [compat(t) for t in range(h + 1)]
    alpha_by_t = [sorted({b for (_, b) in exercised[t]}) for t in range(h)]

    # minimum partition quotient profile (max class count, then sum)
    def parts(n):
        arr = [0] * n

        def rec(i, m):
            if i == n:
                yield tuple(arr)
                return
            for v in range(m):
                arr[i] = v
                yield from rec(i + 1, m)
            arr[i] = m
            yield from rec(i + 1, m + 1)

        yield from rec(1, 1)

    p_candidates = [[tuple(p) for p in parts(len(S[t]))] for t in range(h + 1)]

    def label_valid(t, p):
        for s in range(len(S[t])):
            for u in range(s + 1, len(S[t])):
                if p[s] == p[u] and not C[t][(S[t][s], S[t][u])]:
                    return False
        return True

    # enumerate backward over partitions for h<=2
    best = None
    term_valid = [p for p in p_candidates[h] if label_valid(h, p)]
    for ph in term_valid:
        k_h = max(ph) + 1
        def walk(t, pnext, prof):
            nonlocal best
            if best is not None and max(prof) >= best[0][0]:
                return
            if t < 0:
                prof_forward = tuple(reversed(prof))
                best = ((max(prof_forward), sum(prof_forward), prof_forward), prof_forward)
                return
            for p in p_candidates[t]:
                k = max(p) + 1
                if not label_valid(t, p):
                    continue
                ok = True
                for bi in range(k):
                    for b in alpha_by_t[t]:
                        targets = set()
                        for s_idx, x in enumerate(S[t]):
                            if p[s_idx] != bi:
                                continue
                            d = trans[t].get((x, b), {})
                            if d:
                                xn = next(iter(d))
                                j = S[t + 1].index(xn)
                                targets.add(pnext[j])
                        if len(targets) > 1:
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    walk(t - 1, p, prof + [k])
        walk(h - 1, ph, [k_h])

    # minimum closed cover profile
    cover_candidates = []
    for t in range(h + 1):
        subs = []
        for r in range(1, len(S[t]) + 1):
            for elems in combinations(S[t], r):
                if all(C[t][(x, y)] for x, y in combinations(elems, 2)):
                    subs.append(frozenset(elems))
        covers = []
        for k in range(1, len(S[t]) + 1):
            for choice in combinations(subs, k):
                if set().union(*choice) == set(S[t]):
                    covers.append(choice)
        cover_candidates.append(covers)

    best_cover = None
    for K in range(1, max(len(s) for s in S) + 1):
        cc = [[cov for cov in cover_candidates[t] if len(cov) <= K] for t in range(h + 1)]
        if any(not x for x in cc):
            continue
        feasible = [set() for _ in range(h + 1)]
        feasible[h] = set(cc[h])
        for t in range(h - 1, -1, -1):
            for cov in cc[t]:
                for nextcov in feasible[t + 1]:
                    ok = True
                    for blk in cov:
                        for b in alpha_by_t[t]:
                            succ = set()
                            for x in blk:
                                d = trans[t].get((x, b), {})
                                if d:
                                    succ.add(next(iter(d)))
                            if not succ:
                                continue
                            if not any(succ <= nc for nc in nextcov):
                                ok = False
                                break
                        if not ok:
                            break
                    if ok:
                        feasible[t].add(cov)
                        break
        if feasible[0]:
            best_cover = (K, feasible)
            break
    return {
        "layer_states": [list(s) for s in S],
        "partition_opt": {"persistent_bits": ceil_log2(best[0][0]) if best else None, "profile": list(best[1]) if best else None},
        "cover_opt": {"persistent_bits": ceil_log2(best_cover[0]) if best_cover else None, "max_cover": best_cover[0] if best_cover else None},
    }


def rule56_prescribed_bubble_audit() -> dict:
    rule, w, h = 56, 2, 2
    unique, meta = feedback_delay_trajectories(rule, w, h)
    res = prescribed_quotient_and_cover(unique, h, ("none", "none"), "site0", w)
    # coupled validation: search for any deterministic layered replacement with
    # class sizes <=2 per layer (persistent bits <=1) whose interface outputs
    # drive the delay_right_to_left feedback environment and whose external
    # observations match R on all 8 (x0,q0) initial states.
    def rb(rule, l, c, r):
        return (rule >> (4 * l + 2 * c + r)) & 1

    def step_block(x, b):
        return block_step(rule, w, x, b)

    targets = {}
    rst = {}
    for (x0, q0), (states, inputs) in meta.items():
        obs = (0, 0, states[-1] & 1)
        targets[(x0, q0)] = obs
        rst[(x0, q0)] = states
    valid = 0
    any_valid = None
    for sizes in product((1, 2), repeat=3):
        if max(sizes) < 2:
            continue
        # final layer must distinguish site0 values 0 and 1
        if sizes[2] < 2:
            continue
        rho_choices = list(product(range(sizes[0]), repeat=4))
        iface0_choices = list(product(range(4), repeat=sizes[0]))
        iface1_choices = list(product(range(4), repeat=sizes[1]))
        for rho_vals in rho_choices:
            rho = {x: rho_vals[x] for x in range(4)}
            if len(set(rho_vals)) != sizes[0]:
                continue
            for if0 in iface0_choices:
                for if1 in iface1_choices:
                    data = []
                    for key in targets:
                        x0, q0 = key
                        u0 = rho[x0]
                        b0 = q0 << 1
                        data.append((key, u0, b0))
                    # enumerate transition choices on encountered (u0,b0)
                    keys0 = sorted({(u0, b0) for _, u0, b0 in data})
                    for vals0 in product(range(sizes[1]), repeat=len(keys0)):
                        d0 = dict(zip(keys0, vals0))
                        # determine ep1? interface output at layer1 depends on u1
                        rows = []
                        for key, u0, b0 in data:
                            u1 = d0[(u0, b0)]
                            ep1 = if1[u1]
                            q1 = ep1 & 1
                            b1 = q1 << 1
                            rows.append((key, u1, b1))
                        keys1 = sorted({(u1, b1) for _, u1, b1 in rows})
                        for vals1 in product(range(sizes[2]), repeat=len(keys1)):
                            d1 = dict(zip(keys1, vals1))
                            # final output label must match target site0 for all
                            req = {}
                            ok = True
                            for key, u1, b1 in rows:
                                u2 = d1[(u1, b1)]
                                obs2 = targets[key][2]
                                if u2 in req and req[u2] != obs2:
                                    ok = False
                                    break
                                req[u2] = obs2
                            if not ok:
                                continue
                            # verify all trajectories (trace none at t0,t1; final site0)
                            errs = 0
                            for key in targets:
                                x0, q0 = key
                                q = q0
                                u = rho[x0]
                                obs = []
                                for t in range(3):
                                    if t < 2:
                                        obs.append(0)
                                        b = q << 1
                                        if t == 0:
                                            ep = if0[u]
                                            q = ep & 1
                                            u = d0[(rho[x0], b)]
                                        else:
                                            ep = if1[u]
                                            q = ep & 1
                                            u = d1[(u, b)]
                                    else:
                                        obs.append(req.get(u, 0))
                                if tuple(obs) != targets[key]:
                                    errs += 1
                                    break
                            if errs == 0:
                                valid += 1
                                if any_valid is None:
                                    any_valid = {
                                        "sizes": sizes,
                                        "rho": rho_vals,
                                        "if0": if0,
                                        "if1": if1,
                                    }
    return {
        "rule": rule,
        "environment": "delay_right_to_left feedback w=2,h=2",
        "trace_modes": ["none", "none"],
        "final_mode": "site0",
        "prescribed": res,
        "coupled_valid_replacements_max_class_le_2": valid,
        "any_coupled_valid": any_valid,
    }


# ---------------------------------------------------------------------------
# Lane-3 rule 6 ring witness audit and alternative replacement
# ---------------------------------------------------------------------------


def simulate_ring_region(rule, w, h, N, pos, trace_modes, final_mode):
    rows = {}
    for g0 in range(1 << N):
        g = g0
        states = []
        inputs = []
        obs = []
        for t in range(h + 1):
            x = sum(((g >> ((pos + i) % N)) & 1) << i for i in range(w))
            states.append(x)
            if t < h:
                obs.append(trace_label(x, w, trace_modes[t]))
                L = (g >> ((pos - 1) % N)) & 1
                R = (g >> ((pos + w) % N)) & 1
                inputs.append((L << 1) | R)
                g = ring_step(rule, N, g)
            else:
                obs.append(final_label(x, w, final_mode))
        rows[g0] = {
            "initial_global": g0,
            "initial_block": states[0],
            "block_states": states,
            "inputs": inputs,
            "observations": obs,
        }
    return rows


def _exterior_update(rule, w, N, pos, ext_state, epair):
    block_positions = [(pos + i) % N for i in range(w)]
    ext_positions = [c for c in range(N) if c not in set(block_positions)]
    ge = ext_state
    lo = (epair >> 1) & 1
    ro = epair & 1
    pL, pR = block_positions[0], block_positions[-1]
    ge = (ge | (1 << pL)) if lo else (ge & ~(1 << pL))
    ge = (ge | (1 << pR)) if ro else (ge & ~(1 << pR))
    for p in block_positions[1:-1]:
        ge &= ~(1 << p)
    ng = 0
    for c in ext_positions:
        l = (ge >> ((c - 1) % N)) & 1
        cc = (ge >> c) & 1
        r = (ge >> ((c + 1) % N)) & 1
        ng |= rule_bit(rule, l, cc, r) << c
    return ng


def rule_bit(rule, l, c, r):
    return (rule >> (4 * l + 2 * c + r)) & 1


def verify_coupled_ring_replacement(
    rule, w, h, N, pos, trace_modes, final_mode, replacement
):
    region_rows = simulate_ring_region(rule, w, h, N, pos, trace_modes, final_mode)
    block_positions = [(pos + i) % N for i in range(w)]
    ext_mask = sum(
        1 << c for c in range(N) if c not in set(block_positions)
    )
    errors = []
    rollouts = []
    for g0, row in region_rows.items():
        x0 = row["initial_block"]
        u = replacement["initial_map"][x0]
        ext = g0 & ext_mask
        states = []
        obs = []
        for t in range(h + 1):
            states.append(u)
            if t < h:
                ep = replacement["interface_outputs"][t][u]
                obs.append(trace_label_from_ep(ep, w, trace_modes[t]))
                L = (ext >> ((pos - 1) % N)) & 1
                R = (ext >> ((pos + w) % N)) & 1
                a = (L << 1) | R
                if (u, a) not in replacement["transition_table"][t]:
                    errors.append((g0, t, "missing transition"))
                    break
                u = replacement["transition_table"][t][(u, a)]
                ext = _exterior_update(rule, w, N, pos, ext, ep)
            else:
                obs.append(replacement["final_class_labels"][u])
        if obs != row["observations"]:
            errors.append((g0, "obs mismatch", obs, row["observations"]))
        rollouts.append((g0, row["block_states"], states))
    return {"ok": not errors, "errors": errors, "rollouts": rollouts}


def trace_label_from_ep(ep, w, mode):
    # endpoint pair code for w=2 is (right<<1? ) -- lane3 uses ep = (left<<1)|right
    # matching endpoint_pair_code convention in Round-3: for w=2 full state bits
    # bit0 is left endpoint, bit1 is right endpoint.  ep = (left<<1)|right.
    left = (ep >> 1) & 1
    right = ep & 1
    if mode == "none":
        return 0
    if mode == "left":
        return left
    if mode == "right":
        return right
    if mode == "parity":
        return left ^ right
    if mode == "pair":
        return ep
    raise KeyError(mode)


def ring_quotient_partition(rows, h, w, trace_modes, final_mode):
    S = [set() for _ in range(h + 1)]
    trans = [defaultdict(dict) for _ in range(h)]
    for row in rows.values():
        st = row["block_states"]
        inp = row["inputs"]
        for t in range(h + 1):
            S[t].add(st[t])
        for t in range(h):
            trans[t][(st[t], inp[t])][st[t + 1]] = 1
    S = [sorted(s) for s in S]
    labels = [{x: trace_label(x, w, trace_modes[t]) for x in S[t]} for t in range(h)]
    final = {x: final_label(x, w, final_mode) for x in S[h]}
    # brute force partitions backward for h=2 (4 states/layer max)
    def parts(n):
        arr = [0] * n

        def rec(i, m):
            if i == n:
                yield tuple(arr)
                return
            for v in range(m):
                arr[i] = v
                yield from rec(i + 1, m)
            arr[i] = m
            yield from rec(i + 1, m + 1)

        yield from rec(1, 1)

    cands = []
    for t in range(h + 1):
        c = []
        for p in parts(len(S[t])):
            lab = final if t == h else labels[t]
            ok = True
            for cls in set(p):
                vals = {lab[S[t][i]] for i in range(len(S[t])) if p[i] == cls}
                if len(vals) > 1:
                    ok = False
                    break
            if ok:
                c.append(p)
        cands.append(c)
    best = None

    def rec(t, pnext, prof):
        nonlocal best
        if best is not None and max(prof) >= best[0][0]:
            return
        if t < 0:
            prof_forward = tuple(reversed(prof))
            best = ((max(prof_forward), sum(prof_forward)), prof_forward)
            return
        alpha = sorted({b for (x, b) in trans[t]})
        for p in cands[t]:
            k = max(p) + 1
            ok = True
            for bi in range(k):
                for b in alpha:
                    targets = set()
                    for i, x in enumerate(S[t]):
                        if p[i] != bi:
                            continue
                        d = trans[t].get((x, b), {})
                        if d:
                            xn = next(iter(d))
                            targets.add(pnext[S[t + 1].index(xn)])
                    if len(targets) > 1:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                rec(t - 1, p, prof + [k])

    for ph in cands[h]:
        rec(h - 1, ph, [max(ph) + 1])
    return {
        "layer_states": [list(s) for s in S],
        "class_counts": list(best[1]),
        "persistent_bits": ceil_log2(best[0][0]),
    }


def rule6_ring_audit() -> dict:
    rule, w, h, N, pos = 6, 2, 2, 4, 0
    tmodes, fmode = ("none", "none"), "parity"
    rows = simulate_ring_region(rule, w, h, N, pos, tmodes, fmode)
    quot = ring_quotient_partition(rows, h, w, tmodes, fmode)
    # Our alternative constant-interface 2-state replacement (found by exhaustive
    # search below; tables are verified directly here).
    alt = {
        "initial_map": {0: 0, 1: 0, 2: 0, 3: 1},
        "interface_outputs": [{0: 0, 1: 0}, {0: 0, 1: 0}],
        "transition_table": [
            {(0, 0): 0, (0, 1): 0, (0, 2): 0, (0, 3): 0,
             (1, 0): 0, (1, 1): 1, (1, 2): 1, (1, 3): 0},
            {(0, 0): 0, (0, 1): 1, (0, 2): 0, (0, 3): 1,
             (1, 0): 0, (1, 1): 0, (1, 2): 0, (1, 3): 0},
        ],
        "final_class_labels": {0: 0, 1: 1},
    }
    ver_alt = verify_coupled_ring_replacement(rule, w, h, N, pos, tmodes, fmode, alt)
    # Lane-3 published replacement (transcribed from its results.json certificate)
    lane3_rep = {
        "initial_map": {0: 0, 1: 0, 2: 0, 3: 1},
        "interface_outputs": [{0: 0, 1: 0}, {0: 0, 1: 0}],
        "transition_table": [
            {(0, 0): 0, (0, 1): 1, (0, 2): 1, (0, 3): 0,
             (1, 0): 0, (1, 1): 0, (1, 2): 0, (1, 3): 0},
            {(0, 0): 0, (0, 1): 0, (0, 2): 0, (0, 3): 0,
             (1, 0): 0, (1, 1): 1, (1, 2): 0, (1, 3): 1},
        ],
        "final_class_labels": {0: 0, 1: 1},
    }
    ver_l3 = verify_coupled_ring_replacement(rule, w, h, N, pos, tmodes, fmode, lane3_rep)

    def lifting(ver):
        sets = [set() for _ in range(h + 1)]
        for g0, rstates, ustates in ver["rollouts"]:
            for t in range(h + 1):
                sets[t].add((rstates[t], ustates[t]))
        return [sorted(s) for s in sets]

    def accounting(rep, lift_sets):
        cc = (2, 2, 2)
        widths = [1, 1, 1]
        trans_bits = 2 * 4 * 1 + 2 * 4 * 1
        trace_bits = 0
        final_bits = 2 * 1
        initial_bits = 4 * 1
        iface_bits = 2 * 2 + 2 * 2
        standalone = initial_bits + trans_bits + trace_bits + final_bits + iface_bits
        compressed = standalone - iface_bits
        lifting_pairs = sum(len(s) for s in lift_sets[1:])
        lifting_bits = sum(len(lift_sets[t]) * widths[t] for t in (1, 2))
        return {
            "standalone": standalone,
            "compressed": compressed,
            "lifting_pairs_noninitial": lifting_pairs,
            "lifting_bits_noninitial": lifting_bits,
            "conservative_with_generic_iface": standalone + lifting_bits,
            "conservative_compressed_iface": compressed + lifting_bits,
            "full_state_table_bits": 32,
        }

    lift_alt = lifting(ver_alt)
    lift_l3 = lifting(ver_l3)
    # exhaustive constant-interface0 search for minimum lifting pairs over valid
    # 2-state-per-layer replacements
    best_lift = search_min_lifting_constant_iface(rule, w, h, N, pos, tmodes, fmode)
    # lower bounds: R final parity takes both values; 0-bit replacement impossible.
    final_vals = sorted({row["observations"][-1] for row in rows.values()})
    return {
        "quotient": quot,
        "final_values": final_vals,
        "lane3_replacement_valid": ver_l3["ok"],
        "alternative_replacement_valid": ver_alt["ok"],
        "lane3_lifting_sets": lift_l3,
        "alternative_lifting_sets": lift_alt,
        "lane3_accounting": accounting(lane3_rep, lift_l3),
        "alternative_accounting": accounting(alt, lift_alt),
        "min_lifting_constant_iface": best_lift,
        "exact_min_persistent_bits_lower_bound": ceil_log2(len(final_vals)),
    }


def search_min_lifting_constant_iface(rule, w, h, N, pos, trace_modes, final_mode):
    """Exhaustive search over valid 2-state-per-layer layered ring replacements
    with constant interface output 0, minimizing noninitial lifting pairs."""
    rows = simulate_ring_region(rule, w, h, N, pos, trace_modes, final_mode)
    targets = {}
    rstates = {}
    for g0, row in rows.items():
        targets[g0] = (row["initial_block"], row["observations"])
        rstates[g0] = row["block_states"]
    # canonical partitions of 4 initial states into 2 blocks (first occurrence id)
    def rho_parts():
        seen = set()
        for vals in product((0, 1), repeat=4):
            if 1 not in vals:
                continue
            remap = {}
            norm = []
            for v in vals:
                if v not in remap:
                    remap[v] = len(remap)
                norm.append(remap[v])
            t = tuple(norm)
            if t not in seen and len(set(t)) == 2:
                seen.add(t)
                yield t

    block_positions = [(pos + i) % N for i in range(w)]
    ext_mask = sum(1 << c for c in range(N) if c not in set(block_positions))
    min_lift = None
    best = None
    for rho_t in rho_parts():
        rho = {x: rho_t[x] for x in range(4)}
        data = []
        for g0, (x0, obs) in targets.items():
            ext = g0 & ext_mask
            u0 = rho[x0]
            a0 = (((ext >> ((pos - 1) % N)) & 1) << 1) | ((ext >> ((pos + w) % N)) & 1)
            ext1 = _exterior_update(rule, w, N, pos, ext, 0)
            data.append((g0, u0, a0, ext1, obs))
        keys0 = sorted({(u0, a0) for _, u0, a0, _, _ in data})
        for vals0 in product((0, 1), repeat=len(keys0)):
            d0 = dict(zip(keys0, vals0))
            rows1 = []
            for g0, u0, a0, ext1, obs in data:
                u1 = d0[(u0, a0)]
                a1 = (((ext1 >> ((pos - 1) % N)) & 1) << 1) | ((ext1 >> ((pos + w) % N)) & 1)
                rows1.append((g0, u1, a1, obs[2]))
            keys1 = sorted({(u1, a1) for _, u1, a1, _ in rows1})
            for vals1 in product((0, 1), repeat=len(keys1)):
                d1 = dict(zip(keys1, vals1))
                req = {}
                ok = True
                for g0, u1, a1, obs2 in rows1:
                    u2 = d1[(u1, a1)]
                    if u2 in req and req[u2] != obs2:
                        ok = False
                        break
                    req[u2] = obs2
                if not ok:
                    continue
                final = {0: req.get(0, 0), 1: req.get(1, 0)}
                tr0 = {(u, a): d0.get((u, a), 0) for u in (0, 1) for a in range(4)}
                tr1 = {(u, a): d1.get((u, a), 0) for u in (0, 1) for a in range(4)}
                rep = {
                    "initial_map": rho,
                    "interface_outputs": [{0: 0, 1: 0}, {0: 0, 1: 0}],
                    "transition_table": [tr0, tr1],
                    "final_class_labels": final,
                }
                ver = verify_coupled_ring_replacement(rule, w, h, N, pos, trace_modes, final_mode, rep)
                if not ver["ok"]:
                    continue
                lift = 0
                sets = [set() for _ in range(h + 1)]
                for g0, rs, us in ver["rollouts"]:
                    for t in range(h + 1):
                        sets[t].add((rs[t], us[t]))
                lift = sum(len(s) for s in sets[1:])
                if min_lift is None or lift < min_lift:
                    min_lift = lift
                    best = {"lifting_pairs_noninitial": lift, "sizes": [2, 2, 2]}
    return {"min_lifting_pairs_noninitial": min_lift, "best": best}


def run() -> dict:
    return {
        "S3_witness": s3_audit(),
        "exhaustive_n3_n2": exhaustive_n3_one_input_audit(),
        "rule56_feedback_prescribed_vs_coupled": rule56_prescribed_bubble_audit(),
        "rule6_ring4_witness": rule6_ring_audit(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1, default=str))
