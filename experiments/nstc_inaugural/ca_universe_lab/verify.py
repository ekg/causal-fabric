"""Independent verifier for the CA-universe lab.

Shares NO code with the lab modules: this file re-implements, naively
and from scratch, every primitive it needs (ring/line simulation, rule
transforms, patch vectors, necklace canons, band compatibility, de
Bruijn spectra) using only the Python standard library, then re-checks
each machine-readable claim recorded in data/results.json.

Usage:
    python3 verify.py [path/to/results.json]

Writes verify_report.json next to the results file and exits 0 iff
every claim re-verifies.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path


# ---------------- naive primitives (independent) ----------------


def n_step(rule, N, x):
    out = 0
    for i in range(N):
        l = (x >> ((i - 1) % N)) & 1
        c = (x >> i) & 1
        r = (x >> ((i + 1) % N)) & 1
        out |= ((rule >> (4 * l + 2 * c + r)) & 1) << i
    return out


def n_hist(rule, N, x0, T):
    xs = [x0]
    for _ in range(T - 1):
        xs.append(n_step(rule, N, xs[-1]))
    return xs


def n_lstep(rule, w, x, bl=0, br=0):
    out = 0
    for i in range(w):
        if i == 0:
            l, c, r = bl, x & 1, (x >> 1) & 1 if w > 1 else bl
        elif i == w - 1:
            l, c, r = (x >> (w - 2)) & 1, (x >> (w - 1)) & 1, br
        else:
            l, c, r = (x >> (i - 1)) & 1, (x >> i) & 1, (x >> (i + 1)) & 1
        out |= ((rule >> (4 * l + 2 * c + r)) & 1) << i
    return out


def n_lhist(rule, w, x0, T, bl=0, br=0):
    xs = [x0]
    for _ in range(T - 1):
        xs.append(n_lstep(rule, w, xs[-1], bl, br))
    return xs


def rule_mirror(rule):
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for r in (0, 1):
                out |= ((rule >> (4 * l + 2 * c + r)) & 1) << (4 * r + 2 * c + l)
    return out


def n_patch(hists, N):
    vec = [0] * 16
    for t in range(len(hists) - 1):
        for i in range(N):
            l = (hists[t] >> ((i - 1) % N)) & 1
            c = (hists[t] >> i) & 1
            r = (hists[t] >> ((i + 1) % N)) & 1
            o = (hists[t + 1] >> i) & 1
            vec[2 * (4 * l + 2 * c + r) + o] += 1
    return vec


def bits_of(x, N):
    return [(x >> i) & 1 for i in range(N)]


def word_int(bits):
    v = 0
    for b in bits:
        v = 2 * v + b
    return v


def n_dih_canon(hists, N):
    """Canonical form of a history up to rotation/reflection, naive."""
    cands = []
    for flip in (False, True):
        for k in range(N):
            layers = []
            for x in hists:
                b = bits_of(x, N)
                if flip:
                    b = b[::-1]
                b = b[-k:] + b[:-k] if k else b
                layers.append(word_int(b))
            cands.append(tuple(layers))
    return min(cands)


def n_ballaut_order(N):
    balls = [frozenset({(i - 1) % N, i, (i + 1) % N}) for i in range(N)]
    fam = set(balls)
    cnt = 0
    for tau in itertools.permutations(range(N)):
        if all(frozenset(tau[j] for j in b) in fam for b in balls):
            cnt += 1
    return cnt


def n_band_compatible(N, seq):
    """seq = list of per-layer permutations; check every band edge."""
    T = len(seq)
    for t in range(T - 1):
        st, sn = seq[t], seq[t + 1]
        for i in range(N):
            for j in ((i - 1) % N, i, (i + 1) % N):
                if st[j] not in {(sn[i] - 1) % N, sn[i], (sn[i] + 1) % N}:
                    return False
    return True


def n_apply_seq(hists, seq, N):
    out = []
    for x, s in zip(hists, seq):
        b = bits_of(x, N)
        nb = [0] * N
        for i in range(N):
            nb[s[i]] = b[i]
        out.append(word_int(nb))
    return tuple(out)


def n_degree_profiles(geom, N, T):
    prof = []
    for t in range(T):
        indeg = [0] * N if t == 0 else ([3] * N if geom == "ring" else [2] + [3] * (N - 2) + [2])
        outdeg = [0] * N if t == T - 1 else ([3] * N if geom == "ring" else [2] + [3] * (N - 2) + [2])
        prof.append((tuple(sorted(indeg)), tuple(sorted(outdeg))))
    return tuple(prof)


def n_consistent_rules(hists, N):
    seen = {}
    for t in range(len(hists) - 1):
        for i in range(N):
            l = (hists[t] >> ((i - 1) % N)) & 1
            c = (hists[t] >> i) & 1
            r = (hists[t] >> ((i + 1) % N)) & 1
            o = (hists[t + 1] >> i) & 1
            seen.setdefault(4 * l + 2 * c + r, set()).add(o)
    if any(len(v) > 1 for v in seen.values()):
        return []
    fixed = {k: next(iter(v)) for k, v in seen.items()}
    out = []
    for free_bits in range(256):
        ok = True
        for w, o in fixed.items():
            if ((free_bits >> w) & 1) != o:
                ok = False
                break
        if ok:
            out.append(free_bits)
    return out


def n_r2_hist(tbl, N, x0, T):
    """Radius-2 rule history on ring N >= 5."""
    xs = [x0]
    for _ in range(T - 1):
        x = xs[-1]
        out = 0
        for i in range(N):
            w = 0
            for d in (-2, -1, 0, 1, 2):
                w = (w << 1) | ((x >> ((i + d) % N)) & 1)
            out |= ((tbl >> w) & 1) << i
        xs.append(out)
    return xs


def n_kmer_counts(x, N, k):
    counts = [0] * (1 << k)
    for i in range(N):
        w = 0
        for d in range(k):
            w = (w << 1) | ((x >> ((i + d) % N)) & 1)
        counts[w] += 1
    return counts


def n_necklace_canon(x, N):
    cands = []
    b = bits_of(x, N)
    for flip in (False, True):
        bb = b[::-1] if flip else b
        for k in range(N):
            r = bb[-k:] + bb[:-k] if k else bb
            cands.append(word_int(r))
    return min(cands)


# ---------------- claim dispatch ----------------


def check_claim(c):
    t = c["type"]
    if t == "dihedral_merge":
        u1, u2 = c["u1"], c["u2"]
        h1 = n_hist(u1["rule"], u1["size"], u1["x0"], u1["T"])
        h2 = n_hist(u2["rule"], u2["size"], u2["x0"], u2["T"])
        return n_dih_canon(h1, u1["size"]) == n_dih_canon(h2, u2["size"]), \
            "dihedral canonical keys equal"
    if t == "causal_merge_beyond_dihedral":
        u1, u2, seq = c["u1"], c["u2"], c["seq"]
        N, T = c["N"], c["T"]
        if not n_band_compatible(N, seq):
            return False, "claimed automorphism is not band-compatible"
        h1 = n_hist(u1["rule"], N, u1["x0"], T)
        h2 = n_hist(u2["rule"], N, u2["x0"], T)
        if n_apply_seq(h1, seq, N) != tuple(h2):
            return False, "labels do not match under the claimed automorphism"
        if n_dih_canon(h1, N) == n_dih_canon(h2, N):
            return False, "pair is dihedrally equivalent after all"
        return True, "causal merge beyond dihedral re-verified"
    if t == "hist_pair_unequal":
        h1 = n_hist(c["ruleA"], c["N"], c["x0A"], c["T"])
        h2 = n_hist(c["ruleB"], c["N"], c["x0B"], c["T"])
        return tuple(h1) != tuple(h2), "labeled histories differ"
    if t == "coverage_class":
        h = n_hist(c["rule"], c["N"], c["x0"], c["T"])
        found = n_consistent_rules(h, c["N"])
        return len(found) == c["claimed_class_size"], \
            f"consistent-rule count {len(found)} == claimed {c['claimed_class_size']}"
    if t == "temporal_pair":
        N, T_obs = c["N"], c["T_obs"]

        def obs(x0, rule, m):
            xs = [x0]
            x = x0
            for _ in range(T_obs - 1):
                for _ in range(m):
                    x = n_step(rule, N, x)
                xs.append(x)
            return xs

        for x0 in range(1 << N):
            if obs(x0, c["f"], c["m"]) != obs(x0, c["g"], c["k"]):
                return False, f"observed sequences differ at x0={x0}"
        return True, "all observed sequences equal"
    if t == "ballaut_order":
        got = n_ballaut_order(c["N"])
        return got == c["claimed"], f"BallAut({c['N']}) = {got} == {c['claimed']}"
    if t == "debruijn_pair":
        S1, S2 = c["S1"], c["S2"]
        want = [1] * 32
        if n_kmer_counts(S1, 32, 5) != want or n_kmer_counts(S2, 32, 5) != want:
            return False, "not both de Bruijn order 5"
        if n_necklace_canon(S1, 32) == n_necklace_canon(S2, 32):
            return False, "dihedrally equivalent after all"
        return True, "identical 5-spectra, distinct dihedral necklaces"
    if t == "patch_equal":
        u1, u2 = c["u1"], c["u2"]
        v1 = n_patch(n_hist(u1["rule"], u1["N"], u1["x0"], u1["T"]), u1["N"])
        v2 = n_patch(n_hist(u2["rule"], u2["N"], u2["x0"], u2["T"]), u2["N"])
        return v1 == v2, "patch vectors equal"
    if t == "patch_unequal":
        u1, u2 = c["u1"], c["u2"]
        v1 = n_patch(n_hist(u1["rule"], u1["N"], u1["x0"], u1["T"]), u1["N"])
        v2 = n_patch(n_hist(u2["rule"], u2["N"], u2["x0"], u2["T"]), u2["N"])
        return v1 != v2, "patch vectors differ"
    if t == "geom_separation":
        u1, u2 = c["u1"], c["u2"]
        p1 = n_degree_profiles(u1["geom"], u1["size"], u1["T"])
        p2 = n_degree_profiles(u2["geom"], u2["size"], u2["T"])
        return p1 != p2, "poset degree profiles differ (iso invariant)"
    if t == "out_of_space_empty":
        h = n_r2_hist(c["R2"], c["N"], c["x0"], c["T"])
        found = n_consistent_rules(h, c["N"])
        return len(found) == 0, "no radius-1 rule reproduces the radius-2 history"
    return False, f"unknown claim type {t}"


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else
                Path(__file__).resolve().parent / "data" / "results.json")
    results = json.loads(Path(path).read_text())
    claims = results["claims_for_verifier"]
    failures = []
    checked = 0
    for c in claims:
        ok, why = check_claim(c)
        checked += 1
        if not ok:
            failures.append({"claim": c, "reason": why})
    report = {
        "claims_checked": checked,
        "failures": failures,
        "passed": not failures,
        "verifier": "verify.py (independent naive re-implementation, stdlib only)",
    }
    out = Path(path).resolve().parent / "verify_report.json"
    out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    print(f"verify.py: {checked} claims checked, {len(failures)} failures "
          f"-> {'PASS' if not failures else 'FAIL'} ({out})")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
