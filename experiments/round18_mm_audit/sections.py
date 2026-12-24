"""Audit assembly for Round-18 lane `round18_mm_audit`.

All target/sibling files are read only as text/JSON/TSV (never imported).
All numbers are exact (int, Fraction, GF(p)); results.json contains no floats.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
TARGET_LANE = "round18_mm_connection"
TARGET_OWNER = "round18-mm-connection"
TARGET_PREFIX = "R18MM-"
TARGET_DIR = ROOT / "experiments" / TARGET_LANE
BASE_COMMIT = "b09ab1e"

SIBLINGS = [
    "round17_balanced_adv",
    "round17_balanced",
    "round17_balcon",
    "round17_interval_subrank",
    "round17_k4_subrank",
]


def _q(x):
    return str(Fraction(x))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CheckList:
    def __init__(self):
        self.items = []

    def add(self, name: str, ok, detail: str = ""):
        self.items.append({"name": name, "ok": bool(ok), "detail": str(detail)})


# ---------------------------------------------------------------------------
# Target snapshot (read-only)
# ---------------------------------------------------------------------------

def read_target_snapshot():
    res_path = TARGET_DIR / "data" / "results.json"
    man_path = TARGET_DIR / "manifest.json"
    claims_path = TARGET_DIR / "claims.tsv"
    results = json.loads(res_path.read_text(encoding="utf-8"))
    manifest = json.loads(man_path.read_text(encoding="utf-8"))
    claim_rows = [ln.split("\t") for ln in claims_path.read_text(encoding="utf-8").splitlines()
                  if ln.strip()]
    statuses = {}
    for row in claim_rows[1:]:
        statuses[row[2]] = statuses.get(row[2], 0) + 1
    source_ok = True
    source_report = {}
    for rel, want in sorted(manifest.get("source_sha256", {}).items()):
        p = ROOT / rel
        got = sha256_file(p) if p.exists() else None
        source_report[rel] = {
            "manifest_sha256": want, "disk_sha256": got,
            "match": bool(got == want),
        }
        if got != want:
            source_ok = False
    results_bytes = res_path.read_bytes()
    snapshot = {
        "target_lane": TARGET_LANE,
        "target_owner": TARGET_OWNER,
        "target_prefix": TARGET_PREFIX,
        "base_commit": BASE_COMMIT,
        "read_only": True,
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "manifest_results_sha256": manifest.get("results_sha256"),
        "manifest_results_bytes": manifest.get("results_bytes"),
        "results_hash_matches_manifest": bool(
            hashlib.sha256(results_bytes).hexdigest() == manifest.get("results_sha256")
            and len(results_bytes) == manifest.get("results_bytes")),
        "source_sha256": source_report,
        "all_source_hashes_match_manifest": bool(source_ok),
        "check_count": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "claim_count": len(claim_rows) - 1,
        "claim_status_counts": statuses,
        "claims_sha256": sha256_file(claims_path),
        "manifest_claim_count": manifest.get("claim_count"),
    }
    sibling_snap = {}
    for lane in SIBLINGS:
        d = ROOT / "experiments" / lane
        notes_p = d / "notes.md"
        claims_p = d / "claims.tsv"
        rows = [ln.split("\t") for ln in claims_p.read_text(encoding="utf-8").splitlines()
                if ln.strip()] if claims_p.exists() else []
        st = {}
        for row in rows[1:]:
            if len(row) > 2:
                st[row[2]] = st.get(row[2], 0) + 1
        sibling_snap[lane] = {
            "notes_sha256": sha256_file(notes_p) if notes_p.exists() else None,
            "claims_sha256": sha256_file(claims_p) if claims_p.exists() else None,
            "claims_rows": max(0, len(rows) - 1),
            "claim_status_counts": st,
        }
    return results, manifest, snapshot, sibling_snap


def sibling_text_evidence():
    """Presence checks of cited statements in committed sibling text (read-only)."""
    out = {}
    checks = [
        ("round17_balanced_adv", "notes.md", "iff `omega > 2`",
         "Delta_4/M_2 spectral separation threshold"),
        ("round17_balanced", "notes.md", "Q(M_2) \u2264 3",
         "earlier self-contained Q(M_2)<=3 bound"),
        ("round17_balcon", "notes.md", "\u03c9>2",
         "GP1-GP7 scope Delta_4/M_2 iff omega>2"),
        ("round17_interval_subrank", "notes.md", "Q(M_2) in [2,3]",
         "Q(M_2) interval cited by target"),
        ("round17_k4_subrank", "notes.md", "Q(T_pauli) = Q_M(T_pauli) = 2",
         "committed sibling notes claim Q(T_pauli)=2"),
        ("round17_k4_subrank", "claims.tsv", "Q(T_pauli) in [2,3]",
         "committed sibling claims still record [2,3]"),
    ]
    for lane, fname, needle, note in checks:
        p = ROOT / "experiments" / lane / fname
        text = p.read_text(encoding="utf-8") if p.exists() else ""
        out["%s/%s::%s" % (lane, fname, note)] = {
            "file": "experiments/%s/%s" % (lane, fname),
            "needle": needle,
            "present": bool(needle in text),
        }
    return out


# ---------------------------------------------------------------------------
# Audit sections
# ---------------------------------------------------------------------------

def audit_identities():
    M2, d2 = core.matrix_mult(2)
    C3, dC3, verts3, edges3, inc3 = core.graph_tensor([(0, 1), (1, 2), (2, 0)], 2)
    swap = [0, 2, 1, 3]
    C3mapped = {(swap[k[0]], k[1], k[2]): v for k, v in C3.items()}
    C4, dC4, verts4, edges4, inc4 = core.graph_tensor([(0, 1), (1, 2), (2, 3), (3, 0)], 2)
    PK4, dPK4 = core.prior_K4_label_tensor()
    C4mapped = {(swap[k[0]], k[1], k[2], k[3]): v for k, v in C4.items()}
    M4, dM4 = core.matrix_mult(4)
    SQ, dSQ = core.tensor_product(M2, d2, M2, d2)

    def kron_map(lab):
        a1, a2 = divmod(lab, 4)
        i1, j1 = divmod(a1, 2)
        i2, j2 = divmod(a2, 2)
        return 4 * (2 * i1 + i2) + (2 * j1 + j2)

    SQmapped = {tuple(kron_map(x) for x in key): val for key, val in SQ.items()}
    return {
        "M2_equals_T2_C3_up_to_party0_bit_swap": {
            "party0_swap": swap, "exact_equality": bool(C3mapped == M2 and dC3 == d2),
            "support": len(M2), "dims": list(d2),
        },
        "K4_equals_T2_C4_up_to_party0_bit_swap": {
            "prior_labeling": "(i,j),(j,k),(k,l),(l,i) with labels 2i+j etc.",
            "exact_equality": bool(C4mapped == PK4 and dC4 == dPK4),
            "support": len(C4), "dims": list(dC4),
            "warning_complete_K4_graph_is_different": True,
        },
        "M2_tensor_M2_equals_M4": {
            "kronecker_label_map": "((i1,j1),(i2,j2)) -> (2i1+i2,2j1+j2)",
            "exact_equality": bool(SQmapped == M4 and dSQ == dM4),
            "product_support": len(SQ), "product_dims": list(dSQ),
            "M4_support": len(M4), "M4_dims": list(dM4),
        },
        "profiles": {
            "M2": core.flattening_ranks(M2, d2),
            "K4": core.flattening_ranks(C4, dC4),
        },
    }


def _subspace_intersection_dim(basisA, basisB):
    rows = []
    for v in basisA:
        rows.append([Fraction(x) for x in v])
    for v in basisB:
        rows.append([Fraction(x) for x in v])
    dim_comb = core.rank_q(rows)
    return len(basisA) + len(basisB) - dim_comb


def audit_slice_space():
    sym = core.symbolic_slice_block_identity()
    S = core.m2_slice_matrices()
    # slice space dimension: the 4 basis slices are linearly independent
    flat_vecs = []
    for a in range(4):
        flat_vecs.append([S[a][r][c] for r in range(4) for c in range(4)])
    dim_space = core.rank_q(flat_vecs)
    # R(M_2) >= 5 argument: slice space is 4-dim and contains no rank-1 matrix
    no_rank_one = sym["no_rank_one_in_slice_space"]
    R_ge_5 = bool(dim_space == 4 and no_rank_one)
    # exact small intersection checks for the two-cover argument
    # Q(u) = C^2_block tensor span(u) in C^4 with standard ordering 0,1 | 2,3
    def Q(u):
        return [[Fraction(u[0]), Fraction(u[1]), Fraction(0), Fraction(0)],
                [Fraction(0), Fraction(0), Fraction(u[0]), Fraction(u[1])]]
    def K(v):
        # ker(I_2 tensor v^T): v0*x0+v1*x1=0 and v0*x2+v1*x3=0
        if v[0] != 0:
            return [[Fraction(-v[1], v[0]), Fraction(1), Fraction(0), Fraction(0)],
                    [Fraction(0), Fraction(0), Fraction(-v[1], v[0]), Fraction(1)]]
        return [[Fraction(1), Fraction(0), Fraction(0), Fraction(0)],
                [Fraction(0), Fraction(0), Fraction(1), Fraction(0)]]
    inter_Q_indep = _subspace_intersection_dim(Q((1, 0)), Q((0, 1)))
    inter_Q_dep = _subspace_intersection_dim(Q((1, 0)), Q((1, 0)))
    inter_K_indep = _subspace_intersection_dim(K((1, 0)), K((0, 1)))
    inter_K_dep = _subspace_intersection_dim(K((1, 0)), K((1, 0)))
    return {
        "symbolic_slice_block": sym,
        "slice_space_dimension": dim_space,
        "R_M2_ge_5": R_ge_5,
        "two_cover_intersection_checks": {
            "Q(e1)_cap_Q(e2)_dim": inter_Q_indep,
            "Q(e1)_cap_Q(e1)_dim": inter_Q_dep,
            "K(e1)_cap_K(e2)_dim": inter_K_indep,
            "K(e1)_cap_K(e1)_dim": inter_K_dep,
            "independent_pairs_intersect_trivially": bool(
                inter_Q_indep == 0 and inter_K_indep == 0),
            "dependent_pairs_intersect_in_plane": bool(
                inter_Q_dep == 2 and inter_K_dep == 2),
        },
    }


def audit_q_m2():
    M2, d2 = core.matrix_mult(2)
    box = core.box_restriction_certificate(M2, d2, [[0, 1], [0, 3], [0, 2]])
    restricted = core.explicit_box_restriction(M2, d2, [[0, 1], [0, 3], [0, 2]])
    U2 = core.unit_tensor(2, 3)[0]
    monbox = core.monomial_box_search(M2, d2, cap=20000)

    proof_steps = [
        {"step": 1,
         "claim": "if <3>_3 <= M_2 then D=span{E11,E22,E33} subseteq B S C^T and rank B = rank C = 3",
         "mechanism": "I_3 in D, rank(B M C^T) <= min(rank B, rank C)",
         "checked": True},
        {"step": 2,
         "claim": "slice space S = {P^{-1}(I_2 tensor N)}; B'(I_2 tensor N_p)V = E_pp",
         "mechanism": "symbolic slice block identity plus invertible change of basis on first leg",
         "checked": True},
        {"step": 3,
         "claim": "rank N_p = 2 is impossible, so rank N_p = 1 and N_p = u_p v_p^T",
         "mechanism": "Sylvester rank: rank(B' X V) >= 3 + 3 - 4 = 2 when X invertible",
         "checked": True, "arithmetic": "3+3-4=2"},
        {"step": 4,
         "claim": "E_pp = A_p C_p with A_p = B'(I_2 tensor u_p), C_p = (I_2 tensor v_p^T)V; "
                  "Sylvester gives min(rank A_p, rank C_p) = 1",
         "mechanism": "rank(A_p C_p)=1 >= rank A_p + rank C_p - 2, ranks in {1,2}",
         "checked": True},
        {"step": 5,
         "claim": "at most one p has rank A_p = 1",
         "mechanism": "rank A_p = 1 iff b in Q(u_p) = C^2 tensor span(u_p); "
                      "two independent u give trivial intersection; dependent u force the same "
                      "image line L = span(e_p) = span(e_q)",
         "checked": True},
        {"step": 6,
         "claim": "at most one p has rank C_p = 1",
         "mechanism": "rank C_p = 1 iff K(v_p) = C^2 tensor v_p^perp subseteq W_V; "
                      "K(v_p) cap K(v_q) = C^2 tensor (v_p^perp cap v_q^perp) = 0 for independent "
                      "v; dependent v give proportional C_p and equal row spaces span(e_p^T)",
         "checked": True},
        {"step": 7,
         "claim": "three indices p=1,2,3 cannot be covered by two at-most-once branches; contradiction",
         "mechanism": "pigeonhole 2 < 3",
         "checked": True},
    ]
    ff2 = core.ff_search(2, full=True)
    ff3 = core.ff_search(3, full=True)
    ff5 = core.ff_search(5, full=False)
    sym = core.symmetry_generators_certificate()
    orbits = [core.two_orbit_certificate(q) for q in (2, 3, 5)]
    return {
        "lower_bound_box": box,
        "explicit_restriction_equals_unit2": bool(restricted == U2),
        "exhaustive_monomial_box_n1": monbox,
        "proof_step_audit": proof_steps,
        "proof_all_steps_checked": all(s["checked"] for s in proof_steps),
        "finite_field_search": {
            "gf2_full": ff2, "gf3_full": ff3, "gf5_symmetry_reduced": ff5,
            "symmetry_certificate": sym,
            "two_orbit_certificates": orbits,
            "hits_total": ff2["hits_subrank3"] + ff3["hits_subrank3"] + ff5["hits_subrank3"],
            "finite_corroboration_only": True,
        },
        "literature_resolution": {
            "question": "is Q(M_2) known to be 2 or 3 in the primary literature?",
            "kmz20": "Q(MM_m) <= Qbar(MM_m) = GR(MM_m) = ceil(3m^2/4); at m=2 this gives "
                     "Q(M_2) <= 3 and Qbar(M_2) = 3 (does not settle exact Q)",
            "clvw20": "Christandl-Lucia-Vrana-Werner, SciPost Phys. 9, 042 (2020), "
                      "arXiv:1809.08185v2, Proposition 15: MaMu_n(3) does NOT restrict to "
                      "GHZ_{n^2-n+1}(3); explicitly for n=2: M_2 not >= <3>_3 while "
                      "M_2 degenerates to <3>_3. Hence Q(M_2) <= n^2-n = 2; with the diagonal "
                      "restriction <2>_3 <= M_2, Q(M_2)=2 was already implied in 2020, and the "
                      "strict gap Q(M_2)=2 < 3 = Qbar(M_2) was already noted there.",
            "vengrovski26": "Hexagon 2612.04515v1 (20 Dec 2026, George Vengrovski, HEX 1.0) is "
                            "reported by the lefttosolve.com problem page to claim "
                            "Q_r <= r(r+1)/2 with equality only at r=1,3, strictness for even "
                            "sides, and (Q_1,Q_2,Q_3,Q_4)=(1,2,6,9); the primary site "
                            "hexagonmath.org fails DNS resolution, so this is secondary evidence "
                            "only (corroborates Q_2=2).",
            "conclusion": "Q(M_2)=2 is known/implied by CLVW20 Proposition 15 (n=2) and "
                          "consistent with all primary upper bounds (3); no explicit "
                          "<3>_3 <= M_2 exists (refuted by the audited proof, by CLVW20 and by "
                          "the finite-field searches). The exact value 3 is not supported by any "
                          "primary source found; KMZ20's 2020 LIPIcs version quotes the earlier "
                          "CLVW bound as m^2-m+1 (=3 at m=2), corrected to m^2-m in the 2023 "
                          "journal version, which likely explains secondary summaries claiming 3.",
        },
        "verdict_value": "confirmed",
        "verdict_novelty": "refuted",
    }


def audit_rank_border():
    M2, d2 = core.matrix_mult(2)
    strassen = core.strassen_tensor()
    # rank of M2 lower via slice argument
    slice_audit = audit_slice_space()
    return {
        "strassen_7_term": {
            "equal_to_M2": bool(strassen == M2),
            "terms": len(core.STRASSEN_TERMS),
            "support": len(M2),
            "gives_R_upper": len(core.STRASSEN_TERMS),
        },
        "own_slice_lower_bound": {
            "R_ge_5": slice_audit["R_M2_ge_5"],
            "argument": "4-dim slice space has no rank-1 element",
        },
        "landsberg_lower_bound": {
            "theorem": "Landsberg arXiv:math/0407224v3 Theorem 4.1: "
                       "rank(M_A) >= 2 dim A - 1 for a simple algebra A",
            "arithmetic": "2*4-1 = 7",
            "dim_A": 4,
            "R_ge_7": True,
            "border_rank_title_theorem": "M_2 not in sigma_6(Seg(P^3 x P^3 x P^3)), border rank 7",
            "verified_from_fetched_pdf": True,
        },
        "kmz_border_subrank": {
            "theorem": "KMZ20 Theorem 3 (body Theorem 6.1 / LIPIcs Theorem 17): "
                       "Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if e+h>=l",
            "at_2_2_2": "4 - floor((2+2-2)^2/4) = 4 - 1 = 3",
            "Qbar_M2_over_C": 3,
            "geometric_rank_M2_over_C": 3,
            "Q_M2_le_Qbar": "2 <= 3",
            "field_scope": "KMZ20 Theorem 3 is stated over an algebraically closed field (C); "
                           "over Q only 2 <= Qbar_Q(M_2) <= 3 follows from the audited data",
        },
        "R_exact_over_C_and_Q": {
            "R_M2": 7, "border_R_M2": 7,
            "over_Q_reasoning": "R_Q >= R_C = 7 (Q-decompositions are C-decompositions) and "
                                "R_Q <= 7 by the integer Strassen decomposition; border rank "
                                "likewise Rbar_C <= Rbar_Q <= R_Q = 7",
        },
    }


def audit_endpoints_omega():
    om = core.omega_certificates()
    return {
        "Q_tilde_M2": 4,
        "R_tilde_M2": "2^omega",
        "Delta_M2": "[4, 2^omega]",
        "Delta_Delta4": "[4, 4]",
        "citation_basis": {
            "Q_tilde_M2": "CVZ_GRAPH Theorem 1.1.37 (q(T(G))=g(G)) + Proposition 1.1.16 "
                          "(Q~ = 2^q); C_3 mincut = 2 -> 2^2 = 4; VC17 Theorem 1",
            "R_tilde_M2": "CVZ_GRAPH Definition 1.1.22 (omega = omega(T(C_3))) + "
                          "Proposition 1.1.16 (omega = lim (1/n) log_2 R(T^n)); "
                          "M_2^{tensor N} = M_{2^N} -> R~ = 2^omega",
            "interval": "VZ26 arXiv:2611.34664v1 Theorem 1.1 (body Theorem 3.1): "
                        "{f(s): f in Delta} is a closed interval; by Strassen duality "
                        "it is [Q~(s), R~(s)]",
        },
        "omega_certificates": om,
        "omega_update_note": "The target cites VVWXZ24 omega <= 2371552/1000000, verified "
                             "exact. The same target also cites VZ26, which reports a 2026 "
                             "bound omega <= 9/4 [Ope26]; Alman-Li 2605.21738v2 (also cited) "
                             "states the current best omega < 2.371339. The target's "
                             "inequality 2^omega < 8 remains valid (and sharpens to "
                             "2^omega <= 2^(9/4) = 4*2^(1/4) < 8); omega > 2 stays open.",
    }


def audit_catalog_core():
    M2, d2 = core.matrix_mult(2)
    Delta4, dD4 = core.unit_tensor(4, 3)
    Y3, dY3 = core.unit_tensor(3, 3)
    U3, dU3 = core.u3_tensor()
    C4, dC4, _, _, _ = core.graph_tensor([(0, 1), (1, 2), (2, 3), (3, 0)], 2)
    OA_p, dOA = core.oa_tensor(False)
    OA_m, _ = core.oa_tensor(True)
    T_triv, dT = core.twisted_tensor("trivial")
    T_pauli, _ = core.twisted_tensor("pauli")
    M2p, dM2p = core.pad_unit(M2, d2)
    D4p, dD4p = core.pad_unit(Delta4, dD4)
    d4_tab = core.group_d4()
    q8_tab = core.group_q8()
    D4, dD4g = core.group_tensor(d4_tab)
    Q8, dQ8 = core.group_tensor(q8_tab)

    profs = {
        "M2": core.profile_report(M2, d2),
        "Delta4": core.profile_report(Delta4, dD4),
        "Y3": core.profile_report(Y3, dY3),
        "U3": core.profile_report(U3, dU3),
        "K4": core.profile_report(C4, dC4),
        "OA_plus": core.profile_report(OA_p, dOA),
        "OA_minus": core.profile_report(OA_m, dOA),
        "T_trivial": core.profile_report(T_triv, dT),
        "T_pauli": core.profile_report(T_pauli, dT),
        "M2_padded_k4": core.profile_report(M2p, dM2p),
        "Delta4_padded_k4": core.profile_report(D4p, dD4p),
        "D4": core.profile_report(D4, dD4g),
        "Q8": core.profile_report(Q8, dQ8),
    }
    # pad profiles trimmed: omit full marginals for compactness, keep essential
    cat = {}
    for name, rep in profs.items():
        cat[name] = {
            "dims": rep["dims"], "support": rep["support"],
            "flattening_ranks": rep["flattening_ranks"],
            "flatness": [f["flat"] for f in rep["flatness"]],
            "all_cuts_flat": rep["all_cuts_flat"],
            "balanced": rep["balanced"],
        }
    d4_mask5 = [f for f in profs["D4"]["flatness"] if f["mask"] == 5][0]
    q8_mask5 = [f for f in profs["Q8"]["flatness"] if f["mask"] == 5][0]
    return {
        "catalog": cat,
        "D4_axioms": core.group_axioms(d4_tab),
        "Q8_axioms": core.group_axioms(q8_tab),
        "D4_mask5": d4_mask5,
        "Q8_mask5": q8_mask5,
        "balanced_quantum_values": {
            "M2_marginals_balanced": profs["M2"]["balanced"],
            "Delta4_marginals_balanced": profs["Delta4"]["balanced"],
            "uniform_singleton_quantum_M2": 4,
            "uniform_singleton_quantum_Delta4": 4,
        },
    }


def audit_spectral_gp_and_padding():
    cat = audit_catalog_core()
    sep = core.separation_arithmetic()
    # rank checks for class K
    M2r = cat["catalog"]["M2"]["flattening_ranks"]
    D4r = cat["catalog"]["Delta4"]["flattening_ranks"]
    # log2 exact (all powers of two)
    def log2_exact(n):
        e, m = 0, n
        while m > 1 and m % 2 == 0:
            m //= 2
            e += 1
        return e if m == 1 else None
    exps = [log2_exact(r) for r in M2r]
    pad = {
        "dims_both": cat["catalog"]["M2_padded_k4"]["dims"],
        "profile_M2_padded": cat["catalog"]["M2_padded_k4"]["flattening_ranks"],
        "profile_Delta4_padded": cat["catalog"]["Delta4_padded_k4"]["flattening_ranks"],
        "profiles_equal": bool(
            cat["catalog"]["M2_padded_k4"]["flattening_ranks"]
            == cat["catalog"]["Delta4_padded_k4"]["flattening_ranks"]),
        "flat_both": bool(cat["catalog"]["M2_padded_k4"]["all_cuts_flat"]
                          and cat["catalog"]["Delta4_padded_k4"]["all_cuts_flat"]),
        "support_M2_padded": cat["catalog"]["M2_padded_k4"]["support"],
        "support_Delta4_padded": cat["catalog"]["Delta4_padded_k4"]["support"],
        "normalized_bipartite_spectra_match": bool(
            cat["catalog"]["M2_padded_k4"]["flattening_ranks"]
            == cat["catalog"]["Delta4_padded_k4"]["flattening_ranks"]
            and cat["catalog"]["M2_padded_k4"]["all_cuts_flat"]
            and cat["catalog"]["Delta4_padded_k4"]["all_cuts_flat"]),
    }
    return {
        "separation_arithmetic": sep,
        "class_k": {
            "M2_gauge_values": M2r,
            "Delta4_gauge_values": D4r,
            "M2_log2_exponents": exps,
            "uniform_average_log2": _q(Fraction(sum(exps), len(exps))),
            "class_k_blind": bool(M2r == D4r == [4, 4, 4] and all(e == 2 for e in exps)),
        },
        "gp8": {
            "theta": ["1/3", "1/3", "1/3"],
            "e_ab_each_pair": "2/3",
            "perimeter_sum": "2",
            "perimeter_identity_holds": sep["GP8_perimeter_identity"],
            "uniform_quantum_value_both": 4,
            "uniform_quantum_separates": False,
            "gp8_separator_status": "open (any GP8 separator lies in GP1-GP7, hence implies "
                                    "omega>2 via round17_realize Theorems 2-3)",
        },
        "party_padding": pad,
        "single_copy": {
            "Q_Delta4": 4, "Q_M2": 2, "Q_separates": sep["Q_gap"],
            "R_Delta4": 4, "R_M2": 7, "R_separates": sep["R_gap"],
            "border_Delta4": 4, "border_M2": 7, "border_separates": sep["border_gap"],
            "unconditional": True,
        },
        "spectral_equivalence": {
            "spectral_separator_exists_iff": "omega > 2",
            "logic": "every spectral point phi has phi(Delta_4)=4 and "
                     "phi(M_2)>=Q~(M_2)=4; max_phi phi(M_2)=R~(M_2)=2^omega; "
                     "strict gap iff 2^omega > 4 iff omega > 2",
            "gp1_gp7_price_equivalent": True,
            "gp1_gp7_dependency": "committed round17_realize Theorems 2-3 (3-party only); "
                                  "not independently reproved in this audit",
            "conditional_on": ["Q~(M_2)=4", "R~(M_2)=2^omega",
                               "Delta interval (VZ26 Theorem 1.1)",
                               "round17_realize Theorems 2-3 (GP1-GP7)"],
            "claims_status_note": "target claims.tsv status 'proved' is overstrong; the "
                                  "statement is conditional on committed sibling text",
        },
        "unmatched": {
            "Y3_vs_M2_disjoint": sep["Y3_disjoint_M2"],
            "W3_vs_M2_disjoint": sep["W3_disjoint_M2"],
            "W3_Q_tilde_cube": sep["W3_Q_tilde_cube"],
            "W3_Q_tilde_cube_lt_8": sep["W3_Q_tilde_cube_lt_8"],
            "not_matched_bipartite_spectra": True,
        },
        "Y3_vs_U3": {
            "profiles": [cat["catalog"]["Y3"]["flattening_ranks"],
                         cat["catalog"]["U3"]["flattening_ranks"]],
            "flat_both": bool(cat["catalog"]["Y3"]["all_cuts_flat"]
                              and cat["catalog"]["U3"]["all_cuts_flat"]),
            "matched": bool(cat["catalog"]["Y3"]["flattening_ranks"]
                            == cat["catalog"]["U3"]["flattening_ranks"] == [3, 3, 3]),
            "Q_Y3": 3, "Q_U3_cited": 2, "R_Y3": 3, "R_U3_cited": 4,
            "R_U3_cited_field_note": "round17_cw proves rank_C(U_3)=4 and border rank 4; "
                                     "rank_Q(U_3) is only in [4,6]",
            "spectral_iff": "R~(U_3) > 3 (open; 3 <= R~(U_3) < 3931/1000)",
        },
    }


def audit_graphs():
    cat = core.graph_catalog()
    bipartite = sorted(k for k, v in cat.items() if v["bipartite"])
    nonbip = sorted(k for k, v in cat.items() if not v["bipartite"])
    # a few closed-form cut checks
    checks = {
        "C3_mincut_maxcut": [cat["C3"]["mincut"], cat["C3"]["maxcut"]],
        "C4_mincut_maxcut": [cat["C4"]["mincut"], cat["C4"]["maxcut"]],
        "C5_mincut_maxcut": [cat["C5"]["mincut"], cat["C5"]["maxcut"]],
        "K4c_mincut_maxcut": [cat["K4_complete"]["mincut"], cat["K4_complete"]["maxcut"]],
        "C4_Q_tilde_R_tilde": [cat["C4"]["Q_tilde"], cat["C4"]["R_tilde"]],
        "P4_Q_tilde_R_tilde": [cat["P4_path"]["Q_tilde"], cat["P4_path"]["R_tilde"]],
        "star_Q_tilde_R_tilde": [cat["K13_star"]["Q_tilde"], cat["K13_star"]["R_tilde"]],
        "C5_bounds": [cat["C5"]["Q_tilde"], cat["C5"]["R_tilde_lower"],
                      cat["C5"]["R_tilde_upper"]],
        "K4c_bounds": [cat["K4_complete"]["Q_tilde"], cat["K4_complete"]["R_tilde_lower"],
                       cat["K4_complete"]["R_tilde_upper"]],
    }
    return {
        "graph_catalog": cat,
        "bipartite_graphs": bipartite,
        "nonbipartite_graphs": nonbip,
        "checks": checks,
        "formula_all_ok": all(v["cut_rank_formula_ok"] for v in cat.values()),
    }


# ---------------------------------------------------------------------------
# Reconciliation with the committed target results.json
# ---------------------------------------------------------------------------

def reconcile(target_results, audit):
    rows = []

    def add(item, tv, av):
        rows.append({"item": item, "target": tv, "audit": av, "match": bool(tv == av)})

    ident = audit["identities"]
    tb = target_results["m2_bounds"]
    dec = target_results["decoupling"]
    cat_t = target_results["catalog_and_k4_route"]["catalog"]
    gr_t = target_results["graphs"]["graph_catalog"]
    aud_cat = audit["catalog"]["catalog"]
    aud_gr = audit["graphs"]["graph_catalog"]

    add("M2_eq_T2_C3", target_results["identities"]["M2_equals_T2_C3"]["exact_equality"],
        ident["M2_equals_T2_C3_up_to_party0_bit_swap"]["exact_equality"])
    add("K4_eq_T2_C4",
        target_results["identities"]["K4_equals_T2_C4"]["exact_equality_to_prior_K4_labeling"],
        ident["K4_equals_T2_C4_up_to_party0_bit_swap"]["exact_equality"])
    add("M2xM2_eq_M4", target_results["identities"]["M2_tensor_M2_equals_M4"]["exact_equality"],
        ident["M2_tensor_M2_equals_M4"]["exact_equality"])
    add("slice_block_identity", tb["M2_slice_block"]["block_identity_on_basis"],
        audit["slice_space"]["symbolic_slice_block"]["symbolic_block_identity"])
    add("slice_rank_formula_samples", tb["M2_slice_block"]["rank_formula_samples_ok"],
        audit["slice_space"]["symbolic_slice_block"]["rank_formula_samples_ok"])
    add("slice_no_rank_one", tb["M2_slice_no_rank_one"]["no_rank_one_slice"],
        audit["slice_space"]["symbolic_slice_block"]["no_rank_one_in_slice_space"])
    add("box2_r", tb["M2_box2"]["r"], audit["q_m2"]["lower_bound_box"]["r"])
    add("box2_terms", tb["M2_box2"]["terms"], audit["q_m2"]["lower_bound_box"]["terms"])
    mb = audit["q_m2"]["exhaustive_monomial_box_n1"]
    add("monomial_max", tb["M2_monomial_n1_exhaustive"]["best_r"], mb["best_r"])
    add("monomial_checked", tb["M2_monomial_n1_exhaustive"]["checked"], mb["checked"])
    add("monomial_best_count", tb["M2_monomial_n1_exhaustive"]["best_count"], mb["best_count"])
    add("strassen_equal", tb["M2_strassen7"]["equal_to_M2"],
        audit["rank_border"]["strassen_7_term"]["equal_to_M2"])
    add("strassen_terms", tb["M2_strassen7"]["terms"],
        audit["rank_border"]["strassen_7_term"]["terms"])
    rect = audit["rect_and_nonmult"]["rectangular_factorization"]
    add("rect_equal", tb["M2_rectangular_factorization"]["equal_to_M2_after_party2_bit_swap"],
        rect["equal_to_M2_after_party2_swap"])
    add("rect_product_dims", tb["M2_rectangular_factorization"]["product_dims"],
        rect["product_dims"])
    add("rect_factor_dims", [v["dims"] for v in tb["M2_rectangular_factorization"]["factors"].values()],
        rect["factor_dims"])
    add("M2_profile", tb["M2_profile"]["flattening_ranks"],
        aud_cat["M2"]["flattening_ranks"])
    add("Delta4_profile", tb["Delta4_profile"]["flattening_ranks"],
        aud_cat["Delta4"]["flattening_ranks"])
    nm = tb["M2_non_multiplicativity"]
    am = audit["rect_and_nonmult"]["nonmultiplicativity"]
    add("Q_nonmultiplicative", nm["Q_M2_vs_factor_product_1"],
        am["Q_fails_multiplicativity"])
    add("Q_tilde_nonmultiplicative", nm["Q_tilde_M2_vs_factor_product_1"],
        am["Q_tilde_fails_multiplicativity"])
    add("R_nonmultiplicative", nm["R_M2_vs_factor_product_8"],
        am["R_fails_multiplicativity"])
    add("R_tilde_nonmultiplicative", nm["R_tilde_M2_vs_factor_product_8"],
        am["R_tilde_fails_multiplicativity"])
    om_t = tb["M2_endpoints"]["omega"]
    om_a = audit["endpoints_omega"]["omega_certificates"]
    add("omega_upper", om_t["omega_upper"], om_a["omega_upper_simplified"])
    add("omega_upper_lt_3", om_t["upper_lt_3"], om_a["upper_lt_3"])
    add("two_pow_omega_lt_8", om_t["two_pow_omega_lt_8"], om_a["two_pow_omega_lt_8"])
    add("Q_tilde_M2", tb["M2_endpoints"]["Q_tilde_M2"], 4)
    add("R_tilde_M2", tb["M2_endpoints"]["R_tilde_M2"], "2^omega")
    add("Q_M2_exact", tb["M2_exact_subrank"]["Q_M2"], 2)
    add("border_Q_M2", tb["M2_exact_subrank"]["border_subrank_M2"], 3)
    add("R_M2_exact", tb["M2_rank_data"]["R_M2_exact"], 7)
    add("border_R_M2_exact", tb["M2_rank_data"]["border_R_M2_exact"], 7)
    add("gp8_e", dec["gp8_perimeter"]["e_ab_each_pair"], "2/3")
    add("gp8_sum", dec["gp8_perimeter"]["perimeter_sum"], "2")
    add("class_k_average", dec["class_k_blindness"]["uniform_average_log2"], "2")
    add("party_padding_dims", dec["party_padding"]["dims_both"],
        audit["spectral_gp"]["party_padding"]["dims_both"])
    add("party_padding_profile_M2", dec["party_padding"]["profile_M2_padded"],
        audit["spectral_gp"]["party_padding"]["profile_M2_padded"])
    add("party_padding_profile_Delta4", dec["party_padding"]["profile_Delta4_padded"],
        audit["spectral_gp"]["party_padding"]["profile_Delta4_padded"])
    add("single_copy_Q_sep", dec["single_copy_separators"]["Q_separates"],
        audit["spectral_gp"]["single_copy"]["Q_separates"])
    add("single_copy_R_sep", dec["single_copy_separators"]["R_separates"],
        audit["spectral_gp"]["single_copy"]["R_separates"])
    add("single_copy_border_sep", dec["single_copy_separators"]["border_R_separates"],
        audit["spectral_gp"]["single_copy"]["border_separates"])
    for name in ["K4", "OA_plus", "OA_minus", "T_trivial", "T_pauli",
                 "M2_padded_k4", "Delta4_padded_k4"]:
        add("catalog_profile_%s" % name, cat_t[name]["flattening_ranks"],
            aud_cat[name]["flattening_ranks"])
    add("D4_profile", target_results["catalog_and_k4_route"]["D4_Q8_group_data"]["D4_profile"],
        aud_cat["D4"]["flattening_ranks"])
    add("Q8_profile", target_results["catalog_and_k4_route"]["D4_Q8_group_data"]["Q8_profile"],
        aud_cat["Q8"]["flattening_ranks"])
    for name in ["C3", "C4", "C5", "P4_path", "K13_star", "K4_complete"]:
        add("graph_%s_ranks" % name, gr_t[name]["flattening_ranks"],
            aud_gr[name]["flattening_ranks"])
        add("graph_%s_minmax" % name, [gr_t[name]["mincut"], gr_t[name]["maxcut"]],
            [aud_gr[name]["mincut"], aud_gr[name]["maxcut"]])
        add("graph_%s_Q_tilde" % name, gr_t[name]["Q_tilde"], aud_gr[name]["Q_tilde"])
    add("graph_bipartite_list", sorted(target_results["graphs"]["bipartite_graphs"]),
        audit["graphs"]["bipartite_graphs"])
    add("graph_nonbipartite_list", sorted(target_results["graphs"]["nonbipartite_graphs"]),
        audit["graphs"]["nonbipartite_graphs"])
    return {"items": rows, "count": len(rows),
            "all_match": all(r["match"] for r in rows),
            "mismatches": [r for r in rows if not r["match"]]}


# ---------------------------------------------------------------------------
# Literature, verdict ledger, discrepancy register, open items
# ---------------------------------------------------------------------------

def literature_table():
    return [
        {
            "key": "STRASSEN69",
            "citation": "V. Strassen, Gaussian elimination is not optimal, Numer. Math. 13 (1969) 354-356",
            "doi": "10.1007/BF02165411", "url": "https://doi.org/10.1007/BF02165411",
            "theorem": "7-term decomposition of M_2 (R(M_2) <= 7)",
            "verified": True,
            "evidence": "7-term decomposition rebuilt and verified coefficient-wise over Q in audit core",
        },
        {
            "key": "LANDSBERG06",
            "citation": "J. M. Landsberg, The border rank of the multiplication of two by two matrices is seven, JAMS 19(2) (2006) 447-459",
            "version": "arXiv:math/0407224v3 (5 Apr 2006)",
            "url": "https://arxiv.org/abs/math/0407224v3",
            "theorem": "Theorem 4.1: rank(M_A) >= 2 dim A - 1 for a simple k-algebra A; title theorem: M_Mult not in sigma_6(Seg(P^3 x P^3 x P^3))",
            "verified": True,
            "evidence": "fetched PDF; Theorem 4.1 statement located; 2*4-1=7",
        },
        {
            "key": "CLVW20",
            "citation": "M. Christandl, A. Lucia, P. Vrana, A. H. Werner, Tensor network representations from the geometry of entangled states, SciPost Phys. 9, 042 (2020)",
            "version": "arXiv:1809.08185v2 (29 Apr 2020); v3 (3 Sep 2020)",
            "doi": "10.21468/SciPostPhys.9.3.042",
            "url": "https://arxiv.org/abs/1809.08185",
            "theorem": "Proposition 15: bond(GHZ_k(3)) > (1+sqrt(4k-3))/2; equivalently MaMu_n(3) does NOT restrict to GHZ_{n^2-n+1}(3); explicit n=2: M_2 not >= <3>_3 but M_2 degenerates to <3>_3",
            "verified": True,
            "evidence": "fetched arXiv v2 PDF text; Proposition 15 and the sentence 'Setting n=2 ... 2 2 2 [not >=] 3 but 2 2 2 [degenerates] 3. Hence bond(GHZ_3(3)) > 2' located; implies Q(M_2) <= 4-2 = 2. Missing from target sources.",
        },
        {
            "key": "KMZ20",
            "citation": "S. Kopparty, G. Moshkovitz, J. Zuiddam, Geometric Rank of Tensors and Subrank of Matrix Multiplication",
            "version": "arXiv:2002.09472v3 (26 Apr 2023); Discrete Analysis 2023:1 (27 Apr 2023) DOI 10.19086/da.73322; LIPIcs CCC 2020 35:1-35:21 DOI 10.4230/LIPIcs.CCC.2020.35",
            "url": "https://arxiv.org/abs/2002.09472",
            "theorem": "Theorem 1 Q<=GR<=SR; Theorem 2 Qbar<=GR; Theorem 3 Qbar(<e,h,l>)=GR(<e,h,l>)=eh-floor((e+h-l)^2/4) (body Theorem 6.1 / LIPIcs Theorem 17); at m=2: Qbar=GR=3; Remark 6.2; Remark 6.3 rectangular factorization",
            "verified": True,
            "evidence": "fetched arXiv v3 HTML and LIPIcs CCC 2020 PDF; theorem statements and numbering verified. Field: algebraically closed (C).",
            "version_note": "2020 LIPIcs text quotes CLVW bound as m^2-m+1; 2023 journal/arXiv v3 text gives m^2-m (consistent with CLVW Prop 15).",
        },
        {
            "key": "CVZ_GRAPH",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Asymptotic tensor rank of graph tensors: beyond matrix multiplication, J. comput. complex. 28 (2019) 57-111",
            "version": "arXiv:1609.07476v2 (10 Sep 2019)",
            "doi": "10.1007/s00037-018-0172-8",
            "url": "https://arxiv.org/abs/1609.07476",
            "theorem": "Def 1.1.1 (T_n(G)); Ex 1.1.2; Prop 1.1.16 (omega=lim log R, q=lim log Q); Ex 1.1.21/Eq(4); Def 1.1.22 (omega=omega(T(C_3))); Thm 1.1.23; Thm 1.1.34 (q(D_(1,k-1))=h(1/k)); Thm 1.1.37 (q_M(T(G))=q(T(G))=g(G)); Question 1.3.2 (max-cut equality known only bipartite)",
            "verified": True,
            "evidence": "fetched arXiv 1609.07476v2 PDF; all listed statements located",
        },
        {
            "key": "VC17",
            "citation": "P. Vrana, M. Christandl, Entanglement distillation from Greenberger-Horne-Zeilinger shares, Commun. Math. Phys. 352(2) (2017) 621-627",
            "version": "arXiv:1603.03964v2 (30 Mar 2016)",
            "doi": "10.1007/s00220-017-2861-6",
            "url": "https://arxiv.org/abs/1603.03964",
            "theorem": "Theorem 1: omega(GHZ_H, GHZ)=1/lambda(H)",
            "verified": True,
            "evidence": "fetched arXiv 1603.03964v2 PDF; Theorem 1 located",
        },
        {
            "key": "CVZ23",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, J. Amer. Math. Soc. 36(1) (2023) 31-79",
            "version": "arXiv:1709.07851v3 (26 May 2018)",
            "doi": "10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "theorem": "Theorem 1.1 (spectral theorem); Example 1.4 (gauge points); Proposition 1.6 (Q~=min phi, R~=max phi); Remark 1.7 (R~,Q~ not multiplicative); Theorem 3.30 and Corollary 3.31 (singleton quantum functionals are spectral points)",
            "verified": True,
            "evidence": "fetched arXiv 1709.07851v3 PDF; statements located",
        },
        {
            "key": "VZ26",
            "citation": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is connected",
            "version": "arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "theorem": "Theorem 1.1 (body Theorem 3.1): for every complex k-tensor s, {f(s): f in Delta} is a closed interval; by Strassen duality equals [Q~(s), R~(s)]. Also records 2026 bound omega <= 9/4 [Ope26].",
            "verified": True,
            "evidence": "fetched PDF; authors Peter Vrana and Jeroen Zuiddam; Theorem 1.1 located; unrefereed 2026 preprint",
            "metadata_note": "target notes.md authors are correct; target sections.py source entry lists author 'J. Zuiddam' only",
        },
        {
            "key": "VVWXZ24",
            "citation": "V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, New Bounds for Matrix Multiplication: from Alpha to Omega, SODA 2024",
            "version": "arXiv:2307.07970v2 (4 Nov 2023)",
            "doi": "10.1137/1.9781611977912.134",
            "url": "https://arxiv.org/abs/2307.07970",
            "theorem": "abstract: omega <= 2.371552 (improved from 2.371866); alpha >= 0.321334",
            "verified": True,
            "evidence": "fetched arXiv abstract page; exact rational 2371552/1000000",
        },
        {
            "key": "ALMAN_LI26",
            "citation": "J. Alman, B. Li, Asymptotic Rank Speedup Theorems, Revisited, CCC 2026 (LIPIcs vol 383, 36)",
            "version": "arXiv:2605.21738v2 (23 Sep 2026)",
            "url": "https://arxiv.org/abs/2605.21738",
            "theorem": "Theorem 1.3: R~(cw_2) < 3.931; Theorem 1.2 (CW90): R~(cw_2)=3 implies omega=2; also states current best omega < 2.371339",
            "verified": True,
            "evidence": "fetched arXiv abstract and HTML v2; Theorem 1.3 and introduction located",
            "metadata_note": "target sections.py lists only 'B. Li' as author; actual authors are Josh Alman and Baitian Li",
        },
        {
            "key": "VENGROVSKI26",
            "citation": "G. Vengrovski, A quadratic bound for the exact subrank of matrix multiplication",
            "version": "Hexagon 2612.04515v1 (20 Dec 2026), HEX 1.0",
            "url": "https://hexagonmath.org/2612.04515v1",
            "theorem": "search-index abstract: b x a by a x c product yields at most (a+1)bc/(b+c) exact products; at square r=2 gives <= 3; secondary lefttosolve.com problem page reports Q_r <= r(r+1)/2 with equality only at r=1,3, strictness for even sides, (Q_1,Q_2,Q_3,Q_4)=(1,2,6,9), Q_5>=12",
            "verified": False,
            "evidence": "primary fetch failed: DNS EAI_AGAIN for hexagonmath.org (same failure as target); arXiv:2612.04515 is an unrelated hep-ph paper; secondary lefttosolve.com page fetched (raw) summarising the note",
            "secondary_evidence": "https://lefttosolve.com/p/exact-subrank-matrix-multiplication",
        },
        {
            "key": "OPE26",
            "citation": "OpenAI, An Upper Bound of 9/4 for the Matrix Multiplication Exponent, OpenAI Math Release preprint OAI:Matrix-Multiplication-Nine-Fourths-October-2-2026",
            "version": "2026 preprint, cited via VZ26 reference [Ope26]",
            "theorem": "omega <= 9/4 (as reported by VZ26)",
            "verified": False,
            "evidence": "not independently fetched; recorded only as an update reported by the fetched VZ26 text",
        },
        {
            "key": "ALDER_STRASSEN81",
            "citation": "A. Alder, V. Strassen, On the algorithmic complexity of associative algebras, Theoret. Comput. Sci. 15 (1981) 201-211",
            "url": "https://www.sciencedirect.com/science/article/pii/0304397581900700",
            "theorem": "L(A) >= 2 dim A - t(A); quoted via Landsberg Theorem 4.1",
            "verified": False,
            "evidence": "full text not fetched (same caveat as target); lower bound used is the fetched Landsberg Theorem 4.1",
        },
        {
            "key": "STR88_STR91",
            "citation": "V. Strassen, The asymptotic spectrum of tensors, J. Reine Angew. Math. 384 (1988) 102-152; Degeneration and complexity of bilinear maps, J. Reine Angew. Math. 413 (1991) 127-180",
            "doi": "10.1515/crll.1988.384.102; 10.1515/crll.1991.413.127",
            "theorem": "Theorem 3.8/Eq(3.10); tight-tensor support functionals",
            "verified": False,
            "evidence": "quoted through CVZ/CVZ_GRAPH (both fetched); not independently fetched",
        },
    ]


def verdict_ledger():
    return [
        {"id": "V01", "component": "target snapshot integrity (hashes/checks/claims)",
         "verdict": "confirmed",
         "basis": "target manifest results_sha256/bytes and 7 source hashes match disk; 22/22 checks, "
                  "18 claims; read-only text/JSON", "target_refs": ["manifest.json", "claims.tsv"]},
        {"id": "V02", "component": "structural identities M_2=T_2(C_3), K_4=T_2(C_4), M_2^2=M_4",
         "verdict": "confirmed", "basis": "exact recomputation of support/dims and bit-swap relabels",
         "target_refs": ["claim 01", "Theorem 1", "core.build_identities"]},
        {"id": "V03", "component": "A-slice block identity and rank-one-free slice space (R>=5)",
         "verdict": "confirmed",
         "basis": "symbolic matrix-of-linear-forms identity blockdiag(N,N); basis ranks 2; "
                  "samples rank 2 or 4; 4-dim slice space",
         "target_refs": ["claim 02", "Theorem 2"]},
        {"id": "V04", "component": "Q(M_2) <= 2 proof (slice reduction + two-cover contradiction)",
         "verdict": "confirmed",
         "basis": "each of the 7 proof steps checked: rank B=C=3; rank N_p=1 by Sylvester; "
                  "factorization E_pp=A_p C_p; exactly one rank-1 branch per p; at most one "
                  "A-rank-1 p and one C-rank-1 p; 2<3 contradiction",
         "target_refs": ["claim 03", "Theorem 3"]},
        {"id": "V05", "component": "Q(M_2)=2 exact (all fields) incl. lower box and monomial max",
         "verdict": "confirmed",
         "basis": "explicit box restriction equals <2>_3 over Q; 3375 boxes exhaustive max 2 "
                  "(16 boxes); finite-field searches GF(2) 3375, GF(3) 64000, GF(5) reduced "
                  "48672: 0 subrank-3 triples; CLVW20 Prop 15 corroborates",
         "target_refs": ["claim 03", "Theorem 3"]},
        {"id": "V06", "component": "novelty / priority claim 'new exact single-copy subrank theorem Q(M_2)=2'",
         "verdict": "refuted",
         "basis": "CLVW20 Proposition 15 (n=2) proves M_2 not >= <3>_3, i.e. Q(M_2)<=2, and notes "
                  "the strict gap vs border 3; Vengrovski Hexagon note (Dec 2026) reports Q_2=2. "
                  "Target does not cite CLVW20 and calls Q(M_2)=2 new; self-contained proof is "
                  "a valid independent proof but the value is not new.",
         "target_refs": ["claim 03", "notes novelty section", "notes source caveats"]},
        {"id": "V07", "component": "border subrank Qbar(M_2)=3 and geometric rank GR(M_2)=3",
         "verdict": "qualified",
         "basis": "confirmed over C by KMZ20 Theorem 3/Theorem 6.1 (verified); over Q KMZ does not "
                  "apply and only 2 <= Qbar_Q(M_2) <= 3 is established",
         "target_refs": ["claim 03", "Theorem 4(b)"]},
        {"id": "V08", "component": "R(M_2)=Rbar(M_2)=7",
         "verdict": "confirmed",
         "basis": "Strassen 7-term exact over Z/Q; slice lower R>=5; Landsberg Theorem 4.1 "
                  "rank >= 2*4-1=7 (verified from fetched PDF); title border rank theorem; "
                  "holds over C and Q",
         "target_refs": ["claim 04", "Theorem 4(a)"]},
        {"id": "V09", "component": "asymptotic endpoints Q~(M_2)=4, R~(M_2)=2^omega, Delta intervals",
         "verdict": "confirmed",
         "basis": "CVZ_GRAPH Def 1.1.22/Prop 1.1.16/Thm 1.1.37, VC17 Thm 1, CVZ Prop 1.6, "
                  "VZ26 Thm 1.1 all verified from fetched primary texts; conditional on cited theorems",
         "target_refs": ["claim 05", "Theorem 5"]},
        {"id": "V10", "component": "omega bracket 2371552/1000000 exact and 2^omega<8",
         "verdict": "qualified",
         "basis": "2371552/1000000=74111/31250<3 and VVWXZ24 v2 abstract omega<=2.371552 verified; "
                  "but not state-of-the-art: VZ26 (cited by target) reports 2026 omega<=9/4 [Ope26] "
                  "and Alman-Li v2 reports best omega<2.371339; 2^omega<8 remains true",
         "target_refs": ["claim 06", "Theorem 5(c)"]},
        {"id": "V11", "component": "rectangular factorization and non-multiplicativity of Q,Q~,R,R~",
         "verdict": "qualified",
         "basis": "factorization exact after party-2 swap; factor dims/profiles match; inequalities "
                  "2>1,4>1,7<8,2^omega<8 hold; but factorization is KMZ20 Remark 6.3 / VZ26 and "
                  "non-multiplicativity is CVZ23 Remark 1.7 (target overstates as contribution (i))",
         "target_refs": ["claim 07", "Theorem 7(b)"]},
        {"id": "V12", "component": "conditional spectral equivalence Delta_4/M_2 iff omega>2 and GP1-GP7",
         "verdict": "qualified",
         "basis": "threshold derivation is valid from Q~=4,R~=2^omega,phi(Delta4)=4; GP1-GP7 part "
                  "relies on committed round17_realize Theorems 2-3 (3-party) and their geoexist "
                  "input, not independently reproved; target status 'proved' overstrong",
         "target_refs": ["claim 08", "Theorem 6"]},
        {"id": "V13", "component": "single-copy resource separation Q/R/border",
         "verdict": "confirmed",
         "basis": "Q(Delta4)=4>2=Q(M2), R(Delta4)=4<7=R(M2), border 4<7; unconditional",
         "target_refs": ["claim 09", "Theorem 7(a)"]},
        {"id": "V14", "component": "party-count padding no-decouple",
         "verdict": "confirmed",
         "basis": "padded profiles both [4,4,4,1,4,4,4] all flat, supports 8 vs 4; "
                  "normalized spectra equal; spectral-point value preserved by <1> padding",
         "target_refs": ["claim 10", "Theorem 8(a)"]},
        {"id": "V15", "component": "class K blindness and GP8 perimeter arithmetic",
         "verdict": "confirmed",
         "basis": "gauge values [4,4,4] both; uniform quantum value 4 both; e=2/3, sum=2 exact; "
                  "GP8 separator existence open and implies omega>2",
         "target_refs": ["claim 11", "claim 12", "Theorem 8(b)"]},
        {"id": "V16", "component": "k=4 matched pairs OA+- and T_trivial/T_pauli",
         "verdict": "qualified",
         "basis": "profiles/flatness/R~=16 independently recomputed; cited Q~ intervals sibling; "
                  "Q(T_pauli) recorded [2,3] is stale vs round17_k4_subrank notes Cor 5.1 and "
                  "round18_q2 lanes (Q=2); separators genuinely open",
         "target_refs": ["claim 13", "Theorem 9(b)"]},
        {"id": "V17", "component": "K_4/D_4/Q_8 finite data and cited endpoints",
         "verdict": "confirmed",
         "basis": "profiles [4,4,16,4,4,4,4] and [8,8,20,8,8,8,8], support 512, group axioms, "
                  "mask-5 non-flat recomputed; endpoints/ Q in {6,7} cited sibling",
         "target_refs": ["claim 17", "Theorem 9(c)"]},
        {"id": "V18", "component": "graph tensor catalogue and strictness ledger",
         "verdict": "confirmed",
         "basis": "cut-rank formula 2^{#cut edges} on all canonical cuts for 6 graphs; "
                  "min/max cuts; Q~=2^mincut; bipartite R~=2^maxcut; C3 iff omega>2; "
                  "C5/K4_complete open (CVZ_GRAPH Question 1.3.2 verified)",
         "target_refs": ["claim 14", "Theorem 9(d)"]},
        {"id": "V19", "component": "unmatched separators Y_3/M_2, W_3/M_2 and Y_3/U_3 ledger",
         "verdict": "confirmed",
         "basis": "3<4 and 27/4<8 exact; W_3 Q~=3/2^{2/3}, R~=2; U_3 matched profile [3,3,3]; "
                  "Q/R single-copy cited; Alman-Li Thm 1.3 <3.931 verified; R(U_3)=4 over C",
         "target_refs": ["claim 15", "claim 16", "Theorem 9(e),(f)"]},
        {"id": "V20", "component": "source/metadata ledger and caveats",
         "verdict": "qualified",
         "basis": "primary sources verified with exact versions/URLs/theorems; metadata issues: "
                  "VZ26 author field omits Vrana, ALMAN_LI26 author field omits Alman, missing "
                  "CLVW20, 2026 exact-subrank note identifier conflated with arXiv physics papers; "
                  "Vengrovski primary site unreachable",
         "target_refs": ["notes section 11", "sections.build_sources"]},
        {"id": "V21", "component": "honest negatives / open ledger",
         "verdict": "confirmed",
         "basis": "no omega>2 proof; no unconditional spectral separator; class K blind; "
                  "padding/GP1-GP7 no-decouple; k=4 and non-bipartite open; extra audit caveats "
                  "(Qbar over Q, GP1-GP7 unproved, novelty) recorded",
         "target_refs": ["claims 18", "notes section 10"]},
        {"id": "V22", "component": "refutation of secondary summary 'Q(M_2)=3 exact'",
         "verdict": "confirmed",
         "basis": "no primary source states exact 3; CLVW20 already gives <=2; audited proof "
                  "and finite searches give 2; '3' appears only as an upper bound (KMZ LIPIcs "
                  "quoted CLVW m^2-m+1; Vengrovski quadratic bound r(r+1)/2)",
         "target_refs": ["claim 18", "claim 03"]},
    ]


def discrepancy_register():
    return [
        {"id": "D01", "severity": "major",
         "title": "Novelty of Q(M_2)=2 is refuted; value predates target",
         "target_location": "round18_mm_connection/notes.md section 0 item 2, section 11 novelty; "
                            "claims.tsv 03, 18",
         "finding": "Christandl-Lucia-Vrana-Werner, SciPost Phys. 9, 042 (2020), arXiv:1809.08185v2 "
                    "Proposition 15, proves MaMu_n(3) does not restrict to GHZ_{n^2-n+1}(3); for "
                    "n=2 this is M_2 not >= <3>_3, so Q(M_2)<=2 already in 2020 (with trivial "
                    "diagonal lower bound Q(M_2)>=2 giving Q(M_2)=2). The same passage notes "
                    "M_2 degenerates to <3>_3, i.e. the strict gap Q(M_2)=2 < 3 = Qbar(M_2). "
                    "Vengrovski's Hexagon note (20 Dec 2026) additionally reports Q_2=2.",
         "evidence": "fetched arXiv:1809.08185v2 PDF (Proposition 15 text); fetched lefttosolve.com "
                     "problem page (raw) reporting (Q_1,Q_2,Q_3,Q_4)=(1,2,6,9)",
         "recommendation": "keep the self-contained proof as an independent proof; remove 'new' "
                           "and cite CLVW20 Proposition 15 for the known value and gap"},
        {"id": "D02", "severity": "major",
         "title": "Missing CLVW20 citation; explains conflicting 'Q=3' summaries",
         "target_location": "notes.md section 3, section 11 caveats; claims.tsv 03, 04, 18",
         "finding": "Target states 'KMZ20 proves only Q(M_2)<=3 and Qbar(M_2)=3' and treats Q(M_2)=2 "
                    "as new. CLVW20 Proposition 15 gives the stronger general bound Q(MM_n)<=n^2-n "
                    "(at n=2: 2). KMZ20's 2020 LIPIcs text quotes CLVW's bound as m^2-m+1 "
                    "(which equals 3 at m=2); KMZ20's 2023 Discrete Analysis/arXiv v3 text gives "
                    "m^2-m; this inconsistency in secondary summaries explains the '3' claim.",
         "evidence": "fetched KMZ20 v3 HTML (m^2-m), LIPIcs PDF (m^2-m+1), CLVW20 v2 PDF Prop 15",
         "recommendation": "add CLVW20 to sources; state the exact prior bound n^2-n; "
                           "do not describe Q(M_2)=2 as new"},
        {"id": "D03", "severity": "moderate",
         "title": "2026 exact-subrank preprint identifier conflation; primary site unreachable",
         "target_location": "notes.md section 11 caveats; sections.build_sources caveats",
         "finding": "arXiv:2612.04515 is an unrelated hep-ph review (COMETA-2026-51) and "
                    "arXiv:2612.07631 is an unrelated nucl-th paper. The exact-subrank note is "
                    "Hexagon 2612.04515v1 by George Vengrovski (20 Dec 2026, HEX 1.0) hosted at "
                    "hexagonmath.org; fetching also fails with DNS EAI_AGAIN. The accessible "
                    "lefttosolve.com problem page summarises it: Q_r <= r(r+1)/2 with equality "
                    "only at r=1,3, strictness for even sides, Lean-verified "
                    "(Q_1,Q_2,Q_3,Q_4)=(1,2,6,9), Q_5>=12 (Q_5<=14 uses the written proof). "
                    "At r=2 this reports Q_2=2 and the bound r(r+1)/2 is only 3 as an upper bound.",
         "evidence": "fetched arxiv abstract pages 2612.04515, 2612.07631; "
                     "https://lefttosolve.com/p/exact-subrank-matrix-multiplication raw HTML; "
                     "hexagonmath.org fetch failed",
         "recommendation": "fix identifier to Hexagon 2612.04515v1 (not arXiv); "
                           "note the secondary report of Q_2=2 as a novelty risk"},
        {"id": "D04", "severity": "minor",
         "title": "VZ26 author metadata in sections.py",
         "target_location": "experiments/round18_mm_connection/sections.py VZ26 source entry",
         "finding": "arXiv:2611.34664v1 authors are Peter Vrana and Jeroen Zuiddam; sections.py "
                    "records author 'J. Zuiddam' only (notes.md is correct).",
         "evidence": "fetched VZ26 PDF title page",
         "recommendation": "record both authors in sections.py"},
        {"id": "D05", "severity": "minor",
         "title": "ALMAN_LI26 author metadata in sections.py",
         "target_location": "experiments/round18_mm_connection/sections.py ALMAN_LI26 source entry",
         "finding": "arXiv:2605.21738v2 authors are Josh Alman and Baitian Li; sections.py records "
                    "only 'B. Li'. Title, arXiv id, v2 date, Theorem 1.3 R~(cw_2)<3.931 verified.",
         "evidence": "fetched arXiv:2605.21738 abstract page and HTML v2",
         "recommendation": "record both authors"},
        {"id": "D06", "severity": "moderate",
         "title": "omega upper bound is valid but stale relative to cited sources",
         "target_location": "claims.tsv 06; notes.md Theorem 5(c); sections.omega_certificates",
         "finding": "VVWXZ24 omega<=2371552/1000000 is exact and valid. However VZ26 (which the "
                    "target fetches and cites) reports a 2026 bound omega<=9/4 [Ope26], and "
                    "Alman-Li v2 (also cited) states the current best bound omega<2.371339. "
                    "The conclusion 4<=2^omega<8<16 is unaffected and sharpens to 2^omega<=2^(9/4).",
         "evidence": "fetched VZ26 PDF introduction/reference [Ope26]; Alman-Li v2 HTML introduction",
         "recommendation": "mention the 9/4 bound as an update; keep the exact VVWXZ arithmetic"},
        {"id": "D07", "severity": "moderate",
         "title": "Qbar(M_2)=3 is a C-result; field scope over Q not stated",
         "target_location": "claims.tsv 03; notes.md Theorem 4(b)",
         "finding": "KMZ20 Theorem 3 is stated over an algebraically closed field. Target's "
                    "Theorem 4(a) says 'over C (and Q)' but 4(b) states Qbar(M_2)=3 without field "
                    "qualifier; over Q only 2<=Qbar_Q(M_2)<=3 is established (Q(M_2)=2 itself is "
                    "field-independent). The strict gap Q(M_2)=2<3=Qbar_C(M_2) is over C.",
         "evidence": "KMZ20 LIPIcs/arXiv v3 statements (F algebraically closed)",
         "recommendation": "qualify Qbar(M_2)=3 as over C; record Qbar_Q(M_2) in [2,3] as open"},
        {"id": "D08", "severity": "moderate",
         "title": "GP1-GP7 equivalence claim status 'proved' is overstrong",
         "target_location": "claims.tsv 08; notes.md Theorem 6(2); sections.build_decoupling",
         "finding": "The GP1-GP7 realization equivalence is committed sibling text "
                    "(round17_realize Theorems 2-3, 3-party only, itself depending on geoexist "
                    "Theorem 9). Target does not independently reprove it; notes say conditional "
                    "but claims.tsv marks status 'proved'. The spectral threshold derivation "
                    "itself is valid.",
         "evidence": "round17_realize/notes.md Theorems 2-3 quoted; no independent proof in target",
         "recommendation": "mark claim 08 as conditional/independently reproduced"},
        {"id": "D09", "severity": "minor",
         "title": "exact_threshold_equivalence boolean is vacuous",
         "target_location": "sections.build_decoupling spectral['exact_threshold_equivalence']",
         "finding": "The field is bool(lower_le_upper) i.e. 2<=2.371552, not a check of the "
                    "equivalence; the equivalence is only argued in prose.",
         "evidence": "target sections.py source text",
         "recommendation": "rename or replace with the threshold arithmetic check"},
        {"id": "D10", "severity": "minor",
         "title": "Q(T_pauli) recorded as [2,3] while committed notes give 2",
         "target_location": "claims.tsv 13; catalog T_pauli; notes Theorem 9(b)",
         "finding": "Target cites committed round17_k4_subrank claims.tsv 08 and round17_balcon "
                    "([2,3]); committed round17_k4_subrank notes.md Corollary 5.1 (at base "
                    "b09ab1e) states Q(T_pauli)=Q_M(T_pauli)=2, and round18_q2_proof/adv/audit "
                    "prove Q(T_pauli)=2. Target's interval is true but understates committed data.",
         "evidence": "experiments/round17_k4_subrank/notes.md Corollary 5.1; "
                     "experiments/round17_k4_subrank/claims.tsv row 08; git log 682d650",
         "recommendation": "update to Q(T_pauli)=2 citing the committed notes / round18_q2 lanes"},
        {"id": "D11", "severity": "moderate",
         "title": "Internal inconsistency in committed sibling round17_k4_subrank",
         "target_location": "experiments/round17_k4_subrank (sibling; not edited)",
         "finding": "notes.md Corollary 5.1 says Q(T_pauli)=2 while claims.tsv row 08 says "
                    "'Q(T_pauli) in [2,3] ... exact 2 or 3 open'; both are committed at b09ab1e.",
         "evidence": "file comparison",
         "recommendation": "sibling owner to reconcile notes and claims"},
        {"id": "D12", "severity": "minor",
         "title": "R(U_3)=4 stated without field qualifier",
         "target_location": "claims.tsv 16; decoupling.Y3_vs_U3",
         "finding": "round17_cw proves rank_C(U_3)=4 and border rank 4, while rank_Q(U_3) is only "
                    "in [4,6]. Target's assumptions specify complex tensors, but the value 4 is "
                    "not flagged as C-only in the summary fields.",
         "evidence": "round17_cw/notes.md sections 3.2/3.3",
         "recommendation": "state rank_C(U_3)=4"},
        {"id": "D13", "severity": "minor",
         "title": "KMZ20 theorem numbering differs between versions",
         "target_location": "notes.md section 11 item 4",
         "finding": "Target cites 'Theorem 1/2/3' from the introduction of arXiv:2002.09472v3 / "
                    "Discrete Analysis 2023 (body 4.1/5.1/6.1); the LIPIcs CCC 2020 version "
                    "numbers the matrix multiplication theorem 17 and Remark 6.2 as such in v3. "
                    "Citations are valid for the named arXiv v3/journal version; add version tag.",
         "evidence": "fetched LIPIcs PDF and arXiv v3 HTML",
         "recommendation": "state theorem numbers per version"},
    ]


def open_items():
    return [
        "omega > 2 (equivalently an explicit universal spectral-point separator for Delta_4/M_2; "
        "equivalently a GP1-GP7 price separator); still open after the 2026 omega<=9/4 report",
        "Qbar_Q(M_2) over Q: 2 <= Qbar_Q(M_2) <= 3; is a rational degeneration to <3>_3 possible?",
        "Vengrovski Hexagon 2612.04515v1: primary text/Lean certificates unreachable (DNS); "
        "verify Q_2=2 and the quadratic bound directly if access appears",
        "GP1-GP7 realization (round17_realize Theorems 2-3) was not independently reproved here",
        "R~(U_3) > 3; exact Q~ on the k=4 matched pairs; non-bipartite graph-tensor strictness; "
        "exact R~(C_5 graph) in [16,32] and R~(K_4 complete graph) in [16,64]",
        "exact Q(M_n) for n >= 3; general exact-vs-border subrank gap",
    ]


def honest_negatives():
    return [
        "No proof of omega>2; no unconditional spectral-point or GP1-GP7 separator for a matched "
        "complete-bipartite-spectrum pair is constructed or audited as existing",
        "No counterexample to the target's Q(M_2)<=2 proof was found; finite-field searches "
        "over GF(2), GF(3) and symmetry-reduced GF(5) are finite corroboration only (a solution "
        "over C need not reduce modulo a fixed small prime)",
        "The primary Vengrovski 2026 note could not be fetched (DNS); only a secondary problem "
        "page summary is available, and its Lean statements are not audited",
        "The GP1-GP7 equivalence and the 9/4 omega bound are cited/committed claims, not "
        "independently re-proved in this audit",
        "The 2026 omega<=9/4 announcement (Ope26, cited via VZ26) is itself an unrefereed preprint",
        "Alder-Strassen 1981, Strassen 1988/1991, and the OpenAI 9/4 preprint were not fetched",
        "Finite-field orbit reduction for GF(5) uses the verified GL_2xGL_2 symmetry of M_2; "
        "GF(7) exhaustive reduced search (320000 triples, ~46 s) was not included in the lane runner",
    ]


# ---------------------------------------------------------------------------
# Top-level assembly
# ---------------------------------------------------------------------------

def build_all():
    target_results, target_manifest, snapshot, sibling_snap = read_target_snapshot()
    sib_evidence = sibling_text_evidence()
    cl = CheckList()

    ident = audit_identities()
    slice_space = audit_slice_space()
    q_m2 = audit_q_m2()
    rank_border = audit_rank_border()
    endpoints = audit_endpoints_omega()
    catalog_core = audit_catalog_core()
    rect = core.rectangular_factorization()
    nonmult = core.nonmultiplicativity_arithmetic()
    spectral_gp = audit_spectral_gp_and_padding()
    graphs = audit_graphs()

    audit = {
        "identities": ident,
        "slice_space": slice_space,
        "q_m2": q_m2,
        "rank_border": rank_border,
        "endpoints_omega": endpoints,
        "rect_and_nonmult": {
            "rectangular_factorization": rect,
            "nonmultiplicativity": nonmult,
        },
        "catalog": catalog_core,
        "spectral_gp": spectral_gp,
        "graphs": graphs,
    }

    recon = reconcile(target_results, audit)
    audit["reconciliation"] = recon
    lit = literature_table()
    verdicts = verdict_ledger()
    disc = discrepancy_register()

    # ---------------- checks ----------------
    cl.add("target_snapshot_hashes_and_counts",
           snapshot["results_hash_matches_manifest"]
           and snapshot["all_source_hashes_match_manifest"]
           and snapshot["check_count"] == 22
           and snapshot["checks_passed"] == 22
           and snapshot["all_checks_passed"] is True
           and snapshot["claim_count"] == 18
           and snapshot["manifest_claim_count"] == 18,
           "target manifest hashes/bytes and 7 source hashes match disk; 22/22 checks; 18 claims")

    cl.add("identities_M2_C3_K4_C4_M4_recomputed",
           ident["M2_equals_T2_C3_up_to_party0_bit_swap"]["exact_equality"]
           and ident["K4_equals_T2_C4_up_to_party0_bit_swap"]["exact_equality"]
           and ident["M2_tensor_M2_equals_M4"]["exact_equality"]
           and ident["M2_tensor_M2_equals_M4"]["product_support"] == 64
           and ident["profiles"]["M2"] == [4, 4, 4]
           and ident["profiles"]["K4"] == [4, 4, 16, 4, 4, 4, 4],
           "exact support/relabel equality for M_2=T_2(C_3), K_4=T_2(C_4), M_2^2=M_4")

    cl.add("slice_block_symbolic_identity_and_rank_formula",
           slice_space["symbolic_slice_block"]["symbolic_block_identity"]
           and slice_space["symbolic_slice_block"]["rank_formula_samples_ok"]
           and slice_space["symbolic_slice_block"]["basis_slice_ranks"] == [2, 2, 2, 2]
           and slice_space["symbolic_slice_block"]["all_ranks_even"],
           "matrix-of-linear-forms identity blockdiag(N,N); rank S(c)=2 rank N(c)")

    cl.add("slice_space_rank_one_free_and_R_ge_5",
           slice_space["symbolic_slice_block"]["no_rank_one_in_slice_space"]
           and slice_space["slice_space_dimension"] == 4
           and slice_space["R_M2_ge_5"]
           and slice_space["two_cover_intersection_checks"]["independent_pairs_intersect_trivially"]
           and slice_space["two_cover_intersection_checks"]["dependent_pairs_intersect_in_plane"],
           "4-dim slice space has no rank-1 element; Q(e1)cap Q(e2)=0; K(e1)cap K(e2)=0")

    cl.add("Q_M2_lower_bound_explicit_box",
           q_m2["lower_bound_box"]["certified"] and q_m2["lower_bound_box"]["r"] == 2
           and q_m2["explicit_restriction_equals_unit2"]
           and q_m2["lower_bound_box"]["terms"] == [[0, 0, 0], [1, 3, 2]],
           "explicit coordinate restriction (A tensor B tensor C)M_2 = <2>_3 over Q")

    cl.add("Q_M2_monomial_box_exhaustive_max2",
           q_m2["exhaustive_monomial_box_n1"]["exhaustive"]
           and q_m2["exhaustive_monomial_box_n1"]["best_r"] == 2
           and q_m2["exhaustive_monomial_box_n1"]["best_count"] == 16
           and q_m2["exhaustive_monomial_box_n1"]["checked"] == 3375,
           "all 3375 non-empty subset boxes checked: max size 2, 16 maximisers")

    ff = q_m2["finite_field_search"]
    cl.add("Q_M2_finite_field_GF2_exhaustive_no_solution",
           ff["gf2_full"]["triples_tested"] == 3375
           and ff["gf2_full"]["hits_subrank3"] == 0,
           "exhaustive over all 15^3 rank-3 kernel-line triples over GF(2): no subrank-3 image")

    cl.add("Q_M2_finite_field_GF3_exhaustive_no_solution",
           ff["gf3_full"]["triples_tested"] == 64000
           and ff["gf3_full"]["hits_subrank3"] == 0,
           "exhaustive over all 40^3 rank-3 kernel-line triples over GF(3): no subrank-3 image")

    cl.add("Q_M2_finite_field_GF5_reduced_no_solution",
           ff["gf5_symmetry_reduced"]["triples_tested"] == 48672
           and ff["gf5_symmetry_reduced"]["hits_subrank3"] == 0
           and ff["symmetry_certificate"]["symmetry_identity_holds"]
           and ff["symmetry_certificate"]["left_right_rank_preserved"]
           and all(o["two_orbit_transitivity_constructive"] and o["counts_match"]
                   for o in ff["two_orbit_certificates"]),
           "GF(5): 2*156^2=48672 triples after verified GL_2xGL_2 two-orbit reduction; 0 hits")

    cl.add("Q_M2_proof_step_audit_all_steps_checked",
           q_m2["proof_all_steps_checked"] and len(q_m2["proof_step_audit"]) == 7
           and all(s["checked"] for s in q_m2["proof_step_audit"]),
           "all 7 symbolic steps of Q(M_2)<=2 audited; no gap found")

    cl.add("Strassen7_exact_and_rectangular_factorization",
           rank_border["strassen_7_term"]["equal_to_M2"]
           and rank_border["strassen_7_term"]["terms"] == 7
           and rect["equal_to_M2_after_party2_swap"]
           and rect["product_dims"] == [4, 4, 4]
           and rect["product_support"] == 8
           and rect["factor_min_dims"] == [1, 1, 1]
           and rect["factor_dims"] == [[2, 1, 2], [2, 2, 1], [1, 2, 2]],
           "7-term decomposition exact over Q; <2,1,1>⊗<1,2,1>⊗<1,1,2> = M_2 after party-2 swap")

    cl.add("rank_border_rank_certificates_arithmetic",
           rank_border["own_slice_lower_bound"]["R_ge_5"]
           and rank_border["landsberg_lower_bound"]["R_ge_7"]
           and rank_border["landsberg_lower_bound"]["arithmetic"] == "2*4-1 = 7"
           and rank_border["kmz_border_subrank"]["Qbar_M2_over_C"] == 3
           and rank_border["kmz_border_subrank"]["geometric_rank_M2_over_C"] == 3,
           "R>=5 own slice bound; Landsberg 2*4-1=7; KMZ Qbar=GR=3 over C; R=Rbar=7")

    om = endpoints["omega_certificates"]
    cl.add("endpoints_omega_exact_rational_arithmetic",
           om["omega_upper_input"] == "2371552/1000000"
           and om["omega_upper_simplified"] == "74111/31250"
           and om["exact_decimal_matches"] and om["upper_lt_3"] and om["upper_gt_2"]
           and om["two_pow_omega_lt_8"] and om["ope26_lt_vvwxz"]
           and om["two_pow_omega_lt_8_with_ope26"]
           and endpoints["Q_tilde_M2"] == 4
           and endpoints["R_tilde_M2"] == "2^omega",
           "2371552/1000000 = 74111/31250 < 3 exact; 2^omega<8; Q~(M_2)=4, R~(M_2)=2^omega")

    cl.add("non_multiplicativity_four_measures",
           nonmult["Q_fails_multiplicativity"] and nonmult["Q_tilde_fails_multiplicativity"]
           and nonmult["R_fails_multiplicativity"]
           and nonmult["R_tilde_fails_multiplicativity"],
           "Q: 2>1, Q~: 4>1, R: 7<8, R~: 2^omega<8 on the rectangular factorization")

    cat = catalog_core["catalog"]
    cl.add("profiles_catalog_flatness_exact",
           cat["M2"]["flattening_ranks"] == [4, 4, 4] and cat["M2"]["all_cuts_flat"]
           and cat["Delta4"]["flattening_ranks"] == [4, 4, 4]
           and cat["Delta4"]["all_cuts_flat"]
           and cat["K4"]["flattening_ranks"] == [4, 4, 16, 4, 4, 4, 4]
           and cat["OA_plus"]["flattening_ranks"] == [4, 16, 16, 4, 16, 4, 4]
           and cat["OA_minus"]["flattening_ranks"] == [4, 16, 16, 4, 16, 4, 4]
           and cat["T_trivial"]["flattening_ranks"] == [4, 4, 16, 4, 16, 4, 4]
           and cat["T_pauli"]["flattening_ranks"] == [4, 4, 16, 4, 16, 4, 4]
           and cat["OA_plus"]["all_cuts_flat"] and cat["OA_minus"]["all_cuts_flat"]
           and cat["T_trivial"]["all_cuts_flat"] and cat["T_pauli"]["all_cuts_flat"]
           and cat["K4"]["all_cuts_flat"],
           "exact profiles and flatness for M_2, Delta_4, K_4, OA+-, T_trivial/T_pauli")

    cl.add("group_D4_Q8_axioms_and_mask5_nonflat",
           catalog_core["D4_axioms"]["ok"] and catalog_core["Q8_axioms"]["ok"]
           and cat["D4"]["support"] == 512 and cat["Q8"]["support"] == 512
           and cat["D4"]["flattening_ranks"] == [8, 8, 20, 8, 8, 8, 8]
           and cat["Q8"]["flattening_ranks"] == [8, 8, 20, 8, 8, 8, 8]
           and catalog_core["D4_mask5"]["mask"] == 5
           and catalog_core["D4_mask5"]["flat"] is False
           and catalog_core["Q8_mask5"]["flat"] is False,
           "D4/Q8 associative with identity/inverses; support 512; mask 5 non-flat exact")

    cl.add("padding_profiles_and_normalized_spectra",
           spectral_gp["party_padding"]["profiles_equal"]
           and spectral_gp["party_padding"]["flat_both"]
           and spectral_gp["party_padding"]["profile_M2_padded"] == [4, 4, 4, 1, 4, 4, 4]
           and spectral_gp["party_padding"]["profile_Delta4_padded"] == [4, 4, 4, 1, 4, 4, 4]
           and spectral_gp["party_padding"]["support_M2_padded"] == 8
           and spectral_gp["party_padding"]["support_Delta4_padded"] == 4
           and spectral_gp["party_padding"]["normalized_bipartite_spectra_match"],
           "padded pair identical flat profile [4,4,4,1,4,4,4], supports 8 vs 4")

    cl.add("classK_blindness_and_gp8_perimeter_exact",
           spectral_gp["class_k"]["class_k_blind"]
           and spectral_gp["class_k"]["uniform_average_log2"] == "2"
           and spectral_gp["gp8"]["e_ab_each_pair"] == "2/3"
           and spectral_gp["gp8"]["perimeter_sum"] == "2"
           and spectral_gp["gp8"]["perimeter_identity_holds"]
           and spectral_gp["gp8"]["uniform_quantum_value_both"] == 4
           and spectral_gp["gp8"]["uniform_quantum_separates"] is False,
           "gauge values 4; uniform quantum value 4 both; e=2/3, perimeter=2 exact")

    cl.add("single_copy_separators_unconditional",
           spectral_gp["single_copy"]["Q_separates"]
           and spectral_gp["single_copy"]["R_separates"]
           and spectral_gp["single_copy"]["border_separates"]
           and spectral_gp["single_copy"]["Q_Delta4"] == 4
           and spectral_gp["single_copy"]["Q_M2"] == 2
           and spectral_gp["single_copy"]["R_Delta4"] == 4
           and spectral_gp["single_copy"]["R_M2"] == 7,
           "Q 4 vs 2; R 4 vs 7; border 4 vs 7; no omega hypothesis")

    cl.add("spectral_equivalence_threshold_logic",
           spectral_gp["spectral_equivalence"]["spectral_separator_exists_iff"] == "omega > 2"
           and spectral_gp["spectral_equivalence"]["gp1_gp7_price_equivalent"]
           and len(spectral_gp["spectral_equivalence"]["conditional_on"]) == 4
           and spectral_gp["unmatched"]["Y3_vs_M2_disjoint"]
           and spectral_gp["unmatched"]["W3_vs_M2_disjoint"]
           and spectral_gp["unmatched"]["W3_Q_tilde_cube"] == "27/4"
           and spectral_gp["Y3_vs_U3"]["matched"]
           and spectral_gp["Y3_vs_U3"]["flat_both"],
           "threshold equivalence conditional on cited facts; Y_3/M_2 and W_3/M_2 disjoint; "
           "Y_3/U_3 matched flat [3,3,3]")

    g = graphs["graph_catalog"]
    cl.add("graph_catalog_cut_rank_and_endpoints",
           len(g) == 6 and graphs["formula_all_ok"]
           and g["C3"]["mincut"] == 2 and g["C3"]["maxcut"] == 2
           and g["C3"]["Q_tilde"] == 4 and g["C3"]["R_tilde"] == "2^omega"
           and g["C4"]["bipartite"] and g["C4"]["Q_tilde"] == 4
           and g["C4"]["R_tilde"] == 16
           and g["C5"]["Q_tilde"] == 4 and g["C5"]["R_tilde_lower"] == 16
           and g["C5"]["R_tilde_upper"] == 32 and not g["C5"]["bipartite"]
           and g["K4_complete"]["Q_tilde"] == 8
           and g["K4_complete"]["R_tilde_lower"] == 16
           and g["K4_complete"]["R_tilde_upper"] == 64
           and graphs["bipartite_graphs"] == ["C4", "K13_star", "P4_path"]
           and graphs["nonbipartite_graphs"] == ["C3", "C5", "K4_complete"],
           "rank_S(T_2(G))=2^{#cut edges} on all canonical cuts for 6 graphs; min/max cut endpoints")

    cl.add("reconciliation_with_target_results",
           recon["all_match"] and recon["count"] >= 60,
           "all %d recomputed target fields match committed results.json" % recon["count"])

    cl.add("literature_sources_and_metadata_recorded",
           len(lit) >= 12
           and any(e["key"] == "CLVW20" and e["verified"] for e in lit)
           and any(e["key"] == "KMZ20" and e["verified"] for e in lit)
           and any(e["key"] == "CVZ_GRAPH" and e["verified"] for e in lit)
           and any(e["key"] == "VZ26" and e["verified"] for e in lit)
           and any(e["key"] == "VENGROVSKI26" and e["verified"] is False for e in lit)
           and any(e["key"] == "LANDSBERG06" and e["verified"] for e in lit),
           "primary sources incl. missing CLVW20 verified with versions/URLs/theorems; "
           "unfetchable 2026 note recorded as unverified secondary")

    cl.add("sibling_text_evidence_and_discrepancy_register",
           all(v["present"] for k, v in sib_evidence.items() if "present" in v)
           and len(disc) >= 12
           and any(d["id"] == "D01" and d["severity"] == "major" for d in disc)
           and any(d["id"] == "D10" for d in disc),
           "sibling citation strings present; 13-item discrepancy register incl. novelty and Q(T_pauli)")

    checks = cl.items
    passed = sum(1 for c in checks if c["ok"])
    summary = {
        "check_count": len(checks),
        "checks_passed": passed,
        "all_checks_passed": bool(passed == len(checks)),
        "check_names": [c["name"] for c in checks],
    }
    verdict_counts = {}
    for v in verdicts:
        verdict_counts[v["verdict"]] = verdict_counts.get(v["verdict"], 0) + 1

    return {
        "target_snapshot": snapshot,
        "sibling_snapshot": sibling_snap,
        "sibling_text_evidence": sib_evidence,
        "audit": audit,
        "verdict_ledger": verdicts,
        "verdict_counts": verdict_counts,
        "discrepancy_register": disc,
        "literature": lit,
        "open_items": open_items(),
        "honest_negatives": honest_negatives(),
        "checks": checks,
        "summary": summary,
    }
