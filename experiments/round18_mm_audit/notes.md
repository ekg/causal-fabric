# Round-18 independent adversarial audit lane `round18_mm_audit`

Owner `round18-mm-audit` · round 18 · claim prefix `R18MMA-` · base commit
`b09ab1e` · lane directory `experiments/round18_mm_audit/` · test file
`tests/test_round18_mm_audit.py`.

Commands:

```bash
python3 -m experiments.round18_mm_audit.run_all
python3 -m pytest -q tests/test_round18_mm_audit.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`, and
modular arithmetic over `GF(p)`. There is no floating point, no randomness, no
wall clock and no sibling or target import in `core.py`, `sections.py`,
`run_all.py`, `data/results.json` or `manifest.json`. The committed target
`experiments/round18_mm_connection` and the committed Round-17 siblings
(`round17_balanced_adv`, `round17_balanced`, `round17_balcon`,
`round17_interval_subrank`, `round17_k4_subrank`) were read only as
text/JSON/TSV, never imported or edited. Bounded exact computations certify
finite facts only; the `Q(M_2) <= 2` statement over `C` rests on the audited
symbolic proof (and on CLVW20 Proposition 15), not on finite search.

**Primary-source verification.** `web_search` / `fetch_content` were executed
before building this lane. Main fetched sources: Landsberg
arXiv:math/0407224v3 PDF; KMZ20 arXiv:2002.09472v3 HTML and LIPIcs CCC 2020
PDF; CLVW20 arXiv:1809.08185v2 PDF (`https://arxiv.org/abs/1809.08185`);
CVZ_GRAPH arXiv:1609.07476v2; VC17 arXiv:1603.03964v2; CVZ23
arXiv:1709.07851v3; VZ26 arXiv:2611.34664v1 (Vrana–Zuiddam); VVWXZ24
arXiv:2307.07970v2; Alman–Li arXiv:2605.21738v2 HTML; lefttosolve.com problem
page raw HTML. Failed fetch: `https://hexagonmath.org/2612.04515v1`
(DNS EAI_AGAIN). Unrelated: arXiv:2612.04515 is a hep-ph review and
arXiv:2612.07631 is a nucl-th paper.

---

## 0. Executive verdict

1. **Target snapshot is internally consistent.** `manifest.json`
   `results_sha256 = 7fa2c877a17021cbe14a47483f66efb386cfaacad67e13355547f0c8bdd7691b`,
   54552 bytes, all 7 source hashes match disk, 22/22 checks pass, 18 claims
   (13 proved, 4 independently reproduced, 1 refuted). Read-only.
2. **Structural identities confirmed.** `M_2 = T_2(C_3)` up to party-0 bit
   swap `(0,2,1,3)`, `K_4 = T_2(C_4)` up to the same swap,
   `M_2 ⊗ M_2 = M_4` under `((i1,j1),(i2,j2)) -> (2i1+i2,2j1+j2)`; supports
   8, 16, 64 and profiles `[4,4,4]`, `[4,4,16,4,4,4,4]` recomputed exactly.
3. **Slice block identity and rank-one-free slice space confirmed.** The
   coefficient-wise identity `rowperm(S(c)) = blockdiag(N(c),N(c))`,
   `N = [[c0,c2],[c1,c3]]`, holds by an exact matrix-of-linear-forms check;
   `rank S(c) = 2 rank N(c) ∈ {0,2,4}`; the 4-dim slice space contains no
   rank-1 matrix, so `R(M_2) ≥ 5`.
4. **`Q(M_2) = 2` value confirmed; every step of the target proof verified.**
   The seven steps (rank B = rank C = 3; `B'(I_2⊗N_p)V = E_pp`; `rank N_p = 1`
   by Sylvester `3+3-4=2`; rank-one factorization; at most one A-rank-1 `p`
   and at most one C-rank-1 `p` via `Q(u)∩Q(v)=0` and
   `K(v)∩K(v')=C^2⊗(v^⊥∩v'^⊥)=0`; pigeonhole `2<3`) are valid; no gap or
   field assumption found. Independent finite certificates: explicit
   `<2>_3 ≤ M_2` box contracts exactly to `<2>_3`; exhaustive `n=1` monomial
   box search 3375 boxes max 2 (16 maximisers); no subrank-3 image for any
   rank-3 triple over GF(2) (3375 triples), GF(3) (64000) or GF(5)
   symmetry-reduced (48672 triples; GL_2×GL_2 two-orbit reduction verified
   constructively and the local-symmetry identity verified over Q).
5. **Novelty of `Q(M_2)=2` REFUTED (D01).** Christandl–Lucia–Vrana–Werner,
   *Tensor network representations from the geometry of entangled states*,
   SciPost Phys. 9, 042 (2020), arXiv:1809.08185v2, **Proposition 15** proves
   `MaMu_n(3)` does **not** restrict to `GHZ_{n²−n+1}(3)`; for `n=2` this is
   `M_2 ≱ 〈3〉_3`, hence `Q(M_2) ≤ 2` in 2020, and the same passage notes
   `M_2 ⊴ 〈3〉_3`, i.e. the strict gap `Q(M_2)=2 < 3 = Q̄(M_2)`. The target
   does not cite CLVW20. The inaccessible 2026 note (Vengrovski, Hexagon
   2612.04515v1, 20 Dec 2026) is reported by lefttosolve.com to prove
   `Q_r ≤ r(r+1)/2` with equality only at `r=1,3`, strictness for even sides,
   and Lean-verified `(Q_1,Q_2,Q_3,Q_4)=(1,2,6,9)` — again `Q_2=2`. The
   target's self-contained proof is a valid independent proof of a known
   value; priority is not established.
6. **Rank/border rank confirmed.** Strassen 7-term decomposition equals
   `M_2` over `Q`; own slice bound `R ≥ 5`; Landsberg arXiv:math/0407224v3
   Theorem 4.1 (`rank(M_A) ≥ 2 dim A − 1`, fetched) gives `2·4−1 = 7`;
   Landsberg's title theorem gives border rank 7. Holds over C and Q.
7. **Border subrank/geometric rank QUALIFIED over Q (D07).** KMZ20 Theorem 3
   (body Theorem 6.1 / LIPIcs Theorem 17; fetched) gives
   `Q̄(〈2,2,2〉) = GR(〈2,2,2〉) = ⌈3·4/4⌉ = 3` over an algebraically closed
   field (C). Over Q only `2 ≤ Q̄_Q(M_2) ≤ 3` is established; target's
   Theorem 4(b) omits the field qualifier.
8. **Endpoints confirmed conditional on cited theorems.** `Q~(M_2)=4`,
   `R~(M_2)=2^ω`, `Δ(M_2)=[4,2^ω]`, `Δ(Δ_4)=[4,4]` via CVZ_GRAPH
   Definition 1.1.22 / Proposition 1.1.16 / Theorem 1.1.37, VC17 Theorem 1,
   CVZ Proposition 1.6, VZ26 Theorem 1.1 (Vrana–Zuiddam
   arXiv:2611.34664v1: `{f(s)}` is a closed interval = `[Q~(s),R~(s)]`).
9. **`ω ≤ 2371552/1000000 = 74111/31250 < 3` exact, but stale (D06).**
   VVWXZ24 arXiv:2307.07970v2 abstract states `ω ≤ 2.371552`; the exact
   comparison `2371552 < 3000000` gives `2^ω < 8`. However VZ26 (cited by the
   target) reports the 2026 bound `ω ≤ 9/4` [Ope26], and Alman–Li
   arXiv:2605.21738v2 (cited) states current best `ω < 2.371339`. The
   audited inequality `2^ω < 8` remains true (sharpens to `2^ω ≤ 2^{9/4}`).
   No `ω > 2` proof exists or is claimed.
10. **Rectangular factorization/non-multiplicativity confirmed, novelty
    qualified (D11).** `M_2 = 〈2,1,1〉⊗〈1,2,1〉⊗〈1,1,2〉` after party-2 bit
    swap; factors dims `(2,1,2),(2,2,1),(1,2,2)`, `Q=Q~=1`, `R=R~=2`;
    inequalities `2>1`, `4>1`, `7<8`, `2^ω<8`. The factorization is KMZ20
    Remark 6.3 and appears in VZ26; non-multiplicativity is CVZ23 Remark 1.7.
11. **Spectral/GP1–GP7 equivalence qualified (D08).** Threshold derivation
    `φ(Δ_4)=4`, `φ(M_2)≥4`, `max φ(M_2)=2^ω`, gap iff `ω>2` is valid; the
    GP1–GP7 price equivalence depends on committed `round17_realize`
    Theorems 2–3 (3-party only, themselves depending on geoexist Theorem 9)
    and was not independently reproved. Target claims.tsv status `proved`
    for claim 08 is overstrong; notes say conditional.
12. **Resource separation, padding, class K, GP8, graphs and unmatched
    ledgers confirmed.** `Q(Δ_4)=4>2=Q(M_2)`, `R(Δ_4)=4<7=R(M_2)`, border
    rank `4<7`; padded profiles `[4,4,4,1,4,4,4]` flat for both with
    supports 8 vs 4; gauge `[4,4,4]`, log₂ average 2, uniform singleton
    quantum value 4 both; `e_ab=2/3`, perimeter sum 2; `Y_3/M_2` (`3<4`),
    `W_3/M_2` (`27/4<8`), `Y_3/U_3` matched `[3,3,3]` flat, `Q` 3 vs 2,
    `R` 3 vs 4 over C, `3 ≤ R~(U_3) < 3931/1000` (Alman–Li Theorem 1.3);
    6-graph cut-rank formula `2^{#cut edges}` on all canonical cuts,
    bipartite `R~=2^{maxcut}` (`C_4`: `[4,16]`; `P_4`, star: `Q~=2,R~=8`),
    `C_5` `[4]`×`[16,32]`, complete `K_4` graph `Q~=8`, `[16,64]` open.
13. **Verdict ledger:** 22 entries — confirmed 15, qualified 6, refuted 1.
    **Discrepancy register:** 13 entries (D01–D13).

---

## 1. Target snapshot and sibling snapshot (read-only)

`target_snapshot` records SHA-256 of the committed target `results.json`
(54 552 bytes) and every target source, the 22/22 passing checks, the 18
claims (13 proved / 4 independently reproduced / 1 refuted), and the
read-only flag. `sibling_snapshot` records SHA-256 and claim status counts
for the five Round-17 siblings. `sibling_text_evidence` confirms the quoted
strings are present in committed sibling text, including the internal
sibling discrepancy D11: `round17_k4_subrank/notes.md` Corollary 5.1 states
`Q(T_pauli)=Q_M(T_pauli)=2` while `claims.tsv` row 08 still states
`Q(T_pauli) in [2,3] ... open`.

## 2. Audit of the `Q(M_2) ≤ 2` proof (step by step)

Target Theorem 3 assumes `(A⊗B⊗C)M_2 = 〈3〉_3` with `A,B,C : C^4 → C^3`.

1. **Slice reduction.** Target `A`-slices are `E_{11},E_{22},E_{33}`, so
   `D = span(E_{pp}) ⊆ B S C^T`; `I_3 ∈ D` has rank 3, hence
   `rank B = rank C = 3`. Valid.
2. **Block form.** `M = P^{-1}(I_2⊗N)` with `P` the row permutation
   `(0,2,1,3)`; set `B' = B P^{-1}`, `V = C^T` (both rank 3); then
   `B'(I_2⊗N_p)V = E_{pp}` for `p=1,2,3`. Valid (symbolic linear-form
   identity verified coefficient-wise; note `P` acts on rows only so columns
   keep the standard `C^2_block ⊗ C^2_internal` ordering).
3. **`rank N_p = 1`.** If `rank N_p = 2`, `I_2⊗N_p` is invertible and
   `rank(B'(I_2⊗N_p)V) ≥ 3+3−4 = 2` by Sylvester, contradicting
   `rank E_{pp}=1`. `N_p ≠ 0`, so `rank N_p=1`. Valid.
4. **Rank-one factorization.** `N_p = u_p v_p^T`,
   `I_2⊗N_p = (I_2⊗u_p)(I_2⊗v_p^T)`, `A_p = B'(I_2⊗u_p)` (3×2),
   `C_p = (I_2⊗v_p^T)V` (2×3), `A_p C_p = E_{pp}`; Sylvester
   `1 ≥ rank A_p + rank C_p − 2` gives `rank A_p + rank C_p ≤ 3` with both
   nonzero, so at least one is 1. Valid.
5. **At most one A-rank-1 `p`.** `rank A_p = 1` iff `b ∈ Q(u_p)` where
   `b` spans `ker B'` and `Q(u) = im(I_2⊗u) = C^2⊗span(u)`. If two indices,
   `Q(u_p) ∩ Q(u_q) ∋ b ≠ 0`, forcing `u_p ∥ u_q` and `Q(u_p)=Q(u_q)=:Q`;
   then `im A_p = B'(Q)` is a line `L`, and `A_p C_p = E_{pp}` forces
   `L = span(e_p)`, likewise `span(e_q)`, contradiction. Valid (exact
   intersection checks: dim 0 for independent, 2 for equal).
6. **At most one C-rank-1 `p`.** `rank C_p = 3 − dim(W_V∩K(v_p))` with
   `K(v) = C^2⊗v^⊥`; rank 1 iff `K(v_p) ⊆ W_V` (`W_V = im V`, dim 3).
   Two such give `dim(K(v_p)∩K(v_q)) ≥ 2+2−3 = 1`; but
   `K(v_p)∩K(v_q) = C^2⊗(v_p^⊥∩v_q^⊥) = 0` when `v_p,v_q` are independent;
   otherwise `C_p ∝ C_q`, and `A_p C_p = E_{pp}` forces row space
   `span(e_p^T)`, contradiction. Valid (exact intersection checks 0/2).
7. **Pigeonhole.** Three indices, two at-most-once colours, `2<3`:
   contradiction. Valid.

No hidden algebraic-closure or characteristic assumption appears (ranks,
kernels, the two-cover argument and rank-one factorization work over any
field). Independent finite corroboration: over GF(2) all 15³ = 3375 rank-3
kernel-line triples, over GF(3) all 40³ = 64000 triples, and over GF(5) all
2·156² = 48672 triples with the first factor restricted to the two rank
orbits of the verified `GL_2×GL_2` local symmetry (`(g1⊗g2⊗g3)M_2 = M_2`
checked over Q on 4 generator triples; transitivity on rank-1 and rank-2
projective 2×2 matrices verified constructively for q=2,3,5): zero triples
yield a concise rank-3 (subrank-3) image. Finite searches are corroboration
only, not a proof over C.

## 3. Literature resolution of `Q(M_2)`: known 2, not 3

- **CLVW20** (SciPost Phys. 9, 042 (2020), arXiv:1809.08185v2), Proposition
  15: `bond(GHZ_k(3)) > (1+√(4k−3))/2`; equivalently
  `MaMu_n(3) ≱ GHZ_{n²−n+1}(3)`. Explicitly: *“Setting n=2, this shows in
  particular, that 2 2 2 ≱ 3 but 2 2 2 ⊴ 3. Hence bond(GHZ_3(3)) > 2”*.
  Thus `Q(M_2) ≤ 4−2 = 2`; with the diagonal `<2>_3 ≤ M_2`, `Q(M_2)=2`
  follows, and the strict gap to `Q̄(M_2)=3` was already noted there.
- **KMZ20** gives only `Q ≤ Q̄ = GR = ⌈3m²/4⌉`, i.e. `≤ 3` at `m=2`
  (Theorem 3/6.1/17). Its 2020 LIPIcs version quotes CLVW as
  `Q ≤ m²−m+1` (=3 at `m=2`), while the 2023 Discrete Analysis/arXiv v3
  text gives `m²−m`; the discrepancy explains secondary summaries claiming
  exact `3`.
- **Vengrovski 2026** (Hexagon 2612.04515v1, 20 Dec 2026): primary site
  unreachable (DNS); lefttosolve.com problem page reports
  `Q_r ≤ r(r+1)/2`, equality only at `r=1,3`, strictness for even sides,
  Lean-verified `(Q_1,Q_2,Q_3,Q_4)=(1,2,6,9)` and `Q_5≥12`. At `r=2` this
  is again `Q_2=2`.
- No primary source states exact `Q(M_2)=3`; no explicit `<3>_3 ≤ M_2`
  exists (certified impossible).

## 4. Other confirmed audits and exact certificates

- Strassen 7-term decomposition: coefficient-wise equality with `M_2` over Q.
- Rectangular factorization: support/dims/relabel equality; factors
  `(2,1,2),(2,2,1),(1,2,2)` with one singleton leg each.
- Profiles/flatness (Q exact, Gram `G² = λG`): `M_2`, `Δ_4` `[4,4,4]` flat;
  `K_4` `[4,4,16,4,4,4,4]` flat; `OA±` `[4,16,16,4,16,4,4]` flat;
  `T_trivial/T_pauli` `[4,4,16,4,16,4,4]` flat; padded pair
  `[4,4,4,1,4,4,4]` flat; `D_4/Q_8` `[8,8,20,8,8,8,8]`, support 512,
  group axioms true, mask 5 non-flat; `Y_3/U_3` `[3,3,3]` flat; balanced
  marginals verified.
- `R~(K_4)=16` from `C_4` bipartite maxcut `4` (support 16); `K_4/R~`
  squeeze exact.
- `D_4`/`Q_8` endpoints and `Q(D_4)=Q(Q_8)∈{6,7}`, `Q(K_4)=2`,
  `Q(U_3)=2`, `R_C(U_3)=4`, and k=4 `Q~` intervals are cited from
  committed siblings; the finite profiles, axioms and non-flatness were
  independently recomputed.

## 5. Verdict ledger (22)

| id | component | verdict |
|---|---|---|
| V01 | target snapshot integrity | confirmed |
| V02 | structural identities | confirmed |
| V03 | slice block identity / R≥5 | confirmed |
| V04 | Q(M_2)≤2 proof steps | confirmed |
| V05 | Q(M_2)=2 value (all fields) | confirmed |
| V06 | novelty of Q(M_2)=2 | **refuted** |
| V07 | Q̄(M_2)=3 / GR=3 | qualified (C; Q open) |
| V08 | R=R̄=7 | confirmed |
| V09 | asymptotic endpoints | confirmed (cited) |
| V10 | ω bracket | qualified (stale vs 9/4) |
| V11 | rectangular factorization / non-multiplicativity | qualified (priority) |
| V12 | spectral / GP1–GP7 equivalence | qualified (conditional) |
| V13 | single-copy separation | confirmed |
| V14 | party padding no-decouple | confirmed |
| V15 | class K / GP8 | confirmed |
| V16 | k=4 matched pairs | qualified (Q(T_pauli) stale) |
| V17 | K_4/D_4/Q_8 finite data | confirmed |
| V18 | graph catalogue | confirmed |
| V19 | unmatched / Y_3-U_3 ledger | confirmed |
| V20 | source & metadata ledger | qualified |
| V21 | honest negatives / open ledger | confirmed |
| V22 | refutation of `Q=3` summary | confirmed |

## 6. Discrepancy register (D01–D13)

- **D01 (major)**: novelty of `Q(M_2)=2` refuted; CLVW20 Prop 15 (n=2)
  already implies `Q(M_2)≤2` and the strict gap vs border 3; Vengrovski
  note reports `Q_2=2`. Keep proof as independent; drop “new”.
- **D02 (major)**: missing CLVW20 citation; explains conflicting “Q=3”
  summaries (KMZ 2020 LIPIcs quoted `m²−m+1`; 2023 text gives `m²−m`).
- **D03 (moderate)**: 2026 exact-subrank note identifier conflation:
  arXiv:2612.04515 is hep-ph, arXiv:2612.07631 is nucl-th; the note is
  Hexagon 2612.04515v1 (Vengrovski, 20 Dec 2026); hexagonmath.org DNS
  fails; lefttosolve.com secondary page reports its bounds and `Q_2=2`.
- **D04 (minor)**: target `sections.py` VZ26 author field omits Vrana
  (notes.md correct).
- **D05 (minor)**: ALMAN_LI26 author field omits Josh Alman.
- **D06 (moderate)**: ω upper bound valid but stale: VZ26 reports 2026
  `ω≤9/4` [Ope26]; Alman–Li v2 reports current best `ω<2.371339`;
  `2^ω<8` unchanged.
- **D07 (moderate)**: `Q̄(M_2)=3` is a C-result (KMZ algebraically closed
  field); over Q only `2 ≤ Q̄_Q(M_2) ≤ 3`.
- **D08 (moderate)**: claim 08 GP1–GP7 status `proved` overstrong;
  conditional on committed `round17_realize` Theorems 2–3 (3-party).
- **D09 (minor)**: `exact_threshold_equivalence` boolean is vacuous
  (`lower_le_upper`), not the threshold equivalence.
- **D10 (minor)**: `Q(T_pauli)` recorded `[2,3]` while committed
  `round17_k4_subrank` notes Cor 5.1 and round18_q2 lanes give `2`.
- **D11 (moderate)**: committed sibling `round17_k4_subrank` internal
  inconsistency (notes `Q(T_pauli)=2` vs claims `[2,3]`).
- **D12 (minor)**: `R(U_3)=4` is C-only; `rank_Q(U_3)∈[4,6]`.
- **D13 (minor)**: KMZ20 theorem numbering differs between versions
  (intro Theorems 1/2/3 and body 4.1/5.1/6.1 in arXiv v3/DA 2023; LIPIcs
  Theorem 17 for the matrix-multiplication theorem). Cite version.

## 7. Honest negatives and open items

- No proof of `ω>2`; no unconditional spectral/GP1–GP7 separator for a
  matched complete-bipartite-spectrum pair.
- No counterexample to `Q(M_2)≤2`; finite-field searches are not proofs
  over C (a C-solution need not reduce modulo a fixed small prime).
- `Q̄_Q(M_2)` over Q is open in `[2,3]`.
- GP1–GP7 realization and the 2026 `ω≤9/4` preprint [Ope26] were not
  independently reproved/fetched.
- The Vengrovski note and its Lean files are unreachable (DNS); only a
  secondary summary is available.
- GF(7) reduced search (320000 triples) was timeboxed out of the lane runner.
- Alder–Strassen 1981, Strassen 1988/1991, and [Ope26] were not fetched;
  they are quoted via fetched sources.
- Bounded exact computations certify finite facts only.

## 8. Sources with exact versions / URLs / theorem numbers

See `data/results.json: literature` for the 14-entry machine-readable table.
Key entries: Strassen 1969 DOI 10.1007/BF02165411; Landsberg
arXiv:math/0407224v3 (5 Apr 2006), JAMS 19(2) 447–459, Theorem 4.1 + title
theorem (fetched); CLVW20 SciPost Phys. 9, 042 (2020),
DOI 10.21468/SciPostPhys.9.3.042, arXiv:1809.08185v2, Proposition 15
(fetched); KMZ20 arXiv:2002.09472v3 / Discrete Analysis 2023:1
DOI 10.19086/da.73322 / LIPIcs CCC 2020 35:1–35:21
DOI 10.4230/LIPIcs.CCC.2020.35, Theorems 1/2/3 (body 4.1/5.1/6.1; LIPIcs
Theorem 17), Remarks 6.2/6.3 (fetched); CVZ_GRAPH arXiv:1609.07476v2,
Definition 1.1.1, Example 1.1.2, Proposition 1.1.16, Example 1.1.21/Eq (4),
Definition 1.1.22, Theorem 1.1.23, Theorem 1.1.34, Theorem 1.1.37,
Question 1.3.2 (fetched); VC17 arXiv:1603.03964v2 Theorem 1 (fetched);
CVZ23 arXiv:1709.07851v3 Theorem 1.1, Example 1.4, Proposition 1.6,
Remark 1.7, Theorem 3.30, Corollary 3.31 (fetched); VZ26
arXiv:2611.34664v1 (Vrana–Zuiddam, 25 Nov 2026) Theorem 1.1 (body
Theorem 3.1) (fetched); VVWXZ24 arXiv:2307.07970v2 (4 Nov 2023), SODA 2024,
abstract `ω ≤ 2.371552`, `α ≥ 0.321334` (fetched); Alman–Li
arXiv:2605.21738v2 (23 Sep 2026), CCC 2026, Theorem 1.3 `R~(cw_2)<3.931`
(fetched); Vengrovski Hexagon 2612.04515v1 (20 Dec 2026) — fetch failed
(DNS), secondary lefttosolve.com summary; Ope26 — reported via VZ26, not
fetched.

## 9. Deterministic reproduction and tests

`python3 -m experiments.round18_mm_audit.run_all` writes sorted canonical
`data/results.json` (no floats, no `Fraction(` text) and `manifest.json`
with SHA-256 of `results.json`, all six owned source files and
`tests/test_round18_mm_audit.py`. `tests/test_round18_mm_audit.py` checks
schema/prefix/owner/round, manifest hashes, deterministic rebuild, claims
schema/statuses, hygiene (no float/RNG/clock/sibling/target imports, no
`Fraction(` in results), all checks passing, independent recomputation of
identities, slice block, box/monomial certificates, finite-field searches
(GF(2), GF(3), GF(5) reduced) and orbit certificate, profiles/flatness,
group axioms, padding, class K/GP8 rationals, graph catalogue, target
reconciliation, verdict/discrepancy ledgers and literature entries.
