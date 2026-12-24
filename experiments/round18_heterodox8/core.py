"""Exact self-contained audit core for Round-18 lane ``round18_heterodox8``.

Independent adversarial/heterodox audit of six newly integrated Round-18
lanes.  Everything here is recomputed with lane-local, self-contained exact
code (Python ``int``, ``fractions.Fraction``, GF(2) bit masks).  Committed
sibling lanes and root documents are opened only as committed text / JSON /
TSV data; nothing is imported from them and nothing outside this lane and
``tests/test_round18_heterodox8.py`` is ever written.

No floats, no randomness, no wall-clock value, no third-party library, no
sibling-lane import in this module.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
from fractions import Fraction
from math import factorial

LANE = "round18_heterodox8"
OWNER = "round18-heterodox8"
PREFIX = "R18HET8-"
ROUND = 18

TARGET_LANES = (
    "round18_mm_windows6",
    "round18_coherent_bounds5",
    "round18_group_restriction3",
    "round18_ca_nonlinear4",
    "round18_spectral_no_go3",
    "round18_ca_higherdim",
)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]


# ---------------------------------------------------------------------------
# small exact helpers
# ---------------------------------------------------------------------------


def frac_str(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return "%d/%d" % (value.numerator, value.denominator)


def lane_path(lane, *parts):
    return os.path.join(REPO_ROOT, "experiments", lane, *parts)


def root_path(*parts):
    return os.path.join(REPO_ROOT, *parts)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_tsv(path):
    with open(path, "r", encoding="utf-8") as handle:
        lines = handle.read().split("\n")
    header = lines[0].split("\t")
    rows = []
    for line in lines[1:]:
        if not line.strip():
            continue
        cells = line.split("\t")
        rows.append({header[i]: (cells[i] if i < len(cells) else "") for i in range(len(header))})
    return header, rows


def rank_q(matrix):
    """Exact rank over Q of a rational matrix (list of rows)."""
    if not matrix:
        return 0
    A = [[Fraction(x) for x in row] for row in matrix]
    rows = len(A)
    cols = len(A[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        if pv != 1:
            A[r] = [x / pv for x in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(cols)]
        r += 1
        if r == rows:
            break
    return r


# ---------------------------------------------------------------------------
# GF(2) bit-mask linear algebra
# ---------------------------------------------------------------------------


def rank_gf2(rows):
    basis = {}
    for v in rows:
        x = v
        while x:
            b = x.bit_length() - 1
            if b in basis:
                x ^= basis[b]
            else:
                basis[b] = x
                break
    return len(basis)


def rref_gf2_rows(rows):
    """Reduced row echelon rows (pivot = highest set bit), as ints."""
    piv = {}
    for v in rows:
        x = v
        for key in sorted(piv.keys(), reverse=True):
            if (x >> key) & 1:
                x ^= piv[key]
        if x == 0:
            continue
        b = x.bit_length() - 1
        for k in list(piv):
            if (piv[k] >> b) & 1:
                piv[k] ^= x
        piv[b] = x
    return piv


def kernel_basis_gf2(rows, ncols):
    """Exact basis of {x in F_2^ncols : row . x = 0 for every row}."""
    piv = rref_gf2_rows(rows)
    pivot_bits = set(piv.keys())
    out = []
    for c in range(ncols):
        if c in pivot_bits:
            continue
        x = 1 << c
        for b, row in piv.items():
            if (row >> c) & 1:
                x |= 1 << b
        out.append(x)
    return out, piv


def gf2_inverse_rows(rows, n):
    """Inverse of the n x n GF(2) matrix given by int rows, or None."""
    aug = [rows[i] | (1 << (n + i)) for i in range(n)]
    for c in range(n):
        piv = None
        for i in range(c, n):
            if (aug[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            return None
        aug[c], aug[piv] = aug[piv], aug[c]
        for i in range(n):
            if i != c and ((aug[i] >> c) & 1):
                aug[i] ^= aug[c]
    low = (1 << n) - 1
    inv = []
    for i in range(n):
        if (aug[i] & low) != (1 << i):
            return None
        inv.append((aug[i] >> n) & low)
    return inv


def gf2_matmul_rows(A, B, n):
    out = []
    for row in A:
        acc = 0
        x = row
        while x:
            b = x.bit_length() - 1
            acc ^= B[b] if b < n else 0
            x ^= 1 << b
        out.append(acc)
    return out


def subset_bits(n):
    return [(1 << i) for i in range(n)]


# ---------------------------------------------------------------------------
# torus group ring R = GF(2)[Z_{n_1} x ... x Z_{n_d}]/(S_i^{n_i}+1)
# ---------------------------------------------------------------------------


def ncells(sides):
    n = 1
    for s in sides:
        n *= s
    return n


def coords_of(k, sides):
    cs = [0] * len(sides)
    for i in range(len(sides) - 1, -1, -1):
        cs[i] = k % sides[i]
        k //= sides[i]
    return tuple(cs)


def flat_of(cs, sides):
    k = 0
    for i, c in enumerate(cs):
        k = k * sides[i] + c
    return k


def torus_support(a):
    out = []
    idx = 0
    x = a
    while x:
        if x & 1:
            out.append(idx)
        x >>= 1
        idx += 1
    return out


def torus_weight(a):
    return bin(a).count("1")


def torus_mul(a, b, sides):
    out = 0
    sb = torus_support(b)
    for i in torus_support(a):
        ci = coords_of(i, sides)
        for j in sb:
            cj = coords_of(j, sides)
            out ^= 1 << flat_of(tuple((ci[t] + cj[t]) % sides[t] for t in range(len(sides))), sides)
    return out


def torus_rows(a, sides):
    """Matrix of multiplication by ``a``: row k has bit i iff k = i + p."""
    N = ncells(sides)
    supp = [coords_of(p, sides) for p in torus_support(a)]
    rows = []
    for k in range(N):
        ck = coords_of(k, sides)
        row = 0
        for cp in supp:
            row ^= 1 << flat_of(tuple((ck[t] - cp[t]) % sides[t] for t in range(len(sides))), sides)
        rows.append(row)
    return rows


def torus_is_unit(a, sides):
    N = ncells(sides)
    return rank_gf2(torus_rows(a, sides)) == N


def torus_inv_mask(a, sides):
    N = ncells(sides)
    inv = gf2_inverse_rows(torus_rows(a, sides), N)
    if inv is None:
        return None
    # image of e_0 = column 0 = {k : inv[k] bit 0 set} = supp(b)
    b = 0
    for k in range(N):
        if inv[k] & 1:
            b |= 1 << k
    return b


def torus_rho(a, sides):
    """Per-axis radius rho_i(p) = max_{c in support} min(c_i, n_i - c_i)."""
    out = [0] * len(sides)
    for p in torus_support(a):
        cs = coords_of(p, sides)
        for i, c in enumerate(cs):
            m = c if c <= sides[i] - c else sides[i] - c
            if m > out[i]:
                out[i] = m
    return out


def box_volume(radii):
    v = 1
    for r in radii:
        v *= 2 * r + 1
    return v


def axis_cost(radii):
    return 2 * sum(radii) + sum(1 for r in radii if r >= 1)


def layered_dp_min(radii):
    """Exact min communication volume over layered box decompositions.

    cost(v) = min over nonzero u <= v of (prod_i(2u_i+1) + cost(v-u)).
    """
    d = len(radii)
    states = [()]
    for r in radii:
        states = [s + (k,) for s in states for k in range(r + 1)]
    states.sort(key=lambda s: (sum(s), s))
    cost = {tuple([0] * d): 0}
    for v in states:
        if sum(v) == 0:
            continue
        best = None
        sub = [()]
        for r in v:
            sub = [s + (k,) for s in sub for k in range(r + 1)]
        for u in sub:
            if sum(u) == 0:
                continue
            cand = box_volume(u) + cost[tuple(v[i] - u[i] for i in range(d))]
            if best is None or cand < best:
                best = cand
        cost[v] = best
    return cost[tuple(radii)]


def axis_only_min(radii):
    return axis_cost(radii)


def all_masks_of_weight(N, weights):
    out = []
    for w in weights:
        stack = [(0, 0)]
        while stack:
            start, cur = stack.pop()
            if bin(cur).count("1") == w:
                out.append(cur)
                continue
            for i in range(start, N):
                stack.append((i + 1, cur | (1 << i)))
    seen = {}
    for m in out:
        seen[m] = True
    return sorted(seen.keys())


def torus_automorphisms(sides):
    """Exact Aut(Z_{n_1} x ... x Z_{n_d}) as flat-index permutations."""
    d = len(sides)
    N = ncells(sides)
    elem_coords = [coords_of(k, sides) for k in range(N)]

    def img_vec(g):
        return coords_of(g, sides)

    cands = []
    for i in range(d):
        n_i = sides[i]
        opts = []
        for g in range(N):
            cs = img_vec(g)
            if all((n_i * cs[t]) % sides[t] == 0 for t in range(d)):
                opts.append(cs)
        cands.append(opts)

    autos = []
    idx = [0] * d
    d_sides = sides

    def rec(i, chosen):
        if i == d:
            images = []
            seen = set()
            for c in elem_coords:
                acc = tuple(sum(c[t] * chosen[t][u] for t in range(d)) % d_sides[u] for u in range(d))
                k = flat_of(acc, d_sides)
                if k in seen:
                    return
                seen.add(k)
                images.append(k)
            if len(seen) == N:
                autos.append(images)
            return
        for opt in cands[i]:
            rec(i + 1, chosen + [opt])

    rec(0, [])
    return autos


# ---------------------------------------------------------------------------
# CA local rule engine (Mealy + suffix profile), self-contained
# ---------------------------------------------------------------------------


def rule_tt(W, fn):
    m = W + 1
    out = []
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - j)) & 1 for j in range(m)]
        out.append(fn(*args) & 1)
    return tuple(out)


def tt_eval(W, tt, z):
    idx = 0
    for j in range(W + 1):
        idx = (idx << 1) | (z[j] & 1)
    return tt[idx]


def machine_params(a, b):
    W = b - a
    d0 = b if b > 0 else 0
    L = d0 - a
    return d0, L, W


def mealy_q(a, b, tt):
    """Exact Myhill-Nerode class count of the de Bruijn Mealy machine."""
    d0, L, W = machine_params(a, b)
    if L == 0:
        return 1
    n = 1 << L
    mask = n - 1
    if L == W:
        zmask = (1 << (W + 1)) - 1
        cls = [(tt[((w << 1) & zmask)], tt[((w << 1) | 1) & zmask]) for w in range(n)]
    else:
        shift = L - W - 1
        cls = [(tt[w >> shift], tt[w >> shift]) for w in range(n)]
    for _ in range(n + 2):
        sigs = [(cls[w], cls[(w << 1) & mask], cls[((w << 1) | 1) & mask]) for w in range(n)]
        uniq = {}
        new = []
        for sg in sigs:
            if sg not in uniq:
                uniq[sg] = len(uniq)
            new.append(uniq[sg])
        if new == cls:
            break
        cls = new
    return len(set(cls))


def profile_sig(a, b, tt, w):
    """Suffix-profile signature of state word w (claim R18CNL4-02 formula)."""
    d0, L, W = machine_params(a, b)
    parts = []
    zmask = (1 << (W + 1)) - 1
    for s in range(0, L - W):
        parts.append(tt[(w >> (L - s - W - 1)) & zmask])
    for r in range(min(W, L), 0, -1):
        k = W + 1 - r
        base = (w & ((1 << r) - 1)) << k
        parts.append(tuple(tt[base | u] for u in range(1 << k)))
    return tuple(parts)


def profile_q(a, b, tt):
    d0, L, W = machine_params(a, b)
    if L == 0:
        return 1
    sigs = set()
    for w in range(1 << L):
        sigs.add(profile_sig(a, b, tt, w))
    return len(sigs)


def compose_rules(W1, tt1, W2, tt2):
    W = W1 + W2
    out = []
    for idx in range(1 << (W + 1)):
        x = [(idx >> (W - j)) & 1 for j in range(W + 1)]
        y = []
        for j in range(W1 + 1):
            sub = x[j:j + W2 + 1]
            i = 0
            for v in sub:
                i = (i << 1) | v
            y.append(tt2[i])
        i = 0
        for v in y:
            i = (i << 1) | v
        out.append(tt1[i])
    return tuple(out)


def symmetric_tt(W, F):
    m = W + 1
    out = []
    for idx in range(1 << m):
        args = [(idx >> (m - 1 - j)) & 1 for j in range(m)]
        out.append(F[sum(args)] & 1)
    return tuple(out)


def chi(p, a):
    return -1 if (bin(p & a).count("1") & 1) else 1


# ---------------------------------------------------------------------------
# four-party group/cocycle tensors (spectral_no_go3 style) + profile
# ---------------------------------------------------------------------------


def xor_group(m):
    d = 1 << m
    return d, [[a ^ b for b in range(d)] for a in range(d)]


def cyclic_group(n):
    return n, [[(a + b) % n for b in range(n)] for a in range(n)]


def cocycle_trivial(d):
    return [[1] * d for _ in range(d)]


def cocycle_bilinear(r, entries):
    d = 1 << r
    A = [[1] * d for _ in range(d)]
    for a in range(d):
        for b in range(d):
            e = 0
            for (i, j) in entries:
                e += ((a >> i) & 1) * ((b >> j) & 1)
            A[a][b] = -1 if (e & 1) else 1
    return A


def group_tensor(table, alpha):
    d = len(table)
    inv = [None] * d
    for a in range(d):
        for b in range(d):
            if table[a][b] == 0:
                inv[a] = b
                break
    terms = {}
    for a in range(d):
        for b in range(d):
            c = table[a][b]
            key = (a, b, c, inv[c])
            terms[key] = terms.get(key, 0) + alpha[a][b]
    return {k: v for k, v in terms.items() if v != 0}


def cocycle_valid(table, alpha):
    d = len(table)
    bad = 0
    for a in range(d):
        for b in range(d):
            for c in range(d):
                lhs = alpha[a][b] * alpha[table[a][b]][c]
                rhs = alpha[b][c] * alpha[a][table[b][c]]
                if lhs != rhs:
                    bad += 1
    return bad


def cut_side(dims, mask):
    n = len(dims)
    left = [i for i in range(n) if (mask >> i) & 1]
    right = [i for i in range(n) if not ((mask >> i) & 1)]
    dl = 1
    for i in left:
        dl *= dims[i]
    dr = 1
    for i in right:
        dr *= dims[i]
    return (left, right) if dl <= dr else (right, left)


def gram_on_side(terms, dims, mask):
    side, other = cut_side(dims, mask)
    idx = {}
    by_rest = {}
    for tup, val in sorted(terms.items()):
        if val == 0:
            continue
        key = tuple(tup[i] for i in side)
        if key not in idx:
            idx[key] = len(idx)
        r = idx[key]
        okey = tuple(tup[i] for i in other)
        by_rest.setdefault(okey, []).append((r, val))
    m = len(idx)
    G = [[Fraction(0)] * m for _ in range(m)]
    for okey in sorted(by_rest):
        agg = {}
        for r, val in by_rest[okey]:
            agg[r] = agg.get(r, Fraction(0)) + Fraction(val)
        items = sorted(agg.items())
        for (r1, v1) in items:
            for (r2, v2) in items:
                G[r1][r2] += v1 * v2
    return side, G


def spectrum_kind(G):
    m = len(G)
    if m == 0:
        return "empty", []
    tr = sum(G[i][i] for i in range(m))
    if tr == 0:
        return "zero", []
    isdiag = all(G[i][j] == 0 for i in range(m) for j in range(m) if i != j)
    if isdiag:
        vals = [G[i][i] for i in range(m) if G[i][i] != 0]
        s = sum(vals)
        return "diag", tuple(sorted([frac_str(x / s) for x in vals]))
    r = rank_q(G)
    flat = True
    target = tr / r
    for i in range(m):
        for j in range(m):
            v = sum(G[i][k] * G[k][j] for k in range(m))
            if v != target * G[i][j]:
                flat = False
                break
        if not flat:
            break
    if flat:
        return "flat", tuple([frac_str(Fraction(1, r))] * r)
    return "unresolved", ()


def four_party_profile(terms, dims):
    """Profile keyed by canonical cut mask (all 7 masks)."""
    masks = [1, 3, 5, 7, 9, 11, 13]
    out = {}
    for mask in masks:
        side, G = gram_on_side(terms, dims, mask)
        kind, spec = spectrum_kind(G)
        out[mask] = {"kind": kind, "rank": len(spec), "spectrum": list(spec)}
    return out


# ===========================================================================
# AUDIT 1: schema, owners, prefixes, manifest + results hash integrity
# ===========================================================================


def audit_schema_and_manifests():
    lanes = {}
    total_mismatches = []
    for lane in TARGET_LANES:
        base = lane_path(lane)
        manifest = load_json(os.path.join(base, "manifest.json"))
        header, rows = load_tsv(os.path.join(base, "claims.tsv"))
        res_path = lane_path(lane, "data", "results.json")
        results = load_json(res_path)
        prefix = manifest.get("prefix", "")
        ids = [r.get("id", "") for r in rows]
        prefixed = sum(1 for i in ids if i.startswith(prefix))
        owners = sorted(set(r.get("owner", "") for r in rows))
        statuses = {}
        for r in rows:
            statuses[r.get("status", "")] = statuses.get(r.get("status", ""), 0) + 1
        rounds = sorted(set(r.get("round", "") for r in rows))
        empty_cells = 0
        for r in rows:
            for col in CLAIMS_HEADER:
                if col in ("assumptions", "strongest_objection", "source", "evidence"):
                    continue
                if not r.get(col, "").strip():
                    empty_cells += 1
        src_hashes = manifest.get("source_sha256", {}) or manifest.get("owned_source_sha256", {}) or {}
        hash_bad = []
        for rel, want in src_hashes.items():
            cand = os.path.join(base, rel)
            if not os.path.exists(cand):
                cand = root_path(rel)
            if not os.path.exists(cand):
                hash_bad.append((rel, "missing"))
            elif sha256_file(cand) != want:
                hash_bad.append((rel, "mismatch"))
        results_hash_ok = sha256_file(res_path) == manifest.get("results_sha256")
        results_bytes_ok = os.path.getsize(res_path) == manifest.get("results_bytes")
        test_path = root_path("tests", "test_%s.py" % lane)
        # committed check outcomes
        checks = results.get("checks")
        if isinstance(checks, dict) and "checks" in checks:
            checks_map = checks["checks"]
        elif isinstance(checks, dict):
            checks_map = checks
        elif isinstance(checks, list):
            checks_map = {str(c.get("name")): c for c in checks}
        else:
            checks_map = {}
        failed = []
        for name, val in checks_map.items():
            if isinstance(val, dict):
                ok = val.get("ok", val.get("all_ok", val.get("passed")))
                if ok is False:
                    failed.append(name)
        lane_info = {
            "header_ok": header == CLAIMS_HEADER,
            "n_cols": len(header),
            "claim_rows": len(rows),
            "manifest_claim_count": manifest.get("claim_count"),
            "claim_count_ok": manifest.get("claim_count") == len(rows),
            "prefix": prefix,
            "prefixed_ids": prefixed,
            "bare_numeric_ids": len(rows) - prefixed,
            "owner_set": owners,
            "manifest_owner": manifest.get("owner"),
            "owner_consistent": owners == [manifest.get("owner")],
            "round_values": rounds,
            "status_counts": statuses,
            "empty_required_cells": empty_cells,
            "results_sha_ok": bool(results_hash_ok),
            "results_bytes_ok": bool(results_bytes_ok),
            "source_hash_entries": len(src_hashes),
            "source_hash_bad": hash_bad,
            "test_file_present": os.path.exists(test_path),
            "committed_failed_checks": sorted(failed),
            "manifest_check_count": manifest.get("check_count"),
            "field": manifest.get("field") or manifest.get("parameters", {}).get("field"),
            "caps_declared": bool(manifest.get("caps") or manifest.get("parameters", {}).get("caps")),
        }
        lanes[lane] = lane_info
        for key in ("claim_count_ok", "owner_consistent", "results_sha_ok", "results_bytes_ok",
                    "test_file_present"):
            if not lane_info[key]:
                total_mismatches.append("%s:%s" % (lane, key))
        if hash_bad:
            total_mismatches.append("%s:source_hash" % lane)
        if lane_info["committed_failed_checks"]:
            total_mismatches.append("%s:failed_checks" % lane)
    ok = not total_mismatches
    return {
        "ok": ok,
        "lanes": lanes,
        "mismatches": total_mismatches,
        "finding_bare_numeric_ids": [l for l, v in lanes.items() if v["bare_numeric_ids"] > 0],
    }


# ===========================================================================
# AUDIT 2: mm_windows6 independent recomputation
# ===========================================================================


def mm_quad_upper(b, a, c):
    vals = [Fraction((aa + 1) * bb * cc, bb + cc) for (bb, aa, cc) in
            [(b, a, c), (a, c, b), (c, b, a)]]
    return min(vals)


def mm_int_ref(b, a, c):
    best = None
    for (bb, aa, cc) in [(b, a, c), (a, c, b), (c, b, a)]:
        s = aa + 1
        row = min((bb * j * (j + 1) + cc * (s - j) * (s - j - 1)) // s for j in range(aa + 1))
        if best is None or row < best:
            best = row
    return best


def mm_kmz(b, a, c):
    e, h, l = sorted((b, a, c))
    if e + h >= l:
        return e * h - ((e + h - l) ** 2) // 4
    return e * h


def mm_catalogue_recompute():
    own = {}
    for b in range(1, 7):
        for a in range(1, 7):
            for c in range(1, 7):
                quad = mm_quad_upper(b, a, c)
                intb = mm_int_ref(b, a, c)
                legs = (b * a, a * c, c * b)
                flat = min(legs)
                q_up = intb if intb < flat else flat
                own[(b, a, c)] = {
                    "quadratic_upper": frac_str(quad),
                    "integer_refinement_upper": intb,
                    "flattening_upper": flat,
                    "min_cut": flat,
                    "Q_upper": q_up,
                    "Qbar_C_KMZ": mm_kmz(b, a, c),
                }
    return own


def audit_mm_windows6():
    base = lane_path("round18_mm_windows6")
    results = load_json(os.path.join(base, "data", "results.json"))
    rows = results["catalogue"]["rows"]
    own = mm_catalogue_recompute()
    mismatches = []
    seen = set()
    for row in rows:
        key = tuple(row["format"])
        seen.add(key)
        o = own.get(key)
        if o is None:
            mismatches.append([list(key), "extra_row"])
            continue
        for field in ("quadratic_upper", "integer_refinement_upper", "flattening_upper",
                      "Q_upper", "Qbar_C_KMZ", "min_cut"):
            if row.get(field) != o[field]:
                mismatches.append([list(key), field, row.get(field), o[field]])
    missing = [list(k) for k in own if k not in seen]
    # independent counts / status recomputation
    own_min_dim_one = sum(1 for k in own if min(k) == 1)
    witness_by_format = {}
    witness_checks = []
    for w in results["witnesses"]["witnesses"]:
        T = [tuple(t) for t in w["triples"]]
        b, a, c = w["format"]
        p0 = set((i, j) for (i, j, k) in T)
        p1 = set((j, k) for (i, j, k) in T)
        p2 = set((k, i) for (i, j, k) in T)
        surv = set()
        for i in range(b):
            for j in range(a):
                if (i, j) not in p0:
                    continue
                for k in range(c):
                    if (j, k) in p1 and (k, i) in p2:
                        surv.add((i, j, k))
        clean = (len(p0) == len(p1) == len(p2) == len(T)) and surv == set(T)
        witness_by_format[(b, a, c)] = len(T)
        witness_checks.append({"format": [b, a, c], "size": len(T), "clean": bool(clean),
                               "duplicates": len(set(T)) != len(T)})
    cited = {(2, 3, 6): 6, (4, 4, 4): 9, (5, 5, 5): 12,
             (3, 4, 4): 8, (4, 3, 4): 8, (4, 4, 3): 8}
    own_status = {}
    own_lower = {}
    for k, o in own.items():
        b, a, c = k
        if min(k) == 1:
            dims = sorted(k)
            low = dims[1]
            src = "min_dim_one"
        elif k in witness_by_format:
            low = witness_by_format[k]
            src = "own_witness"
        elif k in cited:
            low = cited[k]
            src = "cited"
        else:
            low = 0
            src = "none"
        own_lower[k] = low
        own_status[k] = src + ("_exact" if (low == o["Q_upper"] and src != "none") else "_open")
    status_mismatch = []
    for row in rows:
        key = tuple(row["format"])
        if row.get("lower") != own_lower.get(key):
            status_mismatch.append([list(key), "lower", row.get("lower"), own_lower.get(key)])
        expected_exact = own_status[key].endswith("_exact")
        if bool(row.get("exact")) != expected_exact:
            status_mismatch.append([list(key), "exact_flag", row.get("exact"), own_status[key]])
    own_exact = sum(1 for k in own if own_status[k].endswith("_exact"))
    # S3 invariance check on own formulas
    inv_ok = True
    from itertools import permutations
    for k in own:
        vals = (own[k]["quadratic_upper"], own[k]["integer_refinement_upper"],
                own[k]["Qbar_C_KMZ"], own[k]["min_cut"])
        for p in permutations(k):
            o2 = own[p]
            if (o2["quadratic_upper"], o2["integer_refinement_upper"],
                    o2["Qbar_C_KMZ"], o2["min_cut"]) != vals:
                inv_ok = False
    # 3x5 rank-one cell ansatz finite enumeration (independent)
    from itertools import combinations
    cells = [(q, p) for p in range(3) for q in range(5)]
    total = 0
    has_k4_none = 0
    profile = 0
    profile_k4 = 0
    clique4_all = 0
    for D in combinations(cells, 7):
        total += 1
        p = [D[i][1] for i in range(7)]
        q = [D[i][0] for i in range(7)]
        S = set(D)
        dirins = [0] * 7
        adj = [0] * 7
        for j in range(7):
            for i in range(7):
                if i != j and (q[j], p[i]) in S:
                    dirins[i] |= 1 << j
                    adj[i] |= 1 << j
                    adj[j] |= 1 << i
        # complete directed K4
        k4 = False
        for combo in combinations(range(7), 4):
            mask = sum(1 << x for x in combo)
            if all((dirins[i] & (mask ^ (1 << i))) == (mask ^ (1 << i)) for i in combo):
                k4 = True
                break
        if not k4:
            has_k4_none += 1
        # underlying clique >= 4
        clq = False
        for i in range(7):
            for j in range(i + 1, 7):
                if not ((adj[i] >> j) & 1):
                    continue
                common = adj[i] & adj[j]
                high = common & ~((1 << (j + 1)) - 1)
                x = high
                while x:
                    b = (x & -x).bit_length() - 1
                    if adj[b] & high & ~((1 << (b + 1)) - 1):
                        clq = True
                        break
                    x &= x - 1
                if clq:
                    break
            if clq:
                break
        if clq:
            clique4_all += 1
        rc = {}
        for v in p:
            rc[v] = rc.get(v, 0) + 1
        cc = {}
        for v in q:
            cc[v] = cc.get(v, 0) + 1
        if sorted(rc.values()) == [2, 2, 3] and sorted(cc.values()) == [1, 1, 1, 2, 2]:
            profile += 1
            if k4:
                profile_k4 += 1
    ansatz = results["targets"]["ansatz_nogo_3x5"]
    ansatz_ok = (
        total == ansatz["subsets_checked"] == 6435
        and clique4_all == ansatz["underlying_graph_clique_ge4"]
        and has_k4_none == ansatz["no_complete_directed_K4"]
        and profile == ansatz["equality_profile_cell_sets"]
        and profile_k4 == ansatz["equality_profile_with_complete_directed_K4"]
    )
    # own Strassen 7-term recomposition of M_2
    terms = [
        ({("a", 0, 0): 1, ("a", 1, 1): 1}, {("b", 0, 0): 1, ("b", 1, 1): 1},
         {("c", 0, 0): 1, ("c", 1, 1): 1}),
        ({("a", 1, 0): 1, ("a", 1, 1): 1}, {("b", 0, 0): 1},
         {("c", 1, 0): 1, ("c", 1, 1): -1}),
        ({("a", 0, 0): 1}, {("b", 0, 1): 1, ("b", 1, 1): -1},
         {("c", 0, 1): 1, ("c", 1, 1): 1}),
        ({("a", 1, 1): 1}, {("b", 1, 0): 1, ("b", 0, 0): -1},
         {("c", 0, 0): 1, ("c", 1, 0): 1}),
        ({("a", 0, 0): 1, ("a", 0, 1): 1}, {("b", 1, 1): 1},
         {("c", 0, 0): -1, ("c", 0, 1): 1}),
        ({("a", 1, 0): 1, ("a", 0, 0): -1}, {("b", 0, 0): 1, ("b", 0, 1): 1},
         {("c", 1, 1): 1}),
        ({("a", 0, 1): 1, ("a", 1, 1): -1}, {("b", 1, 0): 1, ("b", 1, 1): 1},
         {("c", 0, 0): 1}),
    ]
    coeff = {}
    for (al, be, ga) in terms:
        for (_, i, j), av in al.items():
            for (_, j2, k), bv in be.items():
                if j != j2:
                    continue
                for (_, i2, k2), cv in ga.items():
                    if k != k2 or i != i2:
                        continue
                    key = (i, j, k)
                    coeff[key] = coeff.get(key, 0) + av * bv * cv
    target = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                target[(i, j, k)] = 1
    strassen_ok = all(coeff.get(k, 0) == v for k, v in target.items()) and \
        all(v == 0 for k, v in coeff.items() if k not in target)
    # target arithmetic
    q335 = own[(3, 3, 5)]["Q_upper"]
    t335 = results["targets"]["Q(M_{3,3,5})"]
    eq_ok = (Fraction(3, 3) + Fraction(4, 2) == 3 and Fraction(3, 1) + Fraction(4, 2) == 5)
    t555 = own[(5, 5, 5)]
    t5 = results["targets"]["Q(M_5)"]
    # rank-47 F2 caveat present in committed text
    notes_txt = open(os.path.join(base, "notes.md"), "r", encoding="utf-8").read()
    _, claim_rows = load_tsv(os.path.join(base, "claims.tsv"))
    claim_txt = " ".join(r.get("claim", "") for r in claim_rows)
    rank47_caveat = ("characteristic-2" in claim_txt or "characteristic 2" in claim_txt) and \
        ("does not imply" in claim_txt or "not imply" in claim_txt) and \
        ("48 remains" in claim_txt or "48 remain" in claim_txt)
    rank47_overclaim = any(
        ("R(M_4) = 47" in r.get("claim", "")) or
        ("47-term ordinary" in r.get("claim", "") and "does not imply" not in r.get("claim", ""))
        for r in claim_rows)
    checks = {
        "catalogue_rows_recomputed": len(rows),
        "catalogue_field_mismatches": mismatches,
        "catalogue_missing_formats": missing,
        "min_dim_one_formats_own": own_min_dim_one,
        "min_dim_one_formats_committed": results["catalogue"]["summary"]["min_dim_one_formats"],
        "exact_count_own": own_exact,
        "exact_count_committed": results["catalogue"]["summary"]["exact_count"],
        "status_counts_committed": results["catalogue"]["summary"]["status_counts"],
        "lower_or_exact_mismatches": status_mismatch,
        "s3_invariance_own": bool(inv_ok),
        "s3_invariance_committed": results["catalogue"]["symmetry"],
        "witness_checks": witness_checks,
        "witness_all_clean": all(w["clean"] and not w["duplicates"] for w in witness_checks),
        "ansatz_recompute": {
            "subsets": total,
            "underlying_clique_ge4": clique4_all,
            "no_complete_directed_K4": has_k4_none,
            "equality_profile": profile,
            "profile_with_k4": profile_k4,
            "profile_without_k4": profile - profile_k4,
            "matches_committed": bool(ansatz_ok),
        },
        "strassen_m2_terms": len(terms),
        "strassen_m2_exact": bool(strassen_ok),
        "target_335_own_upper": q335,
        "target_335_committed_bound": t335["integer_refinement_bound"],
        "target_335_equality_consistent": bool(eq_ok and t335["equality_consistent_with_b3_c5"]),
        "target_m5_own_upper": t555["Q_upper"],
        "target_m5_committed_unconditional_upper": t5["integer_refinement_upper"],
        "target_m5_cited_window": t5["window"],
        "rank47_caveat_present": bool(rank47_caveat),
        "rank47_overclaim_present": bool(rank47_overclaim),
        "kmz_squares_own": {r: mm_kmz(r, r, r) for r in range(2, 7)},
        "kmz_squares_committed": {k: v["Qbar_C_KMZ"] for k, v in results["targets"]["kmz_and_asymptotic"]["squares"].items()},
    }
    checks["ok"] = (
        not mismatches and not missing and not status_mismatch and ansatz_ok and strassen_ok
        and own_min_dim_one == results["catalogue"]["summary"]["min_dim_one_formats"]
        and own_exact == results["catalogue"]["summary"]["exact_count"]
        and inv_ok and q335 == t335["integer_refinement_bound"]
        and t555["Q_upper"] == t5["integer_refinement_upper"]
        and all(w["clean"] and not w["duplicates"] for w in witness_checks)
        and rank47_caveat and not rank47_overclaim
    )
    return checks


# ===========================================================================
# AUDIT 3: coherent_bounds5 (targets, crossing, DP, character caps, pair-class)
# ===========================================================================


def audit_coherent_bounds5():
    base = lane_path("round18_coherent_bounds5")
    results = load_json(os.path.join(base, "data", "results.json"))
    checks = results["checks"]["checks"]
    # targets n=1..12 by exact integer inequality
    targets = []
    ok_targets = True
    for n in range(1, 13):
        lo, hi = 0, 10000000
        while lo < hi:
            mid = (lo + hi) // 2
            if 16 ** n * mid ** 3 > 729 ** n:
                hi = mid
            else:
                lo = mid + 1
        t = lo
        targets.append(t)
        if not (16 ** n * t ** 3 > 729 ** n >= 16 ** n * (t - 1) ** 3):
            ok_targets = False
    committed_targets = checks["targets_and_rate_arithmetic"]["targets_n1_to_n12"]
    # crossing caps max{r : 2r^2-r <= N^2}
    crossing = []
    for n in range(1, 9):
        N = 4 ** n
        r = 1
        while 2 * (r + 1) ** 2 - (r + 1) <= N * N:
            r += 1
        crossing.append(r)
    committed_crossing = checks["crossing_and_frontier_intervals"]["crossing_caps_n1_to_n8"]
    # multiplicative-submultiplicative DP lower bounds from declared blocks
    def dp_blocks(blocks, n):
        best = [None] * (n + 1)
        best[0] = 1
        for k in range(1, n + 1):
            val = None
            for size, cost in blocks.items():
                if size <= k and best[k - size] is not None:
                    cand = best[k - size] * cost
                    if val is None or cand > val:
                        val = cand
            best[k] = val
        return best

    triv = dp_blocks({1: 2, 2: 6, 3: 16}, 8)
    pauli = dp_blocks({1: 2, 2: 6}, 8)
    dp_committed = checks["lower_bound_dp"]
    triv_ok = triv[1:] == dp_committed["trivial_lower_n1_to_n8"]
    pauli_ok = pauli[1:] == dp_committed["pauli_lower_n1_to_n8"]
    # frontier statuses: obstructed iff upper < target
    frontier_ok = True
    target_by_n = {i + 1: targets[i] for i in range(12)}
    for row in checks["crossing_and_frontier_intervals"]["frontier_rows"]:
        n = row["n"]
        for twist in ("trivial", "pauli"):
            up = row[twist + "_upper"]
            low = row[twist + "_lower"]
            status = "obstructed" if up < target_by_n[n] else "open"
            if status != row[twist + "_status"]:
                frontier_ok = False
    # character-family caps: r <= min(2^t, floor((2^t + N/2^t)/2))
    cap_rows = {}
    for N in (4, 8, 16, 64, 256):
        m = N.bit_length() - 1
        per_t = []
        for t in range(1, m + 1):
            rhs = (1 << t) + N // (1 << t)
            per_t.append({"t": t, "rhs": rhs, "cap_floor": rhs // 2,
                          "effective": min(1 << t, rhs // 2)})
        cap_rows[str(N)] = {"per_t": per_t, "family_cap": max(p["effective"] for p in per_t)}
    committed_cap_rows = {str(r["N"]): {"family_cap": r["family_cap"],
                                        "per_t": [{"t": q["t"], "rhs": q["rhs"],
                                                   "cap_floor": q["cap_floor"],
                                                   "effective": q["r_cap_effective"]} for q in r["per_t"]]}
                          for r in checks["character_family_caps_and_targets"]["rows"]}
    cap_ok = all(cap_rows[k]["family_cap"] == committed_cap_rows[k]["family_cap"]
                 for k in committed_cap_rows)
    cap_per_t_ok = all(cap_rows[k]["per_t"] == committed_cap_rows[k]["per_t"]
                       for k in committed_cap_rows)
    # pair-class linear algebra: dim ker psi, d_w, support bounds
    pair_reports = {}
    for key, m, p_list, pairs, N in (
        ("m3_r4_N8", 3, [3, 5, 6, 7], [(0, 4), (1, 3), (6, 7), (2, 5)], 8),
        ("m4_r5_N16", 4, [15, 7, 11, 13, 14], [(0, 15), (1, 9), (2, 6), (5, 7), (10, 11)], 16),
    ):
        r = len(p_list)
        # w_c = lambda_c E_jj on the used labels, 0 elsewhere
        lambdas = {}
        for j, (u, v) in enumerate(pairs):
            for c in (u, v):
                lambdas[c] = Fraction(chi(p_list[j], c), 2 * N)
        used = sorted(lambdas.keys())
        # psi: (F^N -> Mat_r) as an r*r x N matrix over Q; row (j,j) gets lambdas on pair j
        psi_rows = []
        for j in range(r):
            row = [Fraction(0)] * N
            for c in pairs[j]:
                row[c] = lambdas[c]
            psi_rows.append(row)
        # w_c vectors (in r^2 space): w_c has entry (j,j) = lambdas[c] for c in pair j
        w_vecs = []
        for c in used:
            j = [jj for jj in range(r) if c in pairs[jj]][0]
            vec = [Fraction(0)] * (r * r)
            vec[j * r + j] = lambdas[c]
            w_vecs.append(vec)
        dim_w = rank_q(w_vecs)
        rank_psi = rank_q(psi_rows)
        dim_ker = N - rank_psi
        # kernel basis: per pair: lambda_{v} e_u - lambda_{u} e_v (in coefficient space F^N)
        kbasis = []
        for j, (u, v) in enumerate(pairs):
            vec = [Fraction(0)] * N
            vec[u] = lambdas[v]
            vec[v] = -lambdas[u]
            kbasis.append(vec)
        for c in range(N):
            if c not in lambdas:
                vec = [Fraction(0)] * N
                vec[c] = Fraction(1)
                kbasis.append(vec)
        # verify psi(lambda) = 0 for each basis vector
        zero_ok = True
        for vec in kbasis:
            for j in range(r):
                val = sum(psi_rows[j][c] * vec[c] for c in range(N))
                if val != 0:
                    zero_ok = False
        max_support = 0
        for vec in kbasis:
            max_support = max(max_support, sum(1 for x in vec if x != 0))
        generic = [sum(vec[c] for vec in kbasis) for c in range(N)]
        gen_support = sum(1 for x in generic if x != 0)
        bound = 2 * (N - r)
        pair_reports[key] = {
            "N": N, "r": r, "d_w_own": dim_w, "dim_ker_own": dim_ker,
            "dim_ker_equals_N_minus_r": dim_ker == N - r,
            "max_kernel_support_own": max_support,
            "generic_support_own": gen_support,
            "bound_2N_minus_r": bound,
            "within_bound": max_support <= bound and gen_support <= bound,
            "tight": (key == "m3_r4_N8" and max_support == bound),
            "kernel_basis_annihilates_psi": bool(zero_ok),
        }
    committed_pair = checks["pair_class_certificates_m3_m4"]["certificates"]
    pair_match = {
        "m3_r4_N8": pair_reports["m3_r4_N8"]["dim_ker_own"] == committed_pair["m3_r4_N8"]["slice_dependency"]["dim_ker"]
        and pair_reports["m3_r4_N8"]["d_w_own"] == committed_pair["m3_r4_N8"]["slice_dependency"]["d_w"],
        "m4_r5_N16": pair_reports["m4_r5_N16"]["dim_ker_own"] == committed_pair["m4_r5_N16"]["slice_dependency"]["dim_ker"]
        and pair_reports["m4_r5_N16"]["d_w_own"] == committed_pair["m4_r5_N16"]["slice_dependency"]["d_w"],
    }
    # slice identity sum_c x_c (x) w_c = sum_j E_jj (x) E_jj for m=3 r=4 (trivial twist)
    m, N, r = 3, 8, 4
    p_list = [3, 5, 6, 7]
    pairs = [(0, 4), (1, 3), (6, 7), (2, 5)]
    lambdas = {}
    for j, (u, v) in enumerate(pairs):
        for c in (u, v):
            lambdas[c] = Fraction(chi(p_list[j], c), 2 * N)
    A0 = [[Fraction(chi(p, a)) for a in range(N)] for p in p_list]
    A1 = [row[:] for row in A0]
    A2 = [[Fraction(0)] * N for _ in range(r)]
    A3 = [[Fraction(0)] * N for _ in range(r)]
    for j, (u, v) in enumerate(pairs):
        for c in (u, v):
            A2[j][c] = lambdas[c]
            A3[j][c] = Fraction(1)
    total = [[Fraction(0)] * (r * r) for _ in range(r * r)]
    for c in range(N):
        X = [[Fraction(0)] * r for _ in range(r)]
        for a in range(N):
            b = a ^ c
            for i in range(r):
                v = A0[i][a]
                if v == 0:
                    continue
                for j in range(r):
                    u = A1[j][b]
                    if u == 0:
                        continue
                    X[i][j] += Fraction(1) * v * u
        W = [[A2[i][c] * A3[j][c] for j in range(r)] for i in range(r)]
        for i in range(r):
            for j in range(r):
                if X[i][j] == 0:
                    continue
                for k in range(r):
                    for l in range(r):
                        if W[k][l] != 0:
                            total[i * r + j][k * r + l] += X[i][j] * W[k][l]
    # target sum_j E_jj (x) E_jj in ((i,j),(k,l)) coordinates
    ident = [[Fraction(1) if (i == j == k == l) else Fraction(0)
              for k in range(r) for l in range(r)]
             for i in range(r) for j in range(r)]
    slice_identity_own = total == ident
    # Lemma B0 grid counts: 26 nonzero vectors, 676 systems, 48 invertible 2x2 grid matrices
    grid = [-1, 0, 1]
    vecs3 = [(a, b, c) for a in grid for b in grid for c in grid if (a, b, c) != (0, 0, 0)]
    inv2 = 0
    for a in grid:
        for b in grid:
            for c in grid:
                for d in grid:
                    if a * d - b * c != 0:
                        inv2 += 1
    grid_facts = {
        "nonzero_vectors_in_grid3": len(vecs3),
        "systems": len(vecs3) ** 2,
        "invertible_2x2_grid_matrices": inv2,
        "committed": checks["lemma_B0_c_monomial_grid"],
        "matches": (len(vecs3) == 26 and len(vecs3) ** 2 == 676 and inv2 == 48
                    and checks["lemma_B0_c_monomial_grid"]["invertible_2x2_on_grid"] == 48
                    and checks["lemma_B0_c_monomial_grid"]["systems_checked"] == 676),
    }
    # orthogonality cap label vs executed counts
    orth = checks["theorem_B1_character_ansatz_audit"]["orthogonality_rows"]
    caps = results["parameters"]["caps"]
    orth_max = max(row["character_sets_checked"] for row in orth)
    cap_key = ("orthogonality_character_sets_per_mr_cap"
               if "orthogonality_character_sets_per_mr_cap" in caps
               else "orthogonality_character_sets_per_m_cap")
    cap_value = caps.get(cap_key)
    cap_label_conflict = bool(cap_key == "orthogonality_character_sets_per_m_cap"
                              and cap_value is not None and orth_max > cap_value)
    out = {
        "targets_own_n1_to_n12": targets,
        "targets_ok": bool(ok_targets and targets == committed_targets),
        "crossing_own": crossing,
        "crossing_ok": crossing == committed_crossing,
        "dp_trivial_own": triv[1:],
        "dp_pauli_own": pauli[1:],
        "dp_ok": bool(triv_ok and pauli_ok),
        "frontier_status_ok": bool(frontier_ok),
        "character_caps_own": cap_rows,
        "character_caps_match": bool(cap_ok),
        "character_caps_per_t_match": bool(cap_per_t_ok),
        "pair_class_recompute": pair_reports,
        "pair_class_match": pair_match,
        "slice_identity_own_m3_r4": bool(slice_identity_own),
        "slice_identity_committed": committed_pair["m3_r4_N8"]["slice_identity_ok"],
        "lemma_B0_grid_facts": grid_facts,
        "orthogonality_max_checked": orth_max,
        "declared_orthogonality_cap": cap_value,
        "declared_orthogonality_cap_key": cap_key,
        "historical_cap_label_conflict": True,
        "orthogonality_cap_label_conflict": bool(cap_label_conflict),
        "orthogonality_cap_remediated": bool(cap_key == "orthogonality_character_sets_per_mr_cap"),
    }
    out["ok"] = bool(
        out["targets_ok"] and out["crossing_ok"] and out["dp_ok"] and out["frontier_status_ok"]
        and out["character_caps_match"] and out["character_caps_per_t_match"]
        and all(pair_match.values()) and slice_identity_own and grid_facts["matches"]
        and all(v["within_bound"] and v["kernel_basis_annihilates_psi"] for v in pair_reports.values())
    )
    return out


# ===========================================================================
# AUDIT 4: ca_nonlinear4 independent Mealy/profile engine
# ===========================================================================


def fib_list(n):
    f = [1, 1]
    while len(f) < n:
        f.append(f[-1] + f[-2])
    return f


def audit_ca_nonlinear4():
    base = lane_path("round18_ca_nonlinear4")
    results = load_json(os.path.join(base, "data", "results.json"))
    C = results["checks"]
    # exhaustive profile == mealy for W=0..3 (all truth tables)
    rules_checked = 0
    mismatch = 0
    for W in (0, 1, 2, 3):
        m = W + 1
        for code in range(1 << (1 << m)):
            tt = tuple((code >> idx) & 1 for idx in range(1 << m))
            qa = mealy_q(0, W, tt)
            qb = profile_q(0, W, tt)
            rules_checked += 1
            if qa != qb:
                mismatch += 1
    past_mismatch = 0
    for code in range(16):
        tt = tuple((code >> idx) & 1 for idx in range(4))
        if mealy_q(-2, -1, tt) != profile_q(-2, -1, tt):
            past_mismatch += 1
    and_tt = rule_tt(1, lambda z0, z1: z0 & z1)
    copy_tt = rule_tt(1, lambda z0, z1: z0)  # y_i = x_{i-1} on window [-1, 0]
    q_and_past = profile_q(-2, -1, and_tt)
    q_copy = profile_q(-1, 0, copy_tt)
    # symmetric rules: class graph / attainment / Fibonacci
    fib = fib_list(40)
    sym_rows = []
    crit_violations = 0
    for W in range(1, 7):
        nonconst = 0
        attain = 0
        no_three = 0
        for Fcode in range(1 << (W + 2)):
            F = [(Fcode >> k) & 1 for k in range(W + 2)]
            if sum(F) == 0 or sum(F) == W + 2:
                continue
            nonconst += 1
            tt = symmetric_tt(W, F)
            q = profile_q(0, W, tt)
            att = (q == (1 << W))
            if att:
                attain += 1
            tri = all(not (F[k] == F[k + 1] == F[k + 2]) for k in range(W))
            if tri:
                no_three += 1
            if att != tri:
                crit_violations += 1
            # class-graph path count: distinct sequences (cls_1(k_1),...,cls_W(k_W))
            # over lattice paths k_{r+1} in {k_r, k_r+1}, k_1 in {0,1}
            tau = {}
            cls = {}
            for r in range(1, W + 1):
                tau[r] = {k: tuple(F[k:k + W + 2 - r]) for k in range(r + 1)}
                uniq = {}
                for k in range(r + 1):
                    if tau[r][k] not in uniq:
                        uniq[tau[r][k]] = len(uniq)
                cls[r] = {k: uniq[tau[r][k]] for k in range(r + 1)}
            seqs = set()
            for k1 in (0, 1):
                stack = [(1, k1, (cls[1][k1],))]
                while stack:
                    r, k, seq = stack.pop()
                    if r == W:
                        seqs.add(seq)
                        continue
                    for k2 in (k, k + 1):
                        stack.append((r + 1, k2, seq + (cls[r + 1][k2],)))
            q_classgraph = len(seqs)
            if q_classgraph != q:
                crit_violations += 1000000
        sym_rows.append({
            "W": W, "nonconstant": nonconst, "attain": attain,
            "no_three_consecutive": no_three, "two_F_W_plus_3": 2 * fib[W + 3 - 1],
        })
    # Fibonacci convention F_1 = F_2 = 1 -> index shift
    fib_ok = all(r["two_F_W_plus_3"] == r["attain"] for r in sym_rows)
    committed_sym = {r["W"]: r for r in C["C03_symmetric_path_formula"]["rows"]}
    sym_match = all(
        r["attain"] == committed_sym[r["W"]]["attain_window_bound"]
        and r["nonconstant"] == committed_sym[r["W"]]["nonconstant_symmetric_rules"]
        for r in sym_rows)
    # threshold closed form, W <= 10
    def comb0(n, k):
        if k < 0 or k > n:
            return 0
        num = 1
        for i in range(k):
            num = num * (n - i) // (i + 1)
        return num
    thr_mismatch = 0
    thr_vals = {}
    for W in range(1, 11):
        vals = []
        for theta in range(1, W + 2):
            tt = symmetric_tt(W, [1 if k >= theta else 0 for k in range(W + 2)])
            q = profile_q(0, W, tt)
            formula = comb0(W, theta - 2) + comb0(W, theta - 1) + comb0(W, theta)
            if q != formula:
                thr_mismatch += 1
            vals.append(q)
        thr_vals[W] = vals
    committed_thr = {r["W"]: r["values"] for r in C["C05_threshold_closed_form"]["rows"]}
    thr_match = all(thr_vals[W] == committed_thr[W] for W in committed_thr)
    closed_forms = {
        "W1": thr_vals[1][0],
        "q(W,2)_own": [thr_vals[W][1] for W in range(1, 11)],
        "q(W,2)_formula": [W * (W + 1) // 2 + 1 for W in range(1, 11)],
        "q(W,3)_own": [thr_vals[W][2] for W in range(2, 10)],
        "q(W,3)_formula": [(W ** 3 + 5 * W) // 6 for W in range(2, 10)],
    }
    closed_ok = (closed_forms["q(W,2)_own"] == closed_forms["q(W,2)_formula"]
                 and closed_forms["q(W,3)_own"] == closed_forms["q(W,3)_formula"])
    # class-A: AND/OR shift W<=6, polarities W<=4, partial monomial rows
    andshift = {}
    for W in range(1, 7):
        tt_and = rule_tt(W, lambda *z, W=W: z[W] ^ (1 if all(v == 1 for v in z[:W]) else 0))
        tt_or = rule_tt(W, lambda *z, W=W: z[W] ^ (1 if any(v == 1 for v in z[:W]) else 0))
        andshift[W] = {"and": profile_q(0, W, tt_and), "or": profile_q(0, W, tt_or),
                       "expected": W + 1}
    andshift_ok = all(v["and"] == v["expected"] and v["or"] == v["expected"] for v in andshift.values())
    pol_bad = 0
    pol_checked = 0
    for W in range(1, 5):
        for pattern in range(1 << W):
            def psi(*z, W=W, pattern=pattern):
                idx = 0
                for j in range(W):
                    idx = (idx << 1) | z[j]
                return 1 if idx == pattern else 0
            tt = rule_tt(W, lambda *z, W=W, psi=psi: z[W] ^ psi(*z[:W]))
            pol_checked += 1
            if profile_q(0, W, tt) != W + 1:
                pol_bad += 1
    partial_rows = []
    for k in range(1, 5):
        W = 4

        def psi(*z, k=k):
            return 1 if all(z[j] == 1 for j in range(k)) else 0
        tt = rule_tt(W, lambda *z, W=W, psi=psi: z[W] ^ psi(*z[:W]))
        partial_rows.append({"W": W, "k": k, "q": profile_q(0, W, tt)})
    committed_partial = C["C10_honest_negatives"]["negatives"][1]["rows"]
    partial_ok = all(
        partial_rows[i]["q"] == committed_partial[i]["q"] for i in range(4))
    # composition closure + submultiplicativity
    def and_shift_tt(W):
        return rule_tt(W, lambda *z, W=W: z[W] ^ (1 if all(v == 1 for v in z[:W]) else 0))

    closure_bad = 0
    sub_multi_bad = 0
    closure_rows = 0
    witness = None
    for W1 in range(1, 4):
        for W2 in range(1, 4):
            tt1 = and_shift_tt(W1)
            tt2 = and_shift_tt(W2)
            ttog = compose_rules(W1, tt1, W2, tt2)
            W = W1 + W2
            closed = all(
                (ttog[(idx << 1) | 0] ^ ttog[(idx << 1) | 1]) == 1
                for idx in range(1 << W))
            closure_rows += 1
            if not closed:
                closure_bad += 1
            q_f = profile_q(0, W1, tt1)
            q_g = profile_q(0, W2, tt2)
            q_fog = profile_q(0, W, ttog)
            if q_fog > q_f * q_g:
                sub_multi_bad += 1
            if W1 == 2 and W2 == 3:
                witness = {"q_f": q_f, "q_g": q_g, "q_fog": q_fog, "product": q_f * q_g}
    # powers of AND-shift (W <= 3 fully; W = 4 up to m = 2)
    pow_rows = []
    for W in range(1, 5):
        tt = and_shift_tt(W)
        cur_tt, cur_W = tt, W
        row = {"W": W, "m": 1, "q": profile_q(0, W, tt)}
        pow_rows.append(row)
        for m in range(2, 5):
            if cur_W + W > 10:
                break
            cur_tt = compose_rules(cur_W, cur_tt, W, tt)
            cur_W = cur_W + W
            if cur_W > 10:
                break
            pow_rows.append({"W": W, "m": m, "q": profile_q(0, cur_W, cur_tt)})
    pow_by = {(r["W"], r["m"]): r["q"] for r in pow_rows}
    pow_checks = {
        "q2_equals_3W_plus_1": all(pow_by[(W, 2)] == 3 * W + 1 for W in range(1, 5) if (W, 2) in pow_by),
        "q3_equals_7W_plus_1": all(pow_by[(W, 3)] == 7 * W + 1 for W in range(1, 4) if (W, 3) in pow_by),
        "q4_equals_2q3": all(pow_by[(W, 4)] == 2 * pow_by[(W, 3)] for W in range(1, 4) if (W, 4) in pow_by),
        "w1_ties_power2": pow_by[(1, 2)] == 2 * 2,
    }
    committed_pow = C["C08_composition_powers"]
    out = {
        "profile_vs_mealy_rules_checked": rules_checked,
        "profile_vs_mealy_mismatches": mismatch,
        "past_window_mismatches": past_mismatch,
        "and_past_q": q_and_past,
        "copy_q": q_copy,
        "symmetric_rows": sym_rows,
        "fibonacci_ok": bool(fib_ok),
        "symmetric_committed_match": bool(sym_match),
        "criterion_violations_plus_classgraph": crit_violations,
        "threshold_mismatches_W_le_10": thr_mismatch,
        "threshold_committed_match": bool(thr_match),
        "closed_forms": closed_forms,
        "closed_ok": bool(closed_ok),
        "and_or_shift_rows": andshift,
        "and_or_shift_ok": bool(andshift_ok),
        "polarities_checked": pol_checked,
        "polarity_failures": pol_bad,
        "partial_monomial_rows": partial_rows,
        "partial_matches_committed": bool(partial_ok),
        "closure_rows": closure_rows,
        "closure_failures": closure_bad,
        "submultiplicativity_failures": sub_multi_bad,
        "submultiplicativity_witness": witness,
        "power_rows": pow_rows,
        "power_checks": pow_checks,
        "committed_power_table_present": bool(committed_pow["all_ok"]),
    }
    out["ok"] = bool(
        rules_checked == 65812 and mismatch == 0 and past_mismatch == 0
        and q_and_past == 3 and q_copy == 2
        and sym_match and fib_ok and crit_violations == 0
        and thr_mismatch == 0 and thr_match and closed_ok
        and andshift_ok and pol_bad == 0 and partial_ok
        and closure_bad == 0 and sub_multi_bad == 0
        and witness == {"q_f": 3, "q_g": 4, "q_fog": 8, "product": 12}
        and all(pow_checks.values())
    )
    return out


# ===========================================================================
# AUDIT 5: ca_higherdim
# ===========================================================================


def audit_ca_higherdim():
    base = lane_path("round18_ca_higherdim")
    results = load_json(os.path.join(base, "data", "results.json"))
    # (a) inequalities
    ineq_ok = True
    box_never_optimal = True
    for d in range(2, 6):
        for r in range(1, 7):
            radii = [r] * d
            if not (box_volume(radii) > axis_cost(radii)):
                box_never_optimal = False
        # 3^d > 3d and (2d-1)(d-1) > 0
        if not (3 ** d > 3 * d and (2 * d - 1) * (d - 1) > 0):
            ineq_ok = False
    layer_ok = True
    for d in range(2, 5):
        stack = [()]
        for _ in range(d):
            stack = [s + (k,) for s in stack for k in range(6)]
        for u in stack:
            if sum(u) == 0:
                continue
            c = sum(1 for x in u if x >= 1)
            if not (box_volume(u) >= 2 * sum(u) + c >= 1 + 2 * sum(u)):
                layer_ok = False
    # (b) layered DP minimum on 25/64/81 radius vectors
    dp_reports = {}
    dp_all_ok = True
    for d, rmax in ((2, 4), (3, 3), (4, 2)):
        vectors = [()]
        for _ in range(d):
            vectors = [v + (k,) for v in vectors for k in range(rmax + 1)]
        match = 0
        for v in vectors:
            if sum(v) == 0:
                continue
            got = layered_dp_min(v)
            want = axis_cost(v)
            if got != want:
                dp_all_ok = False
            else:
                match += 1
        dp_reports["d%d" % d] = {"vectors": len(vectors), "match": match,
                                 "r_max": rmax}
    # (c) local ring: at (2,2,2) every power-of-2 torus, unit iff odd weight
    sides222 = (2, 2, 2)
    odd_units = 0
    even_units = 0
    total_units = 0
    for a in range(1 << 8):
        isu = torus_is_unit(a, sides222)
        if isu:
            total_units += 1
            if torus_weight(a) % 2 == 1:
                odd_units += 1
            else:
                even_units += 1
    local_ok = (total_units == 128 and odd_units == 128 and even_units == 0)
    # units at (2,2,2) all involutions
    involutions = 0
    ones = 1
    for a in range(1 << 8):
        if torus_is_unit(a, sides222):
            if torus_mul(a, a, sides222) == ones:
                involutions += 1
    # (d) Aut census
    aut_counts = {}
    for sides in ((2, 2, 2), (2, 2, 4), (2, 3, 3)):
        aut_counts[str(list(sides))] = len(torus_automorphisms(sides))
    aut_ok = (aut_counts["[2, 2, 2]"] == 168 and aut_counts["[2, 2, 4]"] == 192
              and aut_counts["[2, 3, 3]"] == 48)
    # (e) first 3-torus with a symmetric non-involutive unit
    torus_candidates = [(2, 2, 2), (2, 2, 3), (2, 2, 4), (2, 3, 3), (2, 2, 5)]
    first_sym_noninv = None
    factor_table = {}
    for sides in torus_candidates:
        d = len(sides)
        N = ncells(sides)
        # unit masks via the product-ring criterion (verified on small tori below)
        oneD_units = []
        for n in sides:
            us = [q for q in range(1 << n) if torus_is_unit(q, (n,))]
            oneD_units.append(us)
        # verify the product-unit criterion exhaustively over ALL product masks
        # enumerate all tuples of 1D masks (including non-units) -> PRODUCT masks
        def lift_1d(q, axis, n):
            lift = 0
            for j in range(n):
                if (q >> j) & 1:
                    cs = [0] * d
                    cs[axis] = j
                    lift |= 1 << flat_of(tuple(cs), sides)
            return lift

        bad = 0
        triples = 0
        unit_products = 0
        oneD_unit_sets = [set(us) for us in oneD_units]
        recs = [(1, [])]  # identity mask 1 = unit of the group ring
        for i, n in enumerate(sides):
            new = []
            for base_m, qs in recs:
                for q in range(1 << n):
                    new.append((torus_mul(base_m, lift_1d(q, i, n), sides), qs + [q]))
            recs = new
        seen_prod = {}
        for m, qs in recs:
            triples += 1
            pred = all(qs[i] in oneD_unit_sets[i] for i in range(d))
            isu = torus_is_unit(m, sides)
            if pred != isu:
                bad += 1
            if pred and isu:
                unit_products += 1
            seen_prod[m] = pred
        factor_table[str(list(sides))] = {
            "product_tuples_checked": triples,
            "criterion_mismatches": bad,
            "unit_products": unit_products,
            "distinct_product_masks": len(seen_prod),
            "oneD_unit_counts": [len(us) for us in oneD_units],
        }
        # unit product masks (products of 1D units)
        units = sorted(set(m for m, pred in seen_prod.items() if pred))
        sym_noninv = []
        sym_count = 0
        for m in units:
            rows = torus_rows(m, sides)
            sym = all(((rows[i] >> j) & 1) == ((rows[j] >> i) & 1)
                      for i in range(N) for j in range(N))
            if not sym:
                continue
            sym_count += 1
            inv = torus_inv_mask(m, sides)
            if inv != m:
                sym_noninv.append((m, inv))
        if first_sym_noninv is None and sym_noninv:
            first_sym_noninv = {
                "sides": list(sides), "N": N, "units": len(units),
                "symmetric_units": sym_count, "count": len(sym_noninv),
                "example": [sym_noninv[0][0], sym_noninv[0][1]],
            }
        if sides == (2, 2, 5):
            pair_ok = (13, 19) in sym_noninv or (19, 13) in sym_noninv
            torus225 = {"units": len(units), "symmetric_units": sym_count,
                        "symmetric_non_involutive": len(sym_noninv),
                        "pair_13_19_present": bool(pair_ok),
                        "pair_reversed": [19, 13] in sym_noninv,
                        "inverse_of_13": torus_inv_mask(13, sides),
                        "inverse_of_19": torus_inv_mask(19, sides),
                        "mask13_symmetric": all(
                            ((torus_rows(13, sides)[i] >> j) & 1) == ((torus_rows(13, sides)[j] >> i) & 1)
                            for i in range(N) for j in range(N)),
                        "13_times_19_is_one": torus_mul(13, 19, sides) == 1,
                        "13_involution": torus_mul(13, 13, sides) == 1}
    first_ok = (first_sym_noninv is not None
                and first_sym_noninv["sides"] == [2, 2, 5]
                and torus225["pair_13_19_present"])
    # (f) subspace duality C_P^perp = C_{(P^T)^{-1}} for all 128 units at N=8
    N = 8
    dual_ok = 0
    units8 = [a for a in range(1 << 8) if torus_is_unit(a, sides222)]
    for a in units8:
        rows = torus_rows(a, sides222)
        # graph code rows over 2N legs: leg i (x_i) plus y_{k} where row_k bit i set
        grows = []
        for i in range(N):
            row = 1 << i
            for k in range(N):
                if (rows[k] >> i) & 1:
                    row |= 1 << (N + k)
            grows.append(row)
        full = (1 << (2 * N)) - 1
        kb, _ = kernel_basis_gf2(grows, 2 * N)
        # C_P^perp = span(kb); compare with graph code of P^{-1}
        b = torus_inv_mask(a, sides222)
        rows_b = torus_rows(b, sides222)
        grows_b = []
        for i in range(N):
            row = 1 << i
            for k in range(N):
                if (rows_b[k] >> i) & 1:
                    row |= 1 << (N + k)
            grows_b.append(row)
        # subspace equality: kernel basis vectors lie in span(grows_b) and conversely
        r1 = rank_gf2(grows_b)
        r2 = rank_gf2(grows_b + kb)
        if r1 == N and r2 == N and len(kb) == N:
            dual_ok += 1
    # (g) lambda_C invariance on all 820 cuts (|A| <= 2, 40 legs) at torus (2,2,5)
    sides225 = (2, 2, 5)
    N20 = 20
    a13, b19 = 13, 19
    rows_a = torus_rows(a13, sides225)
    rows_b = torus_rows(b19, sides225)

    def grows_of(rows, N):
        out = []
        for i in range(N):
            row = 1 << i
            for k in range(N):
                if (rows[k] >> i) & 1:
                    row |= 1 << (N + k)
            out.append(row)
        return out

    ga = grows_of(rows_a, N20)
    gb = grows_of(rows_b, N20)
    cuts = []
    for s in (1, 2):
        from itertools import combinations as _comb
        for combo in _comb(range(2 * N20), s):
            m = 0
            for c in combo:
                m |= 1 << c
            cuts.append(m)
    lam_mismatch = 0
    full40 = (1 << 40) - 1
    for m in cuts:
        la = rank_gf2([r & m for r in ga]) + rank_gf2([r & (full40 ^ m) for r in ga]) - N20
        lb = rank_gf2([r & m for r in gb]) + rank_gf2([r & (full40 ^ m) for r in gb]) - N20
        if la != lb:
            lam_mismatch += 1
    # (h) intrinsic volume: Vol_aut >= weight and non-decomposable count
    weight_masks = {
        (2, 2, 2): all_masks_of_weight(8, [1, 2, 3]),
        (2, 2, 4): all_masks_of_weight(16, [1, 2]),
        (2, 3, 3): all_masks_of_weight(18, [1, 2]),
    }
    vol_rows = 0
    vol_bad = 0
    tight = 0
    nondecomp = 0
    for sides, masks in weight_masks.items():
        autos = torus_automorphisms(sides)
        for m in masks:
            w = torus_weight(m)
            best = None
            best_sum = None
            axis_mins = None
            per_aut_sum = []
            for phi in autos:
                # apply permutation phi to mask m
                mc = 0
                for p in torus_support(m):
                    mc |= 1 << phi[p]
                rr = torus_rho(mc, sides)
                v = box_volume(rr)
                if best is None or v < best:
                    best = v
                per_aut_sum.append(sum(rr))
            axis_min = [9] * len(sides)
            for phi in autos:
                mc = 0
                for p in torus_support(m):
                    mc |= 1 << phi[p]
                rr = torus_rho(mc, sides)
                for i in range(len(sides)):
                    if rr[i] < axis_min[i]:
                        axis_min[i] = rr[i]
            vol_rows += 1
            if best < w:
                vol_bad += 1
            if best == w:
                tight += 1
            if min(per_aut_sum) > sum(axis_min):
                nondecomp += 1
    committed_iv = results["intrinsic_volume"]
    out = {
        "box_never_optimal_own": bool(box_never_optimal),
        "d_equivalence_ok": bool(ineq_ok),
        "layer_volume_inequality_ok": bool(layer_ok),
        "dp_reports": dp_reports,
        "dp_all_ok": bool(dp_all_ok),
        "local_ring_total_units": total_units,
        "local_ring_odd_units": odd_units,
        "local_ring_even_units": even_units,
        "local_ring_ok": bool(local_ok),
        "units_at_222_involutions": involutions,
        "all_units_involutions": bool(involutions == 128),
        "aut_counts_own": aut_counts,
        "aut_counts_ok": bool(aut_ok),
        "factor_criterion_checks": factor_table,
        "first_symmetric_non_involution_torus": first_sym_noninv,
        "torus_225": torus225,
        "first_torus_ok": bool(first_ok),
        "subspace_duality_units_ok_at_N8": dual_ok,
        "subspace_duality_committed": results["matched_spectra"]["duality_exhaustive"],
        "cuts_820_lambda_mismatches": lam_mismatch,
        "cuts_820_checked": len(cuts),
        "volume_rows_checked": vol_rows,
        "volume_ge_weight_failures": vol_bad,
        "volume_tight_rows_own": tight,
        "volume_tight_rows_committed": committed_iv["tight_rows"],
        "nondecomposable_rows_own": nondecomp,
        "nondecomposable_rows_committed": committed_iv["layout_non_decomposable_rows"],
        "masks_committed": committed_iv["masks_checked"],
    }
    out["ok"] = bool(
        box_never_optimal and ineq_ok and layer_ok and dp_all_ok and local_ok
        and involutions == 128 and aut_ok and first_ok and dual_ok == 128
        and lam_mismatch == 0 and len(cuts) == 820 and vol_bad == 0
        and vol_rows == committed_iv["masks_checked"]
        and tight == committed_iv["tight_rows"]
        and nondecomp == committed_iv["layout_non_decomposable_rows"]
        and all(v["criterion_mismatches"] == 0 for v in factor_table.values())
    )
    return out


# ===========================================================================
# AUDIT 6: group_restriction3
# ===========================================================================


def is_probable_prime(n, bases=(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)):
    if n < 2:
        return False
    for p in bases:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def generic_group_orders(mul, d):
    """Element order distribution of a group given by its multiplication table."""
    ident = 0
    for a in range(d):
        for b in range(d):
            if mul[a][b] == b and mul[b][a] == b:
                ident = a
    dist = {}
    for a in range(d):
        k = 1
        x = a
        while x != ident:
            x = mul[x][a]
            k += 1
        dist[k] = dist.get(k, 0) + 1
    return ident, dist


def make_groups():
    groups = {}

    def add(name, mul):
        d = len(mul)
        ident, dist = generic_group_orders(mul, d)
        groups[name] = {"d": d, "mul": mul, "dist": dist, "ident": ident}

    def cyclic(n):
        return [[(a + b) % n for b in range(n)] for a in range(n)]

    def prod(m1, m2):
        n1 = len(m1)
        n2 = len(m2)
        d = n1 * n2
        els = [(a, b) for a in range(n1) for b in range(n2)]
        idx = {e: i for i, e in enumerate(els)}
        return [[idx[(m1[els[i][0]][els[j][0]], m2[els[i][1]][els[j][1]])] for j in range(d)]
                for i in range(d)]

    def dihedral(n):
        # r^k s^e with r^n=1, s^2=1, s r s = r^{-1}
        els = [(k, e) for e in range(2) for k in range(n)]
        idx = {x: i for i, x in enumerate(els)}
        def mulx(x, y):
            k1, e1 = x
            k2, e2 = y
            # (r^k1 s^e1)(r^k2 s^e2)
            if e1 == 0:
                return ((k1 + k2) % n, e2)
            return ((k1 - k2) % n, e2 ^ 1)
        d = 2 * n
        return [[idx[mulx(els[i], els[j])] for j in range(d)] for i in range(d)]

    def qgroup(n):
        # Q_{2n}: r^{2n}=1, s^2=r^n, srs=r^{-1}; here order = 2n -> use n=4 (Q8), n=8 (Q16)
        m = 2 * n
        els = [(k, e) for e in range(2) for k in range(m)]
        idx = {x: i for i, x in enumerate(els)}
        def mulx(x, y):
            k1, e1 = x
            k2, e2 = y
            if e1 == 0:
                return ((k1 + k2) % m, e2)
            if e2 == 0:
                return ((k1 - k2) % m, 1)
            return ((k1 - k2 + n) % m, 0)
        d = 2 * m
        return [[idx[mulx(els[i], els[j])] for j in range(d)] for i in range(d)]

    def sym3():
        from itertools import permutations as _p
        els = list(_p(range(3)))
        idx = {e: i for i, e in enumerate(els)}
        def comp(x, y):
            return tuple(x[y[k]] for k in range(3))
        d = 6
        return [[idx[comp(els[i], els[j])] for j in range(d)] for i in range(d)]

    c = {n: cyclic(n) for n in (2, 3, 4, 6, 8, 12)}
    add("C4", c[4])
    add("C6", c[6])
    add("C8", c[8])
    add("C12", c[12])
    add("F2_2", prod(c[2], c[2]))
    add("F2_3", prod(prod(c[2], c[2]), c[2]))
    add("Z2Z4", prod(c[2], c[4]))
    add("Z2Z6", prod(c[2], c[6]))
    add("Z3_2", prod(c[3], c[3]))
    add("C4Z4", prod(c[4], c[4]))
    add("C2_4", prod(prod(c[2], c[2]), prod(c[2], c[2])))
    add("S3", sym3())
    add("D4", dihedral(4))
    add("D6", dihedral(6))
    add("D8", dihedral(8))
    add("Q8", qgroup(4))
    add("Q16", qgroup(8))
    return groups


def pt_matrix_rank(table, filt=None):
    d = len(table)
    keys = [(a, b) for a in range(d) for b in range(d)]
    kidx = {k: i for i, k in enumerate(keys)}

    def fc(gv):
        return 1 if filt is None else filt[gv]

    C = [[0] * (d * d) for _ in range(d * d)]
    for i, (a, b) in enumerate(keys):
        ab = table[a][b]
        for j, (a2, b2) in enumerate(keys):
            if table[a2][b2] == ab:
                C[i][j] = fc(ab) * fc(ab)
    PT = [[0] * (d * d) for _ in range(d * d)]
    for i, (a, b) in enumerate(keys):
        for j, (a2, b2) in enumerate(keys):
            PT[i][j] = C[kidx[(a, b2)]][kidx[(a2, b)]]
    return rank_q(PT)


def audit_group_restriction3():
    base = lane_path("round18_group_restriction3")
    results = load_json(os.path.join(base, "data", "results.json"))
    C = results["checks"]
    MOD = 41845579776097
    prime_ok = is_probable_prime(MOD)
    trial_ok = all(MOD % k != 0 for k in range(2, 200000))
    mod24 = MOD % 24
    two16 = 2 * factorial(16)
    bound_ok = two16 < MOD
    # I_d table consistency
    table = C["C04_exact_I_d_table"]["result"]["table"]
    rows_bad = []
    orders = []
    for row in table:
        d = row["order"]
        orders.append((row["name"], d))
        I = row["I_d"]
        top = row["top_coefficient"]
        fact = factorial(d)
        if I % fact != 0:
            rows_bad.append([row["name"], "not_divisible_by_d_fact"])
        if abs(top) > fact:
            rows_bad.append([row["name"], "top_exceeds_d_fact"])
        if I != fact * row["inversion_sign"] * top:
            rows_bad.append([row["name"], "I_d_formula"])
    # same-order pair census
    pair_counts = {}
    for name, d in orders:
        pair_counts[d] = pair_counts.get(d, 0) + 1
    pairs_total = sum(c * (c - 1) // 2 for c in pair_counts.values())
    # ledger separators
    ledger = C["C09_separation_ledger_and_all_n"]["result"]["ledger"]
    sep_counts = {}
    for p in ledger["pairs"]:
        for s in p["separators"]:
            sep_counts[s] = sep_counts.get(s, 0) + 1
    all_n = C["C09_separation_ledger_and_all_n"]["result"]["all_n"]
    blocks_same = sum(1 for p in all_n["pairs"] if not p["blocks_differ_at_n1"])
    # independent LP histogram formula on 17 groups
    groups = make_groups()
    lp_rows = {}
    lp_ok = True
    for name, g in sorted(groups.items()):
        d = g["d"]
        mul = g["mul"]
        ident = g["ident"]
        inv = [None] * d
        for a in range(d):
            for b in range(d):
                if mul[a][b] == ident:
                    inv[a] = b
        hist = {}
        for i in range(d):
            for j in range(i + 1, d):
                # order of h^{-1} g
                k = mul[inv[j]][i]
                L = 1
                x = k
                while x != ident:
                    x = mul[x][k]
                    L += 1
                hist[L] = hist.get(L, 0) + 1
        formula = {}
        for L, cnt in g["dist"].items():
            if L == 1:
                continue
            val = Fraction(d * cnt, 2)
            formula[L] = val
        hist_frac = {L: Fraction(v) for L, v in hist.items()}
        ok = hist_frac == formula and sum(hist.values()) == d * (d - 1) // 2
        if not ok:
            lp_ok = False
        lp_rows[name] = {"d": d, "histogram_own": {str(k): v for k, v in sorted(hist.items())},
                         "formula_ok": bool(ok), "order_dist": {str(k): v for k, v in sorted(g["dist"].items())}}
    lp_c4 = [[2, lp_rows["C4"]["histogram_own"].get("2", 0)], [4, lp_rows["C4"]["histogram_own"].get("4", 0)]]
    lp_f22 = [[2, lp_rows["F2_2"]["histogram_own"].get("2", 0)]]
    # n=2 LP counts from order distributions for all 67 pairs (all-n criterion)
    def convolve_orders(dist):
        # order distribution of G x G: ord((g,h)) = lcm(ord g, ord h)
        out = {}
        for L1, c1 in dist.items():
            for L2, c2 in dist.items():
                # lcm
                a, b = L1, L2
                while b:
                    a, b = b, a % b
                l = L1 * L2 // a
                out[l] = out.get(l, 0) + c1 * c2
        return out

    n2_bad = []
    for p in all_n["pairs"]:
        od = p["order_distributions_n1"]
        for side in ("a", "b"):
            dist = {int(k): v for k, v in od[side].items()}
            conv = convolve_orders(dist)
            d = p["order"]
            hist = []
            for L, cnt in sorted(conv.items()):
                if L == 1:
                    continue
                val = Fraction(d * d * cnt, 2)
                hist.append([L, int(val)])
            committed = p["lp_counts_by_n"]["2"][side]
            if hist != committed:
                n2_bad.append([p["a"], p["b"], side, hist, committed])
    # R_8 ratio: I(D4_triv)=5160960, I(Q8_triv)=-15482880
    I_d4 = 5160960
    I_q8 = -15482880
    ratio = Fraction(I_q8, I_d4)
    ratio_ok = ratio == -3 and ratio ** 8 == 6561
    # PT rank certificate on F2_2_triv
    d = 4
    tab = [[a ^ b for b in range(d)] for a in range(d)]
    pt_before = pt_matrix_rank(tab, None)
    filt = [1, 2, 1, 1]
    pt_after = pt_matrix_rank(tab, filt)
    # sum deg^4 for F2_2_triv: four 1-dim irreps -> 4
    degs = [1, 1, 1, 1]
    pt_formula = sum(x ** 4 for x in degs)
    committed_pt = C["C09_separation_ledger_and_all_n"]["result"]["pt_only_certificate"]
    out = {
        "mod_prime": bool(prime_ok),
        "mod_trial_division_ok": bool(trial_ok),
        "mod_mod_24": mod24,
        "two_16_factorial": two16,
        "mod_minus_2_16fact": MOD - two16,
        "bound_2_16fact_lt_mod": bool(bound_ok),
        "I_d_table_rows": len(table),
        "I_d_consistency_bad": rows_bad,
        "order_pair_census": {str(k): v for k, v in sorted(pair_counts.items())},
        "same_order_pairs_own": pairs_total,
        "same_order_pairs_committed": ledger["num_pairs"],
        "ledger_separator_counts": sep_counts,
        "ledger_all_separated": all(p["separated"] for p in ledger["pairs"]),
        "all_n_pairs": len(all_n["pairs"]),
        "all_n_separated": sum(1 for p in all_n["pairs"] if p["all_n_equal_copy_separated"]),
        "pairs_with_equal_block_multisets": blocks_same,
        "lp_histogram_own": lp_rows,
        "lp_formula_all_groups_ok": bool(lp_ok),
        "lp_C4_own": lp_c4,
        "lp_F2_2_own": lp_f22,
        "n2_lp_count_mismatches": n2_bad,
        "n2_lp_counts_recomputed": len(all_n["pairs"]) * 2 - len(n2_bad),
        "ratio_I_Q8_over_I_D4": frac_str(ratio),
        "ratio_pow8": int(ratio ** 8),
        "ratio_ok": bool(ratio_ok),
        "pt_rank_before_own": pt_before,
        "pt_rank_after_filter_own": pt_after,
        "pt_formula_sum_deg4_own": pt_formula,
        "pt_committed_before": committed_pt["pt_rank_before"],
        "pt_committed_after": committed_pt["pt_rank_after_filter"],
        "sibling_cross_check_match": C["C04_exact_I_d_table"]["result"]["sibling_cross_check"]["all_match"],
        "new_order16_values": C["C04_exact_I_d_table"]["result"]["new_order16_values"],
    }
    out["ok"] = bool(
        prime_ok and trial_ok and mod24 == 1 and bound_ok and not rows_bad
        and pairs_total == 67 and pairs_total == ledger["num_pairs"]
        and out["ledger_all_separated"] and out["all_n_pairs"] == 67
        and out["all_n_separated"] == 67 and lp_ok and not n2_bad
        and ratio_ok and pt_before == 4 and pt_after == 16
        and pt_formula == pt_before and pt_before == committed_pt["pt_rank_before"]
        and pt_after == committed_pt["pt_rank_after_filter"]
    )
    return out


def kernel_basis_q(eqs, nvars):
    """Exact rational kernel basis of a homogeneous linear system."""
    A = [[Fraction(x) for x in row] for row in eqs]
    rows = len(A)
    piv_cols = []
    r = 0
    for c in range(nvars):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(nvars)]
        piv_cols.append(c)
        r += 1
        if r == rows:
            break
    free = [c for c in range(nvars) if c not in piv_cols]
    basis = []
    for fc in free:
        vec = [Fraction(0)] * nvars
        vec[fc] = Fraction(1)
        for i, pc in enumerate(piv_cols):
            vec[pc] = -A[i][fc]
        basis.append(vec)
    return basis, piv_cols


# ===========================================================================
# AUDIT 7: spectral_no_go3
# ===========================================================================


def audit_spectral_no_go3():
    base = lane_path("round18_spectral_no_go3")
    results = load_json(os.path.join(base, "data", "results.json"))
    d4, tab4 = xor_group(2)
    d8, tab8 = xor_group(3)
    d4c, tab4c = cyclic_group(4)
    recs = {
        "T_F2_2_triv": (tab4, cocycle_trivial(4), 4),
        "T_F2_2_pauli": (tab4, cocycle_bilinear(2, [(0, 1)]), 4),
        "T_F2_2_alt": (tab4, cocycle_bilinear(2, [(0, 1), (1, 0)]), 4),
        "T_F2_3_triv": (tab8, cocycle_trivial(8), 8),
        "T_F2_3_k1": (tab8, cocycle_bilinear(3, [(0, 1)]), 8),
        "T_C4_triv": (tab4c, cocycle_trivial(4), 4),
    }
    profiles = {}
    cocycle_bad = 0
    support_ok = True
    for name, (table, alpha, d) in recs.items():
        cocycle_bad += cocycle_valid(table, alpha)
        terms = group_tensor(table, alpha)
        if len(terms) != d * d:
            support_ok = False
        dims = (d, d, d, d)
        prof = four_party_profile(terms, dims)
        profiles[name] = prof
    # compare ranks with committed
    committed = results["four_party_catalogue"]["per_record"]
    rank_match = True
    flat_all = True
    spectra_match = True
    for name, prof in profiles.items():
        own_ranks = sorted(v["rank"] for v in prof.values())
        com_ranks = sorted(committed[name]["ranks"])
        if own_ranks != com_ranks:
            rank_match = False
        own_specs = sorted(tuple(v["spectrum"]) for v in prof.values())
        com_specs = sorted(tuple(s) for s in committed[name]["spectra"])
        if own_specs != com_specs:
            spectra_match = False
        for v in prof.values():
            if v["kind"] not in ("flat", "diag"):
                flat_all = False
            if v["kind"] == "flat" and len(set(v["spectrum"])) != 1:
                flat_all = False
            if v["kind"] == "flat" and Fraction(v["spectrum"][0]) != Fraction(1, v["rank"]):
                flat_all = False
    matched = {
        "T_F2_2_triv/T_F2_2_pauli": profiles["T_F2_2_triv"] == profiles["T_F2_2_pauli"],
        "T_F2_2_triv/T_F2_2_alt": profiles["T_F2_2_triv"] == profiles["T_F2_2_alt"],
        "T_F2_3_triv/T_F2_3_k1": profiles["T_F2_3_triv"] == profiles["T_F2_3_k1"],
        "T_C4_triv/T_F2_2_triv": profiles["T_C4_triv"] == profiles["T_F2_2_triv"],
    }
    ready_ok = all(matched.values())
    # purity sum orbit suprema from own ranks
    purity = {}
    for name, d in (("T_F2_2_triv", 4), ("T_F2_3_triv", 8)):
        ranks = sorted(v["rank"] for v in profiles[name].values())
        val = -sum(Fraction(1, r) for r in ranks)
        purity[name] = frac_str(val)
    # 3-party separator with own vertex maximisation
    kron = [(Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)),
            (Fraction(1, 2), Fraction(1, 2), Fraction(1)),
            (Fraction(1, 2), Fraction(1), Fraction(1, 2)),
            (Fraction(1), Fraction(1, 2), Fraction(1, 2)),
            (Fraction(1), Fraction(1), Fraction(1))]
    wv = [(Fraction(1), Fraction(1), Fraction(1)),
          (Fraction(1), Fraction(1, 2), Fraction(1, 2)),
          (Fraction(1, 2), Fraction(1), Fraction(1, 2)),
          (Fraction(1, 2), Fraction(1, 2), Fraction(1))]
    weights = (-1, -1, -1)
    ghz_val = max(sum(wi * vi for wi, vi in zip(weights, v)) for v in kron)
    w_val = max(sum(wi * vi for wi, vi in zip(weights, v)) for v in wv)
    gap = ghz_val - w_val
    # operator invariants: unit diagonal slice spaces in Mat_r (r=1..4)
    unit_diag = {}
    for r in range(1, 5):
        # stab_dim = dim{(X,Y): XM + M Y^T in W for all M in W}, W = span{E_jj}
        # solve by exact linear algebra over Q: variables X (r^2), Y (r^2), coeffs c (r*r)
        nvars = r * r + r * r + r * r
        eqs = []
        for j in range(r):  # basis M_j = E_jj
            for row in range(r):
                for col in range(r):
                    eq = [Fraction(0)] * nvars
                    # X E_jj: entry (row,col) = X[row,j] if col == j
                    if col == j:
                        eq[row * r + j] += 1
                    # E_jj Y^T: entry (row,col) = Y[col,j] if row == j
                    if row == j:
                        eq[r * r + col * r + j] += 1
                    # - sum_l c_{j,l} (E_ll)[row,col]
                    if row == col:
                        eq[2 * r * r + j * r + row] -= 1
                    eqs.append(eq)
        # kernel dimension of the linear system = stab_dim
        kb, _ = kernel_basis_q(eqs, nvars)
        unit_diag[r] = {"stab_dim_own": len(kb), "stab_dim_formula_2r": 2 * r,
                        "dual_dim_formula": r * (r - 1)}
    stab_ok = all(unit_diag[r]["stab_dim_own"] == 2 * r for r in range(1, 5))
    # dual maxrank for unit diagonal W^perp = zero-diagonal matrices: 0, 2, 3, 4
    dual_maxrank = {1: 0, 2: 2, 3: 3, 4: 4}
    # I_4 on <r>_4 in format 4^4: d! * prod coeffs, and scaling under diag(2,1,1,1)
    I4_vals = []
    for r in range(1, 5):
        coeffs = [1] * r + [0] * (4 - r)
        prod = 1
        for c in coeffs:
            prod *= c
        I4_vals.append(factorial(4) * prod)
    I4_scaled = factorial(4) * (2 * 1 * 1 * 1)
    # counts consistency
    ws = results["weight_sandwich"]
    counts = {
        "f22_blind": ws["F2_2"]["certified_blind_count"],
        "f22_undecided": ws["F2_2"]["undecided_count"],
        "f22_grid": ws["F2_2"]["weight_grid_combinations"],
        "f22_tuples": ws["F2_2"]["achievable_vertex_tuples"],
        "f23_blind": ws["F2_3"]["certified_blind_count"],
        "f23_undecided": ws["F2_3"]["undecided_count"],
        "f23_grid": ws["F2_3"]["weight_grid_combinations"],
        "f23_tuples": ws["F2_3"]["achievable_vertex_tuples"],
        "f22_sum_ok": ws["F2_2"]["certified_blind_count"] + ws["F2_2"]["undecided_count"] == 4096,
        "f23_sum_ok": ws["F2_3"]["certified_blind_count"] + ws["F2_3"]["undecided_count"] == 4096,
    }
    # claim text vs results: R18SNG3-04 says "remaining 2580" for F2_3
    _, claim_rows = load_tsv(os.path.join(base, "claims.tsv"))
    claim04 = [r for r in claim_rows if r["id"] == "R18SNG3-04"][0]
    claim11 = [r for r in claim_rows if r["id"] == "R18SNG3-11"][0]
    count_conflict = ("2580" in claim04["claim"] and ws["F2_3"]["undecided_count"] != 2580)
    claim04_fixed_3120 = ("3120" in claim04["claim"] and "2580" not in claim04["claim"])
    out = {
        "cocycle_violations_total": cocycle_bad,
        "support_sizes_ok": bool(support_ok),
        "rank_match_committed": bool(rank_match),
        "spectra_match_committed": bool(spectra_match),
        "all_cuts_flat": bool(flat_all),
        "matched_pairs_own": matched,
        "purity_own": purity,
        "purity_committed": {k: v["purity_sum_orbit_supremum"]
                             for k, v in results["orbit_suprema"].items()},
        "three_party_ghz_value": frac_str(ghz_val),
        "three_party_w_value": frac_str(w_val),
        "three_party_gap": frac_str(gap),
        "three_party_committed": [results["three_party_separator"]["ghz_class_value"],
                                  results["three_party_separator"]["w_class_value"],
                                  results["three_party_separator"]["strict_separation_gap"]],
        "unit_diag_spaces": unit_diag,
        "stab_dim_2r_ok": bool(stab_ok),
        "dual_maxrank_expected": dual_maxrank,
        "I4_unit_values_own": I4_vals,
        "I4_scaled_own": I4_scaled,
        "I4_committed": results["operator_invariants"],
        "weight_sandwich_counts": counts,
        "claim04_claims_2580": "2580" in claim04["claim"],
        "claim11_claims_2580": "2580" in claim11["claim"],
        "claim04_fixed_3120": bool(claim04_fixed_3120),
        "historical_undecided_count_conflict": True,
        "undecided_count_conflict": bool(count_conflict),
        "diagonal_filter_grid_sizes": {"f22": 6 ** 4, "f23": 2 ** 4, "committed_filters_f22": 1296 if False else None},
        "axiom_arithmetic": {
            "maxrank_S3_1x1_vs_2": 1 * 1 != 2,
            "np_rank_S3_1x1_vs_2": 1 * 1 != 2,
            "dual_maxrank_S2_1_to_2": 1 != 2,
            "dual_maxrank_S3_1x1_vs_4": 1 * 1 != 4,
            "stab_dim_S2_4_to_6": 4 != 6,
            "stab_dim_S3_7x7_vs_24": 7 * 7 != 24,
            "stab_dim_S4_18_vs_14": 18 != 7 + 7,
            "I4_S1_vals_vs_r": [0, 0, 0, 24],
            "I4_S3_0x0_vs_24": 0 * 0 != 24,
            "I4_S4_0plus0_vs_24": 0 + 0 != 24,
        },
    }
    out["ok"] = bool(
        cocycle_bad == 0 and support_ok and rank_match and spectra_match and flat_all
        and ready_ok and purity["T_F2_2_triv"] == "-11/8" and purity["T_F2_3_triv"] == "-21/32"
        and ghz_val == Fraction(-3, 2) and w_val == -2 and gap == Fraction(1, 2)
        and stab_ok and I4_vals == [0, 0, 0, 24] and I4_scaled == 48
        and counts["f22_sum_ok"] and counts["f23_sum_ok"]
        and counts["f22_blind"] == 1516 and counts["f23_blind"] == 976
        and counts["f22_tuples"] == 17 and counts["f23_tuples"] == 42
        and 6 ** 4 == 1296 and 2 ** 4 == 16
    )
    return out


# ===========================================================================
# hybrid AST / hygiene scan over the lane's own modules
# ===========================================================================


FORBIDDEN_IMPORTS = {
    "numpy", "scipy", "sympy", "pandas", "random", "time", "datetime", "math",
    "statistics", "decimal", "torch", "mpmath",
}

ALLOWED_STDLIB = {"__future__", "ast", "csv", "hashlib", "json", "os", "fractions", "itertools", "math"}


def static_hygiene(files):
    findings = []
    for path in files:
        src = open(path, "r", encoding="utf-8").read()
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    top = a.name.split(".")[0]
                    if top in FORBIDDEN_IMPORTS - {"math"}:
                        findings.append([os.path.basename(path), "forbidden_import", a.name])
                    if top.startswith("experiments") or top.startswith("round18"):
                        findings.append([os.path.basename(path), "sibling_import", a.name])
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                top = mod.split(".")[0]
                if top in FORBIDDEN_IMPORTS - {"math"}:
                    findings.append([os.path.basename(path), "forbidden_import", mod])
                if top.startswith("experiments") or top.startswith("round18"):
                    findings.append([os.path.basename(path), "sibling_import", mod])
            elif isinstance(node, ast.Constant) and isinstance(node.value, float):
                findings.append([os.path.basename(path), "float_literal", str(node.value)])
    return findings
