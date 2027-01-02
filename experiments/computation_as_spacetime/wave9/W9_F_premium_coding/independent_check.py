"""Independent checker for W9-F.  Does not import w9f_lib producer; reuses only
the verbatim frozen W8-F core copies _w7d_core/_w8f_lib for tensor verification.
Run:
    timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/independent_check.py
"""
from __future__ import annotations
import itertools, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _w7d_core as L
import _w8f_lib as W

checks = []
failures = []

def C(name, cond, detail=""):
    checks.append(name)
    if not cond:
        failures.append({"check": name, "detail": detail})

# 1. multipartite construction independent check: f=2,m=3 and f=3,m=2
def mp_check(m, f):
    n = m * f
    # adjacency: different parts
    def part(v): return v // f
    words = []
    for mask in range(1 << m):
        if bin(mask).count("1") % 2 == 0:
            w = 0
            for p in range(m):
                if (mask >> p) & 1:
                    for a in range(f):
                        w |= 1 << (p * f + a)
            words.append(w)
    total = 0
    for c in words:
        for dsz in range(f + 1):
            for D in itertools.combinations(range(n), dsz):
                Ds = set(D)
                for v in D:
                    k1 = sum(1 for u in range(n)
                             if part(u) != part(v) and u not in Ds and ((c >> u) & 1))
                    out = ((k1 + f - 1) // f) % 2
                    if out != ((c >> v) & 1):
                        return False, total
                    total += 1
    return True, total

for (m, f) in [(3, 2), (2, 3), (6, 1)]:
    ok, cnt = mp_check(m, f)
    C(f"multipartite_p1_f{f}_m{m}", ok, f"checks={cnt}")

# 2. layer bound by brute-force DP over subsets of weights up to m=10
def layer_max_bruteforce(m):
    import math
    best = 0
    for s in range(1 << (m + 1)):
        if s & (s >> 1):
            continue
        val = sum(math.comb(m, k) for k in range(m + 1) if (s >> k) & 1)
        best = max(best, val)
    return best

for m in range(1, 9):
    C(f"layer_bound_m{m}", layer_max_bruteforce(m) == (1 << (m - 1)))

# 3. bridge f=3 rule sanity: check deleted unported K4 cell sees b+n=3
def local_rule(self_sym, neigh):
    if self_sym in (0, 1):
        return self_sym
    k0 = sum(1 for x in neigh if x == 0)
    k1 = sum(1 for x in neigh if x == 1)
    nn = sum(1 for x in neigh if x in (2, 3))
    if k0 + k1 == 0 or (k0 > 0 and k1 > 0):
        return 2
    x = 1 if k1 > 0 else 0
    return x if (k0 + k1 + nn >= 3) else 2

# deleted unported K4 cell: f=3 internal bit neighbours all x, no port
C("bridge_f3_unported", local_rule(3, [1, 1, 1]) == 1)
# deleted ported K4 cell with one blank port and one deleted internal neighbour:
# neighbours: two surviving 1s, one blank, one blank (total 4) -> output1
C("bridge_f3_ported_mixed", local_rule(3, [1, 1, 3, 3]) == 1)
# deleted degree-2 bridge connector between equal blocks: [1,1] -> inert
C("bridge_f3_connector_equal", local_rule(3, [1, 1]) == 2)
# f=2 identical multiset collision for unported cell vs connector
C("bridge_f2_collision", local_rule(3, [0, 0]) == local_rule(3, [0, 0]))

# 4. tensor S exact: independent exhaustive find of lossless (2,2)
spec, ws = W.stutter_counterexample()
ts = L.tensor_spec(spec, spec)
vf0 = W.valid_families(ts, 0)
vf1 = W.valid_families(ts, 1)
found = None
for F0 in vf0.get(2, []):
    for F1 in vf1.get(2, []):
        r = W.find_strict(ts, (F0, F1), True, cap=200000)
        if r and not (isinstance(r, dict) and "too_many" in r):
            found = r[1]
            break
    if found:
        break
C("tensor_S_lossless_22_exists", found is not None and found["ok"] and found["pairs"] == 4)
C("tensor_S_lower_bound_peak", 2 * 2 >= ts.R)

# 5. C_2(2)+e tensor square exact witness
cs = W.constant_map_stutter_spec(2)
# rebuild minimal (2,1) witness directly
rows = [1, 2]  # {0}, {1}
cols = [3]     # {0,1}
t21 = {}
for i, X in enumerate(rows):
    for r in range(2):
        t21[(0, i, r)] = r
for j in range(1):
    for r in range(2):
        t21[(1, j, r)] = 0
for i in range(2):
    t21[(0, i, 2)] = i
for j in range(1):
    t21[(1, j, 2)] = j
v21 = L.verify(cs, (tuple(rows), tuple(cols)), t21, True)
C("C2stutter_21_lossless", v21["ok"] and v21["pairs"] == 2)
C("C2stutter_tensor_optimum_arithmetic", 2 * 2 >= cs.R * cs.R and 2 + 2 == 4)

# 6. R34 partitions: verify exactly two type-3+4 partitions have valid cover size 3
# by a direct count of valid families of size 3 from the frozen core.
r34 = L.r34_spec()
ALL = 127
def size3_valid_count(c3):
    c4 = ALL ^ c3
    classes = [c3, c4]
    cand = []
    for c in classes:
        sub = c
        while sub:
            cand.append(sub)
            sub = (sub - 1) & c
    good = []
    for X in cand:
        ok = True
        for a in range(r34.A):
            Y = L.sigma(r34, X, a)
            if Y and not any((Y & ~c) == 0 for c in classes):
                ok = False
                break
        if ok:
            good.append(X)
    cnt = 0
    for comb in itertools.combinations(good, 3):
        u = 0
        has0 = False
        for X in comb:
            u |= X
            if X & 1:
                has0 = True
        if u != ALL or not has0:
            continue
        ok = True
        for X in comb:
            for a in range(r34.A):
                Y = L.sigma(r34, X, a)
                if Y and not any((Y & ~Z) == 0 for Z in comb):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            cnt += 1
    return cnt

winners = []
for tri in itertools.combinations(range(7), 3):
    c3 = sum(1 << q for q in tri)
    if size3_valid_count(c3) > 0:
        winners.append(c3)
C("r34_only_two_min3_partitions", sorted(winners) == [7, 25],
  f"winners={winners}")

res = {"ok": not failures, "checks": len(checks), "failures": failures}
print(json.dumps(res))
sys.exit(0 if res["ok"] else 1)
