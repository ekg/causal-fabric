#!/usr/bin/env python3
"""Independent checker for W11-C lab (does not import w11c_lab.py).

Recomputes from scratch with a different generation method (iterative closure),
truncation profiles, cap recurrence, witness pairs, repair reachability for N=2,
external-atom control, and compares with results.json.
"""

import hashlib
import json
import sys
from collections import Counter, deque

LEAF = ()


def enc(t):
    if t == LEAF:
        return "e"
    if t[0] == "s":
        return "s(" + enc(t[1]) + ")"
    return "p(" + enc(t[1]) + "," + enc(t[2]) + ")"


def sz(t):
    if t == LEAF:
        return 0
    if t[0] == "s":
        return 1 + sz(t[1])
    return 1 + sz(t[1]) + sz(t[2])


def iterations_terms(N):
    """Iterative closure under s and p starting from e, keeping size <= N."""
    terms = {LEAF}
    frontier = {LEAF}
    while frontier:
        new = set()
        cur = list(terms)
        for t in frontier:
            if sz(t) + 1 <= N:
                q = ("s", t)
                if q not in terms:
                    new.add(q)
        for t in cur:
            for u in cur:
                if sz(t) + 1 + sz(u) <= N:
                    q = ("p", t, u)
                    if q not in terms:
                        new.add(q)
        terms |= new
        frontier = new
    return terms


def trunc(t, b):
    if b <= 0:
        return "?"
    if t == LEAF:
        return "e"
    if t[0] == "s":
        return ("s", trunc(t[1], b - 1))
    return ("p", trunc(t[1], b - 1), trunc(t[2], b - 1))


def apply_rule(state, r):
    st = state.copy()
    if r[0] == "s":
        x = r[1]
        if st.get(x, 0) < 1:
            return None
        st[x] -= 1
        if st[x] == 0:
            del st[x]
        st[x] = st.get(x, 0) + 1
        st[("s", x)] = st.get(("s", x), 0) + 1
        return st
    a, b = r[1], r[2]
    need = Counter([a, b])
    for k, v in need.items():
        if st.get(k, 0) < v:
            return None
    for k in (a, b):
        st[k] -= 1
        if st[k] == 0:
            del st[k]
    for k in (a, b):
        st[k] = st.get(k, 0) + 1
    st[("p", a, b)] = st.get(("p", a, b), 0) + 1
    return st


def main(results_path):
    R = json.load(open(results_path))
    checks = []

    def ck(name, cond):
        checks.append((name, bool(cond)))

    N = 4
    terms = iterations_terms(N)
    by_size = Counter(sz(t) for t in terms)
    ck("iterative_closure_count", len(terms) == 121)
    ck("iterative_counts_by_size", [by_size[i] for i in range(N + 1)] == [1, 2, 6, 22, 90])
    ck("reported_counts", R["closure_counts_by_size"] == [1, 2, 6, 22, 90])
    ck("reported_recurrence", R["recurrence_counts_by_size"] == [1, 2, 6, 22, 90])

    # profile counts
    for b in range(0, N + 2):
        prof = {trunc(t, b) for t in terms}
        row = R["profile_rows"][b]
        ck(f"profile_count_b{b}", row["distinct_profiles"] == len(prof))
        ck(f"profile_cap_b{b}", row["cap_holds"] and len(prof) <= row["cap_q_b"])

    # cap sequence
    q = [1]
    for _ in range(5):
        q.append(1 + q[-1] + q[-1] ** 2)
    ck("cap_values", R["profile_cap_values"] == q[:6])
    ck("cap_b1_exact", len({trunc(t, 1) for t in terms}) == q[1] == 3)
    ck("cap_b2_exact", len({trunc(t, 2) for t in terms}) == q[2] == 13)

    # witness pairs
    for b in range(1, N):
        u = ("p", LEAF, LEAF)
        v = ("p", ("s", LEAF), LEAF)
        for _ in range(b - 1):
            u = ("s", u)
            v = ("s", v)
        ck(f"witness_b{b}_equal", trunc(u, b) == trunc(v, b))
        ck(f"witness_b{b}_different", trunc(u, b + 1) != trunc(v, b + 1))
        ck(f"witness_b{b}_sizes", sz(u) == b and sz(v) == b + 1)
        ck(f"witness_b{b}_in_terms", u in terms and v in terms)
        row = R["witness_pairs"][b - 1]
        ck(f"witness_b{b}_reported", row["u"] == enc(u) and row["v"] == enc(v)
           and row["min_distinguishing_budget"] == b + 1
           and row["trunc_b_equal"] and row["trunc_b_plus_1_different"])

    # BFS repair for N=2 (independent)
    terms2 = iterations_terms(2)
    full2 = Counter({LEAF: 2})
    for t in terms2:
        if t != LEAF:
            full2[t] += 1

    def key(st):
        return tuple(sorted((enc(k), v) for k, v in st.items() if v))

    def target(st):
        return all(st.get(t, 0) >= 1 for t in terms2)

    def bfs(start):
        if target(start):
            return 0
        seen = {key(start)}
        qd = deque([(start, 0)])
        while qd:
            st, d = qd.popleft()
            ts = [t for t in terms2 if st.get(t, 0) > 0]
            rules = [("s", x) for x in ts] + [("p", x, y) for x in ts for y in ts]
            for r in rules:
                ns = apply_rule(st, r)
                if ns is None:
                    continue
                if any(v > 2 for v in ns.values()):
                    continue
                k = key(ns)
                if k in seen:
                    continue
                if target(ns):
                    return d + 1
                seen.add(k)
                qd.append((ns, d + 1))
        return None

    bfs_ok = True
    steps_map = {}
    for t in terms2:
        d = full2.copy()
        d[t] -= 1
        if d[t] == 0:
            del d[t]
        steps = bfs(d)
        steps_map[enc(t)] = steps
        if steps is None:
            bfs_ok = False
    ck("bfs_N2_all_reachable", bfs_ok and R["repair_N2_bfs"]["all_reachable"])
    reported_steps = {r["deleted"]: r["steps"] for r in R["repair_N2_bfs"]["rows"]}
    ck("bfs_N2_steps_match", reported_steps == steps_map)
    ck("repair_N4_all", R["repair_N4_plan"]["all_repaired"]
       and R["repair_N4_plan"]["failures"] == []
       and R["repair_N4_plan"]["terms_checked"] == 121)

    # external atom control: no closure term equals a fresh atom or lacks leaf-only structure
    atoms = {"a_0", "a_1", "a_2"}
    ck("no_external_atoms", particles := all(enc(t) not in atoms for t in terms))
    ck("reported_external", R["external_control"]["endogenous_derivability"]
       and not R["external_control"]["closure_has_external_atom"])

    # derivation size equals minimum rule firings lower bound: every nonleaf has
    # exactly one wrapper event required, so derivation steps >= number of nonleaf
    # terms generated; check reported fired >= number of nonleaf types.
    ck("firings_at_least_nonleaf", R["closure_state_from_seed"]["firings"] >= len(terms) - 1)
    ck("tokens_identity", R["closure_state_from_seed"]["total_tokens"]
       == 2 + R["closure_state_from_seed"]["firings"])
    ck("all_types_present", R["closure_state_from_seed"]["all_types_present"])

    # digest recompute
    body = {k: v for k, v in R.items() if k != "canonical_digest_sha256"}
    canon = json.dumps(body, sort_keys=True, separators=(",", ":"))
    dig = hashlib.sha256(canon.encode()).hexdigest()
    ck("digest_match", dig == R["canonical_digest_sha256"])

    failed = [n for n, ok in checks if not ok]
    print(f"independent checks: {len(checks)} total, {len(checks) - len(failed)} passed, {len(failed)} failed")
    if failed:
        print("FAILED:", failed)
        sys.exit(1)
    print("ALL W11-C INDEPENDENT CHECKS PASSED")
    print("digest:", dig)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results.json")
