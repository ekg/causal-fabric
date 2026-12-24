# Round-18 Wave-2 adversarial audit lane `round18_wave2_audit`

Owner `round18-wave2-audit` · round 18 · prefix `R18W2AUD-` · base `fc638b4`.
Owns only `experiments/round18_wave2_audit/**` and
`tests/test_round18_wave2_audit.py`.  Target lanes are read only as
text/JSON/TSV and never imported or edited.

Commands:

```bash
python3 -m experiments.round18_wave2_audit.run_all
python3 -m pytest -q tests/test_round18_wave2_audit.py
```

All arithmetic is exact (`int`, `fractions.Fraction`, GF(2) bit masks, exact
integer Gram charpolys, rational cube-root interval brackets).  No floats,
RNG, clock, third-party library or sibling/target imports.  Bounded
computations carry declared caps and certify finite facts only.

## 0. Result summary

Audited targets at base `fc638b4`: `round18_coherent_algebra`,
`round18_gauge_reformulation`, `round18_geometry_monotones`,
`round18_spectral_frontier`, `round18_ca_nonlinear`, plus post-audit
remediation snapshots of `round18_coherent_construction`,
`round18_ca_bridge`, `round18_ca_spacetime`, `round18_geometry_compression`.

Verdict ledger: 28 audited components, counts in
`results.json.verdict_counts`.  Twelve discrepancies `W2A-D01..D12`.

Headline findings:

1. **Central Wave-2 mathematics is confirmed** where independent exact
   recomputation was possible: coherent-algebra target arithmetic, quadratic
   subrank bound consequences `Q(M_2)=2, Q(M_3)=6, Q(M_4)=9`, Pauli algebra
   isomorphism `C^{chi}[F_2^{2n}] = M_{2^n}` and `S_1 = 4 M_2'`, boxes
   `<2>_4/<6>_4`, flattening structure, class-K blindness; gauge `p_4`
   certificate, `D_2/W_3` gap `32>27`, GL matrices `F,Phi,P`, PT ranks 4/16,
   `D_4/Q_8` profiles; geometry slice-algebra catalogue excluding OA,
   polynomial identities `s_2,s_4` with witness `diag(1,-1,1,-1)`, tensor-power
   theorem hypotheses, GL actions and stabilizer dims; spectral frontier
   catalogue, 48/48 strict Hölder certificates, `Q~/R~` nonmultiplicativity
   certificates, slice/commutator/111-algebra invariants, hyperdeterminant
   `1/0/2` and GL law, orbit/Fekete and entropy witnesses; CA transducer
   `q_min`, DFA class counts, partitioned affine collapse and 2-block group
   closures 48/360/3072/24480, n=3 72 spectral classes, n=4 four merged pair
   classes, k=2 power pair spectra and memory counts.
2. **Refuted at this snapshot: `round18_geometry_monotones` GF(4) OA bug
   (`W2A-D01`).**  `tensor_OA` uses label 2 as `omega`, but its own
   `_gf4_mul` has label 2 as the multiplicative identity.  Hence
   `OA_plus == T_trivial` exactly and `OA_minus` differs only at one sign;
   their computed profile is `[4,4,16,4,16,4,4]`.  The committed GF(4) OA
   (`omega = 1` or `3`) has profile `[4,16,16,4,16,4,4]` and slice span /
   algebra dimension 16, not `C^4`.  Therefore geometry claims about
   `OA_plus/OA_minus` isospectrality with `T_trivial/T_pauli`, C^4 type
   collision and separation ledger inherit this substitution.  Parent notes
   this bug was corrected post-audit; this is recorded as a historical
   snapshot verdict, not an edit to the target.
3. **Refuted as literally stated: `round18_ca_nonlinear` identity edge case
   (`W2A-D02`).**  `R18CAN-02(v)` and `Omega_min(T_f)=n(2 dep(f)+1)` fail for
   the identity map (ECA 204, `dep=0`): the empty `tau=0` presentation has
   `Omega=0 < n`, so `Omega_min(T_id)=0`, not `n`.  `R18CAN-07` has the same
   failure for `Omega_P >= n(dep+1)` at `tau=0` identity.  Repair: restrict
   those Omega statements to non-identity `f` or `tau>=1`, as already done in
   post-audit `round18_ca_spacetime` R18CA-04/05.  Non-identity causal-cone
   proof, spot dependency sets/radii and subadditivity checks are valid.
4. **Post-audit remediation is incomplete in `data/results.json`**
   (`W2A-D03..D05`):
   - `round18_coherent_construction`: claims/notes/ledger mark Theorem 1
     forward and Theorem 2 open with unconditional brackets `[6,16]`/`[6,12]`,
     but results.json still contains the former Theorem 2 statement,
     `Q_upper_formula=2^{2n-1}`, `n2_bracket` upper 8, forward-reduction
     wording and a source note claiming Theorem 2 gives `Q(T_pauli)<=2`.
   - `round18_ca_bridge`: claims mark R18CAB-08 refuted and statements are
     corrected, but status fields `theorem_statements.R18CAB-08.status` and
     `reversible_bridge.status` remain `"proved"`; manifest notes still say
     "reversible zero-gap bridge"; R18CAB-07 statement retains `T_102`; caps
     `composition_pair_samples=80` vs 249 checks.
   - `round18_ca_spacetime`: expected values
     `Omega_min(T_P)=n(2rho(P)+1)` for every graph tensor and `n>=4` remain in
     `theorems.R18CA-05` statement and manifest notes, contradicting the
     claims correction (`n>=5`, `Omega_min(T_1)=0`).  `R18CA-04` result is
     corrected.
   - `round18_geometry_compression`: `A_pauli` balanced correction is
     consistent across claims/notes/results; no stale contradictory text.

## 1. Method and independent recomputations

Every central finite certificate was re-derived from scratch in `core.py`
(no target code imported).  Exact matrix/tensor utilities implement rational
Gaussian elimination, Faddeev-LeVerrier charpolys, sparse tensors, flattening
Gram matrices, partial transpose ranks, slice-algebra closure (non-unital and
unital), 111-algebra nullspaces, Cayley hyperdeterminant, GF(2) cyclic
polynomials, ECA global maps, finite DFA minimization (Myhill-Nerode window
classes), exact BFS in finite linear groups and exact rational interval
brackets for cube-root Hölder signs.

Audited proofs by line-by-line reading plus finite certificates:
- coherent-algebra quadratic subrank bound (generic basis lemma, counting
  Lemmas A/B, Cauchy-Schwarz, strict even bound, contraction lemma);
- gauge orbit-supremum theorem G1 and asymptotic-restriction no-go reading
  against fetched VBCLNWZ25 statements;
- geometry tensor-power theorem `L^m=A => A(T^{x n})=A(T)^{x n}`;
- spectral pinning lemma, Hölder additivity rigidity, interval criterion;
- CA dependency-cone bridge, Myhill-Nerode transducer lower bound, 2-block
  affine collapse, partitioned causal-cone bridge.

## 2. Primary sources (fetched in-lane)

See `results.json.primary_sources` for exact URLs, versions, response ids,
theorem labels and status.  Key records:
`hexagon:2612.04515v1` (AI-generated, unrefereed; direct DNS failed, fetched
via `r.jina.ai`; abstract states the same quadratic bound and `Q_4=9 over
every field`); `arXiv:2503.22633v1` Theorem 1.4 / Definition 1.1 / Theorem
1.2 / Proposition 2.7 / Theorem 1.9 / Example 4.4 and
`Delta(U_4)=Delta(C^4^3)`; `arXiv:2611.34664v1` Theorem 1.1 interval and
Section 1 `Q~/R~` nonmultiplicativity; CVZ `arXiv:1709.07851v3` Section
1.1, Example 1.4, Proposition 1.6, Definitions 3.15/3.16, Theorem 3.30,
Corollary 3.31, Definition 4.1, Corollary 5.7; WDGC13 W upper pyramid via
search; Amitsur-Levitzki and char-0 trace-form criteria via search; HSMR2019
and Kari 2024 partitioned CA via secondary search metadata.

## 3. Bounded audit limits (honest)

- `round18_info` full 256-rule `n=4` complete-spectrum class count 68 was not
  re-enumerated: we re-verified all 16 candidate rules across all 127 cuts
  (four classes merged and pairwise distinct), plus the full n=3 256-rule
  enumeration.
- CA R18CAN-09 exhaustive meet-in-the-middle depth lower bounds were not
  re-run; witness compositions n=5,7,8 were verified equal to `Q_n` and
  thresholds checked; n=11 remains `[10,30]`.
- Geometry commutator_dim multiplicativity witness `30 vs 0` and direct
  256-dim `T_pauli^{x2}` closure were not recomputed; the tensor-power theorem
  and exact hypothesis spans were verified.
- Complete labeled spectra use exact integer Gram charpolys; n=4 power pair
  k=2 uses exact charpolys on 127 canonical cuts for the 8 relevant rules.
- Born-digital target symbolic proofs are audited by reading plus finite
  certificates, not formalized.
- Unrefereed AI-generated Hexagon, 2025/2026 preprints and carried
  Strassen/Kleinberg/DVC/AAJT values remain residual provenance risks.

## 4. Reproduction

`python3 -m experiments.round18_wave2_audit.run_all` regenerates
`data/results.json` and `manifest.json` deterministically (sorted keys,
2-space indent, trailing newline).  `manifest.json` records results hash/bytes
and source hashes for all own files and the test.  `pytest -q
tests/test_round18_wave2_audit.py` verifies schema, hashes, target snapshot
hashes, claims schema, all checks passing, verdict counts, discrepancy count
and representative exact recomputations.
