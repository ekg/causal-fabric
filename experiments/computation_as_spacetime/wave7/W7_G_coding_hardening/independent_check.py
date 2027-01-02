#!/usr/bin/env python3
"""
Independent checker for W7-G lab results.

Does not import the producer. Recomputes the coding tables (from the same
transcribed database bounds, independently coded), generator constructions
(NR via octacode, QR via GF(2^8) cyclic code), clique-gap brute checks,
rule truth-table hashes for rule C, a local one-step closure check, and
a blow-up campaign on a regenerated path/cycle graph.

Prints a JSON summary and exits nonzero if any check fails.
"""
import hashlib
import json
import math
import os
import random
import sys
from itertools import combinations, product

HERE = os.path.dirname(os.path.abspath(__file__))
BLANK, INERT, BIT0, BIT1 = 0, 1, 2, 3


def hamming_weight(x):
    return sum(x)


def v2_ball(m, t):
    return sum(math.comb(m, i) for i in range(min(t, m) + 1))


def ceil_div(a, b):
    return -((-a) // b)


def min_dist(code):
    best = len(code[0])
    for i, a in enumerate(code):
        for b in code[i + 1:]:
            d = sum(1 for x, y in zip(a, b) if x != y)
            if d < best:
                best = d
    return best


def code_hash(code):
    rows = sorted(sorted(list(c)) for c in code)
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def punct(code, idx=0):
    return sorted({c[:idx] + c[idx + 1:] for c in code})


def shorten(code, idx=0):
    return sorted({c[:idx] + c[idx + 1:] for c in code if c[idx] == 0})


def nr_code():
    G = [[1, 1, 2, 1, 3, 0, 0, 0],
         [1, 0, 1, 2, 1, 3, 0, 0],
         [1, 0, 0, 1, 2, 1, 3, 0],
         [1, 0, 0, 0, 1, 2, 1, 3]]
    gray = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 0)}
    out = set()
    for a in product(range(4), repeat=4):
        z = [sum(a[i] * G[i][j] for i in range(4)) % 4 for j in range(8)]
        bits = []
        for s in z:
            bits.extend(gray[s])
        out.add(tuple(bits))
    return sorted(out)


def qr_code():
    def gmul(a, b):
        r = 0
        for _ in range(8):
            if b & 1:
                r ^= a
            hi = a & 0x80
            a = (a << 1) & 0xFF
            if hi:
                a ^= 0x1D
            b >>= 1
        return r

    def gpow(a, e):
        r = 1
        for _ in range(e):
            r = gmul(r, a)
        return r

    def pmul(p, q):
        r = [0] * (len(p) + len(q) - 1)
        for i, a in enumerate(p):
            if a:
                for j, b in enumerate(q):
                    if b:
                        r[i + j] ^= gmul(a, b)
        return r

    alpha = 1
    for _ in range(15):
        alpha = gmul(alpha, 2)
    qr = sorted({(i * i) % 17 for i in range(1, 17)})
    g = [1]
    for r in qr:
        g = pmul(g, [gpow(alpha, r), 1])
    gb = [x & 1 for x in g]
    rows = []
    for i in range(9):
        row = [0] * 17
        for j, c in enumerate(gb):
            row[(i + j) % 17] ^= c
        rows.append(row)
    cyc = set()
    for mask in range(1 << 9):
        v = [0] * 17
        for i in range(9):
            if (mask >> i) & 1:
                v = [x ^ y for x, y in zip(v, rows[i])]
        cyc.add(tuple(v))
    cyc = sorted(cyc)
    ext = sorted({c + (sum(c) % 2,) for c in cyc})
    return cyc, ext


def rule_C(self_sym, neigh):
    if self_sym in (BIT0, BIT1):
        return self_sym
    if self_sym == INERT:
        return INERT
    b0 = sum(1 for x in neigh if x == BIT0)
    b1 = sum(1 for x in neigh if x == BIT1)
    b = b0 + b1
    n = len(neigh) - b
    if b >= 2 or (b == 1 and n >= 2):
        return BIT1 if b1 > b0 else BIT0
    return INERT


def truth_hash_C(arity):
    entries = {}
    for s in range(4):
        for nb in product(range(4), repeat=arity - 1):
            entries[(s, tuple(sorted(nb)))] = rule_C(s, list(nb))
    canon = [[list(k), entries[k]] for k in sorted(entries, key=lambda z: (z[0], z[1]))]
    blob = json.dumps({"arity": arity, "table": canon}, separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def interval(a, r, s):
    lo = max(0, a - r)
    hi = min(a, s - 1 - r)
    return set(range(lo, hi + 1)) if lo <= hi else set()


def conflict(x, y, s, f):
    wx, wy = sum(x), sum(y)
    for v in range(s):
        if x[v] == y[v]:
            continue
        a, b = wx - x[v], wy - y[v]
        for r in range(f):
            if interval(a, r, s) & interval(b, r, s):
                return True
    return False


def main():
    results_path = os.path.join(HERE, "results.json")
    with open(results_path) as fh:
        res = json.load(fh)
    failures = []
    n_checks = 0

    def chk(name, cond, detail=""):
        nonlocal n_checks
        n_checks += 1
        if not cond:
            failures.append({"name": name, "detail": str(detail)})

    # 1. producer checks all passed and count matches
    chk("producer all_passed", res["independent_checks"]["all_passed"] is True)
    chk("producer check count consistent",
        res["independent_checks"]["count"] == len(res["independent_checks"]["checks"]))
    chk("producer no failed check",
        all(c["passed"] for c in res["independent_checks"]["checks"]))

    # 2. recompute r2(n,4) and r2(n,6) tables from transcribed database bounds
    A26 = {6: (2, 2), 7: (2, 2), 8: (2, 2), 9: (4, 4), 10: (6, 6), 11: (12, 12),
           12: (24, 24), 13: (32, 32), 14: (64, 64), 15: (128, 128),
           16: (256, 256), 17: (260, 340), 18: (512, 673),
           19: (1024, 1237), 20: (2048, 2279), 21: (3072, 4096),
           22: (4096, 6941), 23: (8192, 13674), 24: (16384, 24106),
           25: (20480, 47538), 26: (40960, 84260), 27: (81920, 157285),
           28: (139264, 291269)}
    A28 = {8: (2, 2), 9: (2, 2), 10: (2, 2), 11: (2, 2), 12: (4, 4),
           13: (4, 4), 14: (8, 8), 15: (16, 16), 16: (32, 32), 17: (36, 36),
           18: (64, 64), 19: (128, 128), 20: (256, 256), 21: (512, 512),
           22: (1024, 1024), 23: (2048, 2048), 24: (4096, 4096),
           25: (4096, 5421), 26: (4224, 9275), 27: (8192, 17099),
           28: (16384, 32151)}

    def b25(m):
        if m <= 4:
            return (1, 1)
        if m == 5:
            return (2, 2)
        return A26.get(m + 1)

    def b27(m):
        if m <= 6:
            return (1, 1)
        if m == 7:
            return (2, 2)
        return A28.get(m + 1)

    def r2_table(bf, nmax):
        out = {}
        for n in range(1, nmax + 1):
            target = 1 << n
            poss = guar = None
            for r in range(0, 41):
                b = bf(n + r)
                if b is None:
                    break
                if poss is None and b[1] >= target:
                    poss = r
                if guar is None and b[0] >= target:
                    guar = r
            out[str(n)] = (poss, guar)
        return out

    t4 = r2_table(b25, 17)
    t6 = r2_table(b27, 13)
    for n in range(1, 18):
        rec = res["coding"]["r2_f4"][str(n)]
        chk(f"r2_f4 bounds n={n}", (rec["r_possible_lower"], rec["r_guaranteed_upper"]) == t4[str(n)],
            (rec, t4[str(n)]))
        if rec["kind"] == "exact":
            chk(f"r2_f4 exact n={n}", rec["r"] == rec["r_possible_lower"] == rec["r_guaranteed_upper"])
    for n in range(1, 14):
        rec = res["coding"]["r2_f6"][str(n)]
        poss, guar = t6[str(n)]
        chk(f"r2_f6 bounds n={n}", (rec["r_possible_lower"], rec["r_guaranteed_upper"]) == (poss, guar),
            (rec, (poss, guar)))

    # 3. check explicit exact rows with Hamming / Plotkin independent
    def hlow(n, f):
        t = f // 2
        for r in range(0, 100):
            m = n + r
            if (1 << n) * v2_ball(m, t) <= (1 << m):
                return r
        return None

    def plow(n, f):
        d = f + 1
        den = 1 << n
        return max(0, ceil_div(2 * d * (den - 1) - n * den, den))

    for n in (5, 6, 7, 8, 9):
        r = res["coding"]["r2_f4"][str(n)]["r"]
        chk(f"hamming excludes r-1 n={n}", (1 << n) * v2_ball(n + r - 1, 2) > (1 << (n + r - 1)))
        chk(f"plotkin <= r n={n}", plow(n, 4) <= r)
        chk(f"hamming <= r n={n}", hlow(n, 4) <= r)

    # 4. NR explicit code and derived codes
    nr = nr_code()
    chk("NR size 256", len(nr) == 256)
    chk("NR dmin 6", min_dist(nr) == 6)
    chk("NR hash matches", code_hash(nr) == res["coding"]["explicit_codes"]["NR"]["derived"]["NR_16_256_6"]["hash"])
    p15 = punct(nr)
    s14 = shorten(p15)
    s13 = shorten(s14)
    s12 = shorten(s13)
    for key, code, n, size, d in [
        ("punctured_15_256_5", p15, 15, 256, 5),
        ("shortened_14_128_5", s14, 14, 128, 5),
        ("shortened_13_64_5", s13, 13, 64, 5),
        ("Nadler_12_32_5", s12, 12, 32, 5),
    ]:
        rec = res["coding"]["explicit_codes"]["NR"]["derived"][key]
        chk(f"{key} indep", (len(code), min_dist(code)) == (size, d))
        chk(f"{key} hash", rec["hash"] == code_hash(code))
    # nonlinearity witness valid
    w = res["coding"]["explicit_codes"]["NR"]["nonlinearity_witness"]
    if w:
        c, d, x = tuple(w[0]), tuple(w[1]), tuple(w[2])
        chk("nonlinear witness in NR", c in set(nr) and d in set(nr))
        chk("nonlinear witness xor absent", x not in set(nr))
        chk("nonlinear witness xor correct", tuple(a ^ b for a, b in zip(c, d)) == x)

    # 5. QR code
    cyc, ext = qr_code()
    chk("QR 17 d5 size512", (len(cyc), min_dist(cyc)) == (512, 5))
    chk("QR 18 d6 size512", (len(ext), min_dist(ext)) == (512, 6))
    chk("QR17 hash", code_hash(cyc) == res["coding"]["explicit_codes"]["QR"]["derived"]["QR_17_9_5"]["hash"])
    chk("QR18 hash", code_hash(ext) == res["coding"]["explicit_codes"]["QR"]["derived"]["QR_ext_18_9_6"]["hash"])
    qr16 = shorten(cyc)
    chk("QR16 d5", (len(qr16), min_dist(qr16)) == (256, 5))

    # 6. [10,3,5], [11,4,5] constructions
    patterns = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0),
                (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    counts = [2, 2, 2, 1, 1, 1, 1]
    cols = []
    for p, c in zip(patterns, counts):
        cols += [p] * c
    words = []
    for u in range(8):
        uu = [(u >> i) & 1 for i in range(3)]
        words.append(tuple(sum(a * b for a, b in zip(uu, p)) % 2 for p in cols))
    chk("linear 10,3,5 indep", min(sum(w) for w in words if any(w)) == 5 and len(words) == 8)
    allcols = [tuple((x >> i) & 1 for i in range(4)) for x in range(1, 16)]
    rem = {(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (1, 1, 0, 0)}
    cols4 = [p for p in allcols if p not in rem]
    ws = []
    for u in range(1, 16):
        uu = [(u >> i) & 1 for i in range(4)]
        ws.append(sum(sum(a * b for a, b in zip(uu, p)) % 2 for p in cols4))
    chk("linear 11,4,5 indep", min(ws) == 5 and len(words) == 8)

    # 7. n=2 balanced exact formula up to f=200
    for f in range(0, 201):
        d = f + 1
        if d % 2 == 0:
            x = y = z = d // 2
        else:
            x = (d + 1) // 2
            y = (d + 1) // 2
            z = (d - 1) // 2
        wts = []
        for u in (1, 2, 3):
            uu = [(u >> i) & 1 for i in range(2)]
            # columns counts x of (1,0), y of (0,1), z of (1,1)
            w = x * uu[0] + y * uu[1] + z * (uu[0] ^ uu[1])
            wts.append(w)
        m = x + y + z
        r = m - 2
        chk(f"n2 f={f} construction", min(wts) >= d and m == ceil_div(3 * d, 2))
        chk(f"n2 f={f} plotkin", r == plow(2, f) and r == ceil_div(3 * f - 1, 2) if f >= 1 else r == 0)

    # 8. clique gap brute force small
    for s in range(3, 7):
        for f in range(2, 4):
            if f + 1 > s:
                continue
            words = [tuple((mask >> i) & 1 for i in range(s)) for mask in range(1 << s)]
            bad = 0
            for i, x in enumerate(words):
                for y in words[i + 1:]:
                    safe = abs(sum(x) - sum(y)) >= f + 1
                    conf = conflict(x, y, s, f)
                    if safe == conf:
                        bad += 1
            chk(f"clique gap s={s} f={f}", bad == 0, bad)

    # 9. rule C truth hashes
    for arity in (3, 4, 5, 6):
        rec = res["repeated_faults"]["rules"][f"rule_C_arity{arity}"]
        chk(f"rule_C hash arity {arity}", rec["sha256"] == truth_hash_C(arity))
        chk(f"rule_C symmetric arity {arity}", rec["symmetric"] and rec["bits_persist"] and rec["inert_persists"])

    # 10. independent local one-step closure for rule C f=3 (two K4 blocks)
    f = 3
    m = 4
    adj = [set() for _ in range(2 * m)]
    for i in range(2):
        for a in range(m):
            for b in range(a + 1, m):
                adj[i * m + a].add(i * m + b)
                adj[i * m + b].add(i * m + a)
    # path between port block0 vertex0 and block1 vertex0
    w1, w2 = 2 * m, 2 * m + 1
    adj.extend([set(), set()])
    adj[w1].update([0, w2])
    adj[w2].update([w1, m])
    adj[0].add(w1)
    adj[m].add(w2)
    # pendants for remaining block vertices
    nxt = 2 * m + 2
    for i in range(2):
        for a in range(1, m):
            adj.append(set())
            v = i * m + a
            adj[v].add(nxt)
            adj[nxt].add(v)
            nxt += 1
    V = nxt
    chk("indep local max degree", max(len(a) for a in adj) <= f + 1)

    def pristine(b0, b1):
        st = [INERT] * V
        for a in range(m):
            st[a] = BIT1 if b0 else BIT0
            st[m + a] = BIT1 if b1 else BIT0
        return st

    bad = 0
    trials = 0
    for b0, b1 in product((0, 1), repeat=2):
        st = pristine(b0, b1)
        for r in range(f + 1):
            for D in combinations(range(V), r):
                y = st[:]
                for v in D:
                    y[v] = BLANK
                out = [rule_C(y[v], [y[u] for u in sorted(adj[v])]) for v in range(V)]
                trials += 1
                if out != st:
                    bad += 1
    chk("indep rule C local closure f=3", bad == 0, f"trials={trials} bad={bad}")

    # 11. independent small repeated campaign on regenerated cycle8 blow-up f=3
    n = 8
    base = [set() for _ in range(n)]
    for i in range(n):
        base[i].add((i + 1) % n)
        base[i].add((i - 1) % n)
    m = 4
    V = n * m
    adj2 = [set() for _ in range(V)]
    for i in range(n):
        for a in range(m):
            for b in range(a + 1, m):
                adj2[i * m + a].add(i * m + b)
                adj2[i * m + b].add(i * m + a)
    nxt = V
    # port assignments: vertex0 -> next base neighbor, vertex1 -> prev
    port_for = {}
    for i in range(n):
        # base[i] sorted: {(i-1)%n, (i+1)%n}
        for k, j in enumerate(sorted(base[i])):
            port_for[(i, j)] = i * m + k
    for i in range(n):
        j = (i + 1) % n
        p, q = port_for[(i, j)], port_for[(j, i)]
        adj2.extend([set(), set()])
        adj2[nxt].update([p, nxt + 1])
        adj2[nxt + 1].update([nxt, q])
        adj2[p].add(nxt)
        adj2[q].add(nxt + 1)
        nxt += 2
    chk("indep campaign max degree", max(len(a) for a in adj2) <= 4)
    rng = random.Random(77)
    rec = [1 if i % 3 == 0 else 0 for i in range(n)]
    badc = 0
    for t in range(15):
        st = [INERT] * nxt
        for i in range(n):
            sym = BIT1 if rec[i] else BIT0
            for a in range(m):
                st[i * m + a] = sym
        r = rng.randint(0, 3)
        D = rng.sample(range(nxt), r)
        y = st[:]
        for v in D:
            y[v] = BLANK
        out = [rule_C(y[v], [y[u] for u in sorted(adj2[v])]) for v in range(nxt)]
        if out != st:
            badc += 1
    chk("indep cycle8 blowup campaign", badc == 0, badc)

    # 12. structural f-core facts
    sc = res["coding"]["local_coding"]["structural_cores"]
    chk("f3 core blocks only", sc["f3_torus4x4"]["core_equals_blocks"])
    chk("f4 core blocks only", sc["f4_torus4x4"]["core_equals_blocks"])
    chk("f2 core not block-only", not sc["f2_cycle16"]["core_contains_only_blocks"])

    # 13. all campaigns passed
    chk("all campaigns ok", all(v["ok"] for v in res["repeated_faults"]["campaigns"].values()))

    out = {"ok": not failures, "checks": n_checks, "failures": failures}
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
