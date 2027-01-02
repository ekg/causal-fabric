"""Independent checker for W8-G. Does not import the producer.
Re-derives key base-code parameters, bracket arithmetic, rule checks and
coding-optimal sanity checks with separate implementations.
"""
from __future__ import annotations
import itertools
import json
import math
import os

CH = []


def chk(name, cond):
    CH.append({"name": name, "ok": bool(cond)})
    if not cond:
        raise AssertionError(name)


def dmin(words):
    w = list(words)
    return min((a ^ b).bit_count() for i, a in enumerate(w) for b in w[i + 1:])


# --- independent Hadamard/Paley builds ---
def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def paley_prime(p):
    S = [[1 if i == j else legendre(j - i, p) for j in range(p)] for i in range(p)]
    return [[1] + [1] * p] + [[-1] + S[i] for i in range(p)]


def gf27_ops():
    # F3[x]/(x^3+2x+1): tuple low->high (1,2,0,1)
    mod = (1, 2, 0, 1)
    def mul(a, b):
        r = [0] * 5
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                r[i + j] = (r[i + j] + x * y) % 3
        for d in range(4, 2, -1):
            c = r[d] % 3
            if c:
                for k in range(4):
                    r[d - 3 + k] = (r[d - 3 + k] - c * mod[k]) % 3
        return r[:3]
    def conv(x):
        return [(x // (3 ** i)) % 3 for i in range(3)]
    def toint(a):
        return a[0] + 3 * a[1] + 9 * a[2]
    def add(x, y):
        return sum(((x // (3 ** i) + y // (3 ** i)) % 3) * (3 ** i) for i in range(3))
    def neg(x):
        return sum(((-(x // (3 ** i))) % 3) * (3 ** i) for i in range(3))
    def pw(x, e):
        r = 1
        while e:
            if e & 1:
                r = toint(mul(conv(r), conv(x)))
            x = toint(mul(conv(x), conv(x)))
            e //= 2
        return r
    def chi(x):
        return 0 if x == 0 else (1 if pw(x, 13) == 1 else -1)
    Q = [[chi(add(i, neg(j))) for j in range(27)] for i in range(27)]
    S = [[1 if i == j else Q[i][j] for j in range(27)] for i in range(27)]
    return [[1] + [1] * 27] + [[-1] + S[i] for i in range(27)]


def hadamard_code(H):
    n = len(H)
    rows = [[H[i][j] * H[i][0] for j in range(n)] for i in range(n)]
    f = rows[0]
    rows = [[rows[i][j] * f[j] for j in range(n)] for i in range(n)]
    out = []
    for i in range(n):
        v = 0
        for j in range(1, n):
            if rows[i][j] == -1:
                v |= 1 << (j - 1)
        out.append(v)
    return sorted(out), n - 1


def is_hadamard(H):
    n = len(H)
    return all(sum(H[i][k] * H[j][k] for k in range(n)) == (n if i == j else 0)
               for i in range(n) for j in range(n))


# --- independent bracket computation ---
D6 = {6:(2,2),7:(2,2),8:(2,2),9:(4,4),10:(6,6),11:(12,12),12:(24,24),13:(32,32),
      14:(64,64),15:(128,128),16:(256,256),17:(260,340),18:(512,673),19:(1024,1237),
      20:(2048,2279),21:(3072,4096),22:(4096,6941),23:(8192,13674),24:(16384,24106),
      25:(20480,47538),26:(40960,84260),27:(81920,157285),28:(139264,291269)}
D8 = {8:(2,2),9:(2,2),10:(2,2),11:(2,2),12:(4,4),13:(4,4),14:(8,8),15:(16,16),
      16:(32,32),17:(36,36),18:(64,64),19:(128,128),20:(256,256),21:(512,512),
      22:(1024,1024),23:(2048,2048),24:(4096,4096),25:(4096,5421),26:(4224,9275),
      27:(8192,17099),28:(16384,32151)}


def upper(tab, m):
    if m <= 28:
        return tab[m][1]
    return tab[28][1] << (m - 28)


def v2(m, t):
    return sum(math.comb(m, i) for i in range(t + 1))


def bracket(n, f, tab, linear):
    t = 2 if f == 4 else 3
    target = 1 << n
    lo = hi = None
    for r in range(f, f + 35):
        m = n + r
        if lo is None and upper(tab, m + 1) >= target:
            lo = r
        if hi is None:
            if m + 1 <= 28 and tab[m + 1][0] >= target:
                hi = r
            elif (n, r) in linear:
                hi = r
        if lo is not None and hi is not None:
            break
    hlow = next(r for r in range(f, f + 60) if target * v2(n + r, t) <= (1 << (n + r)))
    return max(lo, hlow), hi


# --- independent repeated-fault model ---
B, I, Z, O = 0, 1, 2, 3


def r_R1(s, ns):
    if s != B:
        return s
    bs = [x for x in ns if x in (Z, O)]
    return bs[0] if len(bs) == 1 else I


def r_C2(s, ns):
    if s != B:
        return s
    k0 = ns.count(Z); k1 = ns.count(O); n = ns.count(B) + ns.count(I)
    b = k0 + k1
    if (b >= 2 and n >= 1) or (b == 1 and n >= 2):
        return O if k1 > k0 else Z
    return I


def r_W7C(s, ns):
    if s != B:
        return s
    k0 = ns.count(Z); k1 = ns.count(O); n = ns.count(B) + ns.count(I)
    b = k0 + k1
    if b >= 2 or (b == 1 and n >= 2):
        return O if k1 > k0 else Z
    return I


def r_cb(m, f):
    lo, hi = m - f, m - 1
    def rule(s, ns):
        if s != B:
            return s
        k0 = ns.count(Z); k1 = ns.count(O)
        if k1 == 0 and lo <= k0 <= hi:
            return Z
        if k0 == 0 and lo <= k1 <= hi:
            return O
        return I
    return rule


def update(st, adj, D, rule):
    out = []
    for v in range(len(st)):
        s = B if v in D else st[v]
        ns = [B if u in D else st[u] for u in adj[v]]
        out.append(rule(s, ns))
    return tuple(out)


def p1(adj, blocks, f, rule):
    n = len(adj)
    for bits in itertools.product((Z, O), repeat=len(blocks)):
        st = [I] * n
        for bi, bl in enumerate(blocks):
            for v in bl:
                st[v] = bits[bi]
        st = tuple(st)
        for r in range(f + 1):
            for D in itertools.combinations(range(n), r):
                if update(st, adj, set(D), rule) != st:
                    return False
    return True


def build_bridge(nb, m, edges):
    N = nb * m + len(edges)
    adj = [[] for _ in range(N)]
    blocks = [[i * m + j for j in range(m)] for i in range(nb)]
    for bl in blocks:
        for i in range(m):
            for j in range(i + 1, m):
                adj[bl[i]].append(bl[j]); adj[bl[j]].append(bl[i])
    ports = [0] * nb
    for eidx, (a, b) in enumerate(edges):
        c = nb * m + eidx
        u = blocks[a][ports[a]]; ports[a] += 1
        v = blocks[b][ports[b]]; ports[b] += 1
        adj[c] = [u, v]; adj[u].append(c); adj[v].append(c)
    return adj, blocks


def main():
    # Hadamard bases
    H20 = paley_prime(19); H24 = paley_prime(23); H28 = gf27_ops()
    for name, H in [("H20", H20), ("H24", H24), ("H28", H28)]:
        chk(name + "_hadamard", is_hadamard(H))
    c20, l20 = hadamard_code(H20)
    c24, l24 = hadamard_code(H24)
    c28, l28 = hadamard_code(H28)
    chk("c20", (len(c20), l20, dmin(c20)) == (20, 19, 10))
    chk("c24", (len(c24), l24, dmin(c24)) == (24, 23, 12))
    chk("c28", (len(c28), l28, dmin(c28)) == (28, 27, 14))
    u20 = c20 + [w ^ ((1 << 19) - 1) for w in c20]
    u24 = c24 + [w ^ ((1 << 23) - 1) for w in c24]
    u28 = c28 + [w ^ ((1 << 27) - 1) for w in c28]
    chk("u20", dmin(u20) == 9)
    chk("u24", dmin(u24) == 11)
    chk("u28", dmin(u28) == 13)
    # H20 punctured -> (18,16,9)
    low = (1 << 0) - 1
    p18 = [(w & low) | ((w >> 1) << 0) for w in c20]
    chk("p18_select16", dmin(p18[:16]) == 9)
    # simplex base
    def simplex(m):
        cols = list(range(1, 1 << m))
        return [sum(1 << j for j, v in enumerate(cols) if (u & v).bit_count() & 1) for u in range(1 << m)]
    chk("simplex4", (len(simplex(4)), dmin(simplex(4))) == (16, 8))
    chk("simplex5", (len(simplex(5)), dmin(simplex(5))) == (32, 16))
    p30 = [((w >> 1)) for w in simplex(5)]
    chk("simplex5_punctured", dmin(p30) == 15)

    # bracket spot checks and full extensions
    lin4 = {(n, r) for n, r in [(18,10),(19,10),(20,10),(21,10),(22,10),(23,10),
                               (24,11),(25,11),(26,11),(27,11),(28,11),(29,11)]}
    exp4 = {12:(8,9),13:(9,9),15:(9,10),17:(9,10),18:(9,10),22:(9,10),23:(10,10),24:(10,11),29:(10,11)}
    for n, v in exp4.items():
        chk(f"f4_n{n}", bracket(n, 4, D6, lin4) == v)
    lin6 = {(13,13),(14,13),(15,14),(16,14),(17,14)}
    exp6 = {1:(6,6),12:(11,11),13:(12,13),14:(12,13),15:(13,14),16:(13,14),17:(13,14)}
    for n, v in exp6.items():
        chk(f"f6_n{n}", bracket(n, 6, D8, lin6) == v)

    # count-blind interval conflicts and corollaries
    for f in range(1, 5):
        for m in range(f + 1, f + 6):
            block = set(range(m - f, m))
            for t in range(0, 2 * (f + m) + 1):
                J = set(range(max(0, t - f + 1), t + 1))
                pred = t <= m - f - 1 or t >= m + f - 1
                chk(f"cb_pred_f{f}_m{m}_t{t}", (not pred) == bool(J & block))

    # exhaustive rule checks
    adj, blocks = build_bridge(4, 2, [(0,1),(1,2),(2,3),(3,0)])
    chk("f1_bridge_R1", p1(adj, blocks, 1, r_R1))
    edges = list(itertools.combinations(range(4), 2))
    adj, blocks = build_bridge(4, 3, edges)
    chk("f2_bridge_C2", p1(adj, blocks, 2, r_C2))
    chk("f2_bridge_W7C_fails", not p1(adj, blocks, 2, r_W7C))
    adj, blocks = build_bridge(2, 4, [(0,1)] * 4)
    chk("f3_bridge_C2", p1(adj, blocks, 3, r_C2))
    # high-arity count-blind f=2
    m, f = 3, 2
    N = 2 * m + 1
    adj = [[] for _ in range(N)]
    blocks = [[0,1,2],[3,4,5]]
    for bl in blocks:
        for i in range(m):
            for j in range(i + 1, m):
                adj[bl[i]].append(bl[j]); adj[bl[j]].append(bl[i])
    for u in range(6):
        adj[6].append(u); adj[u].append(6)
    chk("countblind_higharity_f2", p1(adj, blocks, f, r_cb(m, f)))

    # coding optimal snippets
    def parity_rule(s, ns):
        if s != B:
            return s
        return O if ns.count(O) % 2 else Z
    s = 5
    words = [w for w in range(1 << s) if w.bit_count() % 2 == 0]
    adj = [[u for u in range(s) if u != v] for v in range(s)]
    ok = True
    for w in words:
        st = tuple(O if (w >> v) & 1 else Z for v in range(s))
        for v in range(s):
            if update(st, adj, {v}, parity_rule) != st:
                ok = False
    chk("parity_1slr_K5", ok)
    # hypercube max independent sets m<=3
    for m in (2, 3):
        target = 1 << (m - 1)
        cnt = 0; parity = 0
        for comb in itertools.combinations(range(1 << m), target):
            if all((comb[i] ^ comb[j]).bit_count() >= 2 for i in range(target) for j in range(i + 1, target)):
                cnt += 1
                ev = sum(1 for w in comb if w.bit_count() % 2 == 0)
                if ev in (0, target):
                    parity += 1
        chk(f"hypercube_unique_m{m}", cnt == 2 and parity == 2)

    print(json.dumps({"ok": all(c["ok"] for c in CH), "checks": len(CH),
                      "failures": [c["name"] for c in CH if not c["ok"]]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
