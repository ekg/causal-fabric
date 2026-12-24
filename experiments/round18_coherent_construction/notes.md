# Round-18 lane `round18_coherent_construction` — corrected post-audit notes

Owner `round18-coherent-construction` · prefix `R18CCOH-` · round 18.

## 0. Post-audit status

The independent `round18_coherent_audit` (`R18COHAUD-07/08`) refuted the
forward proof lemma of the proposed duplicate-output reduction (Theorem 1)
by the exact `Mat_2(C)⊗Mat_2(C)` counterexample `T_1=E_11,T_2=E_22,T_3=E_11`,
`u_1=E_11+E_12,u_2=E_22,u_3=-E_12`: `sum_c T_c⊗u_c=E_11⊗E_11+E_22⊗E_22`
but `dim span{u_c}=3>2=dim D_2` and `u_1` is non-diagonal. Consequently:

1. The **converse** of the duplicate-output reduction is proved and
   explicitly certified for both n=2 boxes: disjoint nonempty classes
   `C_1..C_r`, nonzero scalars `lambda_c`, full-row-rank `P,Q` with
   `P M_j Q^T=E_jj` imply `<r>_4 <= T_omega` via `A_1=P,A_2=Q`, `A_3` row
   lambda on `C_j`, `A_4` row 1 on `C_j`.
2. The **forward** statement of Theorem 1 is OPEN; the proposed proof lemma
   is refuted.
3. The proposed **Theorem 2** `Q(T_omega)<=N/2` for every even `N` and
   nonzero `omega` is OPEN; its proof depends on the invalid forward step.
   No bound `Q(T^{⊗n})<=2^{2n-1}`, no n=2 bracket `[6,8]`, no n<=6 witness
   obstruction, and no exact `Q(T(G_3))=4` is promoted. The exact integer
   threshold table remains arithmetic only and conditional on the unproven
   theorem.
4. Unconditional verified values: `Q(T_trivial)=2` (imported committed
   R17K4-08), `Q(T_pauli)=2` (independently proved by
   `round18_q2_proof`, `round18_q2_adv`, `round18_geometry_compression` and
   reconciled in `round18_q2_audit`), `Q(T_trivial^{⊗2}) in [6,16]`,
   `Q(T_pauli^{⊗2}) in [6,12]`.
5. Verified lower-bound certificates: `<2>_4<=T_trivial,T_pauli`; `<6>_4`
   in both tensor squares (subsets `A=[0,1,2,4,8,15]`,
   `B=[0,6,9,14,13,12]`, `C=D=[0,3,5,7,10,11]`); `<4>_4<=T(G_3)` by the
   explicit rational character restriction; tensor-product identities give
   `<16>_4<=T_trivial^{⊗3}` and `<12>_4<=T_pauli^{⊗3}`. Exact non-tightness
   of `T(G_m)` for every `m>=1` is proved.
6. Coherent extraction advantage over `9/2^{4/3}`: OPEN; no construction and
   no asymptotic no-go from this lane. `Q~` remains in `[9/2^{4/3},4]`.

## 1. Arithmetic threshold table (conditional only)

For `x=9/2^{4/3}=(729/16)^{1/3}`, least integer `r_n>x^n` is the least `r`
with `16^n r^3>729^n`: `r_1..r_8 = 4,13,46,163,582,2076,7415,26483`.
The arithmetic inequality `2^{10n-3}<729^n` holds n=1..6 and fails n=7, but
without Theorem 2 it is not a witness obstruction. The only unconditional
finite obstruction is the separate `round18_coherent_obstruction` bound
`Q(T_pauli^{⊗2})<=12<13`; `T_trivial^{⊗2}` target 13 remains open.

## 2. Proof of the converse (valid)

If `<r>_4 = sum_j e_j^{⊗4}` is obtained via `A_i` and the class data satisfy
`P M_j Q^T=E_jj` with `M_j[a,b]=mu_j(a^b)omega(a,b)`, setting `A_1=P`,
`A_2=Q`, `A_3[row j,c]=lambda_c` on `C_j` (0 otherwise), `A_4[row j,c]=1`
on `C_j` gives coefficient `delta_{j,abc...}` matching the diagonal unit;
exact entrywise checks are in `core.reduction_certificate_from_box` for both
n=2 boxes. The forward direction is NOT used.

## 3. Exact N=8 lower certificate

With `G=F_2^3`, `p=(3,5,6,7)`, pairs `(0,4),(1,3),(6,7),(2,5)`, and
lambdas `±1/16`, the character matrices `chi(p_j,a)` (`±1`) on parties 0,1
and row-selectors on parties 2,3 contract `T(G_3)` exactly to `<4>_4`
(4 nonzero entries all 1). This proves `Q(T(G_3))>=4`; unconditional upper is
8, exact value 4 remains conditional on Theorem 2.

## 4. Non-tightness

For any `m>=1`, no injective `u_i:F_2^m->Z` satisfies
`u_1(a)+u_2(b)+u_3(a^b)+u_4(a^b)=0` on all support: comparing `a=0` with
`a=b` for `b!=0` gives `2(u_1(b)-u_1(0))=0`, contradicting torsion-free Z
and injectivity. Exact nullspace checks at m=1,2 are recorded in results.
CVZ tight-tensor formulas are inapplicable.

## 5. Open ledger and audit status

Open: forward Theorem 1, Theorem 2, exact `Q(T(G_m))` m>=4, coherent
`Q~` in `[9/2^{4/3},4]`, exact n=2 values, coherent rate advantage, exotic
spectral points, source `P_E`. Historical audit verdicts and
`R18COHAUD-07/08` remain separate; this corrected note supersedes all
earlier provisional prose in this lane.
