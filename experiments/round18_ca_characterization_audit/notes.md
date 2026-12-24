# Round-18 audit lane `round18_ca_characterization_audit`

Independent adversarial/heterodox audit of `experiments/round18_ca_characterization`
(`R18CACH-01..09`), its integration in root `claims.tsv` / manifests, and its
implication for the standalone manuscript `manuscript_cellular_spacetime.md`.

Owner `round18-ca-characterization-audit` · Round 18 · claim prefix
**`R18CAAU-`** · owned paths `experiments/round18_ca_characterization_audit/**`
and `tests/test_round18_ca_characterization_audit.py`.

```
python3 -m experiments.round18_ca_characterization_audit.run_all       # ~18 s, 12/12 checks
python3 -m pytest -q tests/test_round18_ca_characterization_audit.py
```

**Discipline.** Every number in `data/results.json` is recomputed by this
lane's own `core.py`: Python `int` bit masks in `R_n = GF(2)[S]/(S^n+1)`,
circulant-matrix GF(2) Gaussian elimination for inversion and dual codes
(independent of the audited lane's extended Euclid), exact `fractions.Fraction`
Gaussian elimination and reduced-density arithmetic, exact Myhill-Nerode
refinement and finite enumeration. No float, no RNG, no clock, no third-party
import, no sibling-lane import (AST scan, check `C01`/`C10`/`C11`). The audited
lane is read as committed text/JSON/TSV **only**; its runner was deliberately
**not** executed (that would rewrite non-owned files) — instead its committed
`data/results.json`, `manifest.json` and `claims.tsv` were verified byte-wise
and every number re-derived independently.

---

## 0. Bottom line

* **All audited theorems survive.** The audit confirms 15 verdict rows,
  qualifies 4, refutes 2 sub-claims (both with documentation-only impact) and
  leaves 1 open row (the inherited open register). No `R18CACH` theorem is
  refuted; every numeric certificate in the audited lane that this audit
  recomputed came out identical, and several were extended to stronger caps
  (exhaustive `lambda` equality at `n=8`, exhaustive partial-transpose ranks on
  all `1022` subsets at `n=5`, exhaustive linear dependency-radius
  subadditivity `n<=8`).
* **Two audited sub-claims are refuted as stated** (`V08`, `V20`): (a) the
  second Myhill-Nerode counterexample pair `tt=3` vs `tt=60` is not inside the
  audited lane's own declared reduced-rule model and contains a *linear*
  member; (b) the audited lane's `rule150(2)` returns mask `3`, contradicting
  its own `O4` caveat "`P_2=1`".
* **One moderate integration discrepancy** (`D03`): `manuscript_cellular_spacetime.md`
  Theorem 7.1 states the *fixed-layout* separation values
  (`rho(Q_n)=floor((n-1)/2)`, "for every `n>=5`"), while `R18CACH-03` proves the
  *layout-minimized* values (`k=floor((n-1)/3)`, strict separation only
  `n>=7`, `n=5` tie). Both are correct in their own coordinate; neither text
  names its coordinate, and the manuscript does not cite `R18CACH`.
* **Integration is clean**: root `claims.tsv` has 9 columns on every row, 9
  `R18CACH` rows, correct owner/prefix/ids/round, canonical statuses (the lane
  status `open` for `R18CACH-06` normalizes to `conjectural`), all manifest
  result/source hashes match, committed results show `12/12` checks and no
  floats, and every claim-text count matches the committed results.

---

## 1. What was checked, and how

| area | audited claim | this audit's independent method | verdict |
|---|---|---|---|
| cyclic cost theorem | `R18CACH-02` Rule-150 table, `10` rows `n<=64` | own ring arithmetic: `P_n*Q_n=1`, `wt(Q_n)=2k+1`, `R_circ`, `R_tw`, `Omega_circ`, fixed-layout signed-span `q_min`, `q_circ`, `P_4=Q_4`, distinct `n>=5` | confirmed (`V01`) |
| edge cases | `n=2, n=4, n=5, 3\|n`, identity `tau=0` | ring sum `P_2 = 1 ^ S ^ S = 1`; `3\|n` non-units for `n in {3,6,9,12,15}`; `Q_5` in the decimation orbit of `P_5`; `Q_4=P_4` | confirmed (`V02`), with `D02` |
| lower-bound machinery | `Sigma>=dep`, layer inequality, orbit minima | exhaustive linear dependency-radius subadditivity `n<=8` (all `2^n x 2^n` pairs, `87296` pairs, `0` violations); nonlinear radius-1 composition on `Z_5,Z_6,Z_7` (`6144` pairs, `0` violations); coordinate order `Lambda<=R_tw<=R_circ<=rho` on all `224` units, `0` violations | confirmed (`V03`) |
| separation | `R18CACH-03` `lambda` equality, distinct tensors | own exhaustive aligned-cuts census: `1022` (`n=5`), `16382` (`n=7`), **`65534` (`n=8`, new)**, plus `1815` structured subsets at `n=11`: `0` mismatches | confirmed (`V04`) |
| PT/LU profile | `R18CACH-03(ii)` PT-rank equality | own exact `Fraction` PT ranks: **all `1022` subsets at `n=5`**, `18` subsets at `n=7`; equality holds, plus the general law `rank(PT)=2^{2 lambda(A)}` (`0` exceptions) and exact flat reduced density `2^{-lambda} I_{2^lambda}` at `8` points | confirmed (`V05`), qualified/strengthened (`V19`) |
| transducer census | `R18CACH-04` all-256 census, distribution | own Mealy refinement vs own suffix-profile count on window `[0,2]`: `0` disagreements, distribution `{1:4, 2:12, 3:96, 4:144}` | confirmed (`V06`) |
| counterexample pairs | `NOR3 (tt=1)` vs `tt=6`; `tt=3` vs `tt=60` | both recomputed on the declared window and on the dependency hull | pair 1 confirmed (`V07`); pair 2 **refuted as stated** (`V08`, `D01`) |
| all-width families | left-permutive `2^W`, AND/OR-shift `W+1`, threshold binomial | own exact enumeration `W=1..6` (all thresholds) and all `20` left-permutive rules `W<=2` | confirmed (`V09`) |
| tau algebra | `C_{tau(p)}=C_p^perp`, `tau^2=id`, anti-automorphism, weight not preserved | all `224` units `4<=n<=8`: `224/224` involution, `224/224` dual code, `1120` anti-automorphism pairs (`0` failures), `34/34` symmetric `tau=inv`, weights `3` vs `5` (`n=7,8`), `3` vs `7` (`n=10`) | confirmed (`V10`) |
| graph-code recovery | labeled `C_P` recovers `p` | own column-recovery on `224/224` units | confirmed (`V10`) |
| weight / slice counterexamples | weight does not determine `R_circ`; multiset slice does not | `R_5` masks `19` vs `7` (weight `3`, `Lambda 1`, `R_tw 1`, `R_circ 1` vs `2`, `Omega_circ 15` vs `25`); multiset class of size `10` with `R_circ in {1,2}` | confirmed (`V11`) |
| labeled slice data | `r_C(A)` all-singleton at `n=4,5` | own census: `n=3` `3/3`, `n=4` `8/8`, `n=5` `15/15` — but the labeled **`lambda`** vector at `n=5` has only `10` classes (`5` singletons) | confirmed for `r_C` (`V12`), qualified (`V18`, `D04`) |
| `d`-dimensional block | `V_cone>=|supp|`, `Vol_aut=|supp|`, axis split | own `Aut` enumerator: `|Aut| = 96, 8, 480, 12` for `(4,4),(4,5),(5,5),(4,7)`; `Vol_aut=|supp|` on all `8` rows; layer-volume inequality on `75` radius triples; axis split strictly cheaper on `6` radius vectors | confirmed (`V13`) |
| ledger | `8` laws, `6` obstructions, `5` open, no overclaim | structure + wording read from committed results/notes | confirmed (`V14`) |
| integration | schema, owner, hashes, consistency | own TSV parse of root `claims.tsv`, own SHA-256 of every manifest-listed file, recursive no-float walk, claim-text counts vs committed results | confirmed (`V15`) |
| provenance | Culik 1987 context only | own `web_search` (`my1bgkzht2rvwy`): Culik II, *On Invertible Cellular Automata*, Complex Systems **1**(6) (1987) 1035–1044, PDF/journal URLs identical to those recorded | confirmed (`V16`) |

---

## 2. Verdict ledger (`15` confirmed / `4` qualified / `2` refuted / `1` open)

Machine-readable in `data/results.json["verdict_ledger"]["verdicts"]`
(`V01..V22`). Summary of the non-confirmed rows:

* **`V08` refuted — `tt=3` vs `tt=60` "on dep `[0,1]`" is not a counterexample
  inside the declared reduced-rule model.** The audited lane defines the model
  as "a reduced binary local rule on finite offsets `[a,b]` (`a=min D`,
  `b=max D`)". Both rules have dependency set `{0,1}`, hence hull window
  `[0,1]` (`W=1`), where `q_min = 2` for **both** (`NOR2` and `XOR2`). The
  `3`-vs-`4` separation only appears when the unreduced window `[0,2]` is used
  as the declared rule window, and `tt=60` is the *linear* rule `x0 xor x1`
  (algebraic degree 1), so "nonlinear counterexample pair" is inaccurate for
  this pair. The substantive theorem of `R18CACH-04` is untouched: the pair
  `NOR3 (tt=1, q=3)` vs `tt=6 (¬x0∧(x1⊕x2), q=4)` has dependency hull equal to
  its declared window `[0,2]`, both members have algebraic degree `>= 2`, and
  the `3`-vs-`4` split holds at the reduced window (`V07`).
* **`V20` refuted — `rule150(2)`.** The audited lane's
  `rule150(n) = 1 | (1<<1) | (1<<(n-1))` gives `3` at `n=2`, and
  `inverse_q(2)` returns `None`; the declared ring sum
  `P_2 = 1 ^ S ^ S = 1` is the identity unit (inverse `1`, `dep=0`, all
  additive costs `0`), which is exactly what the lane's own obstacle text `O4`
  states ("`n=2,5` coordinates degenerate (`P_2=1`, ...)"). No audited
  certificate uses `n=2` (all cyclic rows have `n>=4`), so the impact is
  documentation-only.
* **`V17`, `V18`, `V19`, `V21` qualified** — see the discrepancy register.
* **`V22` open** — the five inherited open items (`Q1..Q5`) remain genuinely
  open; the audit found neither a counterexample to them nor a proof, and
  extended the bounded all-singleton `r_C` observation to `n=3,4,5`.

**Historical/refuted findings preserved.** The audited lane's own four
refuted naive conjectures (`R18CACH-08`: `tau` weight preservation, weight
determines `R_circ`, multiset slice data determines `R_circ`, strict
separation starts at `n=5`) were re-verified as refuted and are kept in this
lane's verdict ledger (`V11`, `V02`, `V22`) alongside the two new refuted
sub-claims. Nothing was deleted or re-labelled to hide a negative result.

---

## 3. Discrepancy register (`7` items: `1` moderate, `2` minor, `4` info)

Machine-readable in `data/results.json["verdict_ledger"]["discrepancies"]`.

| id | severity | target | finding | remediation |
|---|---|---|---|---|
| `D03` | **moderate** | `manuscript_cellular_spacetime.md` Theorem 7.1 vs `R18CACH-03`/`R18CACH-08(d)` | Two intrinsic coordinates are both in circulation and neither text names its coordinate: the manuscript states *fixed-layout* `rho(Q_n)=ell(Q_n)/2=floor((n-1)/2)`, `Omega=3n` vs `n(2 floor((n-1)/2)+1)`, streaming `4` vs `2^{2 floor((n-1)/2)}` "for every `n>=5` with `3` not dividing `n`" (all confirmed true by this audit); `R18CACH-03` states *layout-minimized* `R_circ=R_tw=1` vs `k=floor((n-1)/3)`, strict separation only `n>=7` (`n=5` tie, `Q_5` in the decimation orbit of `P_5`); `R18CACH-08(d)` reports "strict separation starts at `n=5`" as refuted. A reader sees an apparent contradiction that does not exist. | Name the coordinate in Theorem 7.1, state both value sets side by side, record the `n=5` orbit tie, and cite `R18CACH-03` (coordinator fix; this lane does not edit the manuscript). |
| `D01` | minor | `R18CACH-04` + `notes.md` sec.4 | Second counterexample pair outside the declared reduced-rule model; `tt=60` is linear; the 256-rule distribution is the *window-`[0,2]`* census (the dependency-hull census is `{1:8, 2:20, 3:88, 4:140}`, hull widths `{0:8, 1:20, 2:228}` — `28/256` rules are unreduced). | Keep only `NOR3` vs `tt=6` as the reduced-model counterexample; relabel the second pair as a declared-window `[0,2]` pair with one linear member; add one sentence naming the census convention. |
| `D02` | minor | audited `sections.py` `rule150`/`inverse_q` | `rule150(2)=3`, `inverse_q(2)=None` vs the lane's own `O4` statement `P_2=1`. | Combine the three shifts with XOR and/or guard `n>=3` with a comment; no certificate depends on `n=2`. |
| `D04` | info | `notes.md` sec.5 / `R18CACH-05` | The labeled-slice claim holds for `r_C(A)` but not for the labeled `lambda` vector (`10` classes for `15` units at `n=5`). | Keep explicit `r_C(A)` notation (already true in `R18CACH-03`); optionally record the `10/15` figure. |
| `D05` | info | `R18CACH-03(ii)` | PT-rank equality is certified only at `n=5,7` with no argument for other `n`, yet `rank(PT)=2^{2 lambda(A)}` held on every audited subset, so equality follows from `lambda` equality via the Schmidt rank `2^{lambda}`. | Optionally add the one-line Schmidt-rank argument plus the exhaustive `n=5` PT certificate; this strengthens a claim that is already true. |
| `D06` | info | lane `claims.tsv` vs root `claims.tsv` | Lane status `open` for `R18CACH-06` is not one of the five canonical statuses; `tools/build_claims.py` normalizes it to `conjectural` (the practice of 17 other round-18 lane ledgers). | No action; record that the root `conjectural` is the normalization of an *open register*, not a conjectural theorem. |
| `D07` | info | `notes.md` sec.4 | The four `q_min=1` rules at window `[0,2]` are `tt in {0,85,170,255}` (constants and rules depending only on the newest input), not named in the notes. | Optional: name them. |

---

## 4. Required coordinator fixes (this lane cannot apply them)

1. **`manuscript_cellular_spacetime.md` Theorem 7.1 (`D03`)**: name the
   coordinate, give both the fixed-layout `floor((n-1)/2)` and the
   layout-minimized `floor((n-1)/3)` value sets, record the `n=5` tie, cite
   `R18CACH-03`.
2. **`experiments/round18_ca_characterization` (`D01`, `D02`)**: reword the
   second counterexample pair and the 256-rule census convention; fix
   `rule150(2)` (XOR or `n>=3` guard). These are text/code edits inside the
   audited lane and out of this lane's ownership.
3. No change is required to root `claims.tsv` for the audited lane: schema,
   owner, prefix/ids, statuses, manifest hashes and claim-text counts all
   verified consistent.

---

## 5. Caps

Declared in `data/results.json["conventions"]["caps"]` and `manifest.json`:
cyclic family `n in {4,5,7,8,10,11,13,16,32,64}`; edge `n in {2,3,4,5,6,9,12,15}`;
nonlinear composition `Z_5,Z_6,Z_7` with first-rule stride `32` (`6144` pairs);
linear composition exhaustive all pairs `n<=8` (`87296` pairs); `lambda`
exhaustive `n in {5,7,8}`, structured `1815` subsets at `n=11`; PT ranks
exhaustive `n=5` (`1022` subsets), sample `18` subsets at `n=7`; Gram spectrum
`4` cuts (`n=5,7`, both sides); rule enumeration window `[0,2]` (all `256`);
family widths `W<=6`; left-permutive `W<=2`; units `4<=n<=8` (`224`); `Aut` tori
`(4,4),(4,5),(5,5),(4,7)`; layer-volume triples `u in {0..4}^2 x {0..2}`.
Bounded scans certify only these caps; all-`n` statements belong to the audited
lane's analytic proofs and were checked structurally, not re-proved.

---

## 6. Verification and residual risks

* `python3 -m experiments.round18_ca_characterization_audit.run_all` → `12/12`
  checks pass, `~18 s`, canonical no-float `data/results.json`, manifest with
  SHA-256 of all owned files and the test.
* `python3 -m pytest -q tests/test_round18_ca_characterization_audit.py`.
* The audited lane's runner was not executed (would rewrite non-owned files);
  its committed results and hashes were verified instead, and its numbers
  re-derived from scratch.

**Residual risks.**
1. Bounded caps: a counterexample to an audited all-`n` statement outside the
   caps would not be found by enumeration here. The exhaustive `n=8` `lambda`
   census, the exhaustive `n=5` PT census and the exhaustive linear
   subadditivity census `n<=8` widen the audited lane's own caps but do not
   replace its proofs.
2. `Q1..Q5` remain open; in particular the all-singleton labeled `r_C`
   observation is bounded (`n<=5`) and whether `r_C` determines the support
   orbit for all `n` is unresolved.
3. The `rank(PT)=2^{2 lambda}` law is observed on the audited subsets and
   argued via Schmidt rank; it is not proved here for all `n` and cuts.
4. `D03` remains an open integration hazard until the manuscript wording is
   reconciled: the two documents are each internally correct but use
   overlapping language for different coordinates.
5. The nonlinear dependency-radius subadditivity check uses a stride sample of
   first rules rather than all `256 x 256` pairs (the linear case is
   exhaustive), so it is a bounded certificate.


## Post-audit remediation verification (coordinator integration)

The historical verdict ledger (15 confirmed / 4 qualified / 2 refuted / 1
open) and discrepancy register D01–D07 remain preserved above as the
audit-time snapshot. Coordinator remediation is verified in
`data/results.json["integration"]["remediation_verification"]`: D01 the
second pair is now labelled a fixed-window [0,2] non-reduced illustration
(tt=60 linear; hull [0,1] ties at 2) and both window-[0,2] and
dependency-hull `{1:8,2:20,3:88,4:140}` censuses are stated; D02
`rule150(2)` returns identity `P_2=1` via XOR/guard; D03 the standalone
manuscript now names fixed-layout vs layout-minimized coordinates, cites
`R18CACH-03`, records the n=5 layout tie, and uses `>=` for Q-side
range-capped depth; D04/D05/D07 note `r_C(A)` (not the labeled lambda
vector), the general PT-rank argument `2^{2 lambda_C(A)}`, and the four
q_min=1 rules; D06 records the canonical `open -> conjectural` root mapping.
