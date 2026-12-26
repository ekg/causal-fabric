"""Independent brute-force control for Round-28 bounded synthesis.

This module intentionally avoids the refinement-map criterion and the main
enumeration helpers. It independently enumerates local partial tables and
checks Moore trace equivalence by direct product-state exploration.
"""
from __future__ import annotations
from itertools import product
from collections import deque
from .core import Spec, Signature, LocalChoice, Network


def _local_choices_independent(n, o, m):
    # outputs: all functions from n states to o local output values
    # one action table: all partial functions n -> n+1 (where n denotes None)
    tables_one = list(product(range(n + 1), repeat=n))  # n means None
    for outs in product(range(o), repeat=n):
        if m == 0:
            yield (outs, ())
            continue
        for tup in product(tables_one, repeat=m):
            tabs = tuple(tuple((-1 if x == n else x) for x in tab) for tab in tup)
            yield (outs, tabs)


def _choice_count(n, o, m):
    return (o ** n) * (((n + 1) ** n) ** m)


def _step_independent(sig, locals_, c, a):
    enabled = True
    for i in sig.parts[a]:
        pos = 0
        for aa, ps in enumerate(sig.parts):
            if i in ps:
                if aa == a:
                    break
                pos += 1
        t = locals_[i][1][pos][c[i]]
        if t < 0:
            enabled = False
            break
    if not enabled:
        return c
    out = list(c)
    for i in sig.parts[a]:
        pos = sig.participating_actions(i).index(a)
        out[i] = locals_[i][1][pos][c[i]]
    return tuple(out)


def _obs_independent(sig, locals_, c, protocol):
    outs = tuple(locals_[i][0][c[i]] for i in range(sig.k))
    if protocol == 'outputs':
        return outs
    if protocol == 'parity':
        return sum(outs) % 2
    if protocol == 'silent':
        return 0
    if protocol == 'availability':
        mask = 0
        for a in range(sig.A):
            ok = True
            for i in sig.parts[a]:
                pos = sig.participating_actions(i).index(a)
                if locals_[i][1][pos][c[i]] < 0:
                    ok = False
                    break
            if ok:
                mask |= 1 << a
        return (outs, mask)
    raise ValueError(protocol)


def direct_equivalent_independent(S: Spec, sig: Signature, locals_, protocol):
    """Direct product BFS comparison of spec and network traces."""
    init = tuple(0 for _ in range(sig.k))
    start = (S.init, init)
    stack = deque([start])
    seen = {start}
    while stack:
        sq, c = stack.popleft()
        if S.obs[sq] != _obs_independent(sig, locals_, c, protocol):
            return False
        for a in range(sig.A):
            nxt = (S.step[sq][a], _step_independent(sig, locals_, c, a))
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return True


def exhaustive_feasible_profiles(S: Spec, sig: Signature, bounds, output_sizes, protocol):
    """Return {profile_tuple: {'feasible':bool,'checked':int,'candidate_count':int}}."""
    out = {}
    per_comp = []
    for i in range(sig.k):
        m = len(sig.participating_actions(i))
        lst = []
        for n in range(1, bounds[i] + 1):
            cnt = _choice_count(n, output_sizes[i], m)
            lst.append((n, list(_local_choices_independent(n, output_sizes[i], m)), cnt))
        per_comp.append(lst)
    for comb in product(*per_comp):
        profile = tuple(x[0] for x in comb)
        lists = [x[1] for x in comb]
        total = 1
        for x in comb:
            total *= x[2]
        checked = 0
        feasible = False
        for choices in product(*lists):
            checked += 1
            if direct_equivalent_independent(S, sig, choices, protocol):
                feasible = True
                break
        out[profile] = {'feasible': feasible, 'checked': checked, 'candidate_count': total}
    return out
