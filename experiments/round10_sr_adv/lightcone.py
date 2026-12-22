"""Area 1: fresh exact light-cone / no-signaling replication (Q(i), d=2).

Site ordering is the *opposite* of the wave-1 ``qca-nosignal`` lane: here site
0 is the most significant bit of the computational-basis index, and within a
gate tuple the first site is the most significant local bit.  This makes every
support and commutator certificate an independent encoding check.
"""
from __future__ import annotations

from itertools import product

from .exact import GQ, exact_rank, mat_dag, mat_eq, mat_mul


def gq_frac_str(x: GQ) -> str:
    if x.im == 0:
        return str(x.re)
    return f"{x.re}+{x.im}i"

I2 = [[GQ(1), GQ(0)], [GQ(0), GQ(1)]]
X2 = [[GQ(0), GQ(1)], [GQ(1), GQ(0)]]
Y2 = [[GQ(0), GQ(0, -1)], [GQ(0, 1), GQ(0)]]
Z2 = [[GQ(1), GQ(0)], [GQ(0), GQ(-1)]]
S2 = [[GQ(1), GQ(0)], [GQ(0), GQ(0, 1)]]
RHAD = [[GQ(3, 0) / 5, GQ(4, 0) / 5], [GQ(4, 0) / 5, GQ(-3, 0) / 5]]
BSPLIT = [[GQ(3, 0) / 5, GQ(0, 4) / 5], [GQ(0, 4) / 5, GQ(3, 0) / 5]]


def _kron_local(A, B):
    return [
        [A[i // 2][j // 2] * B[i % 2][j % 2] for j in range(4)] for i in range(4)
    ]


SWAP4 = [
    [GQ(1) if (i, j) in {(0, 0), (1, 2), (2, 1), (3, 3)} else GQ(0) for j in range(4)]
    for i in range(4)
]
# CNOT on local tuple (control, target), local index = 2*control + target
CNOT4 = [[GQ(0) for _ in range(4)] for _ in range(4)]
for c, t in product((0, 1), repeat=2):
    ci = 2 * c + t
    co = 2 * c + (t ^ c)
    CNOT4[co][ci] = GQ(1)
CZ4 = [[GQ(0) for _ in range(4)] for _ in range(4)]
for i in range(4):
    CZ4[i][i] = GQ(-1) if i == 3 else GQ(1)

NAMED_1Q = {
    "I": I2,
    "X": X2,
    "Y": Y2,
    "Z": Z2,
    "S": S2,
    "RHAD": RHAD,
    "BSPLIT": BSPLIT,
}
NAMED_2Q = {"SWAP": SWAP4, "CNOT": CNOT4, "CZ": CZ4}

PAULI_1Q = {"I": I2, "X": X2, "Y": Y2, "Z": Z2}


def check_gates_unitary():
    checks = 0
    failures = []
    for name, mat in list(NAMED_1Q.items()) + list(NAMED_2Q.items()):
        checks += 1
        if not mat_eq(mat_mul(mat_dag(mat), mat), [[GQ(1) if i == j else GQ(0) for j in range(len(mat))] for i in range(len(mat))]):
            failures.append(name)
    return {"checks": checks, "failures": failures}


def _local_pauli_matrix(bits):
    mat = PAULI_1Q[bits[0]]
    for b in bits[1:]:
        mat = _kron_local(mat, PAULI_1Q[b])
    return mat


def _trace(mat):
    s = GQ(0)
    for i in range(len(mat)):
        s = s + mat[i][i]
    return s


def _gate_conj_table(gate_mat, k):
    """Return {local_pauli_tuple: {new_tuple: coeff}} for U P U^dag."""
    n = 1 << k
    basis_bits = list(product("IXYZ", repeat=k))
    pmat = {bits: _local_pauli_matrix(bits) for bits in basis_bits}
    udag = mat_dag(gate_mat)
    table = {}
    for bits in basis_bits:
        conj = mat_mul(mat_mul(gate_mat, pmat[bits]), udag)
        expansion = {}
        for obits in basis_bits:
            ov = mat_mul(mat_dag(pmat[obits]), conj)
            coeff = _trace(ov) / GQ(1 << k)
            if not coeff.is_zero():
                expansion[obits] = coeff
        table[bits] = expansion
    return table


_TABLE_CACHE = {}


def _table_for(name):
    if name in _TABLE_CACHE:
        return _TABLE_CACHE[name]
    if name in NAMED_1Q:
        table = _gate_conj_table(NAMED_1Q[name], 1)
    else:
        table = _gate_conj_table(NAMED_2Q[name], 2)
    _TABLE_CACHE[name] = table
    return table


def _pauli_char_mul(a, b):
    """Return (phase, char) with sigma_a sigma_b = phase * sigma_char."""
    if a == "I":
        return GQ(1), b
    if b == "I":
        return GQ(1), a
    if a == b:
        return GQ(1), "I"
    plus = {("X", "Y"): "Z", ("Y", "Z"): "X", ("Z", "X"): "Y"}
    minus = {("Y", "X"): "Z", ("Z", "Y"): "X", ("X", "Z"): "Y"}
    if (a, b) in plus:
        return GQ(0, 1), plus[(a, b)]
    return GQ(0, -1), minus[(a, b)]


def _pad_op(op, N):
    out = {}
    for bits, coeff in op.items():
        out[bits] = coeff
    return out


def pauli_op_mul(A, B, N):
    out = {}
    for sa, ca in A.items():
        for sb, cb in B.items():
            phase = GQ(1)
            chars = []
            for x, y in zip(sa, sb):
                p, ch = _pauli_char_mul(x, y)
                phase = phase * p
                chars.append(ch)
            key = tuple(chars)
            val = ca * cb * phase
            if key in out:
                s = out[key] + val
                if s.is_zero():
                    del out[key]
                else:
                    out[key] = s
            elif not val.is_zero():
                out[key] = val
    return out


def pauli_op_sub(A, B):
    out = dict(A)
    for k, v in B.items():
        if k in out:
            s = out[k] - v
            if s.is_zero():
                del out[k]
            else:
                out[k] = s
        elif not v.is_zero():
            out[k] = -v
    return out


def commutator(A, B, N):
    return pauli_op_sub(pauli_op_mul(A, B, N), pauli_op_mul(B, A, N))


def pauli_string_op(bits, coeff=None):
    return {tuple(bits): GQ(1) if coeff is None else coeff}


def apply_gate_to_op(op, gate_name, sites, N):
    """Conjugate an N-site Pauli dictionary operator by a local gate."""
    k = len(sites)
    table = _table_for(gate_name)
    out = {}
    for bits, coeff in op.items():
        local = tuple(bits[s] for s in sites)
        for new_local, factor in table[local].items():
            new_bits = list(bits)
            for s, ch in zip(sites, new_local):
                new_bits[s] = ch
            key = tuple(new_bits)
            val = coeff * factor
            if key in out:
                s = out[key] + val
                if s.is_zero():
                    del out[key]
                else:
                    out[key] = s
            elif not val.is_zero():
                out[key] = val
    return out


def op_support(op):
    sites = set()
    for bits, coeff in op.items():
        if coeff.is_zero():
            continue
        for i, ch in enumerate(bits):
            if ch != "I":
                sites.add(i)
    return sorted(sites)


class Circuit:
    def __init__(self, name, lattice, N, layers, declared_radius):
        self.name = name
        self.lattice = lattice
        self.N = N
        self.layers = layers
        self.declared_radius = declared_radius

    @property
    def depth(self):
        return len(self.layers)

    @property
    def radius(self):
        r = 0
        for layer in self.layers:
            for gate_name, sites in layer:
                if len(sites) > 1:
                    for i in range(len(sites)):
                        for j in range(i + 1, len(sites)):
                            r = max(r, lattice_distance(self.lattice, self.N, sites[i], sites[j]))
        return r


def lattice_distance(lattice, N, x, y):
    if lattice == "open":
        return abs(x - y)
    d = abs(x - y) % N
    return min(d, N - d)


def cone_sites(lattice, N, region, r, t):
    return {
        y
        for y in range(N)
        if any(lattice_distance(lattice, N, a, y) <= r * t for a in region)
    }


def evolve_op(op, circuit, direction="forward"):
    layers = circuit.layers if direction == "forward" else list(reversed(circuit.layers))
    cur = _pad_op(op, circuit.N)
    for layer in layers:
        for gate_name, sites in layer:
            cur = apply_gate_to_op(cur, gate_name, sites, circuit.N)
    return cur


def declared_circuits():
    return [
        Circuit("ring3_d1", "ring", 3, [[("SWAP", (0, 1)), ("RHAD", (2,))]], 1),
        Circuit(
            "ring4_d2_swap",
            "ring",
            4,
            [[("SWAP", (0, 1)), ("SWAP", (2, 3))], [("SWAP", (1, 2))]],
            1,
        ),
        Circuit(
            "ring4_d2_mixed",
            "ring",
            4,
            [[("SWAP", (0, 1)), ("SWAP", (2, 3))], [("CNOT", (1, 2)), ("S", (0,)), ("Z", (3,))]],
            1,
        ),
        Circuit(
            "ring5_d2",
            "ring",
            5,
            [[("SWAP", (0, 1)), ("BSPLIT", (2,)), ("SWAP", (3, 4))], [("CNOT", (1, 2)), ("RHAD", (4,))]],
            1,
        ),
        Circuit(
            "open4_d2_swap",
            "open",
            4,
            [[("SWAP", (0, 1)), ("SWAP", (2, 3))], [("SWAP", (1, 2))]],
            1,
        ),
        Circuit(
            "open4_d2_mixed",
            "open",
            4,
            [[("SWAP", (0, 1)), ("SWAP", (2, 3))], [("CNOT", (1, 2)), ("RHAD", (0,))]],
            1,
        ),
        Circuit(
            "open5_d2_swap",
            "open",
            5,
            [[("SWAP", (0, 1)), ("SWAP", (3, 4)), ("X", (2,))], [("SWAP", (1, 2)), ("RHAD", (4,))]],
            1,
        ),
        Circuit(
            "open5_d1_r2",
            "open",
            5,
            [[("SWAP", (0, 2)), ("X", (1,)), ("Z", (3,))]],
            2,
        ),
    ]


def lightcone_support_scan():
    circuits = declared_circuits()
    checks = 0
    failures = []
    tightness = []
    for circ in circuits:
        r = circ.radius
        D = circ.depth
        # initial operators: single-site Paulis at up to 3 sites, plus adjacent region
        inits = []
        for s in range(min(3, circ.N)):
            for p in ("X", "Z", "Y"):
                bits = ["I"] * circ.N
                bits[s] = p
                inits.append((tuple(bits), (s,), p))
        # region operator on first two sites of the first layer if 2-site gate exists
        if any(len(g[1]) == 2 for layer in circ.layers for g in layer):
            bits = ["I"] * circ.N
            g0 = next(g for layer in circ.layers for g in layer if len(g[1]) == 2)
            a, b = g0[1]
            bits[a] = "X"
            bits[b] = "Z"
            inits.append((tuple(bits), (a, b), "XZ"))
        for init_bits, region, label in inits:
            for direction in ("forward", "pullback"):
                layers = circ.layers if direction == "forward" else list(reversed(circ.layers))
                cur = pauli_string_op(init_bits)
                for t in range(1, D + 1):
                    for gate_name, sites in layers[t - 1]:
                        cur = apply_gate_to_op(cur, gate_name, sites, circ.N)
                    supp = set(op_support(cur))
                    cone = cone_sites(circ.lattice, circ.N, region, r, t)
                    checks += 1
                    if not supp.issubset(cone):
                        failures.append(
                            {
                                "circuit": circ.name,
                                "direction": direction,
                                "label": label,
                                "region": list(region),
                                "t": t,
                                "support": sorted(supp),
                                "cone": sorted(cone),
                            }
                        )
                    if t == D:
                        maxdist = max(
                            (lattice_distance(circ.lattice, circ.N, a, b) for a in region for b in supp),
                            default=0,
                        )
                        if maxdist == r * D:
                            tightness.append(
                                {
                                    "circuit": circ.name,
                                    "direction": direction,
                                    "label": label,
                                    "region": list(region),
                                    "support": sorted(supp),
                                    "cone_radius": r * D,
                                }
                            )
    return {
        "checks": checks,
        "failures": failures,
        "tightness_witnesses": tightness[:12],
        "n_circuits": len(circuits),
    }


def causal_order_configs():
    return [
        ("ring", 5, 1, 3),
        ("ring", 7, 1, 3),
        ("ring", 5, 2, 2),
        ("open", 5, 1, 3),
        ("open", 6, 2, 2),
    ]


def causal_order_scan():
    checks = 0
    failures = []
    rows = []
    for lattice, N, r, T in causal_order_configs():
        points = [(x, t) for t in range(T + 1) for x in range(N)]

        def rel(p, q):
            x, t = p
            y, tp = q
            if t > tp:
                return False
            return lattice_distance(lattice, N, x, y) <= r * (tp - t)

        def cone_inter(p, q):
            x, t = p
            y, tp = q
            for z in range(N):
                for tt in range(0, max(T, tp) + 1):
                    if tt >= t and lattice_distance(lattice, N, x, z) <= r * (tt - t):
                        if tt <= tp and lattice_distance(lattice, N, y, z) <= r * (tp - tt):
                            return True
            return False

        pcount = len(points)
        cone_mismatch = 0
        path_mismatch = 0
        for p in points:
            for q in points:
                a = rel(p, q)
                b = cone_inter(p, q)
                if a != b:
                    cone_mismatch += 1
                checks += 1
                # causal path length tp - t with steps <= r
                t0 = p[1]
                t1 = q[1]
                if t1 < t0:
                    path_ok = False
                else:
                    reach = {p[0]}
                    for _ in range(t1 - t0):
                        nxt = set()
                        for x in reach:
                            for y in range(N):
                                if lattice_distance(lattice, N, x, y) <= r:
                                    nxt.add(y)
                        reach = nxt
                    path_ok = q[0] in reach
                if a != path_ok:
                    path_mismatch += 1
                checks += 1
        # partial-order axioms
        reflex_ok = all(rel(p, p) for p in points)
        antisym_ok = all(
            not (rel(p, q) and rel(q, p)) or p == q for p in points for q in points
        )
        same_time_ok = all(
            not rel((x, t), (y, t)) for x in range(N) for y in range(N) if x != y for t in range(T + 1)
        )
        trans_checks = 0
        trans_ok = True
        for p in points:
            for q in points:
                if not rel(p, q):
                    continue
                for q2 in points:
                    if rel(q, q2):
                        trans_checks += 1
                        if not rel(p, q2):
                            trans_ok = False
        for ok in (reflex_ok, antisym_ok, same_time_ok, trans_ok):
            checks += 1
            if not ok:
                failures.append(f"axiom failure in {lattice}{N} r={r} T={T}")
        if cone_mismatch or path_mismatch:
            failures.append(
                f"cone/path mismatches in {lattice}{N} r={r} T={T}: {cone_mismatch},{path_mismatch}"
            )
        rows.append(
            {
                "lattice": lattice,
                "N": N,
                "r": r,
                "T": T,
                "points": pcount,
                "cone_distance_mismatches": cone_mismatch,
                "path_distance_mismatches": path_mismatch,
                "transitive_composable_pairs": trans_checks,
                "axioms_ok": all((reflex_ok, antisym_ok, same_time_ok, trans_ok)),
            }
        )
    return {"checks": checks, "failures": failures, "rows": rows}


def _embed_single_site(mat, site, N):
    size = 1 << N
    out = [[GQ(0) for _ in range(size)] for _ in range(size)]
    mask = 1 << (N - 1 - site)
    for col in range(size):
        bit = 0 if (col & mask) == 0 else 1
        base = col & ~mask
        for outbit in (0, 1):
            row = base | (mask if outbit else 0)
            for inbit in (0, 1):
                if inbit == bit:
                    out[row][col] = mat[outbit][inbit]
    return out


def apply_local_state(mat, site, psi, N):
    size = 1 << N
    mask = 1 << (N - 1 - site)
    out = [GQ(0)] * size
    for col in range(size):
        if psi[col].is_zero():
            continue
        bit = 0 if (col & mask) == 0 else 1
        base = col & ~mask
        for outbit in (0, 1):
            val = mat[outbit][bit]
            if not val.is_zero():
                row = base | (mask if outbit else 0)
                out[row] = out[row] + psi[col] * val
    return out


def _partial_trace(rho, keep, N):
    """Partial trace over all sites not in keep; returns matrix indexed by keep bits."""
    keep = list(keep)
    m = len(keep)
    d = 1 << m
    out = [[GQ(0) for _ in range(d)] for _ in range(d)]
    other = [i for i in range(N) if i not in keep]
    for a in range(d):
        row_bits = [(a >> (m - 1 - j)) & 1 for j in range(m)]
        for b in range(d):
            col_bits = [(b >> (m - 1 - j)) & 1 for j in range(m)]
            acc = GQ(0)
            for o in range(1 << len(other)):
                obits = [(o >> (len(other) - 1 - j)) & 1 for j in range(len(other))]
                bits_i = [0] * N
                bits_j = [0] * N
                for j, s in enumerate(keep):
                    bits_i[s] = row_bits[j]
                    bits_j[s] = col_bits[j]
                for j, s in enumerate(other):
                    bits_i[s] = obits[j]
                    bits_j[s] = obits[j]
                idx_i = 0
                idx_j = 0
                for s in range(N):
                    idx_i = (idx_i << 1) | bits_i[s]
                    idx_j = (idx_j << 1) | bits_j[s]
                acc = acc + rho[idx_i][idx_j]
            out[a][b] = acc
    return out


def _povm_probs(rho, site, N, effects):
    res = {}
    for name, eff in effects.items():
        full = _embed_single_site(eff, site, N)
        s = GQ(0)
        for i in range(1 << N):
            for j in range(1 << N):
                s = s + full[i][j] * rho[j][i]
        res[name] = s
    return res


def _trace_rho(rho):
    s = GQ(0)
    for i in range(len(rho)):
        s = s + rho[i][i]
    return s


def _hermitian(rho):
    return all(rho[i][j] == rho[j][i].conj() for i in range(len(rho)) for j in range(len(rho)))


def _pure_density(psi):
    return [[psi[i] * psi[j].conj() for j in range(len(psi))] for i in range(len(psi))]


def _kraus_channel(rho, site, kraus, N):
    size = 2 ** N
    out = [[GQ(0) for _ in range(size)] for _ in range(size)]
    for K in kraus:
        emb = _embed_single_site(K, site, N)
        emb_dag = mat_dag(emb)
        term = mat_mul(mat_mul(emb, rho), emb_dag)
        for i in range(size):
            for j in range(size):
                out[i][j] = out[i][j] + term[i][j]
    return out


def _named_channels():
    return {
        "identity": [I2],
        "X": [X2],
        "Z": [Z2],
        "S": [S2],
        "RHAD": [RHAD],
        "mixture_I_X": [[[GQ(3) / 5, GQ(0)], [GQ(0), GQ(3) / 5]], [[GQ(0), GQ(4) / 5], [GQ(4) / 5, GQ(0)]]],
        "ampdamp_16_25": [
            [[GQ(1), GQ(0)], [GQ(0), GQ(3) / 5]],
            [[GQ(0), GQ(4) / 5], [GQ(0), GQ(0)]],
        ],
        "reset_to_0": [
            [[GQ(1), GQ(0)], [GQ(0), GQ(0)]],
            [[GQ(0), GQ(1)], [GQ(0), GQ(0)]],
        ],
    }


def no_signaling_scan():
    checks = 0
    failures = []
    channels = _named_channels()
    # exact CPTP check
    cptp = {}
    for name, ks in channels.items():
        acc = [[GQ(0), GQ(0)], [GQ(0), GQ(0)]]
        for K in ks:
            prod = mat_mul(mat_dag(K), K)
            for i in range(2):
                for j in range(2):
                    acc[i][j] = acc[i][j] + prod[i][j]
        checks += 1
        ok = mat_eq(acc, I2)
        cptp[name] = ok
        if not ok:
            failures.append(f"not CPTP: {name}")

    # N=2 entangled GQ state (3|00> + 4i|11>)/5 ; N=3 GHZ-type
    states = {
        "bell_exact_2": (2, [GQ(3, 0) / 5, GQ(0), GQ(0), GQ(0, 4) / 5]),
        "plus_exact_2": (2, [GQ(3, 0) / 5, GQ(0), GQ(0), GQ(4, 0) / 5]),
        "ghz_exact_3": (3, [GQ(3, 0) / 5, GQ(0), GQ(0), GQ(0), GQ(0), GQ(0), GQ(0), GQ(0, 4) / 5]),
        "superp_exact_3": (3, [GQ(3, 0) / 5, GQ(0), GQ(0), GQ(0, 4) / 5, GQ(0), GQ(0), GQ(0), GQ(0)]),
    }
    effects = {
        "Z0": [[GQ(1), GQ(0)], [GQ(0), GQ(0)]],
        "Z1": [[GQ(0), GQ(0)], [GQ(0), GQ(1)]],
        "Xplus": [[GQ(1, 0) / 2, GQ(1, 0) / 2], [GQ(1, 0) / 2, GQ(1, 0) / 2]],
        "Xminus": [[GQ(1, 0) / 2, GQ(-1, 0) / 2], [GQ(-1, 0) / 2, GQ(1, 0) / 2]],
    }
    rows = []
    B = 1
    A = 0
    for sname, (N, psi) in states.items():
        rho = _pure_density(psi)
        norm = _trace_rho(rho)
        checks += 1
        if norm != GQ(1):
            failures.append(f"state not normalized: {sname}")
        rho_A_before = _partial_trace(rho, [A], N)
        rho_B_before = _partial_trace(rho, [B], N)
        probs_before = _povm_probs(rho, A, N, effects)
        changed_rhoB = False
        for cname, ks in channels.items():
            rho2 = _kraus_channel(rho, B, ks, N)
            checks += 1
            if not _hermitian(rho2) or _trace_rho(rho2) != GQ(1):
                failures.append(f"channel broke state: {sname}/{cname}")
            rho_A_after = _partial_trace(rho2, [A], N)
            checks += 1
            if not mat_eq(rho_A_before, rho_A_after):
                failures.append(f"rho_A changed: {sname}/{cname}")
            probs_after = _povm_probs(rho2, A, N, effects)
            for eff in effects:
                checks += 1
                if probs_before[eff] != probs_after[eff]:
                    failures.append(f"POVM changed: {sname}/{cname}/{eff}")
            rho_B_after = _partial_trace(rho2, [B], N)
            if not mat_eq(rho_B_before, rho_B_after):
                changed_rhoB = True
            checks += 1
            if not changed_rhoB and cname == "X":
                failures.append(f"witness failed: rho_B did not change: {sname}")
        rows.append({"state": sname, "changed_rho_B": changed_rhoB})
    return {
        "checks": checks,
        "failures": failures,
        "cptp": cptp,
        "rows": rows,
    }


def spacelike_commutator_scan():
    checks = 0
    failures = []
    samples = []
    nonzero_timelike = False
    for circ in declared_circuits():
        r = circ.radius
        D = circ.depth
        # take site0 Pauli X, test commutation with site y at final time
        bits = ["I"] * circ.N
        bits[0] = "X"
        phi = evolve_op(pauli_string_op(bits), circ, "forward")
        for y in range(1, circ.N):
            if lattice_distance(circ.lattice, circ.N, 0, y) > r * D:
                Oy_bits = ["I"] * circ.N
                Oy_bits[y] = "X"
                comm = commutator(phi, pauli_string_op(Oy_bits), circ.N)
                checks += 1
                if comm:
                    failures.append(
                        {"circuit": circ.name, "site": y, "comm_terms": len(comm)}
                    )
        # timelike witness where support overlaps
        supp = op_support(phi)
        for y in supp[:2]:
            if y == 0:
                continue
            Oy_bits = ["I"] * circ.N
            Oy_bits[y] = "Z"
            comm = commutator(phi, pauli_string_op(Oy_bits), circ.N)
            if comm:
                nonzero_timelike = True
            samples.append({"circuit": circ.name, "site": y, "commutator_nonzero": bool(comm)})
    checks += 1
    if not nonzero_timelike:
        failures.append("no timelike nonzero commutator witness found")
    return {
        "checks": checks,
        "failures": failures,
        "samples": samples[:8],
        "timelike_commutator_nonzero": nonzero_timelike,
    }


def _apply_circuit_to_state(psi, circuit):
    cur = list(psi)
    for layer in circuit.layers:
        for gate_name, sites in layer:
            if len(sites) == 1:
                mat = NAMED_1Q[gate_name]
                cur = apply_local_state(mat, sites[0], cur, circuit.N)
            else:
                # build 2-local matrix in global bit ordering using explicit basis mapping
                k = len(sites)
                mat = NAMED_2Q[gate_name]
                out = [GQ(0)] * len(cur)
                for col in range(len(cur)):
                    if cur[col].is_zero():
                        continue
                    local_in = 0
                    for j, s in enumerate(sites):
                        bit = (col >> (circuit.N - 1 - s)) & 1
                        local_in = (local_in << 1) | bit
                    for local_out in range(1 << k):
                        amp = mat[local_out][local_in]
                        if amp.is_zero():
                            continue
                        row = col
                        for j, s in enumerate(sites):
                            bit = (local_out >> (k - 1 - j)) & 1
                            mask = 1 << (circuit.N - 1 - s)
                            if bit:
                                row |= mask
                            else:
                                row &= ~mask
                        out[row] = out[row] + cur[col] * amp
                cur = out
    return cur


def _prob_bit1(psi, site, N):
    mask = 1 << (N - 1 - site)
    s = GQ(0)
    for idx, amp in enumerate(psi):
        if idx & mask:
            s = s + amp * amp.conj()
    return s


def superluminal_and_dynamical():
    checks = 0
    failures = []
    # 1) exact nonlocal CNOT(3 -> 0) signaling witness on ring Z_5 state
    # state (3|all0> + 4i|bit3=1>)/5 with site 0 MSB -> site3 weight 2^(5-1-3)=2
    N = 5
    psi0 = [GQ(0)] * (1 << N)
    psi0[0] = GQ(3, 0) / 5
    psi0[1 << (N - 1 - 3)] = GQ(0, 4) / 5
    circuit_cnot = Circuit("ring5_cnot_nonlocal", "ring", N, [[("CNOT", (3, 0))]], 1)
    psi_nox = _apply_circuit_to_state(psi0, circuit_cnot)
    p_nl_without = _prob_bit1(psi_nox, 0, N)
    psi_x3 = apply_local_state(X2, 3, psi0, N)
    psi_x = _apply_circuit_to_state(psi_x3, circuit_cnot)
    p_nl_with = _prob_bit1(psi_x, 0, N)
    checks += 3
    if p_nl_without != GQ(16, 0) / 25:
        failures.append(f"p_without={p_nl_without}")
    if p_nl_with != GQ(9, 0) / 25:
        failures.append(f"p_with={p_nl_with}")
    if p_nl_with - p_nl_without != GQ(-7, 0) / 25:
        failures.append("delta mismatch")
    # support violation of nonlocal CNOT: X on the control site 3 spreads to site 0
    bits = ["I"] * N
    bits[3] = "X"
    supp_cnot = op_support(apply_gate_to_op(pauli_string_op(bits), "CNOT", (3, 0), N))
    cone = sorted(cone_sites("ring", N, (3,), 1, 1))
    checks += 2
    if not (0 in supp_cnot and not set(supp_cnot).issubset(set(cone))):
        failures.append("nonlocal CNOT support did not violate cone")

    # 2) local nearest-neighbour layer: spacelike no-signaling for B={3} op at t=0,
    #    A={0} measured at t=1 (d_ring=2 > 1); timelike control at site 1 (d=1)
    local = Circuit(
        "ring5_d1_local",
        "ring",
        N,
        [[("SWAP", (0, 1)), ("SWAP", (3, 4))]],
        1,
    )
    psi_loc = [GQ(0)] * (1 << N)
    psi_loc[1 << (N - 1 - 1)] = GQ(3, 0) / 5
    psi_loc[1 << (N - 1 - 3)] = GQ(0, 4) / 5
    psi_nox = _apply_circuit_to_state(psi_loc, local)
    p_without = _prob_bit1(psi_nox, 0, N)
    psi_x3 = apply_local_state(X2, 3, psi_loc, N)
    psi_x = _apply_circuit_to_state(psi_x3, local)
    p_with = _prob_bit1(psi_x, 0, N)
    checks += 2
    if p_with != p_without:
        failures.append("local circuit signaled spacelike")
    if p_without != GQ(9, 0) / 25:
        failures.append(f"unexpected spacelike baseline probability {p_without}")
    psi_ctrl = apply_local_state(X2, 1, psi_loc, N)
    psi_c = _apply_circuit_to_state(psi_ctrl, local)
    p_ctrl = _prob_bit1(psi_c, 0, N)
    checks += 1
    if p_ctrl == p_without:
        failures.append("timelike control did not change probability")
    return {
        "checks": checks,
        "failures": failures,
        "nonlocal_cnot": {
            "probability_without_X3": gq_frac_str(p_nl_without),
            "probability_with_X3": gq_frac_str(p_nl_with),
            "probability_delta": gq_frac_str(p_nl_with - p_nl_without),
            "exact_support": supp_cnot,
            "cone_r1_t1": cone,
            "violates_light_cone": not set(supp_cnot).issubset(set(cone)),
        },
        "local_circuit": {
            "probability_without_X3": gq_frac_str(p_without),
            "probability_with_X3_site3": gq_frac_str(p_with),
            "local_signals": p_with != p_without,
            "timelike_site1_probability": gq_frac_str(p_ctrl),
            "timelike_changes": p_ctrl != p_without,
        },
    }


def run_area1():
    gates = check_gates_unitary()
    support = lightcone_support_scan()
    order = causal_order_scan()
    comm = spacelike_commutator_scan()
    ns = no_signaling_scan()
    sup = superluminal_and_dynamical()
    total_checks = (
        gates["checks"]
        + support["checks"]
        + order["checks"]
        + comm["checks"]
        + ns["checks"]
        + sup["checks"]
    )
    failures = (
        list(gates["failures"])
        + list(support["failures"])
        + list(order["failures"])
        + list(comm["failures"])
        + list(ns["failures"])
        + list(sup["failures"])
    )
    return {
        "gates": gates,
        "light_cone_support": support,
        "causal_order": order,
        "spacelike_commutators": comm,
        "no_signaling": ns,
        "superluminal_and_dynamical": sup,
        "checks": total_checks,
        "failures": failures,
        "all_ok": not failures,
    }
