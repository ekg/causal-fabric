"""Exact small linear algebra, spectra, transformations, and bounded frame audit.

All ranks over Q are exact.  Flattening rank is obtained from the exact integer
characteristic polynomial of the smaller-side Gram matrix (the largest index
of a nonzero coefficient of det(lambda I - M M^T)); the Gram matrix of a real
0/1 matrix has the same rank as the matrix over Q.  Characteristic polynomials
are computed with SymPy's exact integer charpoly (no floating point or modular
rank is used as a certificate).
"""

from __future__ import annotations

import hashlib
import json
import time
from collections import Counter, defaultdict
from itertools import permutations, product
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
import sympy as sp

from experiments.contextual_tensor import ca_blocks as cb


# ---------------------------------------------------------------------------
# Hashing and JSON helpers
# ---------------------------------------------------------------------------

def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Exact Gram/charpoly spectra
# ---------------------------------------------------------------------------

def _gram_charpoly_and_rank(mat: Sequence[Sequence[int]]) -> dict:
    nrows = len(mat)
    ncols = len(mat[0]) if nrows else 0
    if nrows == 0 or ncols == 0:
        return {
            "rank": 0,
            "gram_dim": 0,
            "matrix_shape": [nrows, ncols],
            "charpoly": [1],
        }
    m = np.asarray(mat, dtype=np.int64)
    g = m @ m.T
    coeffs = [int(c) for c in sp.Matrix(g.tolist()).charpoly().all_coeffs()]
    # det(lambda I - G) descending; trailing zeros = nullity of G.
    trailing = 0
    for c in reversed(coeffs):
        if c == 0:
            trailing += 1
        else:
            break
    rank = len(coeffs) - 1 - trailing
    return {
        "rank": rank,
        "gram_dim": int(g.shape[0]),
        "matrix_shape": [nrows, ncols],
        "charpoly": coeffs,
    }


def port_cut_spectrum_from_entries(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    side_ports: Sequence[Tuple[str, int]],
    rest_ports: Sequence[Tuple[str, int]],
    side_name: str = "side",
) -> dict:
    # Put the smaller side on the row side of the Gram matrix.
    if len(side_ports) > len(rest_ports):
        side_ports, rest_ports = rest_ports, side_ports
    mat = cb.flatten_port_matrix(entries, side_ports, rest_ports)
    out = _gram_charpoly_and_rank(mat)
    out["gram_side"] = side_name
    return out


def open_cut_spectrum(rule: int, w: int, h: int, cut_name: str) -> dict:
    entries = cb.entries_for_rule(rule, w, h)
    pa, pb, side_name = cb.party_cut_ports(cut_name, w, h)
    return port_cut_spectrum_from_entries(entries, pa, pb, side_name)


def open_seven_spectra(rule: int, w: int, h: int) -> Dict[str, dict]:
    return {name: open_cut_spectrum(rule, w, h, name) for name in cb.FOUR_PARTY_CUTS}


def open_spectrum_signature(rule: int, w: int, h: int) -> tuple:
    spec = open_seven_spectra(rule, w, h)
    return tuple(
        (
            name,
            spec[name]["rank"],
            tuple(spec[name]["matrix_shape"]),
            spec[name]["gram_side"],
            spec[name]["gram_dim"],
            tuple(spec[name]["charpoly"]),
        )
        for name in cb.FOUR_PARTY_CUTS
    )


def open_spectrum_digest(rule: int, w: int, h: int) -> str:
    return sha256_json(open_spectrum_signature(rule, w, h))


# ---------------------------------------------------------------------------
# Ring spacetime graph tensor (horizon-h trajectory tensor)
# ---------------------------------------------------------------------------

def ring_spacetime_entries(rule: int, N: int, h: int) -> List[Tuple[int, ...]]:
    """Entries of the ring horizon-h spacetime graph tensor.

    Party i (cell i) holds the local spacetime basis value with bits
    ``x_i^0 | x_i^1<<1 | ... | x_i^h<<h`` (local dimension ``2^(h+1)``).
    For h=1 this is the one-step graph tensor with parties (x_i, y_i) used in
    Round 3.  There are ``2^N`` deterministic trajectory entries.
    """
    from experiments.contextual_ca import core as ca_core

    out: List[Tuple[int, ...]] = []
    for g0 in range(1 << N):
        states = [g0]
        for _ in range(h):
            g = ca_core.ring_step_global(
                states[-1],
                N,
                [rule] * N,
                set(range(N)),
                freeze_exterior=False,
            )
            states.append(g)
        entry = []
        for cell in range(N):
            v = 0
            for t in range(h + 1):
                v |= ((states[t] >> cell) & 1) << t
            entry.append(v)
        out.append(tuple(entry))
    return out


def _tensor_party_cut_matrix(
    entries: Sequence[Tuple[int, ...]], party: int, dims: Sequence[int]
) -> Tuple[List[List[int]], int, int]:
    local_dim = dims[party]
    rest_dims = [dims[i] for i in range(len(dims)) if i != party]
    ncols = int(np.prod(rest_dims)) if rest_dims else 1
    mat = [[0] * ncols for _ in range(local_dim)]
    for t in entries:
        row = t[party]
        col = 0
        for i, d in enumerate(dims):
            if i == party:
                continue
            col = col * d + t[i]
        mat[row][col] += 1
    return mat, local_dim, ncols


def ring_party_spectrum(rule: int, N: int, h: int, party: int) -> dict:
    entries = ring_spacetime_entries(rule, N, h)
    dim = 1 << (h + 1)
    dims = [dim] * N
    mat, local_dim, ncols = _tensor_party_cut_matrix(entries, party, dims)
    # local side is always smaller for N=3 and h>=1; still route through helper.
    if local_dim > ncols:
        m = np.asarray(mat, dtype=np.int64)
        mat_t = (m.T).tolist()
        out = _gram_charpoly_and_rank(mat_t)
        out["gram_side"] = f"complement_party{party}"
    else:
        out = _gram_charpoly_and_rank(mat)
        out["gram_side"] = f"party{party}"
    out["party_cuts"] = [party]
    return out


def ring_spacetime_spectra(rule: int, N: int, h: int) -> Dict[str, dict]:
    return {f"party{p}": ring_party_spectrum(rule, N, h, p) for p in range(N)}


def ring_spacetime_signature(rule: int, N: int, h: int) -> tuple:
    spec = ring_spacetime_spectra(rule, N, h)
    return tuple(
        (
            name,
            spec[name]["rank"],
            tuple(spec[name]["matrix_shape"]),
            spec[name]["gram_side"],
            spec[name]["gram_dim"],
            tuple(spec[name]["charpoly"]),
        )
        for name in sorted(spec)
    )


def ring_spacetime_digest(rule: int, N: int, h: int) -> str:
    return sha256_json(ring_spacetime_signature(rule, N, h))


# ---------------------------------------------------------------------------
# Individual boundary-port cuts (bounded / full)
# ---------------------------------------------------------------------------

def port_cut_ranks(
    rule: int,
    w: int,
    h: int,
    *,
    max_min_side_ports: Optional[int] = None,
) -> dict:
    """Exact rational rank over bipartitions of individual boundary ports.

    If ``max_min_side_ports`` is set, only cuts whose smaller side has at most
    that many ports are computed; the coverage counts are returned explicitly.
    """
    ports = cb.port_list(w, h)
    n = len(ports)
    entries = cb.entries_for_rule(rule, w, h)
    ranks: List[int] = []
    cut_masks: List[int] = []
    total = (1 << (n - 1)) - 1
    for mask in range(1, 1 << (n - 1)):
        side = [ports[i] for i in range(n) if (mask >> i) & 1]
        min_side = min(len(side), n - len(side))
        if max_min_side_ports is not None and min_side > max_min_side_ports:
            continue
        rest = [ports[i] for i in range(n) if not ((mask >> i) & 1)]
        if len(side) > len(rest):
            side, rest = rest, side
        mat = cb.flatten_port_matrix(entries, side, rest)
        ranks.append(_gram_charpoly_and_rank(mat)["rank"])
        cut_masks.append(mask)
    return {
        "n_ports": n,
        "total_bipartitions_up_to_complement": total,
        "covered_bipartitions": len(ranks),
        "max_min_side_ports": max_min_side_ports,
        "ranks": ranks,
        "cut_masks": cut_masks,
        "digest": sha256_json(ranks),
    }


# ---------------------------------------------------------------------------
# Rule transformations and simple symmetry orbit
# ---------------------------------------------------------------------------

def flip_rule(rule: int, fl: int = 0, fc: int = 0, fr: int = 0, fo: int = 0) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for r in (0, 1):
                v = cb.rule_bit(rule, l ^ fl, c ^ fc, r ^ fr) ^ fo
                out |= v << (4 * l + 2 * c + r)
    return out


def reflection_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for r in (0, 1):
                v = cb.rule_bit(rule, r, c, l)
                out |= v << (4 * l + 2 * c + r)
    return out


def dual_rule(rule: int) -> int:
    return flip_rule(rule, fo=1)


def complement_inputs_rule(rule: int) -> int:
    return flip_rule(rule, fl=1, fc=1, fr=1)


_SIMPLE_GENS = None


def _simple_generators(rule: int) -> List[int]:
    return [
        reflection_rule(rule),
        flip_rule(rule, fl=1),
        flip_rule(rule, fc=1),
        flip_rule(rule, fr=1),
        dual_rule(rule),
    ]


def simple_orbit(rule: int) -> frozenset:
    seen = {rule}
    stack = [rule]
    while stack:
        u = stack.pop()
        for v in _simple_generators(u):
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return frozenset(seen)


def simple_orbit_representative(rule: int) -> int:
    return min(simple_orbit(rule))


# ---------------------------------------------------------------------------
# Bounded party-local basis-permutation isomorphism audit
# ---------------------------------------------------------------------------

def _support_from_spec(spec: Sequence[Tuple[int, ...]]) -> frozenset:
    return frozenset(tuple(t) for t in spec)


def _joint_wl(sa: frozenset, sb: frozenset, parties: int) -> dict:
    sides = [sa, sb]
    incs: List[dict] = [defaultdict(list), defaultdict(list)]
    for si, s in enumerate(sides):
        for t in s:
            for i in range(parties):
                incs[si][(si, i, t[i])].append(t)
    color: Dict[Tuple[int, int, int], object] = {}
    for si in (0, 1):
        for (_, i, v), es in incs[si].items():
            color[(si, i, v)] = (i, len(es))
    for _ in range(12):
        sigs: Dict[Tuple[int, int, int], tuple] = {}
        for si in (0, 1):
            for (_, i, v), es in incs[si].items():
                other_sigs = []
                for t in es:
                    other_sigs.append(
                        tuple(
                            sorted(
                                (j, color[(si, j, t[j])])
                                for j in range(parties)
                                if j != i
                            )
                        )
                    )
                sigs[(si, i, v)] = (color[(si, i, v)], tuple(sorted(other_sigs)))
        uniq = sorted(set(sigs.values()))
        idx = {x: k for k, x in enumerate(uniq)}
        new_color = {k: idx[v] for k, v in sigs.items()}
        if all(new_color[k] == color[k] for k in color):
            break
        color = new_color
    return color


def party_basis_equiv_bounded(
    rule_a: int,
    rule_b: int,
    w: int,
    h: int,
    *,
    node_limit: int = 20000,
    time_limit: float = 1.5,
) -> dict:
    """Node/time-bounded search for a party-local basis permutation.

    Party basis indices match ``ca_blocks.party_basis_support``:
    left = L | (LT << h), right = R | (RT << h), bottom = I, top = F.
    Returns equivalent=True with an explicit verified permutation witness,
    equivalent=False when the bounded search exhausts without one, or
    equivalent=None when a cap was hit.
    """
    dims = [1 << (2 * h), 1 << (2 * h), 1 << w, 1 << w]
    sa = _support_from_spec(cb.party_basis_support(rule_a, w, h))
    sb = _support_from_spec(cb.party_basis_support(rule_b, w, h))
    start = time.time()
    if len(sa) != len(sb):
        return {
            "equivalent": False,
            "witness": None,
            "nodes": 0,
            "reason": "different_support_size",
            "elapsed_seconds": round(time.time() - start, 4),
        }
    Va = [sorted({t[i] for t in sa}) for i in range(4)]
    Vb = [sorted({t[i] for t in sb}) for i in range(4)]
    if any(len(Va[i]) != len(Vb[i]) for i in range(4)):
        return {
            "equivalent": False,
            "witness": None,
            "nodes": 0,
            "reason": "different_party_projection_sizes",
            "elapsed_seconds": round(time.time() - start, 4),
        }
    color = _joint_wl(sa, sb, 4)
    # Necessary joint color-multiset condition per party.
    for i in range(4):
        ca = sorted(color[(0, i, v)] for v in Va[i])
        cbcol = sorted(color[(1, i, v)] for v in Vb[i])
        if ca != cbcol:
            return {
                "equivalent": False,
                "witness": None,
                "nodes": 0,
                "reason": "wl_color_multiset_mismatch",
                "elapsed_seconds": round(time.time() - start, 4),
            }
    order = sorted(range(4), key=lambda i: (len(Va[i]), i))
    maps: Dict[int, Dict[int, int]] = {}
    inv_maps: Dict[int, Dict[int, int]] = {}
    nodes = 0
    aborted = {"flag": None}

    def check_prefix(ps: Sequence[int]) -> bool:
        img = {tuple(maps[i][t[i]] for i in ps) for t in sa}
        tgt = {tuple(t[i] for i in ps) for t in sb}
        return img == tgt

    def rec(k: int) -> bool:
        nonlocal nodes
        if time.time() - start > time_limit:
            aborted["flag"] = "time_limit"
            return False
        if k == 4:
            img = frozenset(tuple(maps[i][t[i]] for i in range(4)) for t in sa)
            if img != sb:
                return False
            return True
        party = order[k]
        mapped_others = order[:k]
        # Link signatures relative to already-mapped parties, canonicalized to
        # A-side values on both sides.
        la: Dict[int, tuple] = {}
        for v in Va[party]:
            ls = []
            for t in sa:
                if t[party] == v:
                    ls.append(tuple(maps[j][t[j]] for j in mapped_others))
            la[v] = tuple(sorted(ls))
        lb: Dict[int, tuple] = {}
        for v in Vb[party]:
            ls = []
            for t in sb:
                if t[party] == v:
                    ls.append(tuple(inv_maps[j][t[j]] for j in mapped_others))
            lb[v] = tuple(sorted(ls))
        groups_a: Dict[tuple, List[int]] = defaultdict(list)
        groups_b: Dict[tuple, List[int]] = defaultdict(list)
        for v in Va[party]:
            groups_a[(color[(0, party, v)], la[v])].append(v)
        for v in Vb[party]:
            groups_b[(color[(1, party, v)], lb[v])].append(v)
        if set(groups_a) != set(groups_b):
            return False
        keys = sorted(groups_a)
        if any(len(groups_a[key]) != len(groups_b[key]) for key in keys):
            return False

        maps[party] = {}
        inv_maps[party] = {}

        def assign_groups(gi: int) -> bool:
            nonlocal nodes
            if time.time() - start > time_limit:
                aborted["flag"] = "time_limit"
                return False
            if gi == len(keys):
                if not check_prefix(order[: k + 1]):
                    return False
                return rec(k + 1)
            key = keys[gi]
            A = groups_a[key]
            B = groups_b[key]
            for perm in permutations(B):
                nodes += 1
                if nodes > node_limit:
                    aborted["flag"] = "node_limit"
                    return False
                for a, bval in zip(A, perm):
                    maps[party][a] = bval
                    inv_maps[party][bval] = a
                if assign_groups(gi + 1):
                    return True
                for a, bval in zip(A, perm):
                    maps[party].pop(a, None)
                    inv_maps[party].pop(bval, None)
            return False

        if assign_groups(0):
            return True
        maps.pop(party, None)
        inv_maps.pop(party, None)
        return False

    ok = rec(0)
    elapsed = round(time.time() - start, 4)
    if ok:
        # Extend to full party basis permutations on unused values.
        full_perms: Dict[str, List[int]] = {}
        for i in range(4):
            perm = [-1] * dims[i]
            for a, bval in maps[i].items():
                perm[a] = bval
            unused_a = [a for a in range(dims[i]) if perm[a] == -1]
            used_b = set(maps[i].values())
            unused_b = [bval for bval in range(dims[i]) if bval not in used_b]
            for a, bval in zip(unused_a, unused_b):
                perm[a] = bval
            full_perms[str(i)] = perm
        # Verify full witness directly on the support.
        witness_support = frozenset(
            (
                full_perms["0"][t[0]],
                full_perms["1"][t[1]],
                full_perms["2"][t[2]],
                full_perms["3"][t[3]],
            )
            for t in sa
        )
        assert witness_support == sb
        return {
            "equivalent": True,
            "witness": {
                "appearing_maps": {
                    str(i): [[a, bval] for a, bval in sorted(maps[i].items())]
                    for i in range(4)
                },
                "full_perms": full_perms,
            },
            "nodes": nodes,
            "reason": "explicit_party_local_basis_permutation",
            "elapsed_seconds": elapsed,
        }
    if aborted["flag"] is not None:
        return {
            "equivalent": None,
            "witness": None,
            "nodes": nodes,
            "reason": aborted["flag"],
            "elapsed_seconds": elapsed,
        }
    return {
        "equivalent": False,
        "witness": None,
        "nodes": nodes,
        "reason": "exhausted_no_party_local_basis_permutation",
        "elapsed_seconds": elapsed,
    }

# ---------------------------------------------------------------------------
# Collision grouping helper
# ---------------------------------------------------------------------------

def collision_groups_from_digests(digests: Dict[int, str], rules: Sequence[int] = None):
    if rules is None:
        rules = sorted(digests)
    by_sig: Dict[str, List[int]] = defaultdict(list)
    for r in rules:
        by_sig[digests[r]].append(r)
    groups = [tuple(sorted(v)) for v in by_sig.values() if len(v) > 1]
    groups.sort(key=lambda g: (len(g), g[0]))
    pairs = sum(len(g) * (len(g) - 1) // 2 for g in groups)
    return {
        "rules": sorted(rules),
        "n_rules": len(list(rules)),
        "n_distinct_signatures": len(by_sig),
        "n_collision_groups": len(groups),
        "n_collision_pairs": pairs,
        "groups": [list(g) for g in groups],
        "group_size_histogram": dict(sorted(Counter(len(g) for g in groups).items())),
        "largest_group_size": max((len(g) for g in groups), default=0),
    }

