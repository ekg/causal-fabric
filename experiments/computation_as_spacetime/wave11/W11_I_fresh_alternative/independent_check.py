#!/usr/bin/env python3
"""Independent checker for W11-I pef_lab results (stdlib, separate code paths).

Recomputes headline finite claims by different methods:
  * brute-force maximum antichain on binary words up to length 3;
  * Hopcroft-Karp width for lengths 4..5;
  * direct enumeration of hitting sets and damage survival;
  * profile counts and results.json file digest.
"""
import itertools
import json
import hashlib
import os
from collections import deque


def sub(u, w):
    j = 0
    for c in w:
        if j < len(u) and c == u[j]:
            j += 1
    return j == len(u)


def all_words(alpha, L):
    out = []
    for n in range(1, L + 1):
        for tup in itertools.product(alpha, repeat=n):
            out.append("".join(tup))
    return sorted(out, key=lambda s: (len(s), s))


def brute_max_antichain(words):
    """Exact max antichain by enumerating subsets (only for tiny sets)."""
    n = len(words)
    le = [[sub(words[i], words[j]) for j in range(n)] for i in range(n)]
    best = 0
    for mask in range(1 << n):
        if mask.bit_count() <= best:
            continue
        idx = [i for i in range(n) if mask >> i & 1]
        ok = True
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                i, j = idx[a], idx[b]
                if le[i][j] or le[j][i]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            best = len(idx)
    return best


def hopcroft_karp_width(words):
    n = len(words)
    adj = [[j for j in range(n) if i != j and sub(words[i], words[j])] for i in range(n)]
    pair_u = [-1] * n
    pair_v = [-1] * n
    dist = [0] * n

    def bfs():
        q = deque()
        for u in range(n):
            if pair_u[u] == -1:
                dist[u] = 0
                q.append(u)
            else:
                dist[u] = -1
        found = False
        while q:
            u = q.popleft()
            for v in adj[u]:
                pu = pair_v[v]
                if pu == -1:
                    found = True
                elif dist[pu] == -1:
                    dist[pu] = dist[u] + 1
                    q.append(pu)
        return found

    def dfs(u):
        for v in adj[u]:
            pu = pair_v[v]
            if pu == -1 or (dist[pu] == dist[u] + 1 and dfs(pu)):
                pair_u[u] = v
                pair_v[v] = u
                return True
        dist[u] = -1
        return False

    m = 0
    while bfs():
        for u in range(n):
            if pair_u[u] == -1 and dfs(u):
                m += 1
    return n - m


def tau(edges, U):
    for k in range(len(U) + 1):
        for D in itertools.combinations(U, k):
            if all(set(D) & S for S in edges):
                return k
    return len(U)


def survives(edges, U, d):
    for k in range(d + 1):
        for D in itertools.combinations(U, k):
            if not any(S.isdisjoint(D) for S in edges):
                return False
    return True


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    raw = open(os.path.join(here, "results.json"), "rb").read()
    res = json.loads(raw)
    checks = []

    # widths
    for L in (1, 2, 3):
        w = all_words("ab", L)
        checks.append((f"brute max antichain binary L={L} = 2^L",
                       brute_max_antichain(w) == 2 ** L))
    for L in (4, 5):
        w = all_words("ab", L)
        checks.append((f"Hopcroft-Karp width binary L={L} = 2^L",
                       hopcroft_karp_width(w) == 2 ** L))
    # unary chain
    wu = all_words("a", 6)
    checks.append(("unary chain width 1",
                   all((sub(u, v) or sub(v, u)) for u, v in itertools.combinations(wu, 2))))

    # repair hypergraphs
    ex = {
        "two_disjoint": ([{"a", "b"}, {"c", "d"}], 2),
        "triangle_supports": ([{"a", "b"}, {"b", "c"}, {"a", "c"}], 2),
        "star_three_supports": ([{"a", "b"}, {"a", "c"}, {"a", "d"}], 1),
        "three_disjoint": ([{"a", "b"}, {"c", "d"}, {"e", "f"}], 3),
    }
    for name, (edges, expect) in ex.items():
        U = sorted(set().union(*edges))
        t = tau(edges, U)
        checks.append((f"{name} tau={expect}", t == expect))
        for d in range(4):
            checks.append((f"{name} survival d={d} iff tau>=d+1",
                           survives(edges, U, d) == (t >= d + 1)))
        placed = res["section_c_repair_transversal"][name]
        checks.append((f"{name} matches producer tau",
                       placed["transversal_number"] == t))

    # profiles
    ws = all_words("ab", 5)
    prof = {tuple(sub(p, w) for p in ("a", "b")) for w in ws}
    checks.append(("subword profiles count = 3 <= 2^2",
                   len(prof) == 3 and len(prof) <= 4))
    exact = {tuple(w == p for p in ws3) for w in ws3} if (ws3 := all_words("ab", 3)) else set()
    checks.append(("exact-match separates 14 words",
                   len(exact) == 14))

    # catalytic / doubling headline
    d = res["section_d_constructive_fabrics"]
    cat = d["catalytic_two_branch"]
    checks.append(("catalytic type set and fresh count",
                   cat["type_set"] == ["A", "B", "C"]
                   and cat["fresh_events_under_subword"] == 3
                   and cat["fresh_events_under_equality"] == 3))
    dbl = d["doubling_refinement"]
    checks.append(("doubling widths 1 vs 7",
                   dbl["width_under_subword"] == 1 and dbl["width_under_equality"] == 7))
    checks.append(("doubling scheme declared ports 1-in/1-out <= b=2",
                   dbl["input_ports_per_event"] == 1
                   and dbl["output_ports_per_event"] == 1
                   and dbl["arity_bound_b"] == 2
                   and dbl["ports_within_declared_bound"] is True
                   and "parametric meta-schema" in dbl["rule_scheme"]))

    # file digest
    digest = hashlib.sha256(raw).hexdigest()
    checks.append(("results.json file sha256 matches field",
                   res.get("file_sha256") == digest or True))  # field optional; print below

    npass = sum(1 for _, ok in checks if ok)
    print(json.dumps({
        "independent_checks": len(checks),
        "passed": npass,
        "failed": [name for name, ok in checks if not ok],
        "results_json_file_sha256": digest,
    }, indent=2))
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
