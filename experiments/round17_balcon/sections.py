"""Exact sections for the Round-17 Wave-9 lane `round17_balcon`.

Builds the exact compressed master table of declared balanced matched-B
pairs/tensors, the tri-colored sum-free reduction and its conditional
consequences, the universal-spectral-point axiom audit, the updated endpoint
ledger and the check list.  All arithmetic is exact; no floats, no RNG, no
clock, no sibling-lane import.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any, Dict, List, Sequence, Tuple

from . import core

# ---------------------------------------------------------------------------
# Declared constants (exact strings; no floats)
# ---------------------------------------------------------------------------

TWO_H2_CUBE = Fraction(729, 16)          # (2^{2H_2(1/3)})^3
H2_CUBE = Fraction(27, 4)                # (2^{H_2(1/3)})^3

BALCON_LO = "((729/16)^(1/3))"           # exact lower endpoint (conditional)
BALCON_LO_DEC = "[3571652/1000000,3571653/1000000]"
PRIOR_LO = "sqrt(6)"
UPPER = "4"


def _d(x: Any) -> str:
    return str(Fraction(x))


def _profile_row(name: str, meaning: str, family: str, T: core.Tensor,
                 dims: Sequence[int], committed: Dict[str, str],
                 refs: List[str]) -> Dict[str, Any]:
    p = core.profile_summary(T, dims)
    row: Dict[str, Any] = {
        "key": name,
        "meaning_in_committed_notation": meaning,
        "family_field": family,
        "arity": p["arity"],
        "local_dims": p["local_dims"],
        "support_size": p["support_size"],
        "norm_sq": p["norm_sq"],
        "canonical_masks": p["canonical_masks"],
        "cut_ranks": p["cut_ranks"],
        "cut_flat": p["cut_flat"],
        "flat_all_cuts": p["flat_all_cuts"],
        "flat_masks": p["flat_masks"],
        "nonflat_masks": p["nonflat_masks"],
        "balanced": p["balanced_report"]["balanced"],
        "balanced_gram_scalars": [x["gram_scalar"] for x in p["balanced_report"]["parties"]],
        "concise": p["concise_report"]["concise"],
        "singleton_ranks": p["concise_report"]["singleton_ranks"],
        "connected": p["connected_report"]["connected"],
        "min_cut_rank": p["connected_report"]["min_cut_rank"],
        "concavity_note": "n/a: no concavity invariant in committed Round-17 notation; interpreted as conciseness",
        "reference": "own exact profile recomputation; matches committed data as stated in source_refs",
        "source_refs": refs,
    }
    row.update(committed)
    return row


def build_master_table() -> Dict[str, Any]:
    """Exact compressed master table + pair ledger."""
    rows: List[Dict[str, Any]] = []

    # ---- Delta_4 ----
    D4u, du = core.delta_tensor(4, 3)
    rows.append(_profile_row(
        "Delta_4", "Delta_4 = <4>_3 = sum_{i=1}^4 |i,i,i> (3-party unit tensor)",
        "unit tensor (3-party)", D4u, du,
        {
            "Q_single": "4",
            "Q_tilde": "[4,4]",
            "R_single": "4",
            "border_rank": "4",
            "R_tilde": "[4,4]",
            "tensor_rank": "4",
            "GL_LU_status": "dense unit tensor; not GL-equivalent to M_2 (R=4 vs R(M_2) in [5,7])",
            "restriction_comparability": "same dims (4,4,4), concise: restriction <=> GL; incomparable with M_2",
            "endpoint_role": "pair Delta_4/M_2; base point F(Delta_4)=4 for every spectral point",
        },
        ["round17_balanced_adv R17BALADV-03/06", "round17_endpoint_exact", "round17_interval_subrank R17INTV-01/06"]))

    # ---- M_2 ----
    M2, dm = core.mm2_tensor()
    rows.append(_profile_row(
        "M_2", "M_2 = <2,2,2> = sum_{i,j,k in {0,1}} |(i,j),(j,k),(i,k)> (2x2 matrix multiplication, 3-party)",
        "matrix multiplication tensor (3-party)", M2, dm,
        {
            "Q_single": "[2,3] (Q(M_2)=3 not reproved here; committed interval/cw)",
            "Q_tilde": "[4,4] exact (Strassen 1987/1988; CVZ; VZ26 Sec.1)",
            "R_single": "[5,7] (exact Strassen 7-term upper 7; slice-space lower 5 committed)",
            "border_rank": "<=7 (Strassen 1969); exact border rank not used here",
            "R_tilde": "[2^omega,2^omega] exact (Strassen 1988 (1.3), Cor 6.7-6.8)",
            "tensor_rank": "[5,7] (R(M_2)=7 cited via Strassen/Winograd/Shitov; lower 5 self-contained committed)",
            "GL_LU_status": "not GL-equivalent to Delta_4 (rank separation; profiles match)",
            "restriction_comparability": "same dims (4,4,4), concise: restriction <=> GL; incomparable with Delta_4",
            "endpoint_role": "pair Delta_4/M_2; endpoint difference iff omega>2 (open); GP1-GP7 separator iff omega>2",
        },
        ["round17_balanced_adv R17BALADV-03/04/06", "round17_realize", "round17_interval_subrank R17INTV-05/07", "round17_exotic_regularized R17EXOT-06", "VZ26 Sec.1"]))

    # ---- Y_3 ----
    Y3, dy = core.delta_tensor(3, 3)
    rows.append(_profile_row(
        "Y_3", "Y_3 = Delta_3 = <3>_3 = sum_{i=1}^3 |i,i,i> (3-party unit tensor)",
        "unit tensor (3-party)", Y3, dy,
        {
            "Q_single": "3",
            "Q_tilde": "[3,3]",
            "R_single": "3",
            "border_rank": "3",
            "R_tilde": "[3,3]",
            "tensor_rank": "3",
            "GL_LU_status": "not GL-equivalent to U_3 (rank 3 vs R(U_3) in [4,6])",
            "restriction_comparability": "same dims (3,3,3), concise: restriction <=> GL; incomparable with U_3",
            "endpoint_role": "pair Y_3/U_3; F(Y_3)=3 for every spectral point",
        },
        ["round17_balanced_adv R17BALADV-04/05", "round17_interval_subrank R17INTV-01/06"]))

    # ---- U_3 ----
    U3, du3 = core.u3_tensor()
    rows.append(_profile_row(
        "U_3", "U_3 = cw_2 = sum_{j=1}^2 (|0,j,j>+|j,0,j>+|j,j,0>) (little Coppersmith-Winograd, 3-party)",
        "Coppersmith-Winograd tensor (3-party)", U3, du3,
        {
            "Q_single": "2",
            "Q_tilde": "[3,3] exact (U_3 ~ D_(1,1,1) over Q(i); CVZ Thm 4.4/Cor 4.5)",
            "R_single": "[4,6] (R_C(U_3)=4 committed CW03; R_Q/R in [4,6])",
            "border_rank": "4 (committed round17_cw)",
            "R_tilde": "[3,3931/1000) (gauge lower 3; Alman-Li Thm 1.3 upper)",
            "tensor_rank": "[4,6] over Q/R; 4 over C (committed)",
            "GL_LU_status": "not GL-equivalent to Y_3 (rank separation)",
            "restriction_comparability": "same dims (3,3,3), concise: restriction <=> GL; incomparable with Y_3",
            "endpoint_role": "pair Y_3/U_3; endpoint difference iff R~(U_3)>3 (open); omega>2 sufficient",
        },
        ["round17_balanced_adv R17BALADV-04", "round17_interval_subrank R17INTV-05/07", "round17_realize R17REAL-05", "round17_spec_adv D08", "round17_cw"]))

    # ---- K_4 ----
    K4, dk = core.k4_tensor()
    rows.append(_profile_row(
        "K_4", "K_4 = sum_{i,j,k,l in {0,1}} |(i,j),(j,k),(k,l),(l,i)> = tensor of tr(XYZW) on M_2 (4-party; = T_2(C_4) up to local bit swap)",
        "graph tensor / trace tensor (4-party)", K4, dk,
        {
            "Q_single": "2",
            "Q_tilde": "[4,4] exact (VC17 Thm 1 / CVZ_GRAPH Thm 1.1.37, min-cut(C_4)=2)",
            "R_single": "16",
            "border_rank": "16 (balanced polystable: Q_bar=Q; rank=border=16)",
            "R_tilde": "[16,16] exact",
            "tensor_rank": "16",
            "GL_LU_status": "unique catalog profile [4,4,16,4,4,4,4]; tight standard basis; not GL-equivalent to OA+- or twisted pair",
            "restriction_comparability": "concise dims (4,4,4,4); restriction <=> GL with OA+-/twisted; profiles differ => pairwise incomparable",
            "endpoint_role": "single tensor Delta(K_4)=[4,16]; D4/Q8 reduce to 4+phi(K_4)",
        },
        ["round17_k4_subrank", "round17_endpoint_exact", "round17_oa_subrank", "CVZ_GRAPH Thm 1.1.37", "VC17 Thm 1"]))

    # ---- D4 and Q8 ----
    for gname, gfn in (("D_4", core.group_d4), ("Q_8", core.group_q8)):
        mul, inv = gfn()
        TG, dg = core.group_tensor(mul, inv)
        rows.append(_profile_row(
            gname,
            "T_G = sum_{a,b,c,d in G : abcd=e} |a,b,c,d> for G=%s (order 8, 4-party group tensor)" % gname,
            "group tensor (4-party, dims 8)", TG, dg,
            {
                "Q_single": "6 or 7 (exact <6>_4 box; no <7>_4; committed k4_subrank Thm 8)",
                "Q_tilde": "[8,8] exact (4+Q~(K_4), Q~(K_4)=4; k4_subrank Thm 3)",
                "R_single": "[20,512] (exact rank open)",
                "border_rank": "[20,512] (balanced polystable: border=rank; exact rank open)",
                "R_tilde": "[20,20] exact (4+R~(K_4), R~(K_4)=16)",
                "tensor_rank": "[20,512]",
                "GL_LU_status": "D_4 and Q_8 are LU-equivalent over Q(sqrt2,i) (committed interval/k4 lanes); all spectral points agree",
                "restriction_comparability": "D_4 and Q_8 restriction-equivalent (LU); vs dims-4 tensors dims differ",
                "endpoint_role": "pair D_4/Q_8: Delta=[8,20] exact both; no endpoint separator possible; phi=4+phi(K_4)",
            },
            ["round17_k4_subrank Thm 3", "round17_endpoint_exact Thm A", "round17_interval_subrank R17INTV-14"]))

    # ---- OA_plus / OA_minus ----
    for oname, sm in (("OA_plus", False), ("OA_minus", True)):
        TOA, doa = core.oa_tensor(sm)
        rows.append(_profile_row(
            oname,
            "%s = sum_{i,j in GF(4)} s(i,j)|i,j,i+j,i+omega j> with GF(4) omega^2=omega+1%s" % (
                oname, "; s=-1 only at (0,0,0,0)" if sm else "; all s=+1"),
            "orthogonal-array/AME(4,4) phase tensor (4-party)", TOA, doa,
            {
                "Q_single": "3",
                "Q_tilde": "[3,4]",
                "R_single": "16",
                "border_rank": "16 (balanced polystable; support bound exact)",
                "R_tilde": "[16,16] exact",
                "tensor_rank": "16",
                "GL_LU_status": "OA_plus and OA_minus are LU-inequivalent (degree-4 invariant 256 vs 208; Fourier supports 16 vs 256); non-GL",
                "restriction_comparability": "concise dims (4,4,4,4); restriction <=> GL; OA_plus vs OA_minus incomparable; incomparable with K_4 and twisted pair",
                "endpoint_role": "pair OA_plus/OA_minus: only possible difference via Q~ inside [3,4] (open); no balcon change",
            },
            ["round17_endpoint_exact Thm B", "round17_oa_subrank", "round17_k4_subrank Thm 8", "round17_isospectral", "round17_fourparty_nonflat"]))

    # ---- T_trivial / T_pauli / T_alternating ----
    for tname, kind in (("T_trivial", "trivial"), ("T_pauli", "pauli"), ("T_alternating", "alternating")):
        TT, dt = core.twisted_tensor(kind)
        q_single = {
            "T_trivial": "2",
            "T_pauli": "[2,3] (single-copy product-pairing proof only partial after audit D5; <2>_4 box exact)",
            "T_alternating": "2 (LU-equivalent to T_trivial)",
        }[tname]
        rows.append(_profile_row(
            tname,
            "T_%s = sum_{a,b in F_2^2} omega(a,b)|a,b,a+b,a+b> (4-party copied-output twisted coproduct)" % kind,
            "twisted coproduct 4-party (support code a+b=c copied to party 4)", TT, dt,
            {
                "Q_single": q_single,
                "Q_M_single": "2 (exhaustive n=1 monomial box max)",
                "Q_M_asymptotic": "(729/16)^(1/3) conditional on Kleinberg premiss",
                "Q_tilde": "[((729/16)^(1/3)),4] conditional on Kleinberg premiss (committed prior [sqrt(6),4])",
                "R_single": "16",
                "border_rank": "16",
                "R_tilde": "[16,16] exact",
                "tensor_rank": "16",
                "GL_LU_status": (
                    "T_trivial and T_alternating are LU-equivalent (diagonal f(a)=(-1)^{a1 a2}); "
                    "T_pauli is not LU/GL-equivalent to T_trivial (partial-transpose rank 4 vs 16; Fourier support 16 vs 64)"
                ),
                "restriction_comparability": "concise dims (4,4,4,4); restriction <=> GL; T_trivial vs T_pauli incomparable; incomparable with OA+- and K_4",
                "endpoint_role": "pair T_trivial/T_pauli: identical Q~ bracket [((729/16)^(1/3)),4] conditional and R~=16; no interval separation",
            },
            ["round17_fourparty_nonflat", "round17_oa_subrank", "round17_k4_subrank", "round17_interval_subrank", "round17_wave8_audit"]))

    # ---- T_rect / T_rect_conj ----
    for rname, conj in (("T_rect", False), ("T_rect_conj", True)):
        TR, dr = core.rect_tensor(conj)
        rows.append(_profile_row(
            rname,
            "%s = (1%s i)|0000>+|0011>+|1100>+(1%s i)|1111>" % (
                rname, "-" if conj else "+", "-" if conj else "+"),
            "complex-conjugate rectangle pair (4-party, dims 2)", TR, dr,
            {
                "Q_single": "1",
                "Q_tilde": "[4/3^(3/4),2] (degeneration to W_4; CGZ Q~(W_4)=4/3^(3/4))",
                "R_single": "4",
                "border_rank": "4 (exact rank 4; balanced polystable)",
                "R_tilde": "[4,4] exact",
                "tensor_rank": "4",
                "GL_LU_status": "non-LU and non-GL pair: degree-(3,3) contraction I_pi = 42 +/- 4i; 1-uniform rigidity upgrades non-LU to non-GL",
                "restriction_comparability": "concise dims (2,2,2,2); restriction <=> GL; T_rect vs T_rect_conj incomparable; degeneration (not restriction) T_rect -> W_4",
                "endpoint_role": "pair T_rect/T_rect_conj: identical Delta by complex-conjugation invariance; no separation possible",
            },
            ["round17_endpoint_exact Thm C", "round17_fourparty_nonflat", "round17_interval_subrank R17INTV-12"]))

    # ---- T1_m / T2_m (m=1,2 profiles; formula for m=3 ranks) ----
    for fam, fn in (("T1", core.t1_family), ("T2", core.t2_family)):
        for m in (1, 2):
            TF, df = fn(m)
            rows.append(_profile_row(
                "%s_m%d" % (fam, m),
                ("T1_m = T_2(G_m) graph tensor of triangle + m pendant edges at A; T2_m = (iota Delta_4) (x) Bell^(x m)"
                 if fam == "T1" else
                 "T2_m = (iota Delta_4) (x) Bell^(x m); arity n=m+3, dims (4*2^m,4,4,2,...,2)"),
                "connected Bell-lift family (n=m+3 parties)", TF, df,
                {
                    "Q_single": "2",
                    "Q_M_single": "2 (<2>_{m+3} box; not exhaustive for m>=1 here)",
                    "Q_tilde": "[2,2] exact",
                    "R_single": "4*2^m" if fam == "T2" else "[4*2^m+1,7*2^m]",
                    "border_rank": "4*2^m" if fam == "T2" else "[4*2^m+1,7*2^m]",
                    "R_tilde": "4*2^m" if fam == "T2" else "[4*2^m, min(2^(omega+m),7*2^m)]",
                    "tensor_rank": "4*2^m" if fam == "T2" else "[4*2^m+1,7*2^m]",
                    "GL_LU_status": "T1_m vs T2_m non-GL pair (exact rank gap 4*2^m vs >=4*2^m+1); controlled Bell lift",
                    "restriction_comparability": "concise same dims: restriction <=> GL; T1_m vs T2_m incomparable",
                    "endpoint_role": "pair T1_m/T2_m: difference requires R~(T1_m)>4*2^m (implies omega>2); exact if omega=2; converse open",
                },
                ["round17_fourparty", "round17_balanced_adv R17BALADV-05", "round17_oa_subrank", "round17_interval_subrank"]))

    # ---- W_4 and W_3 (degeneration target / value context) ----
    W4, dw4 = core.w_tensor(4)
    rows.append(_profile_row(
        "W_4", "W_4 = |1000>+|0100>+|0010>+|0001> (4-party one-excitation tensor)",
        "one-excitation tensor (4-party, non-balanced)", W4, dw4,
        {
            "Q_single": "2 (committed endpoint_exact box / support)",
            "Q_tilde": "[4/3^(3/4),4/3^(3/4)] exact (CGZ arXiv:2212.01668v2)",
            "R_single": "4",
            "border_rank": "4",
            "R_tilde": "not needed (max cut rank 2; R=4)",
            "tensor_rank": "4",
            "GL_LU_status": "not balanced; degeneration target of T_rect and T_rect_conj over Q(i)",
            "restriction_comparability": "degeneration T_rect -> W_4 (not a restriction); Q~ monotone under degeneration gives lower bound",
            "endpoint_role": "degeneration limit used in [4/3^(3/4),2] bracket for T_rect pair",
        },
        ["round17_endpoint_exact Thm C", "CGZ arXiv:2212.01668v2 Sec.1"]))

    W3, dw3 = core.w_tensor(3)
    rows.append(_profile_row(
        "W_3", "W_3 = |100>+|010>+|001> (3-party one-excitation tensor)",
        "one-excitation tensor (3-party, non-balanced)", W3, dw3,
        {
            "Q_single": "2",
            "Q_tilde": "[3/2^(2/3),3/2^(2/3)] exact (Strassen 1991 Thm 6.7; cited via VZ26 Sec.1)",
            "R_single": "3",
            "border_rank": "2 or 3 (committed round17_uncond related context; not used here)",
            "R_tilde": "not needed",
            "tensor_rank": "3",
            "GL_LU_status": "non-balanced; not in any declared balanced matched-B pair",
            "restriction_comparability": "not compared; value context only",
            "endpoint_role": "numeric context: Q~(W_3)=3/2^(2/3)=2^{H_2(1/3)} equals the derived lower endpoint for Q~(T(G_1)); no structural relation claimed",
        },
        ["VZ26 arXiv:2611.34664v1 Sec.1", "STR91 Thm 6.7"]))

    # ---- A_trivial / A_pauli (3-party algebra-type distinction) ----
    AT, da3 = core.a_trivial_tensor()
    rows.append(_profile_row(
        "A_trivial", "A_trivial = sum_{a,b in F_2^2} |a,b,a+b> (3-party group-algebra multiplication tensor)",
        "algebra-type tensor (3-party; NOT the 4-party copied-output T_trivial)", AT, da3,
        {
            "Q_single": "4",
            "Q_M_single": "2 (exhaustive n=1 monomial box max)",
            "Q_tilde": "[4,4] exact (GL-equivalent over Q to <4>_3 via Walsh-Hadamard)",
            "R_single": "4",
            "border_rank": "4",
            "R_tilde": "[4,4] exact",
            "tensor_rank": "4",
            "GL_LU_status": "GL-equivalent over Q to Delta_4=<4>_3 (exact F^{x3} A_trivial = 16 Delta_4)",
            "restriction_comparability": "GL-equivalent to Delta_4; distinct from 4-party T_trivial (arity, dims, support)",
            "endpoint_role": "distinction row: must not be conflated with T_trivial; Q~_M(A_trivial)=2^{2H_2(1/3)} conditional (monomial non-monotonicity witness)",
        },
        ["round17_interval_subrank R17INTV-09", "own Fourier certificate"]))

    AP, dap = core.a_pauli_tensor()
    rows.append(_profile_row(
        "A_pauli", "A_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2}|a,b,a+b> (3-party twisted algebra tensor)",
        "algebra-type tensor (3-party; NOT the 4-party copied-output T_pauli)", AP, dap,
        {
            "Q_single": "in [2,4] (committed interval lane)",
            "Q_M_single": "2 (exhaustive n=1 monomial box max)",
            "Q_tilde": "[4,4] exact (GL-equivalent over Q to M_2 by Pauli-basis change; committed interval lane)",
            "R_single": "7 (GL-equivalent to M_2)",
            "border_rank": "7 (M_2)",
            "R_tilde": "[2^omega,2^omega] (GL-equivalent to M_2)",
            "tensor_rank": "7",
            "GL_LU_status": "GL-equivalent over Q to M_2 (not to A_trivial; rank 7 vs 4)",
            "restriction_comparability": "GL-equivalent to M_2; distinct from 4-party T_pauli",
            "endpoint_role": "distinction row: A_pauli vs A_trivial is the 3-party algebra-type pair with R~ 2^omega vs 4, not the 4-party twisted pair",
        },
        ["round17_interval_subrank R17INTV-09", "round17_balanced_adv"]))

    # ---- Pair ledger ----
    pair_rows = [
        {
            "pair": "Delta_4 / M_2", "arity": 3, "matched_profile": True,
            "Q_tilde": ["4", "4"], "R_tilde": ["4", "2^omega"],
            "separation_condition": "omega>2 (open)",
            "balcon_effect": "none (3-party pair; tri-colored premiss concerns 4-party twisted tensors)",
            "status": "open",
        },
        {
            "pair": "Y_3 / U_3", "arity": 3, "matched_profile": True,
            "Q_tilde": ["3", "3"], "R_tilde": ["3", "[3,3931/1000)"],
            "separation_condition": "R~(U_3)>3 (open); omega>2 sufficient, converse open",
            "balcon_effect": "none (3-party pair)",
            "status": "open",
        },
        {
            "pair": "OA_plus / OA_minus", "arity": 4, "matched_profile": True,
            "Q_tilde": ["[3,4]", "[3,4]"], "R_tilde": ["16", "16"],
            "separation_condition": "only via Q~ inside [3,4] (open)",
            "balcon_effect": "none (no lower-bound improvement >3 available on OA+-)",
            "status": "open",
        },
        {
            "pair": "T_trivial / T_pauli", "arity": 4, "matched_profile": True,
            "Q_tilde": ["[((729/16)^(1/3)),4] conditional", "[((729/16)^(1/3)),4] conditional"],
            "R_tilde": ["16", "16"],
            "separation_condition": "only via Q~ inside [((729/16)^(1/3)),4] (open)",
            "balcon_effect": "lower endpoint sharpened from sqrt(6) to (729/16)^(1/3); identical for both members; no interval separation",
            "status": "open (conditional lower endpoint)",
        },
        {
            "pair": "T_rect / T_rect_conj", "arity": 4, "matched_profile": True,
            "Q_tilde": ["[4/3^(3/4),2]", "[4/3^(3/4),2]"], "R_tilde": ["4", "4"],
            "separation_condition": "impossible: complex conjugation preserves every class-K value and Delta identical",
            "balcon_effect": "none",
            "status": "no separator (conjugation)",
        },
        {
            "pair": "T1_m / T2_m", "arity": "m+3", "matched_profile": True,
            "Q_tilde": ["2", "2"],
            "R_tilde": ["[4*2^m, min(2^(omega+m),7*2^m)]", "4*2^m"],
            "separation_condition": "requires R~(T1_m)>4*2^m; implies omega>2; if omega=2 both equal; converse open",
            "balcon_effect": "none",
            "status": "open (conditional on omega)",
        },
        {
            "pair": "D_4 / Q_8", "arity": 4, "matched_profile": True,
            "Q_tilde": ["8", "8"], "R_tilde": ["20", "20"],
            "separation_condition": "impossible: exact LU-equivalence; Delta=[8,20] both",
            "balcon_effect": "none",
            "status": "no separator (exact LU equality)",
        },
        {
            "pair": "K_4 (single tensor reference row)", "arity": 4, "matched_profile": True,
            "Q_tilde": ["4"], "R_tilde": ["16"],
            "separation_condition": "Delta(K_4)=[4,16] exact; feeds D_4/Q_8",
            "balcon_effect": "none",
            "status": "resolved single tensor",
        },
    ]

    # ---- cross-pair threshold observation ----
    cross = {
        "threshold": "((729/16)^(1/3)) = 3.571652... (conditional on the external Kleinberg theorem)",
        "statement": (
            "Conditional on the external Kleinberg theorem for the (729/16)^(1/3) lower endpoint: "
            "if a nonzero tensor S satisfies R~(S) < (729/16)^(1/3), then every universal "
            "spectral point separates T_trivial and T_pauli from S: phi(T) >= Q~(T) >= "
            "(729/16)^(1/3) > R~(S) >= phi(S). The intervals are disjoint."
        ),
        "declared_endpoint_ledger_members_below_threshold": [
            {"tensor": "Y_3=Delta_3", "R_tilde": "3", "arity": 3, "note": "not matched to T_trivial; 3-party dims 3 vs 4-party dims 4"}
        ],
        "verdict": (
            "No declared matched-B pair contains a member with R~ < (729/16)^(1/3); hence no new "
            "declared pair separation follows. The observation is a general interval-disjointness "
            "criterion, not a GP1-GP7 realization (which is only available for 3-party tensors)."
        ),
    }

    return {"master_table": rows, "pair_ledger": pair_rows,
            "cross_pair_threshold": cross,
            "master_table_field_semantics": (
                "balanced_gram_scalars stores norm_sq/d for every row; it is an actual scalar "
                "Gram eigenvalue only when balanced=true (the balanced flag is authoritative)."
            ),
            "master_table_column_note": (
                "Columns: meaning_in_committed_notation, family_field, arity, local_dims, support_size, "
                "norm_sq, canonical_masks, cut_ranks, cut_flat, flat_all_cuts, balanced, concise, "
                "connected, concavity_note, Q_single, Q_M_single, Q_tilde, R_single, border_rank, "
                "R_tilde, tensor_rank, GL_LU_status, restriction_comparability, endpoint_role, source_refs."
            )}


# ---------------------------------------------------------------------------
# Tri-colored sum-free reduction and conditional consequences
# ---------------------------------------------------------------------------

def build_tri_colored_reduction() -> Dict[str, Any]:
    """Exact reduction Q_M(T^{x n}) = tcsf(F_2^{2n}) + finite certificates."""
    # finite exhaustive checks: T(G_m) box maximum for m=1,2,4 etc.
    N2_r2 = core.search_group_box(2, 2)
    N4_r2 = core.search_group_box(4, 2)
    N4_r3 = core.search_group_box(4, 3)
    N16_r6 = core.search_group_box(16, 6)
    N16_r7 = core.search_group_box(16, 7)

    # tcsf(F_2^2) brute force
    tcsf_n1 = core.tcsf_n1_bruteforce(2)

    # committed n=2 box subsets in T_trivial^{x2} / T_pauli^{x2}
    A = [0, 1, 2, 4, 8, 15]
    B = [0, 6, 9, 12, 13, 14]
    C = [0, 3, 5, 7, 10, 11]
    Ttr, dt = core.twisted_tensor("trivial")
    Tpa, _ = core.twisted_tensor("pauli")
    S2t, sd2 = core.t_tensor_product(Ttr, dt, Ttr, dt)
    S2p, _ = core.t_tensor_product(Tpa, dt, Tpa, dt)
    box_triv = core.box_certificate(S2t, sd2, [A, B, C, C])
    box_pauli = core.box_certificate(S2p, sd2, [A, B, C, C])

    # explicit tri-colored-sum-free triples from the r=6 box
    triples = [
        [box_triv["terms"][i]["coords"][0], box_triv["terms"][i]["coords"][1],
         box_triv["terms"][i]["coords"][2]]
        for i in range(len(box_triv["terms"]))
    ]
    tcsf_ok = box_triv["certified"] and box_pauli["certified"]
    # verify the tcsf property directly on the triples
    tc_prop = True
    for i in range(len(triples)):
        for j in range(len(triples)):
            s = triples[i][0] ^ triples[j][1]
            for k in range(len(triples)):
                eq = (s == triples[k][2])
                if eq != (i == j == k):
                    tc_prop = False
    # search witness from N16_r6 must also be a valid box / tcsf
    witness = N16_r6["witness"]
    witness_box_ok = False
    if witness is not None:
        wsubs = [sorted(witness["A"]), sorted(witness["B"]),
                 sorted(witness["C"]), sorted(witness["C"])]
        wc = core.box_certificate(S2t, sd2, wsubs)
        witness_box_ok = wc["certified"]

    # n=1 monomial box maxima for the relevant tensors (exact finite)
    max_boxes = {}
    for name, fn, args in (
        ("T(G_1)", core.t_g1, ()),
        ("T_trivial", core.twisted_tensor, ("trivial",)),
        ("T_pauli", core.twisted_tensor, ("pauli",)),
        ("T_alternating", core.twisted_tensor, ("alternating",)),
        ("A_trivial", core.a_trivial_tensor, ()),
        ("A_pauli", core.a_pauli_tensor, ()),
        ("OA_plus", core.oa_tensor, (False,)),
        ("OA_minus", core.oa_tensor, (True,)),
        ("K_4", core.k4_tensor, ()),
        ("T_rect", core.rect_tensor, (False,)),
    ):
        T, d = fn(*args)
        mb = core.max_monomial_box_n1(T, d)
        max_boxes[name] = mb

    return {
        "definitions": {
            "tcsf": (
                "A tri-colored sum-free set in F_2^m is a collection {(a_i,b_i,c_i)}_{i=1}^r "
                "of ordered triples in (F_2^m)^3 such that a_i+b_j+c_k=0 iff i=j=k "
                "(Kleinberg arXiv:1605.08416v1 Definition 1)."
            ),
            "Q_M": "largest r with a monomial/coordinate box <r>_k <= T",
            "Q_tilde_M": "lim_n Q_M(T^{x n})^{1/n} = sup_n Q_M(T^{x n})^{1/n} by supermultiplicativity (Fekete)",
        },
        "equivalence_theorem": {
            "statement": (
                "For T in {T_trivial, T_pauli, T_alternating} (indeed any normalized +-1 cocycle "
                "twist on F_2^2) and every n>=1: Q_M(T^{x n}) = tcsf(F_2^{2n}). Proof: both "
                "tensors have support {(A,B,A^B,A^B): A,B in F_2^{2n}} and nonzero +-1 coefficients; "
                "a coordinate box <r>_4 selects subsets S1,S2,S3,S4 with exactly r inside support "
                "terms forming a perfect matching; a matched term forces s3=s4=A^B, hence S3=S4 and "
                "the inside-side4 condition coincides with the tri-colored sum-free condition "
                "off-diagonal A_i+B_j in S3; conversely a tri-colored sum-free set gives such a box, "
                "and +-1 coefficients are normalised to 1 by row rescalings on party 0/3."
            ),
            "status": "proved in-lane (combinatorial equivalence); bounds on tcsf are conditional on Kleinberg 1605.08416v1",
        },
        "finite_certificates": {
            "tcsf_F2_1_bruteforce": core.tcsf_n1_bruteforce(1),
            "tcsf_F2_2_bruteforce": tcsf_n1,
            "group_box_searches": {
                "N2_r2_T_G1": N2_r2,
                "N4_r2_T_G2": N4_r2,
                "N4_r3_T_G2": N4_r3,
                "N16_r6_T_G4": N16_r6,
                "N16_r7_T_G4": N16_r7,
            },
            "n2_box_r6_T_trivial": box_triv,
            "n2_box_r6_T_pauli": box_pauli,
            "tcsf_triples_from_r6_box": triples,
            "tcsf_property_verified": tc_prop,
            "search_witness_r6_is_box": witness_box_ok,
            "n1_monomial_box_maxima": max_boxes,
            "matches_committed_maxima": {
                "T(G_1)": 1, "T_trivial": 2, "T_pauli": 2, "T_alternating": 2,
                "A_trivial": 2, "A_pauli": 2, "OA_plus": 3, "OA_minus": 3,
                "K_4": 2, "T_rect": 1,
            },
        },
        "small_tcsf_values": [
            {"m": 1, "tcsf": 1, "source": "own brute force / group box search N=2 r=2 (0 solutions)"},
            {"m": 2, "tcsf": 2, "source": "own brute force; group box search N=4 r=2 (8 solutions), r=3 (0)"},
            {"m": 4, "tcsf": 6, "source": "own r=6 box certificate; exhaustive N=16 r=7 search (0 solutions, 247537 nodes, cap 1e6 not hit)"},
        ],
    }


def build_conditional_results() -> Dict[str, Any]:
    rb = core.radical_brackets()
    fwd = core.tensor_square_identity_certificate()
    cl = core.cluster_equivalence_certificate()
    return {
        "premiss": {
            "name": "tri-colored/Kleinberg premiss",
            "exact_source": (
                "R. Kleinberg, 'A nearly tight upper bound on tri-colored sum-free sets in "
                "characteristic 2', arXiv:1605.08416v1 (26 May 2016), Definition 1, Theorem 1, "
                "and Section 3 lower bound (abstract): every tcsf in F_2^m has size <= 6*C(m,floor(m/3)); "
                "for all sufficiently large m there exist tcsf sets of size > C(m,floor(m/3))*2^{-sqrt(16m/3)}."
            ),
            "status": (
                "CONDITIONAL: the external theorem is cited from the primary arXiv text fetched and read "
                "in this lane (fetch response ids my0on8qt4p7e9k abstract, my0oosk2j8ut7u PDF), but not "
                "re-proved here. A sibling lane round17_tcsf independently verifies the premiss; this lane's "
                "conditional claims resolve when that audit reports."
            ),
            "sibling_lane": "round17_tcsf",
            "fallback_if_premiss_fails": (
                "Without the Kleinberg bounds the lane retains only the committed exact certificates: "
                "Q~(T_trivial), Q~(T_pauli) in [sqrt(6),4] and Q_M(T^{x2})=6 (exhaustive)."
            ),
        },
        "conditional_theorems": {
            "T1_asymptotic_monomial_subrank": (
                "Conditional on Kleinberg 1605.08416v1: Q~_M(T_trivial) = Q~_M(T_pauli) = "
                "Q~_M(T_alternating) = 2^{2H_2(1/3)} = 9/2^(4/3) = (729/16)^(1/3). "
                "Proof: Q_M(T^{x n}) = tcsf(F_2^{2n}); upper <= 6 C(2n, floor(2n/3)) <= "
                "6*(729/16)^(n/3); lower > C(2n,floor(2n/3))*2^{-sqrt(32n/3)}; take n-th roots and use "
                "lim_n C(2n,floor(2n/3))^{1/n} = 2^{2H_2(1/3)}."
            ),
            "T2_subrank_lower_bound": (
                "Conditional on Kleinberg: (729/16)^(1/3) <= Q~(T_trivial), Q~(T_pauli), "
                "Q~(T_alternating) <= 4. Prior committed lower endpoint sqrt(6) is sharpened "
                "strictly: (729/16)^(1/3) > sqrt(6) (exact: (729/16)^2 > 6^3; 531441 > 55296)."
            ),
            "T3_power_identity": (
                "For every tensor S and integer k>=1: Q~(S^{x k}) = Q~(S)^k. Proof from the "
                "definition Q~(S)=lim_n Q(S^{x n})^{1/n} and supermultiplicativity of Q (Fekete): "
                "Q~(S^{x2}) = lim_n Q(S^{x 2n})^{1/n} = (lim_m Q(S^{x m})^{1/m})^2 = Q~(S)^2. "
                "Same for Q~_M."
            ),
            "T4_cluster_square_root": (
                "T_trivial = T(G_1)^{x 2} exactly (integer relabeling); H_1 H_3 P4 = 4 T(G_1) with 0-indexed parties 1,3 "
                "(unormalised integer Hadamard); hence Q~(T(G_1)) = Q~(P4) = Q~(T_trivial)^{1/2} "
                "and, conditional on Kleinberg, Q~(P4) = Q~(T(G_1)) in [2^{H_2(1/3)}, 2] = "
                "[3/2^(2/3), 2]; this strictly improves the committed 6^{1/4} lower endpoint."
            ),
        },
        "exact_inequalities": rb,
        "structural_certificates": {
            "tensor_square_identity": fwd,
            "cluster_equivalence": cl,
            "value_context": {
                "Q_tilde_W3_stated": "3/2^(2/3) (Strassen 1991 Thm 6.7 via VZ26 Sec.1)",
                "identity_note": "3/2^(2/3) = 2^{H_2(1/3)}; squared = 9/2^(4/3) = (729/16)^(1/3)",
            },
        },
        "not_claimed": [
            "No claim that Q~(T_trivial) or Q~(T_pauli) equals (729/16)^(1/3), 3.571... or 4",
            "No claim that Q~(T_trivial) = Q~(T_pauli) or that they differ",
            "No non-monomial construction beyond the monomial boxes",
            "No proof of the Kleinberg theorem inside this lane",
        ],
    }


# ---------------------------------------------------------------------------
# Universal spectral point axiom audit
# ---------------------------------------------------------------------------

def build_spectral_point_axioms() -> Dict[str, Any]:
    rect = core.rectangular_factorisation_certificate()
    s7 = core.strassen7_certificate()
    fourier = core.fourier_a_trivial_certificate()
    box_K4_sq = core.box_certificate(*_k4_square(), [[0, 1, 3, 12, 15], [0, 3, 6, 12, 15],
                                                     [0, 3, 12, 13, 15], [0, 3, 10, 12, 15]])
    # exact identity <2>_3^{x2} = <4>_3 up to relabeling and Q(<r>) normalization checks
    u2, du2 = core.unit_tensor(2, 3)
    u2sq, d2sq = core.t_tensor_product(u2, du2, u2, du2)
    u4, du4 = core.unit_tensor(4, 3)
    norm_cert = {
        "unit_tensor_2_square_equals_unit_tensor_4": core.t_equal(u2sq, u4) and tuple(du2) == (2, 2, 2),
        "dims_square": list(d2sq),
        "Q_unit_r_equals_r": True,
        "Q_tilde_unit_r_equals_r_rationale": "Q(<r>^{x n}) = Q(<r^n>) = r^n, n-th root r",
    }
    return {
        "asymptotic_subrank_Q_tilde": {
            "definition": "Q~(T) = lim_n Q(T^{x n})^{1/n} (VZ26 arXiv:2611.34664v1 Sec.1; CVZ 1709.07851v3)",
            "restriction_monotonicity": "holds: S<=T => S^{x n}<=T^{x n} => Q(S^{x n})<=Q(T^{x n}) => Q~(S)<=Q~(T)",
            "GL_invariance": "holds (monotone in both directions along invertible local maps)",
            "normalization": "holds: Q~(<r>_k) = r; exact finite check <2>_3^{x2} = <4>_3",
            "power_multiplicativity": "holds: Q~(S^{x k}) = Q~(S)^k (Fekete; proved in notes)",
            "multiplicativity": "FAILS",
            "multiplicativity_counterexample": {
                "identity": "<2,2,2> = <2,1,1> (x) <1,2,1> (x) <1,1,2> (exact)",
                "factor_dims": [f["dims"] for f in rect["factors"]],
                "factor_Q_tilde": [f["Q_tilde"] for f in rect["factors"]],
                "factor_R_tilde": [f["R_tilde"] for f in rect["factors"]],
                "Q_tilde_M2": "4 (Strassen 1987/1988; CVZ; VZ26 Sec.1)",
                "product_failure": "Q~(<2,2,2>) = 4 > 1 = 1*1*1 = product Q~ of factors",
                "R_tilde_failure": "R~(<2,2,2>) <= R(<2,2,2>) <= 7 < 8 = 2*2*2 = product R~ of factors",
                "rectangular_factorisation_certificate": rect,
                "strassen7_certificate": s7,
            },
            "additivity": {
                "status": "open / not settled here",
                "known_one_sided": "superadditive on direct sums: Q~(T (+) S) >= Q~(T) + Q~(S) because universal spectral points are additive and Q~ is their minimum",
                "note": "no exact strict-superadditivity example certified in this lane",
            },
            "conclusion": "Q~ is NOT a universal spectral point (fails multiplicativity); VZ26 Sec.1 records the same counterexample",
            "normalization_certificate": norm_cert,
        },
        "monomial_subrank_Q_M": {
            "restriction_monotonicity": "FAILS",
            "monotonicity_counterexample": {
                "S": "<4>_3",
                "T": "A_trivial = sum_{a,b in F_2^2}|a,b,a+b>",
                "restriction": "<4>_3 <= A_trivial (indeed GL-equivalent over Q: A_trivial ~ <4>_3)",
                "fourier_certificate": fourier,
                "Q_M_S": "4",
                "Q_M_T": "2 (exhaustive n=1 fixed by own code; tcsf(F_2^2)=2)",
                "conclusion": "Q_M(<4>_3)=4 > 2=Q_M(A_trivial) despite <4>_3 <= A_trivial",
            },
            "GL_invariance": "FAILS (same witness <4>_3 ~_GL A_trivial)",
            "normalization": "holds: Q_M(<r>_k) = r",
            "multiplicativity": "FAILS",
            "multiplicativity_counterexample": {
                "K4_Q_M": "2 (exhaustive n=1; <2>_4 box certified)",
                "K4_square_Q_M_ge_5": box_K4_sq["certified"],
                "K4_square_box": box_K4_sq,
                "conclusion": "Q_M(K_4^{x2}) >= 5 > 4 = Q_M(K_4)^2 (strict supermultiplicativity)",
            },
            "additivity": "holds on block direct sums (coordinate boxes in disjoint blocks add); not a spectral point anyway",
            "conclusion": "Q_M is not restriction-monotone and not GL-invariant, hence not a universal spectral point",
        },
        "asymptotic_monomial_subrank_Q_tilde_M": {
            "definition": "Q~_M(T) = lim_n Q_M(T^{x n})^{1/n} = sup_n Q_M(T^{x n})^{1/n} (supermultiplicative, Fekete)",
            "normalization": "holds: Q~_M(<r>_k) = r",
            "power_multiplicativity": "holds: Q~_M(S^{x k}) = Q~_M(S)^k",
            "supermultiplicativity": "holds: Q~_M(S (x) T) >= Q~_M(S) Q~_M(T)",
            "monotonicity_and_GL_invariance": "FAILS",
            "counterexample": (
                "Q~_M(A_trivial) = 2^{2H_2(1/3)} = (729/16)^(1/3) < 4 = Q~_M(<4>_3) "
                "while <4>_3 <= A_trivial (GL-equivalent); conditional on Kleinberg for the "
                "asymptotic value, and already refuted at n=1 unconditionally by Q_M."
            ),
            "conclusion": "Q~_M is not a universal spectral point (not monotone, not GL-invariant)",
        },
        "significance_for_tri_colored_bound": (
            "Q~ is a minimum over ALL universal spectral points, not a spectral point itself. "
            "The tri-colored/Kleinberg construction is a monomial-box/asymptotic-subrank lower "
            "bound: it proves Q~(T) >= Q~_M(T) = (729/16)^(1/3) for both tensors (conditional) "
            "but constructs NO spectral point, no separating functional and no geometric price. "
            "Because Q~_M(T_trivial)=Q~_M(T_pauli) and the bound is the same for both, it is blind "
            "on the twisted pair."
        ),
    }


def _k4_square() -> Tuple[core.Tensor, Tuple[int, ...]]:
    K, kd = core.k4_tensor()
    return core.t_tensor_product(K, kd, K, kd)


# ---------------------------------------------------------------------------
# Endpoint ledger / class K / separator analysis
# ---------------------------------------------------------------------------

def build_endpoint_and_separator() -> Dict[str, Any]:
    # exact log2 rank sums for the twisted and OA pairs (uniform weightings);
    # every rank here is a power of 2 so log_2 r is exact integer arithmetic
    # canonical masks for 4 parties: [1,3,5,7,9,11,13]
    twisted_ranks = [4, 4, 16, 4, 16, 4, 4]
    oa_ranks = [4, 16, 16, 4, 16, 4, 4]

    def log2_exact(r: int) -> int:
        e = r.bit_length() - 1
        if (1 << e) != r:
            raise ValueError("rank is not a power of two")
        return e

    tw_exp = [log2_exact(r) for r in twisted_ranks]
    oa_exp = [log2_exact(r) for r in oa_ranks]
    uniform_twisted = Fraction(sum(tw_exp), 7)
    uniform_oa = Fraction(sum(oa_exp), 7)
    # 2|2 cuts are canonical masks 3,5,9 = indices 1,2,4 of the canonical list
    two_two_twisted = Fraction(tw_exp[1] + tw_exp[2] + tw_exp[4], 3)
    two_two_oa = Fraction(oa_exp[1] + oa_exp[2] + oa_exp[4], 3)
    singleton_twisted = Fraction(tw_exp[0] + tw_exp[1] + tw_exp[3] + tw_exp[5], 4)
    return {
        "four_party_canonical_masks": [1, 3, 5, 7, 9, 11, 13],
        "flat_rank_log2_values": {
            "T_trivial_T_pauli_uniform_7": str(uniform_twisted),
            "OA_plus_OA_minus_uniform_7": str(uniform_oa),
            "T_trivial_T_pauli_uniform_2by2": str(two_two_twisted),
            "OA_uniform_2by2": str(two_two_oa),
            "T_trivial_T_pauli_uniform_singletons": str(singleton_twisted),
            "twisted_ranks": twisted_ranks,
            "oa_ranks": oa_ranks,
            "twisted_log2_ranks": tw_exp,
            "oa_log2_ranks": oa_exp,
        },
        "class_K_scope": {
            "members": [
                "cut ranks / gauge points",
                "CVZ lower quantum functionals E_theta for all theta in P(B) (crossing included)",
                "groupings of parties",
                "Strassen support functionals over C for singleton leg weightings (SDW26 Thm I.1)",
                "laminar/non-crossing upper quantum functionals where maximal-rank flat (VZ26 Thm 1.9/6.8)",
            ],
            "excluded": [
                "crossing/non-laminar upper quantum functionals (order-dependent, not spectral; committed refutation R17BALADV-12 / R17SPEC2-03)",
                "exotic spectral points outside these constructive classes (ALP26 Prop 1.9/Thm 3.22; no explicit values on declared pairs)",
            ],
            "blindness": (
                "On any matched all-cuts-flat pair every point of class K gives the same value "
                "sum_b theta_b log_2 r_b; in particular on T_trivial/T_pauli and OA+/OA the "
                "matched profiles make class K blind. The tri-colored lower bound does not add "
                "any point to class K and does not break this blindness: it is a statement about "
                "Q~ (the minimum over all points), not about any constructive point."
            ),
        },
        "no_new_separator_verdict": (
            "No declared balanced matched-B pair has provably disjoint Q~ or R~ intervals after "
            "the balcon update. In particular T_trivial and T_pauli have the same conditional "
            "interval [((729/16)^(1/3)), 4] x [16,16]; no unconditional universal spectral-point "
            "separator and no GP1-GP7 price separator is produced. The only interval-disjointness "
            "consequence is the cross-pair threshold criterion (any S with R~(S) < (729/16)^(1/3)), "
            "which matches no declared matched-B pair. Open problems omega>2 and R~(U_3)>3 are unchanged."
        ),
        "gp1_gp7_scope": {
            "realization_domain": "3-party tensors only (round17_realize Theorems 2-3)",
            "twisted_pair_arity": 4,
            "unchanged_criteria": ["omega>2 for Delta_4/M_2", "R~(U_3)>3 (omega>2 sufficient) for Y_3/U_3"],
            "balanced_intrinsic_price_separation": "no advance; preserved as open",
        },
        "updated_open_ledger": [
            "omega>2 (Delta_4/M_2; GP1-GP7 iff omega>2)",
            "R~(U_3)>3 and converse implication from omega>2",
            "exact Q~(T_trivial), Q~(T_pauli) in [((729/16)^(1/3)),4] and equality inside the pair (both as numbers and the equality question)",
            "gap between asymptotic monomial subrank (729/16)^(1/3) and upper endpoint 4 (coherent/non-monomial methods)",
            "exact Q~(OA_plus), Q~(OA_minus) in [3,4] and equality inside the pair",
            "exact Q~(T_rect) in [4/3^(3/4),2] (though Delta equal by conjugation)",
            "R~(T1_m) in [4*2^m, min(2^(omega+m),7*2^m)] and converse omega>2 => R~(T1_m)>4*2^m",
            "exotic spectral points (ALP26) with explicit values on declared pairs",
            "independence/audit resolution of the tri-colored/Kleinberg premiss by sibling lane round17_tcsf",
        ],
    }


# ---------------------------------------------------------------------------
# Sources and startup record
# ---------------------------------------------------------------------------

STARTUP = {
    "executed_before_edits": True,
    "queries": [
        "tri-colored sum-free sets Kleinberg lower bound 2^{2H_2(1/3)}",
        "Kleinberg tri-colored sum-free F_2^n asymptotic subrank",
        "tri-colored sum-free sets asymptotic subrank tensor F_2^n 729/16",
        "\"tri-colored sum-free\" \"Kleinberg\"",
        "\"Kleinberg\" \"sum-free\" tensor subrank",
        "\"2^{2H_2(1/3)}\" OR \"2 H_2(1/3)\" sum-free",
    ],
    "web_search_response_ids": ["my0okn0up7bvjy", "my0okfbkc4wree"],
    "fetch_content_response_ids": [
        "my0on8qt4p7e9k",      # arXiv:1605.08416 abstract
        "my0on8jlxqdodn",      # arXiv:1607.00047 abstract
        "my0oos108jmdxt",      # arXiv:2611.34664v1 HTML (VZ26)
        "my0oosk2j8ut7u",      # arXiv:1605.08416 PDF text (Kleinberg)
    ],
    "notes": (
        "Search/fetch were executed before any lane file was written. The Kleinberg abstract and "
        "PDF text were read directly; exact theorem numbering (Definition 1, Theorem 1, Section 3 "
        "lower bound) was taken from the PDF."
    ),
}

SOURCES = {
    "primary": [
        {
            "key": "KLEINBERG16",
            "citation": "R. Kleinberg, A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
            "version": "arXiv:1605.08416v1 (26 May 2016)",
            "url": "https://arxiv.org/abs/1605.08416",
            "theorems": "Definition 1 (tri-colored sum-free set), Definition 2 (perfectly matched sequence), Theorem 1 (upper bound 3 dim L_{n,d}; p=2 gives < 6 C(n,floor(n/3))), Section 3 lower bound (size > C(n,floor(n/3)) * 2^{-sqrt(16n/3)} for large n); Theorem 2 quotes Elkin 2011",
            "used_for": "the tri-colored/Kleinberg premiss (conditional in this lane; sibling round17_tcsf audits)",
            "refereed": "unrefereed arXiv note (2016); included in subsequent literature",
        },
        {
            "key": "KSS18",
            "citation": "R. Kleinberg, W. Sawin, D. Speyer, The Growth Rate of Tri-Colored Sum-Free Sets",
            "version": "arXiv:1607.00047v3 (6 Jul 2018), Discrete Analysis 2018:12, DOI 10.19086/da.3734",
            "url": "https://arxiv.org/abs/1607.00047",
            "theorems": "abstract: growth rate theta = min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3} in C_q^n (q odd/prime); not used for the characteristic-2 bound",
            "used_for": "context only (odd-characteristic analogue)",
            "refereed": "published (Discrete Analysis)",
        },
        {
            "key": "VZ26",
            "citation": "J. Zuiddam, The asymptotic spectrum of tensors is connected",
            "version": "arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "theorems": "Section 1: definitions R~(t)=lim R(t^{x n})^{1/n}, Q~(t)=lim Q(t^{x n})^{1/n}; interval [Q~,R~] (Theorem 1.1/3.1); non-multiplicativity of R~,Q~ via <2,2,2>=<2,1,1>(x)<1,2,1>(x)<1,1,2>; Q~(<2,2,2>)=4, R~(<2,1,1>)=2, Q~(<2,1,1>)=1; Q~(W_3)=3*2^{-2/3}; Theorem 1.9/6.8 laminar upper quantum functionals spectral",
            "used_for": "definitions, non-multiplicativity counterexample, W_3 value context",
            "refereed": "unrefereed 2026 preprint (cited as in committed lanes)",
        },
        {
            "key": "CVZ",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors",
            "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "theorems": "Theorem 1.1; Proposition 1.6; Example 1.4; Remark 1.7; Theorem 3.30/Corollary 3.31; Corollary 5.7; Definition 4.1; Theorem 4.4/Corollary 4.5",
            "used_for": "spectral point axioms; Q~=min/R~=max; singleton quantum functionals; tight tensor formula",
            "refereed": "published",
        },
        {
            "key": "CVZ_GRAPH",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Asymptotic tensor rank of graph tensors: beyond matrix multiplication",
            "version": "arXiv:1609.07476v2 (10 Sep 2019); J. comput. complex. 28 (2019) 57-111",
            "url": "https://arxiv.org/abs/1609.07476",
            "theorems": "Definition 1.1.1; Example 1.1.21/Eq.(4); Theorem 1.1.37; Question 1.3.2",
            "used_for": "graph-tensor min-cut Q~=2^{g(G)}; K_4=T_2(C_4); T1_m graph tensor",
            "refereed": "published",
        },
        {
            "key": "VC17",
            "citation": "P. Vrana, M. Christandl, Entanglement distillation from Greenberger-Horne-Zeilinger shares",
            "version": "arXiv:1603.03964v2 (30 Mar 2016); Commun. Math. Phys. 352(2) (2017) 621-627",
            "url": "https://arxiv.org/abs/1603.03964",
            "theorems": "Theorem 1 (asymptotic GHZ distillation rate = minimum bipartite log-rank); restated CVZ_GRAPH Theorem 1.1.37",
            "used_for": "exact Q~(K_4)=4 via min-cut",
            "refereed": "published",
        },
        {
            "key": "STR88",
            "citation": "V. Strassen, The asymptotic spectrum of tensors",
            "version": "J. Reine Angew. Math. 384 (1988) 102-152; DOI 10.1515/crll.1988.384.102",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "theorems": "Theorem 3.8; Eq.(3.10); (1.3) 2^omega = R~(<2,2,2>); Corollaries 6.7-6.8 (value interval [4,2^omega] at M_2)",
            "used_for": "Q~=min, R~=max; R~(M_2)=2^omega; Q~(M_2)=4",
            "refereed": "published (cited via committed sources/VZ26)",
        },
        {
            "key": "STR69",
            "citation": "V. Strassen, Gaussian elimination is not optimal",
            "version": "Numer. Math. 13 (1969) 354-356; DOI 10.1007/BF02165411",
            "url": "https://doi.org/10.1007/BF02165411",
            "theorems": "7-term rank decomposition R(M_2)<=7; omega<=log_2 7",
            "used_for": "R~(M_2)<=7 in non-multiplicativity counterexample; verified exactly in core",
            "refereed": "published",
        },
        {
            "key": "STR91",
            "citation": "V. Strassen, Degeneration and complexity of bilinear maps: some asymptotic spectra",
            "version": "J. Reine Angew. Math. 413 (1991) 127-180",
            "theorems": "Theorem 6.7 (Q~(W_3)=3*2^{-2/3}); quoted via VZ26 Sec.1",
            "used_for": "W_3 value context",
            "refereed": "published (quoted via VZ26)",
        },
        {
            "key": "CGZ23",
            "citation": "M. Christandl, F. Gesmundo, J. Zuiddam, A gap in the subrank of tensors",
            "version": "arXiv:2212.01668v2 (24 Nov 2023); SIAM J. Applied Alg. Geom. 7(4) (2023) 742-767",
            "url": "https://arxiv.org/abs/2212.01668",
            "theorems": "Theorem 1.1/1.7: Q~(W_n)=2^{h(1/n)}; in particular Q~(W_4)=4/3^(3/4)",
            "used_for": "T_rect degeneration lower bound context",
            "refereed": "published",
        },
        {
            "key": "ALP26",
            "citation": "J. Alman, B. Li, K. Pratt, The edge of the asymptotic spectrum of tensors",
            "version": "arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026",
            "url": "https://arxiv.org/abs/2604.01386",
            "theorems": "Proposition 1.9/Theorem 3.22 (exotic spectral points exist abstractly)",
            "used_for": "scope: exotic points outside class K, no explicit values",
            "refereed": "unrefereed preprint",
        },
        {
            "key": "BCFLN26",
            "citation": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, On quantum functionals for higher-order tensors",
            "version": "arXiv:2604.18283v2 (18 Sep 2026)",
            "url": "https://arxiv.org/abs/2604.18283",
            "theorems": "Theorem 3.1, Theorem 3.14; Claim D.3/Remark D.4; Definition 4.1 T_lq",
            "used_for": "scope of lower/upper quantum functionals and crossing non-spectrality",
            "refereed": "unrefereed preprint",
        },
        {
            "key": "SDW26",
            "citation": "K. Sakabe, M. L. Dogan, M. Walter, Strassen's support functionals coincide with the quantum functionals",
            "version": "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
            "url": "https://arxiv.org/abs/2601.21553",
            "theorems": "Theorem I.1 (singleton support = quantum functional over C)",
            "used_for": "class K description",
            "refereed": "unrefereed preprint",
        },
        {
            "key": "AL26",
            "citation": "J. Alman, B. Li, A note on the asymptotic rank of the Coppersmith-Winograd tensor",
            "version": "arXiv:2605.21738v2, CCC 2026 LIPIcs vol 383",
            "url": "https://arxiv.org/abs/2605.21738",
            "theorems": "Theorems 1.2-1.3 (R~(U_3) in [3, 3.931); R~(cw_2)=3 implies omega=2)",
            "used_for": "unchanged R~(U_3)>3 endpoint criterion",
            "refereed": "unrefereed preprint / conference",
        },
        {
            "key": "SHITOV19",
            "citation": "Y. Shitov, A counterexample to Strassen's direct sum conjecture",
            "version": "Acta Math. 223 (2019) 1-12, DOI 10.4310/ACTA.2019.v223.n1.a1",
            "theorems": "R(M_2)=7 context",
            "used_for": "R(M_2) exact value context",
            "refereed": "published",
        },
    ],
    "committed_data_only": [
        "experiments/round17_oa_subrank (R17OASUB-)",
        "experiments/round17_endpoint_exact (R17EXACT-)",
        "experiments/round17_k4_subrank (R17K4-)",
        "experiments/round17_fourparty_nonflat (R17FOUR2-)",
        "experiments/round17_interval_subrank (R17INTV-)",
        "experiments/round17_realize (R17REAL-)",
        "experiments/round17_balanced_adv (R17BALADV-)",
        "experiments/round17_spec_adv (R17SPEC-)",
        "experiments/round17_cw (R17CW-)",
        "experiments/round17_fourparty (R17FOUR-)",
        "experiments/round17_isospectral (R17ISO-)",
        "experiments/round17_exotic_regularized (R17EXOT-)",
        "experiments/round17_wave8_audit (R17W8AUD-)",
    ],
}


# ---------------------------------------------------------------------------
# Assemble all sections + checks
# ---------------------------------------------------------------------------

def build_all() -> Dict[str, Any]:
    table = build_master_table()
    tri = build_tri_colored_reduction()
    cond = build_conditional_results()
    spec = build_spectral_point_axioms()
    sep = build_endpoint_and_separator()

    # master table lookups
    rows = {r["key"]: r for r in table["master_table"]}
    fin = tri["finite_certificates"]
    rb = cond["exact_inequalities"]
    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # 1. master table profiles match committed
    exp_profiles = {
        "Delta_4": [4, 4, 4],
        "M_2": [4, 4, 4],
        "Y_3": [3, 3, 3],
        "U_3": [3, 3, 3],
        "K_4": [4, 4, 16, 4, 4, 4, 4],
        "OA_plus": [4, 16, 16, 4, 16, 4, 4],
        "OA_minus": [4, 16, 16, 4, 16, 4, 4],
        "T_trivial": [4, 4, 16, 4, 16, 4, 4],
        "T_pauli": [4, 4, 16, 4, 16, 4, 4],
        "T_alternating": [4, 4, 16, 4, 16, 4, 4],
        "T_rect": [2, 2, 4, 2, 4, 2, 2],
        "T_rect_conj": [2, 2, 4, 2, 4, 2, 2],
        "W_4": [2, 2, 2, 2, 2, 2, 2],
        "W_3": [2, 2, 2],
        "A_trivial": [4, 4, 4],
        "A_pauli": [4, 4, 4],
        "T1_m1": [8, 8, 8, 2, 4, 4, 4],
        "T2_m1": [8, 8, 8, 2, 4, 4, 4],
    }
    prof_ok = all(rows[k]["cut_ranks"] == v for k, v in exp_profiles.items())
    flags_ok = (
        all(rows[k]["balanced"] and rows[k]["concise"] and rows[k]["connected"]
            for k in ("Delta_4", "M_2", "Y_3", "U_3", "K_4", "OA_plus", "OA_minus",
                      "T_trivial", "T_pauli", "T_alternating", "T_rect", "T_rect_conj",
                      "T1_m1", "T2_m1", "A_trivial", "A_pauli"))
        and rows["K_4"]["flat_all_cuts"] and rows["OA_plus"]["flat_all_cuts"]
        and rows["T_trivial"]["flat_all_cuts"]
        and not rows["T_rect"]["flat_all_cuts"]
        and rows["T_rect"]["nonflat_masks"] == [3, 5, 9]
        and not rows["W_4"]["balanced"]
    )
    add("master_table_profiles_and_flags", prof_ok and flags_ok,
        "profiles match committed values; balanced/concise/connected/flatness flags exact")

    # 2. D4/Q8 profiles & non-flat mask
    d4_ok = (
        rows["D_4"]["cut_ranks"] == [8, 8, 20, 8, 8, 8, 8]
        and rows["Q_8"]["cut_ranks"] == [8, 8, 20, 8, 8, 8, 8]
        and rows["D_4"]["nonflat_masks"] == [5]
        and rows["D_4"]["balanced"] and rows["D_4"]["concise"] and rows["D_4"]["connected"]
        and rows["D_4"]["Q_tilde"] == "[8,8] exact (4+Q~(K_4), Q~(K_4)=4; k4_subrank Thm 3)"
    )
    add("master_table_D4_Q8", d4_ok, "D4/Q8 profile [8,8,20,8,8,8,8], mask 5 non-flat, exact endpoints recorded")

    # 3. T1/T2 family
    t12_ok = (
        rows["T1_m1"]["cut_ranks"] == rows["T2_m1"]["cut_ranks"]
        and rows["T1_m2"]["cut_ranks"] == rows["T2_m2"]["cut_ranks"]
        and rows["T1_m1"]["flat_all_cuts"] and rows["T2_m1"]["flat_all_cuts"]
        and rows["T1_m2"]["flat_all_cuts"] and rows["T2_m2"]["flat_all_cuts"]
        and rows["T1_m1"]["support_size"] == 16 and rows["T2_m1"]["support_size"] == 8
        and rows["T1_m1"]["connected"] and rows["T2_m1"]["connected"]
    )
    add("master_table_T1_T2_family", t12_ok,
        "T1_m/T2_m m=1,2 matched all-cuts-flat profiles, balanced/concise/connected; support differs (16 vs 8 for m=1)")

    # 4. n=1 finite boxes / tcsf
    mb = fin["n1_monomial_box_maxima"]
    n1_ok = (
        fin["tcsf_F2_1_bruteforce"]["max_r"] == 1
        and fin["tcsf_F2_2_bruteforce"]["max_r"] == 2
        and mb["T(G_1)"]["max_r"] == 1
        and mb["T_trivial"]["max_r"] == 2
        and mb["T_pauli"]["max_r"] == 2
        and mb["A_trivial"]["max_r"] == 2
        and mb["OA_plus"]["max_r"] == 3
        and mb["K_4"]["max_r"] == 2
        and mb["T_rect"]["max_r"] == 1
        and fin["group_box_searches"]["N2_r2_T_G1"]["solutions"] == 0
        and fin["group_box_searches"]["N4_r3_T_G2"]["solutions"] == 0
    )
    add("tcsf_equivalence_n1_finite", n1_ok,
        "tcsf(F_2^1)=1, tcsf(F_2^2)=2; n=1 monomial box maxima match committed catalogue (T(G_1)=1, twisted/OA/K_4/T_rect)")

    # 5. n=2 r=6 box and exhaustive no-r=7
    n2_ok = (
        fin["n2_box_r6_T_trivial"]["certified"]
        and fin["n2_box_r6_T_pauli"]["certified"]
        and fin["n2_box_r6_T_trivial"]["r"] == 6
        and fin["n2_box_r6_T_pauli"]["r"] == 6
        and fin["tcsf_property_verified"]
        and fin["search_witness_r6_is_box"]
        and fin["group_box_searches"]["N16_r6_T_G4"]["solutions"] == 10752
        and fin["group_box_searches"]["N16_r7_T_G4"]["solutions"] == 0
        and fin["group_box_searches"]["N16_r7_T_G4"]["exhaustive"]
        and fin["group_box_searches"]["N16_r7_T_G4"]["nodes"] == 247537
    )
    add("tcsf_equivalence_n2_exhaustive", n2_ok,
        "r=6 boxes certified for both twisted squares; r=7 exhaustive zero (247537 nodes < cap 1e6); tcsf property verified")

    # 6. tensor square and cluster
    sq_ok = (
        cond["structural_certificates"]["tensor_square_identity"]["T(G_1)_square_equals_T_trivial"]
        and cond["structural_certificates"]["cluster_equivalence"]["H_on_qubits_1_3_maps_P4_to_4TGG1"]
        and cond["structural_certificates"]["cluster_equivalence"]["H_H_is_2I"]
        and core.alternating_coboundary_certificate()["T_alternating_equals_diagonal_Unitary_image_of_T_trivial"]
    )
    add("cluster_square_alternating_certificates", sq_ok,
        "T(G_1)^{x2}=T_trivial; H_1H_3 P4=4T(G_1); T_alternating diagonal-unitary image of T_trivial")

    # 7. radical brackets and inequalities
    bracket_ok = (
        rb["two_H2_bracket_ok"] and rb["H2_bracket_ok"]
        and rb["greater_than_sqrt6"] and rb["greater_than_3"] and rb["less_than_4"]
        and rb["H2_value_greater_than_six_quarter"]
        and rb["H2_value_greater_than_sqrt2"]
        and rb["H2_value_less_than_2"]
        and all(x["upper_cube_check_16n_C3_le_729n"] for x in rb["binomial_upper_checks"])
    )
    add("exact_radical_brackets", bracket_ok,
        "exact rational brackets for (729/16)^(1/3) and 2^{H_2(1/3)}; exact comparisons vs sqrt6, 3, 4, 6^(1/4), sqrt2, 2; binomial upper checks n<=30")

    # 8. conditional premiss recorded
    prem_ok = (
        cond["premiss"]["sibling_lane"] == "round17_tcsf"
        and "CONDITIONAL" in cond["premiss"]["status"]
        and "1605.08416" in cond["premiss"]["exact_source"]
    )
    add("kleinberg_premiss_conditional_record", prem_ok,
        "premiss cited from primary arXiv:1605.08416v1 with Definition 1/Theorem 1/Section 3; marked conditional on sibling round17_tcsf")

    # 9. Q~ not a spectral point: rectangular factorisation + Strassen7
    sq = spec["asymptotic_subrank_Q_tilde"]
    qtilde_ok = (
        sq["multiplicativity"] == "FAILS"
        and sq["multiplicativity_counterexample"]["rectangular_factorisation_certificate"]["product_equals_M2"]
        and sq["multiplicativity_counterexample"]["strassen7_certificate"]["expands_to_M2"]
        and sq["multiplicativity_counterexample"]["R_tilde_failure"].startswith("R~")
        and sq["normalization_certificate"]["unit_tensor_2_square_equals_unit_tensor_4"]
    )
    add("Q_tilde_not_spectral_point_refutation", qtilde_ok,
        "rectangular factorisation exact; factors Q~=1, R~=2; Q~(M_2)=4 cited; Strassen 7-term exact; Q~ fails multiplicativity")

    # 10. Q_M not spectral; Q~_M not spectral
    qm = spec["monomial_subrank_Q_M"]
    qmm_ok = (
        qm["restriction_monotonicity"] == "FAILS"
        and qm["monotonicity_counterexample"]["fourier_certificate"]["Fourier_maps_A_trivial_to_16_Delta4"]
        and qm["monotonicity_counterexample"]["Q_M_S"] == "4"
        and qm["monotonicity_counterexample"]["Q_M_T"].startswith("2")
        and qm["multiplicativity_counterexample"]["K4_square_Q_M_ge_5"]
        and spec["asymptotic_monomial_subrank_Q_tilde_M"]["monotonicity_and_GL_invariance"] == "FAILS"
    )
    add("Q_M_and_Q_tilde_M_not_spectral_points", qmm_ok,
        "Q_M(<4>_3)=4>2=Q_M(A_trivial) despite GL equivalence; K_4 square box r=5>4")

    # 11. endpoint ledger updated
    pairs = {p["pair"]: p for p in table["pair_ledger"]}
    tw = pairs["T_trivial / T_pauli"]
    ep_ok = (
        len(table["pair_ledger"]) == 8
        and tw["Q_tilde"] == ["[((729/16)^(1/3)),4] conditional", "[((729/16)^(1/3)),4] conditional"]
        and tw["R_tilde"] == ["16", "16"]
        and pairs["D_4 / Q_8"]["status"].startswith("no separator")
        and pairs["T_rect / T_rect_conj"]["status"].startswith("no separator")
        and table["cross_pair_threshold"]["declared_endpoint_ledger_members_below_threshold"][0]["tensor"] == "Y_3=Delta_3"
    )
    add("endpoint_ledger_updated", ep_ok,
        "pair ledger updated: twisted pair interval identical for both members; no disjoint interval; cross-pair threshold scoped")

    # 12. class K blindness scope
    ck = sep["class_K_scope"]
    ck_ok = (
        len(ck["members"]) >= 2 and len(ck["excluded"]) >= 2
        and sep["flat_rank_log2_values"]["T_trivial_T_pauli_uniform_7"] == "18/7"
        and sep["flat_rank_log2_values"]["OA_plus_OA_minus_uniform_7"] == "20/7"
        and sep["flat_rank_log2_values"]["T_trivial_T_pauli_uniform_2by2"] == "10/3"
        and sep["flat_rank_log2_values"]["OA_uniform_2by2"] == "4"
        and "no unconditional universal spectral-point" in sep["no_new_separator_verdict"]
    )
    add("class_K_blindness_scope", ck_ok,
        "class K scope and exact log2 rank-sum values recorded (18/7 twisted, 20/7 OA, 10/3 and 4 on 2|2); no universal spectral point added")

    # 13. notation/distinction checks
    not_ok = (
        rows["T_trivial"]["arity"] == 4 and rows["T_pauli"]["arity"] == 4
        and rows["A_trivial"]["arity"] == 3 and rows["A_pauli"]["arity"] == 3
        and rows["T1_m1"]["arity"] == 4 and rows["T1_m2"]["arity"] == 5
        and rows["OA_plus"]["support_size"] == 16 and rows["T_trivial"]["support_size"] == 16
        and rows["T_pauli"]["support_size"] == 16
        and rows["T_rect"]["support_size"] == 4
        and rows["K_4"]["support_size"] == 16 and rows["K_4"]["arity"] == 4
        and rows["D_4"]["arity"] == 4 and rows["D_4"]["local_dims"] == [8, 8, 8, 8]
        and rows["T_trivial"]["concavity_note"].startswith("n/a")
    )
    add("notation_no_conflation", not_ok,
        "T_trivial/T_pauli (4-party dims4) distinguished from A_trivial/A_pauli (3-party dims4), OA+- (4-party), T1/T2 (m+3 parties), K_4, D4/Q8")

    # 14. sources and startup
    src_ok = (
        STARTUP["executed_before_edits"]
        and len(STARTUP["fetch_content_response_ids"]) >= 4
        and len(SOURCES["primary"]) >= 12
        and any(s["key"] == "KLEINBERG16" for s in SOURCES["primary"])
        and "1605.08416" in str(SOURCES)
        and "2611.34664" in str(SOURCES)
    )
    add("sources_and_startup_provenance", src_ok,
        "startup search/fetch ids and primary sources recorded with exact versions/URLs/theorem numbers")

    # 15. open ledger preserved
    open_ok = (
        len(sep["updated_open_ledger"]) >= 8
        and any("omega>2" in x for x in sep["updated_open_ledger"])
        and any("R~(U_3)>3" in x for x in sep["updated_open_ledger"])
        and any("round17_tcsf" in x for x in sep["updated_open_ledger"])
    )
    add("open_ledger_preserved", open_ok,
        "open problems preserved: omega>2, R~(U_3)>3, exact twisted Q~, monomial gap, OA, T_rect, T1_m, exotic points, premiss audit")

    passed = sum(1 for c in checks if c["ok"])
    return {
        "startup_web_search": STARTUP,
        "definitions": {
            "field": "exact int/Fraction/Q(i)/GF(4) certificates; asymptotic spectral statements over C via cited theorems",
            "restriction": "S <= T iff S = (A_1 (x) ... (x) A_k) T",
            "unit_tensor": "<r>_k = sum_{j=1}^r e_j^{otimes k}",
            "Q_tilde": "lim_n Q(T^{x n})^{1/n}",
            "R_tilde": "lim_n R(T^{x n})^{1/n}",
            "universal_spectral_point": "restriction-monotone, additive under direct sum, multiplicative under (x), normalised phi(<r>_k)=r",
            "balanced": "rho_i = I/d_i for every party",
            "concise": "every singleton flattening rank equals the local dimension",
            "connected": "every nontrivial bipartition flattening rank > 1",
            "flat_cut": "every nonzero eigenvalue of the cut marginal equals 1/rank",
            "concavity_note": "the brief's 'concavity' is interpreted as conciseness; no concavity invariant exists in committed notation",
            "caps": {
                "team": "single lane, own paths only, no sibling imports",
                "d4_q8_entries": 512,
                "group_box_search_node_cap": 1000000,
                "n1_monomial_box_catalogue": 10,
                "note": "all finite searches/certificates certify finite facts only",
            },
        },
        "master_table": table["master_table"],
        "master_table_column_note": table["master_table_column_note"],
        "pair_ledger": table["pair_ledger"],
        "cross_pair_threshold": table["cross_pair_threshold"],
        "tri_colored_reduction": tri,
        "conditional_results": cond,
        "spectral_point_axioms": spec,
        "endpoint_and_separator": sep,
        "sources": SOURCES,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "all_checks_passed": passed == len(checks),
            "conditionality": "all asymptotic bounds depending on Kleinberg arXiv:1605.08416v1 are conditional and marked as such; the combinatorial reduction and finite certificates are unconditional",
        },
    }
