"""Independent Round-18 audit lane `round18_q2_audit`.

Audits, reconciles and independently recomputes exact certificates for the
three committed proofs of Q(T_pauli)=2:

* experiments/round18_q2_proof  (slice compression + 2x2 orthogonality)
* experiments/round18_q2_adv    (rank-one collinearity + 72-case cosets)
* experiments/round18_geometry_compression (rank-3 compression no-go + GF(3))

Committed targets are read only as text/JSON/TSV (never imported or edited).
All central arithmetic is exact: Python integers, fractions.Fraction, Gaussian
rationals Q(i) as pairs of Fractions, and modular arithmetic over GF(p).
There is no floating point, randomness, wall clock or sibling import.
Bounded finite checks certify finite facts only; the symbolic arguments of the
target notes are audited in notes.md and their elementary reductions are
recomputed here where finite certificates exist.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Exact rational linear algebra
# ---------------------------------------------------------------------------

def frac_str(x):
    """Deterministic JSON-safe string for an exact rational."""
    if not isinstance(x, Fraction):
        x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def _as_q(A):
    return [[Fraction(x) for x in row] for row in A]


def mat_mul(A, B):
    n = len(A)
    m = len(B[0]) if B else 0
    k = len(B)
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_scale(c, A):
    return [[c * A[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_transpose(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def kron_q(A, B):
    na, ma = len(A), len(A[0])
    nb, mb = len(B), len(B[0])
    return [[A[i // nb][j // mb] * B[i % nb][j % mb]
             for j in range(ma * mb)] for i in range(na * nb)]


def rank_q(rows):
    if not rows:
        return 0
    M = [[Fraction(x) for x in r] for r in rows]
    m, n = len(M), len(M[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(r + 1, m):
            if M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def det_q(A):
    n = len(A)
    if n == 0:
        return Fraction(1)
    M = _as_q(A)
    d = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        pv = M[c][c]
        d *= pv
        M[c] = [x / pv for x in M[c]]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[c][j] for j in range(n)]
    return d


def inv_q(A):
    n = len(A)
    aug = [[Fraction(A[i][j]) for j in range(n)] +
           [Fraction(1 if i == j else 0) for j in range(n)]
           for i in range(n)]
    for c in range(n):
        piv = None
        for i in range(c, n):
            if aug[i][c] != 0:
                piv = i
                break
        if piv is None:
            raise ValueError("singular matrix")
        aug[c], aug[piv] = aug[piv], aug[c]
        pv = aug[c][c]
        aug[c] = [x / pv for x in aug[c]]
        for i in range(n):
            if i != c and aug[i][c] != 0:
                f = aug[i][c]
                aug[i] = [aug[i][j] - f * aug[c][j] for j in range(2 * n)]
    return [[aug[i][n + j] for j in range(n)] for i in range(n)]


def nullspace_q(rows, ncols):
    """Basis of {x : rows * x = 0} over Q."""
    M = _as_q(rows)
    m = len(M)
    pivots = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, m):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(ncols)]
        pivots.append(c)
        r += 1
        if r == m:
            break
    free = [c for c in range(ncols) if c not in pivots]
    basis = []
    for fc in free:
        v = [Fraction(0)] * ncols
        v[fc] = Fraction(1)
        for ri, pc in enumerate(pivots):
            v[pc] = -M[ri][fc]
        basis.append(v)
    return basis


def in_span_q(M, basis):
    """Exact membership of matrix M (given as nested list) in Q-span of basis."""
    vec = [Fraction(x) for row in M for x in row]
    rows = [[Fraction(x) for row in B for x in row] for B in basis]
    r0 = rank_q(rows)
    r1 = rank_q(rows + [vec])
    return r1 == r0


def matrix_space_rank(basis):
    return rank_q([[x for row in M for x in row] for M in basis])


# ---------------------------------------------------------------------------
# Exact Gaussian rationals Q(i)
# ---------------------------------------------------------------------------

class QI:
    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re = Fraction(re)
        self.im = Fraction(im)

    def __add__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return QI(self.re + other.re, self.im + other.im)

    __radd__ = __add__

    def __neg__(self):
        return QI(-self.re, -self.im)

    def __sub__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return QI(self.re - other.re, self.im - other.im)

    def __rsub__(self, other):
        return QI(other) - self

    def __mul__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return QI(self.re * other.re - self.im * other.im,
                  self.re * other.im + self.im * other.re)

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        den = other.re * other.re + other.im * other.im
        return QI((self.re * other.re + self.im * other.im) / den,
                  (self.im * other.re - self.re * other.im) / den)

    def __eq__(self, other):
        other = other if isinstance(other, QI) else QI(other)
        return self.re == other.re and self.im == other.im

    def is_zero(self):
        return self.re == 0 and self.im == 0

    def is_real(self):
        return self.im == 0


def qi_str(z):
    if not isinstance(z, QI):
        z = QI(z)
    if z.im == 0:
        return frac_str(z.re)
    if z.re == 0:
        if z.im == 1:
            return "i"
        if z.im == -1:
            return "-i"
        return frac_str(z.im) + "i"
    sign = "+" if z.im > 0 else ""
    return frac_str(z.re) + sign + frac_str(z.im) + "i"


def qi_m2(a, b, c, d):
    return ((QI(a), QI(b)), (QI(c), QI(d)))


def qi_mm(A, B):
    return (
        (A[0][0] * B[0][0] + A[0][1] * B[1][0],
         A[0][0] * B[0][1] + A[0][1] * B[1][1]),
        (A[1][0] * B[0][0] + A[1][1] * B[1][0],
         A[1][0] * B[0][1] + A[1][1] * B[1][1]),
    )


def qi_add(A, B):
    return ((A[0][0] + B[0][0], A[0][1] + B[0][1]),
            (A[1][0] + B[1][0], A[1][1] + B[1][1]))


def qi_sub(A, B):
    return ((A[0][0] - B[0][0], A[0][1] - B[0][1]),
            (A[1][0] - B[1][0], A[1][1] - B[1][1]))


def qi_scale(c, A):
    return ((c * A[0][0], c * A[0][1]), (c * A[1][0], c * A[1][1]))


def qi_tr(A):
    return A[0][0] + A[1][1]


def qi_det(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def qi_rank(rows):
    M = [[x if isinstance(x, QI) else QI(x) for x in r] for r in rows]
    m = len(M)
    n = len(M[0]) if m else 0
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if not M[i][c].is_zero():
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(r + 1, m):
            if not M[i][c].is_zero():
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


# ---------------------------------------------------------------------------
# Finite field GF(p) linear algebra
# ---------------------------------------------------------------------------

def gf_normalize_line(v, p):
    v = [x % p for x in v]
    for x in v:
        if x != 0:
            inv = pow(x, p - 2, p)
            return tuple((y * inv) % p for y in v)
    return None


def gf_rank(rows, p):
    if not rows:
        return 0
    M = [[x % p for x in r] for r in rows]
    m, n = len(M), len(M[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if M[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], p - 2, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(r + 1, m):
            if M[i][c] % p:
                f = M[i][c]
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def gf_mat_mul(A, B, p):
    return [[sum(A[i][t] * B[t][j] for t in range(len(B))) % p
             for j in range(len(B[0]))] for i in range(len(A))]


def gf_mat_transpose(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def gf_nullspace(rows, ncols, p):
    M = [[x % p for x in r] for r in rows]
    m = len(M)
    pivots = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, m):
            if M[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], p - 2, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(m):
            if i != r and M[i][c] % p:
                f = M[i][c]
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(ncols)]
        pivots.append(c)
        r += 1
        if r == m:
            break
    free = [c for c in range(ncols) if c not in pivots]
    basis = []
    for fc in free:
        v = [0] * ncols
        v[fc] = 1
        for ri, pc in enumerate(pivots):
            v[pc] = (-M[ri][fc]) % p
        basis.append(v)
    return basis


def gf_lines(n, p):
    out = []
    seen = set()
    for v in product(range(p), repeat=n):
        nv = gf_normalize_line(v, p)
        if nv is not None and nv not in seen:
            seen.add(nv)
            out.append(nv)
    return out


# ---------------------------------------------------------------------------
# Tensor conventions and exact helpers
# ---------------------------------------------------------------------------

def omega(a, b):
    """Pauli cocycle alpha(a,b)=(-1)^{a1*b2} with a1 high bit, b2 low bit."""
    return -1 if ((((a >> 1) & 1) * (b & 1)) % 2) else 1


def omega_alt(a, b):
    q = ((a >> 1) & 1) * (b & 1) + (a & 1) * ((b >> 1) & 1)
    return -1 if (q % 2) else 1


def t_pauli_dense():
    T = []
    for a, b, c, d in product(range(4), repeat=4):
        T.append(omega(a, b) if (c == (a ^ b) and d == (a ^ b)) else 0)
    return T


def t_trivial_dense():
    T = []
    for a, b, c, d in product(range(4), repeat=4):
        T.append(1 if (c == (a ^ b) and d == (a ^ b)) else 0)
    return T


def unit_tensor_dense(r, k):
    T = []
    for tup in product(range(r), repeat=k):
        T.append(1 if len(set(tup)) == 1 else 0)
    return T


def support_terms(T, dims):
    terms = []
    for idx, tup in enumerate(product(*[range(d) for d in dims])):
        if T[idx] != 0:
            terms.append((tup, T[idx]))
    return terms


def flattening_rank_q(T, dims, mask):
    legs = list(range(len(dims)))
    row_legs = [i for i in legs if (mask >> i) & 1]
    col_legs = [i for i in legs if not ((mask >> i) & 1)]
    rd = 1
    for i in row_legs:
        rd *= dims[i]
    cd = 1
    for i in col_legs:
        cd *= dims[i]
    M = [[0] * cd for _ in range(rd)]
    for idx, tup in enumerate(product(*[range(d) for d in dims])):
        val = T[idx]
        if val == 0:
            continue
        ri = 0
        for i in row_legs:
            ri = ri * dims[i] + tup[i]
        ci = 0
        for i in col_legs:
            ci = ci * dims[i] + tup[i]
        M[ri][ci] += val
    return rank_q(M)


# ---------------------------------------------------------------------------
# Explicit matrices used by the target conventions
# ---------------------------------------------------------------------------

I2 = [[1, 0], [0, 1]]
X2 = [[0, 1], [1, 0]]
Z2 = [[1, 0], [0, -1]]
ZX2 = [[0, 1], [-1, 0]]
XZ2 = [[0, -1], [1, 0]]


def q2_proof_phi_matrices():
    return [I2, Z2, X2, ZX2]


def q2_proof_S_matrices():
    S = []
    for c in range(4):
        M = [[0] * 4 for _ in range(4)]
        for a in range(4):
            b = a ^ c
            M[a][b] = omega(a, b)
        S.append(M)
    return S


def geometry_M_matrices():
    M = []
    for a in range(4):
        Mx = [[0] * 4 for _ in range(4)]
        for b in range(4):
            Mx[b][a ^ b] = omega(a, b)
        M.append(Mx)
    return M


def q2_adv_W_basis():
    return [kron_q(I2, I2), kron_q(I2, X2), kron_q(X2, Z2), kron_q(X2, XZ2)]


def q2_adv_T_basis():
    return [kron_q(I2, I2), kron_q(X2, I2), kron_q(Z2, I2), kron_q(XZ2, I2)]


def geometry_W_std_basis():
    out = []
    for a in range(2):
        for b in range(2):
            E = [[1 if (i, j) == (a, b) else 0 for j in range(2)]
                 for i in range(2)]
            out.append(kron_q(I2, E))
    return out


# ---------------------------------------------------------------------------
# Report 1: startup provenance and primary source quotes
# ---------------------------------------------------------------------------

def startup_provenance_report():
    quotes = {
        "cvz_restriction": (
            "We say f restricts to g, and write f >= g, if there are linear "
            "maps Ai: F^{mi} -> F^{ni} such that g = f o (A1,...,Ak) where o "
            "denotes composition."
        ),
        "cvz_unit_tensor": (
            "the unit tensor <n> for n in N is defined as the multilinear map "
            "(F^n)^{xk} -> F that maps (e_{i1},...,e_{ik}) to 1 if "
            "i1 = ... = ik and to 0 otherwise."
        ),
        "cvz_subrank": (
            "One commonly defines the tensor rank R(f) = min{r in N | f <= <r>}, "
            "and the subrank Q(f) = max{s in N | <s> <= f}, and asymptotically "
            "the asymptotic rank R~(f) = lim_{n->infty} R(f^{otimes n})^{1/n} "
            "and the asymptotic subrank Q~(f) = lim_{n->infty} Q(f^{otimes n})^{1/n}."
        ),
        "wz_theorem_4_22": (
            "Theorem 4.22 (Strassen [Str87]). For every m in N, Q~(MM_m) = m^2. "
            "In particular, Q~(MM_2) = 4."
        ),
    }
    quote_hashes = {k: hashlib.sha256(v.encode("utf-8")).hexdigest()
                    for k, v in quotes.items()}
    return {
        "search_response_ids": ["my0sosgh7ggl4d"],
        "fetch_response_ids": [
            "my0sol5jjtcive",   # arXiv CVZ abstract
            "my0soy1db2vh0t",   # arXiv CVZ HTML v3 full text
            "my0sozrxk9mi57",   # Wigderson-Zuiddam final 2025 PDF
        ],
        "primary": [
            {
                "key": "CVZ1709",
                "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "arxiv": "arXiv:1709.07851v3",
                "arxiv_version_date": "2018-05-26",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79",
                "doi": "10.1090/jams/996",
                "urls": ["https://arxiv.org/abs/1709.07851",
                         "https://arxiv.org/html/1709.07851v3"],
                "used": "Section 1.1 definitions of restriction f>=g, tensor product, unit tensor <n>, subrank Q and asymptotic subrank Q~",
                "response_ids": ["my0sol5jjtcive", "my0soy1db2vh0t"],
            },
            {
                "key": "WZ2025",
                "authors": "A. Wigderson, J. Zuiddam",
                "title": "Asymptotic spectra: theory, applications and extensions",
                "venue": "Bulletin of the American Mathematical Society (author final PDF 2025)",
                "doi": "10.1090/bull/1880",
                "urls": ["https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf"],
                "used": "Theorem 4.22 (Strassen [Str87]): Q~(MM_m)=m^2 and Q~(MM_2)=4",
                "response_ids": ["my0sozrxk9mi57"],
            },
            {
                "key": "Strassen1987",
                "authors": "V. Strassen",
                "title": "Relative bilinear complexity and matrix multiplication",
                "journal": "J. reine angew. Math. 375-376 (1987) 406-443",
                "doi": "10.1515/crll.1987.375-376.406",
                "url": "https://doi.org/10.1515/crll.1987.375-376.406",
                "used": "bibliographic metadata and original source of Q~(MM_m)=m^2, cited via WZ2025 Theorem 4.22; original paper not directly fetched",
                "response_ids": ["my0sosgh7ggl4d"],
            },
        ],
        "quotes": quotes,
        "quote_sha256": quote_hashes,
        "notes": (
            "Primary definitions and WZ Theorem 4.22 were verified from fetched "
            "primary/hosted full text. Autogenerated search summaries were not "
            "used as evidence; Strassen 1987 original text was not fetched."
        ),
    }


# ---------------------------------------------------------------------------
# Report 2: committed target snapshot (read-only text/JSON/TSV)
# ---------------------------------------------------------------------------

def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _file_record(rel):
    path = ROOT / rel
    if not path.exists():
        return {"exists": False, "rel": rel}
    data = path.read_bytes()
    return {"exists": True, "rel": rel, "bytes": len(data),
            "sha256": _sha256_bytes(data)}


def target_snapshot_report():
    targets = {
        "round18_q2_proof": [
            "experiments/round18_q2_proof/notes.md",
            "experiments/round18_q2_proof/claims.tsv",
            "experiments/round18_q2_proof/manifest.json",
            "experiments/round18_q2_proof/data/results.json",
        ],
        "round18_q2_adv": [
            "experiments/round18_q2_adv/notes.md",
            "experiments/round18_q2_adv/claims.tsv",
            "experiments/round18_q2_adv/manifest.json",
            "experiments/round18_q2_adv/data/results.json",
        ],
        "round18_geometry_compression": [
            "experiments/round18_geometry_compression/notes.md",
            "experiments/round18_geometry_compression/claims.tsv",
            "experiments/round18_geometry_compression/manifest.json",
            "experiments/round18_geometry_compression/data/results.json",
        ],
        "round17_k4_subrank": [
            "experiments/round17_k4_subrank/notes.md",
            "experiments/round17_k4_subrank/claims.tsv",
        ],
        "round17_pauli": [
            "experiments/round17_pauli/notes.md",
            "experiments/round17_pauli/claims.tsv",
        ],
        "round17_balanced_adv": [
            "experiments/round17_balanced_adv/notes.md",
            "experiments/round17_balanced_adv/claims.tsv",
        ],
    }
    files = {}
    for lane, rels in targets.items():
        files[lane] = [_file_record(rel) for rel in rels]

    integrity = {}
    for lane in ("round18_q2_proof", "round18_q2_adv",
                 "round18_geometry_compression"):
        mpath = ROOT / "experiments" / lane / "manifest.json"
        rpath = ROOT / "experiments" / lane / "data" / "results.json"
        if mpath.exists() and rpath.exists():
            manifest = json.loads(mpath.read_text())
            data = rpath.read_bytes()
            integrity[lane] = {
                "manifest_results_sha256_matches": (
                    manifest.get("results_sha256") == _sha256_bytes(data)),
                "manifest_results_bytes_matches": (
                    manifest.get("results_bytes") == len(data)),
                "manifest_check_count": manifest.get("check_count"),
                "manifest_claim_count": manifest.get("claim_count"),
                "manifest_prefix": manifest.get("prefix"),
            }
        else:
            integrity[lane] = {"manifest_present": False}

    conclusions = {}
    p = json.loads((ROOT / "experiments/round18_q2_proof/data/results.json").read_text())
    conclusions["round18_q2_proof"] = {
        "theorem_exact_value": p["theorem"]["exact_value"],
        "theorem_verdict": p["theorem"]["verdict"],
        "summary_result": p["summary"]["result"],
    }
    a = json.loads((ROOT / "experiments/round18_q2_adv/data/results.json").read_text())
    conclusions["round18_q2_adv"] = {
        "main_result_text": a["summary"]["main_result"],
        "verdict_counts": a["verdict_counts"],
        "obstruction_all_ok": a["obstruction_theorem"]["all_ok"],
    }
    g = json.loads((ROOT / "experiments/round18_geometry_compression/data/results.json").read_text())
    conclusions["round18_geometry_compression"] = {
        "corollary_conclusion": g["compression"]["corollary_q_pauli"]["conclusion"],
        "gf3_diagonal_3space_count": g["compression"]["gf3_exhaustive_classification"]["diagonal_3space_count"],
        "theorem_name": g["compression"]["theorem"]["name"],
    }

    q2_adv_notes = (ROOT / "experiments/round18_q2_adv/notes.md").read_text()
    q2_proof_manifest_exists = (ROOT / "experiments/round18_q2_proof/manifest.json").exists()
    q2_proof_claims_text = (ROOT / "experiments/round18_q2_proof/claims.tsv").read_text()

    k4_claims_text = (ROOT / "experiments/round17_k4_subrank/claims.tsv").read_text()
    pauli_claims_text = (ROOT / "experiments/round17_pauli/claims.tsv").read_text()
    geometry_claims_text = (
        ROOT / "experiments/round18_geometry_compression/claims.tsv").read_text()

    reconciliation = {
        "q2_proof_committed_at_audit_base": bool(q2_proof_manifest_exists),
        "q2_adv_notes_mentions_uncommitted": ("uncommitted" in q2_adv_notes),
        "q2_adv_mentions_C13_open_reconciliation": (
            "C13" in q2_adv_notes and "reconciliation" in q2_adv_notes.lower()),
        "q2_proof_has_R18Q2P_prefix": ("R18Q2P-" in q2_proof_claims_text),
        "all_three_commit_Q_T_pauli_eq_2": bool(
            p["theorem"]["exact_value"] == 2
            and "Q(T_pauli)=2" in a["summary"]["main_result"]
            and g["compression"]["corollary_q_pauli"]["conclusion"] == "Q(T_pauli) = 2"
        ),
        "reconciled_now": bool(
            q2_proof_manifest_exists
            and p["theorem"]["exact_value"] == 2
            and "Q(T_pauli)=2" in a["summary"]["main_result"]
            and g["compression"]["corollary_q_pauli"]["conclusion"] == "Q(T_pauli) = 2"
        ),
    }

    committed_data_checks = {
        "R17K4_claims_mention_Q_T_trivial_eq_2": ("Q(T_trivial)=2" in k4_claims_text),
        "R17K4_claims_mention_Q_T_pauli_in_2_3": ("Q(T_pauli) in [2,3]" in k4_claims_text),
        "R17K4_claim_ids_are_bare_numbers": all(
            line.split("\t")[0] == "%02d" % i
            for i, line in enumerate(
                [ln for ln in k4_claims_text.splitlines()[1:] if ln.strip()],
                start=1)),
        "R17PAULI_claims_mention_9_over_2_4_3": ("9/2^{4/3}" in pauli_claims_text),
        "R17PAULI_claims_mention_729_over_16": ("729/16" in pauli_claims_text),
        "geometry_claims_mention_gf_p_p_ne_2": (
            "GF(p), p != 2" in geometry_claims_text or "GF(p)` p != 2" in geometry_claims_text),
        "geometry_theorem_statement_has_char2_scope": (
            "char(k) != 2" in (ROOT / "experiments/round18_geometry_compression/notes.md").read_text()),
    }

    return {
        "files": files,
        "manifest_integrity": integrity,
        "target_conclusions": conclusions,
        "reconciliation": reconciliation,
        "committed_data_checks": committed_data_checks,
    }


# ---------------------------------------------------------------------------
# Report 3: structural facts, box lower bound, literal-equality tests
# ---------------------------------------------------------------------------

def structural_report():
    T = t_pauli_dense()
    Ttr = t_trivial_dense()
    terms = support_terms(T, (4, 4, 4, 4))
    plus = sum(1 for _, c in terms if c == 1)
    minus = sum(1 for _, c in terms if c == -1)
    neg_positions = [list(tup) for tup, c in terms if c == -1]
    masks = [1, 3, 5, 7, 9, 11, 13]
    pauli_flat = {str(m): flattening_rank_q(T, (4, 4, 4, 4), m) for m in masks}
    triv_flat = {str(m): flattening_rank_q(Ttr, (4, 4, 4, 4), m) for m in masks}
    pauli_single = [flattening_rank_q(T, (4, 4, 4, 4), m) for m in (1, 2, 4, 8)]
    U3 = unit_tensor_dense(3, 4)
    unit_single = [flattening_rank_q(U3, (3, 3, 3, 3), m) for m in (1, 2, 4, 8)]

    # Certified coordinate box lower bound A={0,1}, B={0,2}, C=D={0,3}.
    subsets = ([0, 1], [0, 2], [0, 3], [0, 3])
    projected_maps = [
        {0: 0, 1: 1},   # party 0 selects {0,1} -> basis e_0,e_1
        {0: 0, 2: 1},   # party 1 selects {0,2} -> basis e_0,e_1
        {0: 0, 3: 1},   # party 2
        {0: 0, 3: 1},   # party 3
    ]
    inside = []
    restricted = {}
    for (a, b, c, d), coeff in [(tup, c) for tup, c in terms]:
        if (a in subsets[0] and b in subsets[1]
                and c in subsets[2] and d in subsets[3]):
            inside.append([a, b, c, d, coeff])
    for idx, tup in enumerate(product(range(4), repeat=4)):
        val = T[idx]
        if val == 0:
            continue
        mapped = []
        alive = True
        for party in range(4):
            if tup[party] in projected_maps[party]:
                mapped.append(projected_maps[party][tup[party]])
            else:
                alive = False
                break
        if not alive:
            continue
        key = tuple(mapped)
        restricted[key] = restricted.get(key, 0) + val
    restricted_nonzero = {str(k): v for k, v in sorted(restricted.items()) if v != 0}
    expected_unit2 = {"(0, 0, 0, 0)": 1, "(1, 1, 1, 1)": 1}
    party_projections = [sorted(set(tup[i] for tup, _ in terms if tup[0] in subsets[0]
                                    and tup[1] in subsets[1]
                                    and tup[2] in subsets[2]
                                    and tup[3] in subsets[3]))
                         for i in range(4)]
    matching = all(len(p) == len(set(p)) == 2 for p in party_projections)

    # Literal raw-basis equality tests (targets only claim left-right/conjugation).
    S = q2_proof_S_matrices()
    Wstd = geometry_W_std_basis()
    raw_pauli_vs_Wstd = {
        "combined_span_rank": rank_q([[x for row in M for x in row]
                                      for M in (S + Wstd)]),
        "S_span_rank": matrix_space_rank(S),
        "Wstd_span_rank": matrix_space_rank(Wstd),
        "literal_equality": matrix_space_rank(S) == matrix_space_rank(Wstd)
        and rank_q([[x for row in M for x in row] for M in (S + Wstd)]) == 4,
        "S0_in_Wstd_span": in_span_q(S[0], Wstd),
    }
    W = q2_adv_W_basis()
    M2I = q2_adv_T_basis()
    raw_adv_vs_M2I = {
        "combined_span_rank": rank_q([[x for row in M for x in row]
                                      for M in (W + M2I)]),
        "W_span_rank": matrix_space_rank(W),
        "M2I_span_rank": matrix_space_rank(M2I),
        "literal_equality": matrix_space_rank(W) == matrix_space_rank(M2I)
        and rank_q([[x for row in M for x in row] for M in (W + M2I)]) == 4,
        "I_tensor_X_in_M2I_span": in_span_q(kron_q(I2, X2), M2I),
    }

    return {
        "G": "F_2^2 = {0,1,2,3}, bits (a1,a2)=((a>>1)&1,a&1), a+b=a XOR b",
        "omega": "(-1)^(a1*b2)",
        "support_size_pauli": len(terms),
        "pauli_coefficient_counts": {"1": plus, "-1": minus},
        "pauli_negative_positions": neg_positions,
        "pauli_canonical_flattening_ranks_masks_1_3_5_7_9_11_13": pauli_flat,
        "trivial_canonical_flattening_ranks_masks_1_3_5_7_9_11_13": triv_flat,
        "pauli_singleton_flattening_ranks": pauli_single,
        "unit_3_4_singleton_flattening_ranks": unit_single,
        "rank3_local_map_lemma": {
            "hypothesis": "if <3>_4 = (A0 x A1 x A2 x A3) T_pauli and each Ai: k^4 -> k^3, then rank(Ai)=3",
            "flattening_ranks_match_requirement": bool(
                pauli_single == [4, 4, 4, 4] and unit_single == [3, 3, 3, 3]),
        },
        "box_lower_bound": {
            "subsets": [list(s) for s in subsets],
            "inside_support_terms": inside,
            "party_projections": party_projections,
            "matching": matching,
            "restricted_nonzero_terms": restricted_nonzero,
            "restricted_equals_unit_tensor_2": (
                restricted_nonzero == expected_unit2),
            "ok": bool(matching and restricted_nonzero == expected_unit2),
        },
        "literal_raw_basis_equality_tests": {
            "q2_proof_S_space_vs_W_std": raw_pauli_vs_Wstd,
            "q2_adv_W_space_vs_M2_tensor_I2": raw_adv_vs_M2I,
        },
    }


# ---------------------------------------------------------------------------
# Symbolic polynomial helpers (exact sparse polynomials in 4 variables)
# ---------------------------------------------------------------------------

def poly_add(p, q, sign=1):
    out = dict(p)
    for m, c in q.items():
        out[m] = out.get(m, 0) + sign * c
        if out[m] == 0:
            del out[m]
    return out


def poly_mul(p, q):
    out = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            m = tuple(m1[i] + m2[i] for i in range(4))
            out[m] = out.get(m, 0) + c1 * c2
    return {m: c for m, c in out.items() if c != 0}


def poly_var(i):
    m = [0, 0, 0, 0]
    m[i] = 1
    return {tuple(m): 1}


def poly_const(c):
    return {(0, 0, 0, 0): c} if c else {}


def poly_det(M):
    n = len(M)
    out = {}
    for perm in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n)
                  if perm[i] > perm[j])
        term = poly_const(1)
        for i in range(n):
            term = poly_mul(term, M[i][perm[i]])
        out = poly_add(out, term, -1 if inv % 2 else 1)
    return out


def poly_div_exact(num, den):
    """Exact multivariate division of sparse polys (lex order) or None."""
    num = dict(num)
    den = dict(den)
    if not den:
        return None

    def lm(p):
        return max(p.keys())

    dl = lm(den)
    dc = den[dl]
    quo = {}
    while num:
        nl = lm(num)
        nc = num[nl]
        if any(nl[i] < dl[i] for i in range(4)):
            return None
        m = tuple(nl[i] - dl[i] for i in range(4))
        if nc % dc != 0:
            return None
        c = nc // dc
        quo[m] = quo.get(m, 0) + c
        for dm, dd in den.items():
            mm = tuple(m[i] + dm[i] for i in range(4))
            num[mm] = num.get(mm, 0) - c * dd
            if num[mm] == 0:
                del num[mm]
    return {m: c for m, c in quo.items() if c != 0}


def symbolic_pauli_rank_certificate():
    v = [poly_var(i) for i in range(4)]
    c0, c1, c2, c3 = v
    Xp = [[poly_add(c0, c1), poly_add(c2, c3, -1)],
          [poly_add(c2, c3), poly_add(c0, c1, -1)]]
    Bp = [[{} for _ in range(4)] for _ in range(4)]
    for copy in range(2):
        for a in range(2):
            for b in range(2):
                Bp[2 * copy + a][2 * copy + b] = Xp[a][b]
    detX = poly_add(poly_add(poly_add(poly_mul(c0, c0), poly_mul(c1, c1), -1),
                             poly_mul(c2, c2), -1), poly_mul(c3, c3), 1)
    detB = poly_det(Bp)
    det_identity = (detB == poly_mul(detX, detX))

    nonzero_3x3 = 0
    all_divisible = True
    for rows in combinations(range(4), 3):
        for cols in combinations(range(4), 3):
            Msub = [[Bp[i][j] for j in cols] for i in rows]
            d = poly_det(Msub)
            if d:
                nonzero_3x3 += 1
                if poly_div_exact(d, detX) is None:
                    all_divisible = False

    cross_ok = True
    for a in range(2):
        for b in range(2):
            minor = poly_add(poly_mul(Bp[a][b], Bp[2 + a][2 + b]),
                             poly_mul(Bp[a][2 + b], Bp[2 + a][b]), -1)
            if minor != poly_mul(Xp[a][b], Xp[a][b]):
                cross_ok = False

    # Parametrisation of M_c has det = -detX^2 because det(CZ) = -1.
    CZ = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]]
    det_cz = det_q(CZ)
    return {
        "X_entries": "[[c0+c1, c2-c3], [c2+c3, c0-c1]]",
        "det_X_polynomial": "c0^2 - c1^2 - c2^2 + c3^2",
        "det_B_equals_det_X_squared": bool(det_identity),
        "nonzero_3x3_minors": nonzero_3x3,
        "all_3x3_minors_divisible_by_det_X": bool(all_divisible),
        "cross_block_2x2_minors_equal_X_ab_squared": bool(cross_ok),
        "det_CZ": frac_str(det_cz),
        "det_on_Mc_parametrisation": "-(c0^2 - c1^2 - c2^2 + c3^2)^2",
        "rank_conclusion": (
            "for nonzero B(c)=I2(x)X(c), rank(B)=2*rank(X) in {2,4}; "
            "no nonzero rank-1 or rank-3 elements"
        ),
        "all_ok": bool(det_identity and all_divisible and cross_ok and nonzero_3x3 == 8),
    }


# ---------------------------------------------------------------------------
# Report 4: slice-space normal forms, rank spectra, finite-field distributions
# ---------------------------------------------------------------------------

def _rank_tally_over_grid(basis, grid):
    dims = len(basis)
    n = len(basis[0])
    counts = {}
    for coeffs in product(grid, repeat=dims):
        M = [[sum(coeffs[t] * basis[t][i][j] for t in range(dims))
              for j in range(n)] for i in range(n)]
        r = 0 if all(all(x == 0 for x in row) for row in M) else rank_q(M)
        counts[r] = counts.get(r, 0) + 1
    return {str(k): counts[k] for k in sorted(counts)}


def _comb(n, k):
    if k < 0 or k > n:
        return 0
    num = 1
    den = 1
    for i in range(k):
        num *= (n - i)
        den *= (i + 1)
    return num // den


def _build_field_basis(kind, p):
    if kind == "W_pauli":
        return [[[omega(a, b) % p if (a ^ b) == c else 0 for c in range(4)]
                 for b in range(4)] for a in range(4)]
    if kind == "W_alt":
        return [[[omega_alt(a, b) % p if (a ^ b) == c else 0 for c in range(4)]
                 for b in range(4)] for a in range(4)]
    if kind == "W_triv":
        return [[[1 % p if (a ^ b) == c else 0 for c in range(4)]
                 for b in range(4)] for a in range(4)]
    if kind == "W_std":
        out = []
        for a in range(2):
            for b in range(2):
                M = [[0] * 4 for _ in range(4)]
                for copy in range(2):
                    M[2 * copy + a][2 * copy + b] = 1 % p
                out.append(M)
        return out
    if kind == "D3":
        out = []
        for k in range(3):
            out.append([[1 if i == j == k else 0 for j in range(3)]
                        for i in range(3)])
        return out
    if kind == "D4":
        out = []
        for k in range(4):
            out.append([[1 if i == j == k else 0 for j in range(4)]
                        for i in range(4)])
        return out
    raise ValueError(kind)


def _expected_rank_distribution(kind, p):
    if kind in ("W_pauli", "W_std"):
        r2 = (p - 1) * (p + 1) * (p + 1)
        return {"0": 1, "1": 0, "2": r2, "3": 0,
                "4": p ** 4 - 1 - r2}
    if kind in ("W_triv", "W_alt", "D4"):
        return {str(k): _comb(4, k) * (p - 1) ** k for k in range(5)}
    if kind == "D3":
        return {str(k): _comb(3, k) * (p - 1) ** k for k in range(4)}
    raise ValueError(kind)


def gf_rank_distributions_report(fields=(3, 5, 7)):
    kinds = ["W_pauli", "W_std", "W_triv", "W_alt", "D3", "D4"]
    out = {"fields": list(fields), "spaces": {}, "all_closed_forms_ok": True}
    for kind in kinds:
        out["spaces"][kind] = {}
        for p in fields:
            basis = _build_field_basis(kind, p)
            d = len(basis)
            n = len(basis[0])
            counts = {}
            for coeffs in product(range(p), repeat=d):
                if all(x == 0 for x in coeffs):
                    counts[0] = counts.get(0, 0) + 1
                    continue
                M = [[sum(coeffs[t] * basis[t][i][j] for t in range(d)) % p
                      for j in range(n)] for i in range(n)]
                r = gf_rank(M, p)
                counts[r] = counts.get(r, 0) + 1
            got = {str(k): counts.get(k, 0) for k in range(n + 1)}
            want = _expected_rank_distribution(kind, p)
            ok = (got == want)
            if not ok:
                out["all_closed_forms_ok"] = False
            out["spaces"][kind][str(p)] = {
                "counts": got,
                "expected": want,
                "closed_form_ok": bool(ok),
            }
    return out


def minor_constraint_report(fields=(3, 5)):
    out = {"fields": list(fields), "spaces": {}, "all_ok": True}
    expected = {
        "W_pauli": lambda p: 0,
        "W_std": lambda p: 0,
        "W_triv": lambda p: 4 * (p - 1),
        "W_alt": lambda p: 4 * (p - 1),
        "D3": lambda p: 3 * (p - 1),
    }
    for kind in expected:
        out["spaces"][kind] = {}
        for p in fields:
            basis = _build_field_basis(kind, p)
            d = len(basis)
            n = len(basis[0])
            cnt = 0
            total_global = 0
            for coeffs in product(range(p), repeat=d):
                M = [[sum(coeffs[t] * basis[t][i][j] for t in range(d)) % p
                      for j in range(n)] for i in range(n)]
                if gf_rank(M, p) <= 1:
                    total_global += 1
                    if any(coeffs):
                        cnt += 1
            want = expected[kind](p)
            ok = (cnt == want)
            if not ok:
                out["all_ok"] = False
            out["spaces"][kind][str(p)] = {
                "nonzero_rank_le_1_global_sections": cnt,
                "total_global_sections": total_global,
                "expected_nonzero": want,
                "ok": bool(ok),
            }
    return out


def slice_normal_form_report():
    I = I2
    S = q2_proof_S_matrices()
    phis = q2_proof_phi_matrices()

    # q2_proof Wedderburn certificate.
    products_ok = all(
        mat_mul(phis[a], phis[b]) ==
        [[omega(a, b) * x for x in row] for row in phis[a ^ b]]
        for a in range(4) for b in range(4))
    basis_rank = rank_q([[x for row in M for x in row] for M in phis])
    cocycle_violations = 0
    for a, b, c in product(range(4), repeat=3):
        if omega(a, b) * omega(a ^ b, c) != omega(b, c) * omega(a, b ^ c):
            cocycle_violations += 1
    coord_matrix = [[phis[a][i // 2][i % 2] for a in range(4)]
                    for i in range(4)]
    coord_det = det_q(coord_matrix)

    # q2_proof normal form Q0^T S_c Q1s = 2 (X_c x I2).
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    q2proof_identity_ok = True
    for c in range(4):
        lhs = mat_mul(mat_mul(mat_transpose(Q0), S[c]), Q1s)
        rhs = mat_scale(2, kron_q(phis[c], I))
        if lhs != rhs:
            q2proof_identity_ok = False
    S_span_rank = matrix_space_rank(S)
    S_dets = [frac_str(det_q(M)) for M in S]
    M2I_basis = geometry_W_std_basis()
    M2I_span_rank = matrix_space_rank(M2I_basis)

    # geometry M_a conjugation P^{-1} M_a P = I2 x rho_a.
    geom_M = geometry_M_matrices()
    P = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    Pinv = inv_q(P)
    rhos = [I, [[1, 0], [0, -1]], [[0, 1], [1, 0]], [[0, -1], [1, 0]]]
    geom_conj_ok = True
    for a in range(4):
        lhs = mat_mul(mat_mul(Pinv, geom_M[a]), P)
        rhs = kron_q(I, rhos[a])
        if _as_q(lhs) != _as_q(rhs):
            geom_conj_ok = False

    # q2_adv M_c CZ = W_c and K W_i = T_i K.
    CZ = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]]
    W = q2_adv_W_basis()
    Tb = q2_adv_T_basis()
    adv_cz_ok = all(mat_mul(S[c], CZ) == W[c] for c in range(4))
    K = [[-1, 1, -1, -1], [0, 1, 0, -1], [1, -1, -1, -1], [1, 0, -1, 0]]
    adv_conj_ok = all(mat_mul(K, W[i]) == mat_mul(Tb[i], K) for i in range(4))

    # GF(3) equivalences.
    P_mod3 = [[x % 3 for x in row] for row in P]
    geom_M_mod3 = [[[x % 3 for x in row] for row in M] for M in geom_M]
    rhos_basis = [kron_q(I, r) for r in rhos]
    rhos_mod3 = [[[x % 3 for x in row] for row in M] for M in rhos_basis]
    gf3_equiv = all(
        gf_mat_mul(geom_M_mod3[a], P_mod3, 3) ==
        gf_mat_mul(P_mod3, rhos_mod3[a], 3) for a in range(4))
    detP = det_q(P)
    field_checks = {}
    for p in (3, 5, 7):
        field_checks[str(p)] = {
            "det_P_mod_p": int(detP) % p,
            "det_P_nonzero_mod_p": (int(detP) % p) != 0,
            "det_Q0_mod_p": int(det_q(Q0)) % p,
            "det_Q1s_mod_p": int(det_q(Q1s)) % p,
            "q0_q1s_nonzero_mod_p": (int(det_q(Q0)) % p) != 0 and (int(det_q(Q1s)) % p) != 0,
        }

    # Rank spectrum certificates.
    symbolic = symbolic_pauli_rank_certificate()
    grid_S = _rank_tally_over_grid(S, (-1, 0, 1))
    grid_geom = _rank_tally_over_grid(geom_M, (-1, 0, 1))

    # Trivial slice space Fourier diagonalisation and rank-1/4 witnesses.
    H2 = [[1, 1], [1, -1]]
    F = kron_q(H2, H2)
    Finv = inv_q(F)
    triv_basis_q = [[[Fraction(x) for x in row] for row in M] for M in
                    _build_field_basis("W_triv", 5)]
    fourier_diag_ok = True
    for a in range(4):
        diag = mat_mul(mat_mul(F, triv_basis_q[a]), Finv)
        if any(diag[i][j] != 0 for i in range(4) for j in range(4) if i != j):
            fourier_diag_ok = False
    E00 = [[1 if (i, j) == (0, 0) else 0 for j in range(4)] for i in range(4)]
    rank1_witness = mat_mul(mat_mul(Finv, E00), F)
    rank1_witness_ok = (in_span_q(rank1_witness, triv_basis_q)
                        and rank_q(rank1_witness) == 1)

    return {
        "q2_proof_wedderburn": {
            "basis_order": ["I2", "Z=diag(1,-1)", "X", "ZX"],
            "all_16_products_ok": bool(products_ok),
            "basis_rank": basis_rank,
            "cocycle_triples_checked": 64,
            "cocycle_violations": cocycle_violations,
            "coordinate_matrix_det": frac_str(coord_det),
            "S_c_determinants": S_dets,
            "S_span_rank": S_span_rank,
        },
        "q2_proof_normal_form": {
            "Q0_det": frac_str(det_q(Q0)),
            "Q1s_det": frac_str(det_q(Q1s)),
            "identity_Q0T_S_c_Q1s_equals_2_Xc_tensor_I2": bool(q2proof_identity_ok),
            "M2_tensor_I2_span_rank": M2I_span_rank,
            "lemma_conclusion": "for rank-3 A0,A1, span{A0 S_c A1^T} = {U (X x I2) V : X in M2} with rank-3 U,V",
            "ok": bool(products_ok and basis_rank == 4 and cocycle_violations == 0
                       and abs(coord_det) == 4 and q2proof_identity_ok
                       and S_span_rank == 4 and M2I_span_rank == 4),
        },
        "geometry_conjugation": {
            "P_det": frac_str(detP),
            "P_inverse_M_a_P_equals_I2_tensor_rho_a": bool(geom_conj_ok),
            "ok": bool(geom_conj_ok and detP == -4),
        },
        "q2_adv_conjugacy": {
            "M_c_CZ_equals_W_c": bool(adv_cz_ok),
            "K_det": frac_str(det_q(K)),
            "K_W_i_equals_T_i_K": bool(adv_conj_ok),
            "ok": bool(adv_cz_ok and adv_conj_ok and det_q(K) == 4),
        },
        "gf3_w_pauli_equivalence": {
            "M_a_P_equals_P_B_a_mod3": bool(gf3_equiv),
            "ok": bool(gf3_equiv and (int(detP) % 3) != 0),
        },
        "field_scope_checks": field_checks,
        "rank_spectrum": {
            "symbolic": symbolic,
            "grid_{-1,0,1}^4_S_c_space": grid_S,
            "grid_{-1,0,1}^4_geometry_M_a_space": grid_geom,
            "grid_is_diagnostic_only": True,
            "conclusion": "symbolic det identity proves ranks {0,2,4} over C; no rank-1 or rank-3 elements",
        },
        "trivial_slice_space": {
            "F_ST_p_a_F_inverse_diagonal": bool(fourier_diag_ok),
            "rank1_witness_in_W_triv": bool(rank1_witness_ok),
            "minrank": 1,
            "maxrank": 4,
            "closing": "noncommutative Pauli twist changes rank spectrum from {0,1,2,3,4} to {0,2,4}",
        },
        "finite_field_rank_distributions": gf_rank_distributions_report(),
        "finite_field_minor_constraints": minor_constraint_report(),
    }


# ---------------------------------------------------------------------------
# Report 5: 2x2 orthogonality lemma and F2/F3 sanity checks
# ---------------------------------------------------------------------------

def orthogonality_lemma_report():
    # Lemma 2 F2 sanity check (q2_proof).
    vecs2 = [(1, 0), (0, 1), (1, 1)]

    def dot2(a, b):
        return (a[0] * b[0] + a[1] * b[1]) % 2

    total2 = off2 = zero2 = exc2 = 0
    for b1, b2, b3, d1, d2, d3 in product(vecs2, repeat=6):
        total2 += 1
        bs, ds = [b1, b2, b3], [d1, d2, d3]
        if all(dot2(bs[p], ds[q]) == 0 for p in range(3) for q in range(3)
               if p != q):
            off2 += 1
            if all(dot2(bs[p], ds[q]) == 0 for p in range(3) for q in range(3)):
                zero2 += 1
            else:
                exc2 += 1

    # Same lemma over GF(3) projective lines (4 lines in P^1(F_3)).
    lines3 = gf_lines(2, 3)

    def dot3(a, b):
        return (a[0] * b[0] + a[1] * b[1]) % 3

    total3 = off3 = all_b_line = all_cross = exc3 = 0
    for b1, b2, b3, d1, d2, d3 in product(lines3, repeat=6):
        total3 += 1
        bs, ds = [b1, b2, b3], [d1, d2, d3]
        if all(dot3(bs[p], ds[q]) == 0 for p in range(3) for q in range(3)
               if p != q):
            off3 += 1
            b_same = (b1 == b2 == b3)
            cross = all(dot3(bs[p], ds[q]) == 0
                        for p in range(3) for q in range(3))
            if b_same:
                all_b_line += 1
            if cross:
                all_cross += 1
                if not b_same:
                    exc3 += 1
            else:
                exc3 += 1
    # Algebra identity for Lemma 3: U_p W_q^T = (b_p . d_q) a_p c_q^T.
    test_vecs = [(1, 0), (0, 1), (1, 1), (1, -1), (2, 1)]
    factor_identity_ok = True
    for ap in test_vecs:
        for bp in test_vecs:
            for cq in test_vecs:
                for dq in test_vecs:
                    Up = [[ap[i] * bp[j] for j in range(2)] for i in range(2)]
                    Wq = [[cq[i] * dq[j] for j in range(2)] for i in range(2)]
                    lhs = mat_mul(Up, mat_transpose(Wq))
                    dot = bp[0] * dq[0] + bp[1] * dq[1]
                    rhs = [[dot * ap[i] * cq[j] for j in range(2)]
                           for i in range(2)]
                    if lhs != rhs:
                        factor_identity_ok = False
    return {
        "lemma_2_statement": (
            "nonzero b1,b2,b3,d1,d2,d3 in C^2 with b_p.d_q=0 for p!=q "
            "lie in a line L / L^perp; in particular all cross products vanish"
        ),
        "lemma_3_statement": (
            "no rank-3 U in C^{3x4}, V in C^{4x3} with U(X x I2)V diagonal "
            "for all X in M2(C)"
        ),
        "proof_audit": (
            "Lemma 2 is a field-independent 1-dimensional orthogonality argument; "
            "Lemma 3 reshapes rows/columns of U,V to U_p,W_q in M2, obtains "
            "U_p W_q^T=0 for p!=q, rank ones, b_p.d_q=0, collinearity and "
            "rank(U)<=2 contradiction. Steps verified algebraically in notes.md."
        ),
        "F2_enumeration": {
            "assignments_enumerated": total2,
            "off_diagonal_orthogonal_assignments": off2,
            "all_cross_products_zero": zero2,
            "exceptions": exc2,
            "ok": bool(total2 == 729 and off2 == 3 and zero2 == 3 and exc2 == 0),
        },
        "F3_projective_line_enumeration": {
            "lines_in_P1_F3": len(lines3),
            "assignments_enumerated": total3,
            "off_diagonal_orthogonal_assignments": off3,
            "all_b_in_one_line": all_b_line,
            "all_cross_products_zero": all_cross,
            "exceptions": exc3,
            "ok": bool(off3 > 0 and all_b_line == off3 and all_cross == off3
                       and exc3 == 0),
        },
        "factor_identity_checked_exact": bool(factor_identity_ok),
    }


# ---------------------------------------------------------------------------
# Report 6: q2_proof Case A/B, q2_adv cases and 72-case coset enumeration
# ---------------------------------------------------------------------------

def _qi_pauli():
    O = QI(0)
    I = QI(1)
    II = QI(0, 1)
    I2q = ((I, O), (O, I))
    Xq = ((O, I), (I, O))
    Zq = ((I, O), (O, -I))
    XZq = ((O, -I), (I, O))
    return [I2q, Xq, Zq, XZq]


def _qi_H(h, Ps, eps):
    A = ((QI(0), QI(0)), (QI(0), QI(0)))
    for c in range(4):
        if not h[c].is_zero():
            A = qi_add(A, qi_scale(h[c] / QI(2 * eps[c]), Ps[c]))
    return A


def _qi_solve_D(cs, p):
    # Solve tr(D cs[r]) = delta_{pr} for D = [[a,b],[c,d]] over Q(i).
    rows = []
    for r in range(3):
        C = cs[r]
        rows.append([C[0][0], C[1][0], C[0][1], C[1][1],
                     QI(1 if r == p else 0)])
    rr = 0
    pivots = []
    for col in range(4):
        piv = None
        for i in range(rr, 3):
            if not rows[i][col].is_zero():
                piv = i
                break
        if piv is None:
            continue
        rows[rr], rows[piv] = rows[piv], rows[rr]
        pv = rows[rr][col]
        rows[rr] = [x / pv for x in rows[rr]]
        for i in range(3):
            if i != rr and not rows[i][col].is_zero():
                f = rows[i][col]
                rows[i] = [rows[i][j] - f * rows[rr][j] for j in range(5)]
        pivots.append(col)
        rr += 1
    sol = [QI(0)] * 4
    for ri, col in enumerate(pivots):
        sol[col] = rows[ri][4]
    D = ((sol[0], sol[1]), (sol[2], sol[3]))
    for r in range(3):
        # tr(D cs[r]) = sum_{i,j} D_{ij} (cs[r])_{ji}
        val = (D[0][0] * cs[r][0][0] + D[0][1] * cs[r][1][0]
               + D[1][0] * cs[r][0][1] + D[1][1] * cs[r][1][1])
        if val != QI(1 if r == p else 0):
            raise AssertionError("solve_D verification failed")
    return D


def _coset_enumeration():
    Ps = _qi_pauli()
    eps = [1, 1, 1, -1]
    root_candidates = [QI(1), QI(-1), QI(0, 1), QI(0, -1)]
    roots_map = {}
    for pair in combinations(range(4), 2):
        a, b = pair
        roots = []
        for t in root_candidates:
            R = qi_sub(Ps[a], qi_scale(t, Ps[b]))
            if qi_det(R).is_zero():
                roots.append(t)
        # degree-2 polynomial check via values at 0,1,2 and leading coeff det(-P_b).
        vals = [qi_det(qi_sub(Ps[a], qi_scale(t, Ps[b])))
                for t in (QI(0), QI(1), QI(2))]
        c0 = vals[0]
        c2 = (vals[2] - QI(2) * vals[1] + vals[0]) / QI(2)
        c1 = vals[1] - vals[0] - c2
        leading = qi_det(qi_scale(QI(-1), Ps[b]))
        poly_ok = (c2 == leading)
        for t in roots:
            poly_ok = poly_ok and (c0 + c1 * t + c2 * t * t).is_zero()
        if len(roots) == 2:
            poly_ok = poly_ok and (roots[0] * roots[1] == c0 / c2)
            poly_ok = poly_ok and (roots[0] + roots[1] == -c1 / c2)
        roots_map[str(pair)] = {
            "pair": list(pair),
            "roots": [qi_str(t) for t in roots],
            "degree": 2,
            "leading_nonzero": not leading.is_zero(),
            "polynomial_checks_ok": bool(poly_ok and len(roots) == 2),
            "root_QIs": roots,
        }

    configurations = 0
    all_inv_dist = {}
    total_all_inv = 0
    singleton_ok = True
    coset_rule_ok = True
    detail_ok = True
    for pair in combinations(range(4), 2):
        a, b = pair
        rest = [c for c in range(4) if c not in pair]
        rr = roots_map[str(pair)]
        if not rr["polynomial_checks_ok"]:
            detail_ok = False
        for t in rr["root_QIs"]:
            for assign in permutations(range(3)):
                configurations += 1
                hs = [None, None, None]
                hs[assign[0]] = [t if c == a else (QI(1) if c == b else QI(0))
                                 for c in range(4)]
                hs[assign[1]] = [QI(1) if c == rest[0] else QI(0)
                                 for c in range(4)]
                hs[assign[2]] = [QI(1) if c == rest[1] else QI(0)
                                 for c in range(4)]
                cs = [_qi_H(h, Ps, eps) for h in hs]
                R = qi_sub(Ps[a], qi_scale(t, Ps[b]))
                if R[0][0].is_zero() and R[0][1].is_zero() and R[1][0].is_zero() and R[1][1].is_zero():
                    detail_ok = False
                if not qi_det(R).is_zero():
                    detail_ok = False
                for C in cs:
                    # tr(R C)
                    if not (R[0][0] * C[0][0] + R[0][1] * C[1][0]
                            + R[1][0] * C[0][1] + R[1][1] * C[1][1]).is_zero():
                        detail_ok = False
                all_inv_positions = []
                for p in range(3):
                    D = _qi_solve_D(cs, p)
                    dD = qi_det(D)
                    coeff = qi_det(qi_add(D, R)) - dD
                    for lam in (QI(0), QI(1), QI(2), QI(-1), QI(0, 1), QI(0, -1)):
                        if qi_det(qi_add(D, qi_scale(lam, R))) != dD + lam * coeff:
                            coset_rule_ok = False
                    allinv = (not dD.is_zero()) and coeff.is_zero()
                    if allinv:
                        all_inv_positions.append(p)
                nall = len(all_inv_positions)
                all_inv_dist[str(nall)] = all_inv_dist.get(str(nall), 0) + 1
                total_all_inv += nall
                singletons = {assign[1], assign[2]}
                if set(all_inv_positions) != singletons:
                    singleton_ok = False

    return {
        "roots_by_pair": {k: {kk: vv for kk, vv in v.items() if kk != "root_QIs"}
                          for k, v in roots_map.items()},
        "configurations": configurations,
        "expected_configurations": 72,
        "all_invertible_coset_count_distribution": all_inv_dist,
        "total_all_invertible_cosets": total_all_inv,
        "all_invertible_positions_equal_singleton_block_indices": bool(singleton_ok),
        "coset_rule_det_D_plus_lambda_R_linear_in_lambda": bool(coset_rule_ok),
        "detail_checks_ok": bool(detail_ok),
        "all_ok": bool(configurations == 72
                       and all_inv_dist == {"2": 72}
                       and total_all_inv == 144
                       and singleton_ok and coset_rule_ok and detail_ok),
    }


def case_analysis_report():
    # q2_proof Case A: singleton-label enumeration over 4 indices labelled 0..3
    # (0 = zero w_c; 1,2,3 = delta labels); all three diagonal labels used.
    total = with_zero = without_zero = 0
    singleton_all = True
    for pat in product(range(4), repeat=4):
        if not ({1, 2, 3} <= set(pat)):
            continue
        total += 1
        counts = [pat.count(p) for p in (1, 2, 3)]
        if 1 not in counts:
            singleton_all = False
        if 0 in pat:
            with_zero += 1
        else:
            without_zero += 1

    # Compression rank example A0=A1=coordinate projection 3x4.
    S = q2_proof_S_matrices()
    A_sel = [[1 if j == i else 0 for j in range(4)] for i in range(3)]
    comp_ranks = [rank_q(mat_mul(mat_mul(A_sel, S[c]),
                                 mat_transpose(A_sel))) for c in range(4)]

    # Rank-one spanning counterexample for the proposed Case-B sketch.
    E01 = [[0, 1], [0, 0]]
    E10 = [[0, 0], [1, 0]]
    E11 = [[0, 0], [0, 1]]
    E00 = [[1, 0], [0, 0]]
    cex_ranks = [rank_q(M) for M in (E01, E10, E11)]
    cex_span = rank_q([[x for row in M for x in row]
                       for M in (E01, E10, E11)])
    cex_entries = [M[0][0] for M in (E01, E10, E11)]

    # q2_adv: delta pairing rank and singular basis counterexample.
    delta = [[1 if (p == q == r == s) else 0 for r in range(3) for s in range(3)]
             for p in range(3) for q in range(3)]
    delta_rank = rank_q(delta)
    B0 = [[1, 0], [0, 0]]
    B1 = [[0, 1], [0, 0]]
    B2 = [[0, 0], [1, 0]]
    sing_ranks = [rank_q(M) for M in (B0, B1, B2)]
    sing_span = rank_q([[x for row in M for x in row] for M in (B0, B1, B2)])
    Bsum = mat_add(mat_add(B0, B1), B2)
    sing_sum_det = det_q(Bsum)
    sing_sum_rank = rank_q(Bsum)

    # Support partition counts for q2_adv dim B=3 rank R=1.
    size_counts = {}
    ordered_total = 0
    unexpected = 0
    for s0 in range(1, 16):
        for s1 in range(1, 16):
            if s0 & s1:
                continue
            for s2 in range(1, 16):
                if (s0 | s1) & s2:
                    continue
                sizes = tuple(sorted((bin(s0).count("1"), bin(s1).count("1"),
                                      bin(s2).count("1")), reverse=True))
                if sizes not in {(1, 1, 1), (2, 1, 1)}:
                    unexpected += 1
                ordered_total += 1
                key = "%d,%d,%d" % sizes
                size_counts[key] = size_counts.get(key, 0) + 1
    unused_dets = []
    for M in q2_adv_pauli_matrices():
        unused_dets.append(frac_str(det_q(M)))

    coset = _coset_enumeration()

    return {
        "q2_proof_case_A": {
            "valid_label_patterns_all_three_labels": total,
            "with_zero_w_c": with_zero,
            "all_four_nonzero": without_zero,
            "every_valid_pattern_has_singleton_label": bool(singleton_all),
            "compression_rank_example": comp_ranks,
            "sylvester_bound": "rank(A0 S_c A1^T) >= 3+3-4 = 2 for rank-3 A0,A1 and invertible S_c",
            "ok": bool(total == 60 and with_zero == 24 and without_zero == 36
                       and singleton_all and comp_ranks == [3, 2, 2, 2]),
        },
        "q2_proof_case_B_audit": {
            "rank_one_spanning_counterexample": {
                "matrices": ["E01", "E10", "E11"],
                "ranks": cex_ranks,
                "top_left_entries": cex_entries,
                "span_rank": cex_span,
                "span_equals_top_left_zero_subspace": bool(cex_span == 3),
                "ok": bool(cex_ranks == [1, 1, 1] and cex_entries == [0, 0, 0]
                           and cex_span == 3),
            },
            "nilpotent_normalization_caveat": {
                "E00_trace": frac_str(E00[0][0] + E00[1][1]),
                "E01_trace": frac_str(E01[0][0] + E01[1][1]),
                "trace_values": [frac_str(E00[0][0] + E00[1][1]),
                                 frac_str(E01[0][0] + E01[1][1])],
                "conjugation_cannot_map_E01_to_E00": bool(
                    E00[0][0] + E00[1][1] != E01[0][0] + E01[1][1]),
            },
        },
        "q2_adv_delta_pairing_rank": delta_rank,
        "q2_adv_singular_basis_counterexample": {
            "matrices": ["[[1,0],[0,0]]", "[[0,1],[0,0]]", "[[0,0],[1,0]]"],
            "ranks": sing_ranks,
            "span_rank": sing_span,
            "sum_det": frac_str(sing_sum_det),
            "sum_rank": sing_sum_rank,
            "ok": bool(sing_ranks == [1, 1, 1] and sing_span == 3
                       and sing_sum_det == -1 and sing_sum_rank == 2),
        },
        "q2_adv_support_partition": {
            "ordered_support_triples": ordered_total,
            "size_pattern_counts": size_counts,
            "unexpected_patterns": unexpected,
            "unused_coordinate_P_d_determinants": unused_dets,
            "all_unused_invertible": all(d != "0" for d in unused_dets),
            "ok": bool(ordered_total == 60 and size_counts.get("1,1,1") == 24
                       and size_counts.get("2,1,1") == 36 and unexpected == 0
                       and all(d != "0" for d in unused_dets)),
        },
        "q2_adv_coset_enumeration": coset,
    }


def q2_adv_pauli_matrices():
    I = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    XZ = [[0, -1], [1, 0]]
    return [I, X, Z, XZ]


# ---------------------------------------------------------------------------
# Report 7: geometry compression GF(3) exhaustive and rational negative control
# ---------------------------------------------------------------------------

def compression_gf3_report():
    p = 3
    lines = gf_lines(4, p)
    Ps = [gf_nullspace([list(k)], 4, p) for k in lines]
    all_rank3 = all(gf_rank(Pmat, p) == 3 for Pmat in Ps)
    rho = [[[1, 0], [0, 1]], [[1, 0], [0, 2]],
           [[0, 1], [1, 0]], [[0, 2], [1, 0]]]
    Basis = []
    for R in rho:
        M = [[0] * 4 for _ in range(4)]
        for copy in range(2):
            for a in range(2):
                for b in range(2):
                    M[2 * copy + a][2 * copy + b] = R[a][b] % p
        Basis.append(M)
    dim_hist = {}
    batch_hist = {}
    diag_count = 0
    loops_hist = {}
    class_hist = {}
    total = 0
    for Pmat in Ps:
        for Qmat in Ps:
            Qt = gf_mat_transpose(Qmat)
            Ns = [gf_mat_mul(Pmat, gf_mat_mul(B, Qt, p), p) for B in Basis]
            chosen = []
            flat = []
            for N in Ns:
                v = [x % p for row in N for x in row]
                if gf_rank(flat + [v], p) > len(chosen):
                    chosen.append(N)
                    flat.append(v)
            d = len(chosen)
            dim_hist[str(d)] = dim_hist.get(str(d), 0) + 1
            total += 1

            # image evaluation-matroid loop / parallel-class histogram
            funcs = []
            for ci in range(3):
                for cj in range(3):
                    funcs.append(tuple(chosen[k][ci][cj] % p for k in range(d)))
            loops = sum(1 for f in funcs if all(x == 0 for x in f))
            classes = {}
            for f in funcs:
                nf = gf_normalize_line(f, p)
                if nf is not None:
                    classes[nf] = classes.get(nf, 0) + 1
            key_l = "d%d_loops%d" % (d, loops)
            loops_hist[key_l] = loops_hist.get(key_l, 0) + 1
            key_c = "d%d_classes%d" % (d, len(classes))
            class_hist[key_c] = class_hist.get(key_c, 0) + 1

            if d < 3:
                batch_hist["0"] = batch_hist.get("0", 0) + 1
                continue
            seen_coeff = set()
            rank_one_pairs = set()
            for cv in product(range(p), repeat=d):
                if all(x == 0 for x in cv):
                    continue
                ncv = gf_normalize_line(cv, p)
                if ncv in seen_coeff:
                    continue
                seen_coeff.add(ncv)
                M = [[sum(cv[t] * chosen[t][r][c] for t in range(d)) % p
                      for c in range(3)] for r in range(3)]
                if gf_rank(M, p) != 1:
                    continue
                pr = pc = None
                for r in range(3):
                    for c in range(3):
                        if M[r][c] % p:
                            pr, pc = r, c
                            break
                    if pr is not None:
                        break
                if pr is None:
                    continue
                inv = pow(M[pr][pc] % p, p - 2, p)
                v = [(M[pr][k] * inv) % p for k in range(3)]
                u = [M[k][pc] % p for k in range(3)]
                rank_one_pairs.add((gf_normalize_line(u, p),
                                    gf_normalize_line(v, p)))
            plist = list(rank_one_pairs)
            max_batch = 0
            for r in range(min(3, len(plist)), 0, -1):
                found = False
                for comb in combinations(range(len(plist)), r):
                    U = [list(plist[t][0]) for t in comb]
                    V = [list(plist[t][1]) for t in comb]
                    if gf_rank(U, p) == r and gf_rank(V, p) == r:
                        max_batch = r
                        found = True
                        break
                if found:
                    break
            batch_hist[str(max_batch)] = batch_hist.get(str(max_batch), 0) + 1
            if max_batch >= 3:
                diag_count += 1

    return {
        "field": "GF(3)",
        "num_kernel_lines": len(lines),
        "all_canonical_P_rank3": bool(all_rank3),
        "classes_checked": total,
        "dim_histogram": {k: dim_hist[k] for k in sorted(dim_hist)},
        "max_diagonal_rank_one_batch_histogram": {
            k: batch_hist[k] for k in sorted(batch_hist)},
        "diagonal_3space_count": diag_count,
        "image_loop_histogram": {k: loops_hist[k] for k in sorted(loops_hist)},
        "image_parallel_class_count_histogram": {
            k: class_hist[k] for k in sorted(class_hist)},
        "all_ok": bool(len(lines) == 40 and all_rank3 and total == 1600
                       and dim_hist == {"3": 64, "4": 1536}
                       and batch_hist == {"0": 576, "1": 768, "2": 256}
                       and diag_count == 0),
    }


def rational_negative_control_report():
    P = [[1, 2, -1, 2], [1, -1, 2, -2], [1, 2, 0, 1]]
    Q = [[-2, 0, -1, -1], [-2, 0, -2, -2], [0, 0, -1, 1]]
    Wstd = geometry_W_std_basis()
    Qt = mat_transpose(Q)
    Ns = [mat_mul(mat_mul(P, B), Qt) for B in Wstd]
    image_dim = rank_q([[x for row in N for x in row] for N in Ns])
    found = []
    seen = set()
    for coeffs in product(range(-4, 5), repeat=4):
        if all(v == 0 for v in coeffs):
            continue
        M = [[sum(coeffs[t] * Ns[t][i][j] for t in range(4))
              for j in range(3)] for i in range(3)]
        if rank_q(M) != 1:
            continue
        piv = None
        for i in range(3):
            for j in range(3):
                if M[i][j] != 0:
                    piv = (i, j)
                    break
            if piv is not None:
                break
        pr, pc = piv
        u = [Fraction(M[i][pc]) for i in range(3)]
        v = [Fraction(M[pr][j]) / Fraction(M[pr][pc]) for j in range(3)]
        iu = next(i for i, x in enumerate(u) if x != 0)
        un = tuple(x / u[iu] for x in u)
        iv = next(j for j, x in enumerate(v) if x != 0)
        vn = tuple(x / v[iv] for x in v)
        key = (un, vn)
        if key not in seen:
            seen.add(key)
            found.append((M, un, vn, coeffs))
    left_lines = sorted(set(f[1] for f in found))
    right_lines = sorted(set(f[2] for f in found))
    left_rank = rank_q([list(u) for u in left_lines])
    right_rank = rank_q([list(v) for v in right_lines])
    d3_present = False
    for combo in combinations(range(len(found)), 3):
        U = [list(found[t][1]) for t in combo]
        V = [list(found[t][2]) for t in combo]
        if rank_q(U) == 3 and rank_q(V) == 3:
            d3_present = True
            break
    images_rank = rank_q([[x for row in f[0] for x in row] for f in found])
    return {
        "P": [[str(x) for x in row] for row in P],
        "Q": [[str(x) for x in row] for row in Q],
        "P_rank": rank_q(P),
        "Q_rank": rank_q(Q),
        "image_dim": image_dim,
        "coefficient_tuples_cap": 6561,
        "distinct_rank_one_factor_pairs_found": len(found),
        "left_factor_span_rank": left_rank,
        "right_factor_span_rank": right_rank,
        "all_rank_one_images_span_rank": images_rank,
        "three_independent_rank_one_matrices_found": bool(images_rank == 3),
        "diagonal_3space_present_in_scanned_grid": bool(d3_present),
        "ok": bool(rank_q(P) == 3 and rank_q(Q) == 3 and image_dim == 4
                   and len(found) > 0 and left_rank == 2 and right_rank == 2
                   and images_rank == 3 and not d3_present),
    }


# ---------------------------------------------------------------------------
# Report 8: verdict ledger and discrepancy register
# ---------------------------------------------------------------------------

def verdict_ledger_report():
    entries = [
        {
            "id": "C01",
            "component": "target conclusion Q(T_pauli)=2 over C/Q",
            "verdict": "confirmed",
            "evidence": "three independent symbolic proofs audited; box <2>_4 <= T_pauli and no <3>_4 <= T_pauli recomputed; all three committed results agree.",
        },
        {
            "id": "C02",
            "component": "slice-space normal form M_2(C) tensor I_2 via explicit left-right/conjugation matrices",
            "verdict": "confirmed",
            "evidence": "Q0^T S_c Q1s=2(X_c x I2) (det 4,-4); P^{-1} M_a P=I2 x rho_a (det P=-4); M_c CZ=W_c and K W_i=T_i K (det K=4); all verified exactly.",
        },
        {
            "id": "C03",
            "component": "Pauli slice-space rank spectrum {0,2,4} and det = +-Delta^2; no rank-1 or rank-3",
            "verdict": "confirmed",
            "evidence": "symbolic det(B)=det(X)^2, 8 nonzero 3x3 minors all divisible by detX, cross-block 2x2 minors X_ab^2; grid tallies 1/32/48; GF(3),GF(5),GF(7) closed forms match.",
        },
        {
            "id": "C04",
            "component": "q2_proof 2x2 orthogonality lemma and diagonal-compression Lemma 3",
            "verdict": "confirmed",
            "evidence": "elementary proof audited; F2 729-assignment check gives 3 good all-cross-zero (0 exceptions); F3 projective-line check 4096 assignments 0 exceptions; factor identity verified.",
        },
        {
            "id": "C05",
            "component": "q2_proof Case A (dim W=3) and Case B (dim W=4) elimination",
            "verdict": "confirmed",
            "evidence": "60 valid label patterns (24 zero/36 nonzero), every one has singleton label; compression ranks example [3,2,2,2]; Sylvester lower bound 2; Case B normal form + Lemma 3 closes.",
        },
        {
            "id": "C06",
            "component": "q2_adv rank-one collinearity for dim B=4 and dim B=3 rank(R)=2",
            "verdict": "confirmed",
            "evidence": "delta 9x9 pairing rank 3 recomputed; collinearity argument audited step-by-step; independent exact check of the implied rank<=2 contradiction.",
        },
        {
            "id": "C07",
            "component": "q2_adv dim B=3 rank(R)=1 support-partition classification and 72-case affine-coset obstruction",
            "verdict": "confirmed",
            "evidence": "support triples 60 (24 of (1,1,1), 36 of (2,1,1)); ratio roots {+1,-1,+i,-i} by pair; independent Q(i) enumeration of 72 configurations gives all-invertible coset distribution {2:72}, total 144, exactly at singleton-block indices; coset determinant rule verified.",
        },
        {
            "id": "C08",
            "component": "geometry_compression rank-3 compression no-go (Theorem 2), GF(3) 1600-class certificate, rational negative control",
            "verdict": "confirmed",
            "evidence": "symbolic kernel/image case proof audited; independent GF(3) enumeration 40 lines/1600 classes, dim hist {3:64,4:1536}, batch hist {0:576,1:768,2:256}, D3-type count 0; rational negative control image dim 4, factor spans rank 2, no D3-type triple.",
        },
        {
            "id": "C09",
            "component": "certified <2>_4 <= T_pauli lower bound and no <3>_4 <= T_pauli upper bound",
            "verdict": "confirmed",
            "evidence": "box A={0,1}, B={0,2}, C=D={0,3} contains exactly (0,0,0,0) and (1,2,3,3) with +1; contraction equals <2>_4; flattening ranks force rank-3 local maps; upper bound closed by all three routes.",
        },
        {
            "id": "C10",
            "component": "relation to committed Q(T_trivial)=2, interval change Q(T_pauli) [2,3] -> 2, and preserved Q~ gap",
            "verdict": "confirmed",
            "evidence": "committed R17K4-08 text confirms Q(T_trivial)=2 and Q(T_pauli) in [2,3]; new value 2 inside and strictly improves upper bound; exact cube 729>432 proves 9/2^{4/3}>3 so strict single-copy/asymptotic gap 2<Q~; asymptotic interval unchanged.",
        },
        {
            "id": "C11",
            "component": "q2_adv C13/D1 statement that q2_proof was uncommitted at its audit time",
            "verdict": "qualified",
            "evidence": "historical snapshot statement was accurate for the uncommitted branch; at base 2bbe63a q2_proof is committed (prefix R18Q2P-, 11 claims, 10 checks) and all three conclusions agree; reconciliation is now complete.",
        },
        {
            "id": "C12",
            "component": "field scope and coordinate conventions across the three targets",
            "verdict": "qualified",
            "evidence": "all three prove over C/Q; geometry additionally states GF(p), p!=2, which is supported since its Theorem 2 proof works over any field and det P=-4 is invertible for p!=2; char 2 and other cocycles are not covered.",
        },
        {
            "id": "C13",
            "component": "q2_adv D4 attribution for Q(M_2)<=3 and R(M_2)=7",
            "verdict": "qualified",
            "evidence": "conclusion Q(M_2)<=3 stands; Strassen 1969 gives the 7-term algorithm (upper bound <=7) while exact rank 7 / border rank 7 lower bound is later or can be replaced by the self-contained slice-space lower bound R(M_2)>=5; ordinary Q(M_2)=3 and asymptotic Q~(MM_2)=4 are distinct and consistent.",
        },
        {
            "id": "C14",
            "component": "literal raw-basis equality of the Pauli slice space with M_2(C) tensor I_2",
            "verdict": "refuted",
            "evidence": "exact membership/rank tests: S_0 not in span(I2 tensor E_ij); I2 tensor X not in span(M2 tensor I2); combined spans have rank >4. Targets correctly claim only left-right/conjugation equivalence.",
        },
        {
            "id": "C15",
            "component": "naive inference 'every individual A_p singular => the 3-dimensional span is singular'",
            "verdict": "refuted",
            "evidence": "exact counterexample A0=[[1,0],[0,0]], A1=[[0,1],[0,0]], A2=[[0,0],[1,0]] has ranks (1,1,1), span rank 3, sum determinant -1 rank 2; not used by committed q2_proof or geometry_compression proofs.",
        },
        {
            "id": "C16",
            "component": "exact coherent Q~(T_pauli), Q~(T_trivial) and equality inside [9/2^{4/3},4]",
            "verdict": "open",
            "evidence": "none of the three targets determines Q~; committed lower 9/2^{4/3} and upper 4 remain; only single-copy Q(T_pauli)=2 is settled.",
        },
        {
            "id": "C17",
            "component": "characteristic 2, general finite fields/cocycles and higher-dimensional compression classifications",
            "verdict": "open",
            "evidence": "char-2 trace/H degeneracy and trivialized phase omega; geometry's GF(3) certificate is finite; other cocycles, OA+- and general D3-type compressions remain open.",
        },
        {
            "id": "C18",
            "component": "machine/formal line-by-line verification of the symbolic case proofs",
            "verdict": "open",
            "evidence": "this audit verifies symbolic steps manually and recomputes all finite exact certificates; no proof assistant formalization exists in the committed lanes.",
        },
        {
            "id": "C19",
            "component": "notation/typography defects in target notes",
            "verdict": "qualified",
            "evidence": "geometry_compression writes lambda in ((k^3)^*)^* while applying it to vectors e_p in k^3 (intended lambda in (k^3)^*); q2_adv manifest/notes retain historical uncommitted-sibling wording; no mathematical defect.",
        },
    ]
    counts = {"confirmed": 0, "qualified": 0, "refuted": 0, "open": 0}
    for e in entries:
        counts[e["verdict"]] += 1
    return {
        "entries": entries,
        "counts": counts,
        "expected_counts": {"confirmed": 10, "qualified": 4,
                            "refuted": 2, "open": 3},
        "all_ok": bool(counts == {"confirmed": 10, "qualified": 4,
                                  "refuted": 2, "open": 3}),
    }


def discrepancy_register():
    return [
        {
            "id": "AUD-D01",
            "target": "round18_geometry_compression/notes.md Section 4",
            "finding": "writes lambda in ((k^3)^*)^*, a double dual element, while applying lambda(e_p)=1 to basis vectors e_p in the D-output k^3; the intended object is lambda in (k^3)^*.",
            "severity": "notation only; functional with lambda(e_p)=1 exists over every field",
        },
        {
            "id": "AUD-D02",
            "target": "round18_q2_adv/notes.md D4",
            "finding": "cites Strassen 1969 for tensor rank of M_2 equal to 7; Strassen 1969 supplies a 7-multiplication decomposition (R(M_2)<=7), while the matching lower bound is later (border-rank 7) or is replaced here by the self-contained slice-space bound R(M_2)>=5.",
            "severity": "provenance qualification; conclusion Q(M_2)<=3 stands; Q(M_2)=3 (ordinary) is distinct from Q~(MM_2)=4 (asymptotic, WZ Theorem 4.22)",
        },
        {
            "id": "AUD-D03",
            "target": "q2_proof vs q2_adv Pauli basis conventions",
            "finding": "q2_proof uses phi(e1)=Z, phi(e2)=X, phi(e3)=ZX; q2_adv uses P1=X, P2=Z, P3=XZ. Both satisfy the same cocycle alpha=(-1)^{a1*b2} (up to sign gauge on odd elements/bit labels); all 16 products verified in each convention.",
            "severity": "convention only; both valid and equivalent for Q(T_pauli)",
        },
        {
            "id": "AUD-D04",
            "target": "slice matrices used by q2_proof/q2_adv vs geometry_compression",
            "finding": "q2_proof/q2_adv use S_c with (S_c)_{a,b}=omega(a,b) delta_{a^b,c}; geometry uses A-slice matrices M_a with (M_a)_{b,c}=omega(a,b) delta_{a^b,c}. They are different matrix-coordinate spaces but both are 4-dimensional, left-right equivalent to M_2 tensor I_2, and both have rank spectrum {0,2,4}; both verified separately.",
            "severity": "coordinate clarification only",
        },
        {
            "id": "AUD-D05",
            "target": "round18_q2_adv notes C13/D1 and manifest notes",
            "finding": "records sibling q2_proof as uncommitted at audit time; at base 2bbe63a q2_proof is committed and its conclusions match q2_adv and geometry_compression. Reconciliation is now complete; the historical snapshot wording remains accurate for its time.",
            "severity": "resolved by this audit",
        },
        {
            "id": "AUD-D06",
            "target": "round17_k4_subrank/claims.tsv ids",
            "finding": "rows use bare ids '01'..'18' while notes/other targets refer to R17K4-07/R17K4-08; labels are the same claims.",
            "severity": "labeling only",
        },
        {
            "id": "AUD-D07",
            "target": "committed Q~ lower bounds",
            "finding": "R17K4-08 records Q~ in [sqrt5,4]; R17PAULI-05/16 give the stronger lower bound 9/2^{4/3} > sqrt5, and geometry_compression cites [(729/16)^(1/3),4]. All compatible; strongest committed lower bound is 9/2^{4/3}; exact cube certificate 729>432 proves it exceeds 3.",
            "severity": "compatible interval bookkeeping",
        },
        {
            "id": "AUD-D08",
            "target": "geometry_compression Theorem 2 statements",
            "finding": "the theorem statement assumes char(k)!=2 for W_std, while the kernel/image proof itself is characteristic-independent; char!=2 is used only to transfer W_pauli to W_std via det P=-4. Conservative hypothesis, not an error.",
            "severity": "scope clarification only",
        },
    ]


def open_questions():
    return {
        "open_problems": [
            "Exact coherent Q~(T_pauli) and Q~(T_trivial) inside [9/2^{4/3},4], and whether they are equal; non-monomial coherent bounds remain open.",
            "Characteristic 2 (where omega trivializes and the trace pairing/H degenerate), and arbitrary finite fields/cohomology classes/cocycles beyond the Pauli and alternating twists.",
            "Extension of the rank-3 compression obstruction classification to larger fields/dimensions and to other catalog tensors (OA_plus, OA_minus, K_4, D4/Q8).",
            "Whether a normalized, restriction-monotone regularized geometric invariant can separate T_trivial from T_pauli (minrank fails monotonicity; no new spectral point found).",
            "Formal proof-assistant verification or independent line-by-line human review of the three symbolic case arguments and the 72-case reduction exhaustiveness.",
            "Computational complexity consequences (omega>2, Q~(MM_2)=4 vs Q~ of T tensors) remain conditional/open as recorded by committed sibling lanes.",
        ],
        "residual_risks": [
            "The three symbolic proofs were audited manually; finite certificates cannot replace review of the symbolic reductions.",
            "The q2_adv 72-case enumeration is exhaustive only given its structural reductions (support disjointness, scale invariance, degree-2 ratio roots); those reductions were audited but not formalized.",
            "All target proof values are for single-copy Q over characteristic zero; no asymptotic or char-2 conclusion follows.",
            "primary literature verification was bounded to CVZ v3 HTML/abstract, WZ 2025 PDF and Strassen 1987 bibliographic metadata; the Strassen 1987 original paper was not fetched.",
            "Target lane snapshots in this audit refer to base 2bbe63a; future target edits would require re-audit.",
        ],
    }
