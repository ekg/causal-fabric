# W6-C — Uniform-rule asymptotic geometry, binary erasure regimes and repeated-fault hardening (Wave 6)

**Program:** *Computation as Spacetime*, Wave 6, lane W6-C.
**Evidence labels:** `[P]` primary technical source read this pass; `[R]` curated database/reference record read this pass; `[A]` abstract/metadata only; `[H]` proved here (self-contained); `[I]` inherited from a prior internal note read in full this pass; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/` (`results.json`, `tests/`).

**Read this pass:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/orientation.md`; `notes/computation_as_spacetime/wave6/WAVE6_BRIEF.md`; Wave-5 `T13_uniform_geometry_task_forcing.md`, `R14_uniform_repair_geometry.md`, `R6_repair_generativity.md` §0–§2; Wave-4 `T6_sustained_geometry_uniform_rules.md`, `R3_generativity_blind.md`; prior lab structure `experiments/computation_as_spacetime/wave5/R14_uniform_repair_geometry/`. External records are in §10. Only the files listed in §9 were created; no prior file was modified; no commit; no staged files.

---

## 0. Orientation record (required by `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Under a single bounded anonymous symmetric uniform local rule with explicit supplied metrics/tasks, what does repeated-fault repair plus unbounded record capacity actually force? Specifically: (a) what are the exact binary erasure-redundancy regimes once the T13 Singleton/BCH estimates are replaced by exact and sharp bounds? (b) can the T13-C/R14 block witness survive **repeated/adaptive** per-epoch faults, and if not, what local structure does hardening require? (c) does a repeatedly hardened rule/task plus growing `n=Θ(N)` capacity force any topology, dimension, diameter exponent or separator class, or only a supplied local block/degree budget and metric-growth inequality? The lane keeps the `DIRECTION.md` distinction between observable behaviour/task, causal realization, and supplied representation/metric.
2. **Alternatives / assumptions held open.** (i) Repeated hardening may require unbounded redundancy or high connectivity and thus force geometry. (ii) Only local block degree/extra redundancy is required; global geometry remains supplied. (iii) Nonlinear binary codes may beat linear codes asymptotically for erasure tolerance. (iv) Exact integer-bit redundancy may differ from raw `A_2(m,d)` code size. (v) A single-anchor fast-readout task may force high/unbounded doubling dimension in the supplied metric, while a distributed block task forces nothing global. (vi) Deletion convention matters: this note fixes the T6/T13/R14 convention that a deleted predecessor is seen as a fixed blank `⊥` symbol; truly absent input arity, asynchronous schedules and permanent site failures are distinct models not assumed equivalent. **No primitive global clock, foliation, lattice, metric, or dimension is assumed derived from the rule**: all metrics used are explicitly supplied graph shortest-path metrics (T6 A4).
3. **What counts as conceptual advance, boundary result, or failure.** Advance: exact binary redundancy for `f=1,2,3` (linear-optimal for all `n`), sharp fixed-`f` asymptotics, finite nonlinear integer-bit advantage at `f=4,5`, a repeated-fault-hardened uniform rule on a fixed `K5` block template with an exact pristine-return proof, and an asymptotic matched-carrier non-forcing theorem with explicit supplied metric and task. Boundary: hardening requires a supplied local min-degree block (`K_{f+2}` for threshold-2 carrier-proofing), and fast single-anchor readout forces unbounded supplied-metric doubling or density but selects neither topology nor low dimension; T13's BCH-only route to `Θ(f log(n/f))` is repaired by Gilbert–Varshamov, and its `⌈f/2⌉` upper is loose for odd `f`. Failure: claiming T13-C is repeatedly hardened (it dies in two epochs even with a prescheduled campaign); claiming universal 1D impossibility from our erosion results (Gács's asynchronous 1D fault-tolerant CA is a boundary `[A]`/`[I]`); claiming a uniform rule achieves global coding-optimal redundancy (our block construction pays `(f+2)n` vertices, not `n+Θ(f log n)`).
4. **Avoiding proxy progress.** The measure is not theorem, test, or graph count. It is whether a *new* structural consequence survives adversarial checking: exact coding regimes, an actual repeated adaptive-fault proof/obstruction with explicit quantifiers, and whether any geometric invariant is forced once the supplied interface/metric/task clauses are made explicit. The finite lab (`13` tests, `34` recorded checks) is corroboration and exact finite evidence, not the progress criterion. The answer is: repeated hardening forces a supplied local block degree/redundancy budget and nothing global; fast single-anchor readout forces only a supplied-metric growth inequality.
5. **Unresolved / redirect.** Exact `r_2(n,f)` for `f≥4` general `n` is open; the exact constant in the growing-`f` regime is open; whether cross-block/time coding can tolerate per-epoch `f>Δ` without growing block degree is unclassified; achievability of coding-optimal redundancy by a bounded uniform local rule on a given geometry is open; the anchor-*state*-only readout variant (as opposed to a supplied decoder over the anchor's causal cone) is open. Reorientation for synthesis: treat supplied block/global clauses as axioms and distinguish local repair from generative organization; do not multiply small tasks on the same block-template mechanism.

---

## 1. Model, task and metric conventions (kept explicit)

Keep T6 A1–A8 and T13 G1–G3 verbatim in substance. In particular:

- **Carrier and uniform rule.** A finite connected graph `G=(V,E)`, max degree `Δ`, `N=|V|`; layered events `(v,t)`, closed-neighbourhood predecessors `{(u,t-1):u∈N_G[v]}` (self slot distinguished); alphabet `Σ` with `|Σ|≤2^b` (`b` bits/event); one deterministic rule `f:Σ_⊥^{≤Δ+1}→Σ`, symmetric in the non-self neighbour arguments, description length bounded, applied at every event on every carrier (**U2**, common rule across families). `⊥` is a fixed blank/erasure symbol supplied to the rule for deleted predecessors.
- **T13 task schema `𝒯(n,f,R_heal)`.** Supplied data: a partition of a declared region into `n` slots/blocks `B_1,…,B_n` (a fixed finite template repeated `n` times), a state `x∈{0,1}^n`, a decoder `D` from an anchor's radius-`R` causal view (events in the causal past within graph distance/causal depth `≤R`) to `x`, and (for strict accumulation) a supplied write/initialization channel. `D` is a supplied function of the whole radius-`R` causal view, not necessarily of the anchor's own state alone; this matches T13 G1. The anchor-state-only variant is **not** claimed.
- **Repeated per-epoch adaptive transient deletion (`E2-rep`).** At each epoch `t=0,…,T-1`, an adversary chooses `D_t⊆V`, `|D_t|≤f`, possibly as a function of all prior states (adaptivity). Deleted events at layer `t` appear as `⊥` to the layer-`t+1` rule; events at the same vertices at later epochs exist again. The requirement is: **for every `T≥0` and every sequence `(D_0,…,D_{T-1})` with `|D_t|≤f`**, the designated blocks decode `x` after every update (we also verify decoding at the attacked layer from surviving block cells). Because the rule is deterministic, quantifying over all sequences covers adaptive adversaries.
- **Supplied metric (T6 A4).** A supplied metric `d` on events with every direct causal step of length `≤1`; unit-ball density `|B(x,1)|≤M`; doubling constant `λ=2^δ` at all needed scales. The graph shortest-path metric of a carrier is one such supplied metric; **it is not derived from the rule**. `Δ` (degree), `D` (diameter), `κ` (connectivity), balanced separator, `C_t` (edge cost) and `N` (volume) are graph/resource parameters, not dimension. The only dimension symbol used is the supplied-metric doubling `δ_dbl=log₂λ`. **Low diameter is not dimension**: a complete binary tree has `D=Θ(log n)` and unbounded doubling `[H]`; grids have `δ_dbl=Θ(2)` and `D=Θ(√n)`.
- **Accumulation modes (kept separate).** `A-hist` (new events over unbounded `T`) is automatic; `A-cap` (record capacity `n_N→∞` across a family with growing `N`) is what the carriers below have; `A-state` (unbounded distinct global configurations in one fixed finite fabric) is impossible (`≤2^{bN}`, T6 U4 `[I]`); strict writes are supplied interface, not endogenous growth.

---

## 2. Exact binary erasure-redundancy regimes (`[H]`, constructions verified `[E]`)

### 2.1 Definitions and the erasure/parity lemmas

Let `A_2(m,d)` be the maximum size of a binary code of length `m` and minimum Hamming distance `≥d` (not necessarily linear), and `A_2^{lin}(m,d)` the maximum size of a binary **linear** code. Define
\[
r_2(n,f)=\min\{r\ge0:\ A_2(n+r,f+1)\ge 2^n\},\qquad
r_2^{\rm lin}(n,f)=\min\{r\ge0:\ \exists\ \text{linear }[n+r,\ge n,f+1]\}.
\]
A linear code of dimension `k≥n` and redundancy `r=m-k` shortens to an `n`-bit code with the same redundancy and distance, so the condition may equivalently be written with `A_2^{lin}(n+r,f+1)≥2^n`. Always `r_2≤r_2^{lin}`.

**Lemma 2.1 (erasure equivalence; T13 `[I]`/`[H]`).** A code `C⊆{0,1}^m` recovers every set of `≤f` known erasures iff `d_min(C)≥f+1`. Proof: if two codewords differ in `≤f` positions, erasing those positions makes them coincide; conversely, two codewords at distance `≥f+1` cannot agree outside any `f`-set. ∎

**Lemma 2.2 (parity extension/puncturing).** For all integers `m≥2t≥2`,
\[
A_2(m,2t)=A_2(m-1,2t-1),\qquad A_2^{\rm lin}(m,2t)=A_2^{\rm lin}(m-1,2t-1).
\]
Proof: appending the coordinate-sum parity bit to a length-`(m-1)` code with `d≥2t-1` makes all codewords even weight, so the extension has even distances `≥2t`; conversely puncturing a length-`m` code with `d≥2t` lowers distance by at most one. Both operations preserve linearity and are mutually inverse in size. ∎ This relation is also recorded by Brouwer's table (`A2(n-1,2e-1)=A2(n,2e)`) `[R]`. It immediately gives the exact odd-`f` bridge
\[
r_2(n,f)=1+r_2(n,f-1)\quad(f\ \text{odd},\ f\ge1),\qquad r_2(n,0)=0,
\tag{2.1}
\]
and the same identity for `r_2^{lin}`.

### 2.2 Exact `f=1,2,3` redundancy (linear-optimal for every `n`)

**Theorem 2.3 (`f=1`).** For `n≥1`, `r_2(n,1)=r_2^{lin}(n,1)=1` (single parity check; Singleton `m≥n+1`). Proof: `A_2(m,2)=2^{m-1}`; one redundant bit is necessary and sufficient. ∎

**Theorem 2.4 (`f=2`, exact for all `m,n`).** Let `s=⌈log₂(m+1)⌉`. Then
\[
\lfloor\log_2 A_2(m,3)\rfloor=m-s=m-\lceil\log_2(m+1)\rceil,
\]
and consequently
\[
r_2(n,2)=r_2^{\rm lin}(n,2)=\min\{r\ge0:\ n\le 2^r-1-r\}.
\tag{2.2}
\]
In particular `r_2(n,2)=log₂ n+o(1)`.

*Proof.* Upper: a binary code with `d≥3` has disjoint radius-1 Hamming balls, so `A_2(m,3)(m+1)≤2^m` (Hamming/sphere-packing; Guruswami p. 1 `[P]`). Since `2^{s-1}<m+1≤2^s`, `A_2(m,3)<2^{m-s+1}`, and integrality gives `⌊log₂ A_2(m,3)⌋≤m-s`.
Lower: take the binary parity-check matrix with columns the first `m` nonzero `s`-bit vectors `1,…,m` (`m≤2^s-1`). The columns are nonzero and distinct, so no weight-1 or weight-2 codeword exists (`d≥3`), and because `2^{s-1}≤m` the columns contain a basis, so rank is `s`; the code has size `2^{m-s}`. Hence `⌊log₂ A_2(m,3)⌋≥m-s`. Substituting `m=n+r` gives `n≤n+r-⌈log₂(n+r+1)⌉ ⇔ 2^r≥n+r+1 ⇔ n≤2^r-1-r`. ∎

All steps were checked exhaustively for `m=1..16` in the lab (`shortened_hamming_checks`, `all_shortened_hamming_ok=true`) and `[7,4,3]` was enumerated (`16` words, `d_min=3`) `[E]`.

**Theorem 2.5 (`f=3`, exact for all `m,n`).** For `m≥2`,
\[
\lfloor\log_2 A_2(m,4)\rfloor=m-1-\lceil\log_2 m\rceil,
\]
and
\[
r_2(n,3)=r_2^{\rm lin}(n,3)=1+r_2(n,2)=\min\{r\ge0:\ n\le 2^{r-1}-r\}.
\tag{2.3}
\]
In particular `r_2(n,3)=log₂ n+1+o(1)`.

*Proof.* Lemma 2.2 gives `A_2(m,4)=A_2(m-1,3)` (with linear equality), and Theorem 2.4 at length `m-1` gives `⌊log₂ A_2(m,4)⌋=(m-1)-⌈log₂ m⌉`. Substituting `m=n+r` gives `r-1≥⌈log₂(n+r)⌉ ⇔ n≤2^{r-1}-r`, and comparing with (2.2) gives `r_2(n,3)=1+r_2(n,2)`. Linear achievability is the parity extension of shortened Hamming (equivalently shortened extended Hamming `[2^s,2^s-1-s,4]`); parameters checked for `m=2..16` and `[8,4,4]` enumerated (`16` words, `d_min=4`) `[E]`. ∎

**Small exact table (`[E]`):**

| `n` | 1 | 2 | 3 | 4 | 8 | 16 | 32 | 64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `r_2(n,2)` | 2 | 3 | 3 | 3 | 4 | 5 | 6 | 7 |
| `r_2(n,3)` | 3 | 4 | 4 | 4 | 5 | 6 | 7 | 8 |

**Raw size vs integer-bit redundancy (`[R]`/`[H]`).** For `f=2,3`, a nonlinear code can have strictly more codewords than any linear code at the same `m` without improving integer-bit redundancy. Brouwer's table gives `A_2(9,4)=20` and hence `A_2(8,3)=A_2(9,4)=20` (parity relation), whereas the best linear code at length `9`, `d=4` has size `16` (`[9,4,4]`; a `[9,5,4]` would have `32>20` codewords, impossible) and at length `8`, `d=3` also `16` (`[8,4,3]`; `32` violates Hamming `32·9>256`). Both `20` and `16` lie in `[16,32)`, so `⌊log₂⌋=4` for both: no integer-bit gain. Likewise `A_2(10,4)=40` vs linear `32` (`[10,5,4]`), both `⌊log₂⌋=5`; and `A_2(9,4)` vs `16` is the same phenomenon `[R]` (Best; Östergård–Baicheva–Kolev; Brouwer page). The `A_2` values in this paragraph are curated database records `[R]` read this pass, not re-proved here. This separates **raw size** from **bit redundancy**.

### 2.3 Fixed-`f` asymptotics and a correction to T13

**Theorem 2.6 (fixed `f≥2`).** For every fixed `f≥2`, as `n→∞`,
\[
r_2(n,f)=\lfloor f/2\rfloor\log_2 n+O(f\log f),
\tag{2.4}
\]
and the same leading term is achieved by linear codes. More precisely, with `t=⌊f/2⌋`,
\[
t\log_2\frac{n}{t}\ \le\ r_2(n,f)\ \le\ t\lceil\log_2(n+1)\rceil+O(t)
\quad\text{(for the stated small-`t` BCH range)},
\tag{2.5}
\]
where for odd `f` the upper bound uses (2.1) and a `t=(f-1)/2` BCH code.

*Proof.* (Lower) A code with `d≥f+1` corrects `t=⌊f/2⌋` errors, so radius-`t` Hamming balls are disjoint: `A_2(m,f+1)V_2(m,t)≤2^m`, `V_2(m,t)=∑_{i≤t}C(m,i)≥C(m,t)`. For `1≤t≤m` and `i<t`, `(m-i)/(t-i)≥m/t`, so `C(m,t)≥(m/t)^t`; hence `r≥t log₂(m/t)≥t log₂(n/t)` (using `m=n+r≥n`). (Upper, `f=2t` even) The binary BCH code of length `2^k-1` has parity-check count `≤kt` and distance `≥2t+1` whenever `m_0=2^k-1≥3` and `t<2^{k-1}` (Han p. 2 `[P]`). Choose `k` with `2^k-1≥n+kt`; shortening to dimension `n` gives redundancy `≤kt`, so `r_2(n,f)≤k t=t(log₂ n+O(1))` for fixed `t`. (Upper, `f=2t+1` odd) apply (2.1): `r_2(n,f)=1+r_2(n,2t)≤1+t(\log₂ n+O(1))=t\log₂ n+O(t)`. Combining with the lower bound (noting `log₂ t=O(t)` additive for fixed `t`) gives (2.4). ∎

**Correction to T13 §2 (`[H]`).** T13 used the BCH bound at `t=⌈f/2⌉`, which for odd `f` is not tight: for `f=3` it gives `2log₂ n+O(1)` whereas the exact result (2.3) has coefficient `1`, and generally the parity relation (2.1) with `t=⌊f/2⌋=(f-1)/2` improves the upper by a factor `≈f/(f-1)` at fixed odd `f`. The correct fixed-`f` leading coefficient is `⌊f/2⌋`, not `⌈f/2⌉`.

### 2.4 Growing `f`: the `Θ(f log(n/f))` regime and where T13's proof failed

**Theorem 2.7 (growing `f`, `2≤f=o(n)`).** For `2≤f=o(n)`,
\[
r_2(n,f)=\Theta\!\big(f\log_2(n/f)\big),
\tag{2.6}
\]
with explicit integer bounds sufficient for the claim: for large `n` and `2≤f=o(n)`,
\[
\left\lfloor\frac f2\right\rfloor
\log_2\!\frac{n}{\lfloor f/2\rfloor}
\ \le\ r_2(n,f)\ \le\
2f\log_2\!\frac{en}{f}+O(f).
\tag{2.7}
\]
The same order is achieved with linear codes. `[H]`, using Gilbert–Varshamov `[P]`.

*Proof.* Lower: the Hamming bound of Theorem 2.6. Upper: the Gilbert–Varshamov greedy/the parity-check bound gives existence of a binary (indeed linear) code of length `m`, distance `≥f+1` and size at least `2^m/V_2(m,f)` (Guruswami p. 1 `[P]`: "existence of (linear) `q`-ary codes of block length `n`, distance at least `d`, and size at least `q^n/Vol_q(n,d-1)`"). Thus it suffices to choose `m=n+r` with `r≥log₂V_2(m,f)`. For `f≤m/2`, `V_2(m,f)≤2^{mH_2(f/m)}` and `H_2(x)≤x log₂(e/x)`; with `f=o(n)` a choice `r=O(f log₂(n/f))` gives `m=n(1+o(1))`, `f≤m/2`, and `log₂V_2(m,f)≤f log₂(em/f)=f log₂(n/f)+O(f)≤r` for large `n`. Hence the upper bound. The lower bound from `t=⌊f/2⌋` is `≈(f/2)log₂(n/f)`; both have the same `Θ` order. ∎

**Correction to T13 §2 (`[H]`).** T13's displayed BCH upper `⌈f/2⌉(log₂ n+2)` does **not** imply `r_2(n,f)=Θ(f log₂(n/f))` in the full stated range `f=o(n/log n)`: when `log f` is comparable to `log n` (e.g. `f=n/log²n`, where `log₂(n/f)=2log₂log n` but `log₂n` is much larger), BCH gives `Θ(f log n)`, while the true order is `Θ(f log(n/f))`. The conclusion is true—and in fact extends to `2≤f=o(n)`—but the proof requires the Gilbert–Varshamov upper bound (Theorem 2.7), not BCH alone. For `f=n^α` with fixed `0<α<1`, `log(n/f)=Θ(log n)` and BCH + Hamming already give `Θ(f log n)`. For `f=Θ(n)`, Singleton `r≥f`, Hamming and GV all give `r=Θ(n)`; no `f log(n/f)` reading is used there. Exact constants in (2.6) are open; known tables `[R]` show finite improvements over the coarse bounds.

### 2.5 Finite nonlinear integer-bit advantage at `f=4,5` (exact finite, not asymptotic)

**Theorem 2.8 (finite nonlinear strict advantage `[H]`/`[E]`/`[R]`).** At `n=8` bits:
\[
r_2(8,4)=7<8=r_2^{\rm lin}(8,4),\qquad
r_2(8,5)=8<9=r_2^{\rm lin}(8,5).
\tag{2.8}
\]
*Proof.* **Nonlinear upper/existence.** The octacode over `Z_4` (generator matrix in Error Correction Zoo Octacode `[P]`, eq. (1)) has `4^4=256` words; its Gray image is the Nordstrom–Robinson `(16,256,6)` code `[P]`/`[R]` (Nordstrom–Robinson 1967; MacWilliams–Sloane). The lab constructs all 256 words explicitly and verifies `d_min=6`, non-closure under XOR, punctured `(15,256,5)` (`d_min=5`) and shortened `(15,128,6)`, `(14,64,6)` `[E]`. Thus a length-15 code with 256 words and `d≥5` exists (`r≤7` for `f=4,n=8`) and a length-16 code with 256 words and `d≥6` exists (`r≤8` for `f=5,n=8`).
**Nonlinear lower.** For `f=4`, `r≤6` would require 256 words at length `m≤14` with `d≥5`; the radius-2 Hamming bound `M(1+m+C(m,2))≤2^m` gives, by exact integer evaluation for every `m≤14`, `M≤154<256` (worst `m=14`: `2^14/106=154.5…`) `[E]`. For `f=5`, `r≤7` would require 256 words at length `m≤15` with `d≥6`; by Lemma 2.2 (`A_2(m,6)=A_2(m-1,5)`) this reduces to the same `m-1≤14`, `d=5` case, again `≤154<256`. Hence the nonlinear values are exactly `7` and `8`.
**Linear separation (database records `[R]`, not re-proved here).** `[15,8]` over `GF(2)` has exact maximum distance `4` and `[16,8]` exact maximum distance `5` (codetables.de queries fetched this pass, `[R]`; upper bounds by Griesmer one-step); hence no linear `[15,8,5]` or `[16,8,6]`. `[16,8,5]` and `[17,8,6]` exist (`[16,8]` exact `d=5`, `[17,8]` exact `d=6`; constructions listed on the fetched pages). For shorter `m` the exclusion combines the Hamming bound with these database records: for `m≤14` the radius-2 Hamming bound gives `M≤154<256` (as computed in the nonlinear lower bound above), excluding any 256-word `[m,8,5]` (or, via Lemma 2.2, `[m,8,6]` with `m≤15`); `m=15` for `f=4` and `m=16` for `f=5` are excluded by the `[15,8]` (`d=4`) and `[16,8]` (`d=5`) records, and a hypothetical shorter code could be zero-padded to length 15 or 16 to contradict that record. Thus `r_2^{lin}(8,4)=16-8=8` and `r_2^{lin}(8,5)=17-8=9`; the database entries are `[R]` records, not hand-proved in this note. ∎

**Scope.** (2.8) is a **finite** integer-bit separation at `n=8`; it does not change the fixed-`f` leading asymptotics of Theorem 2.6 (both linear and nonlinear have coefficient `⌊f/2⌋`), nor does it prove any general nonlinear advantage. Preparata codes give an infinite family at `d=6` with twice as many codewords as extended double-error BCH (`(2^{m+1},2^{2^{m+1}-2m-2},6)`, `m` odd; Error Correction Zoo Preparata `[P]`, citing Preparata 1968 and MacWilliams–Sloane p. 471); the integer-bit consequence at lengths `2^{m+1}` similarly improves the extended-BCH exponent by one bit, but we verified explicitly only `m=3` (`(16,256,6)`) in the lab. General `r_2(n,4/5)` for all `n` is not known from our bounds.

### 2.6 Bound table (`n=16`, exact integers `[E]`)

| `f` | Singleton `≥f` | Hamming radius `⌊f/2⌋` lower | exact | BCH+parity upper | GV upper | best upper |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 1 | 1 | 5 | 1 |
| 2 | 2 | 5 | 5 | 5 | 9 | 5 |
| 3 | 3 | 5 | 6 | 6 | 12 | 6 |
| 4 | 4 | 9 | — | 10 | 16 | 10 |
| 5 | 5 | 9 | — | 11 | 19 | 11 |
| 6 | 6 | 12 | — | 15 | 22 | 15 |

Full rows for `n∈{8,16,32,64}`, `f=1..6` are in `results.json["coding"]["bound_table"]`; all lower≤upper checks pass. For fixed `f`, BCH beats GV on these small `n`; for growing `f` and large `n`, GV is the bound that yields Theorem 2.7.

**Consequence for T13-B1.** The volume–coding inequality must use `n+r_2(n,f)` (binary) or `n/b+r_{2^b}(n/b,f)`; the exact values for `f=2,3` sharpen T13's `n+Θ(f log n)` only in additive constants for fixed `f`, but the corrected growing-`f` regime and the finite nonlinear gaps matter whenever `f` grows or `n` is small. In all cases `r_2(n,f)≥0` and `r_2(n,f)≥f` (Singleton), so the fast-readout forcing bound of §4 is unchanged in order.

---

## 3. Repeated/adaptive faults: obstruction for T13-C and a hardened rule

### 3.1 `f_rep` is not repeatedly hardened

The T13-C/R14-corrected rule `f_rep` on alphabet `{⊥,I,0,1}`: bits persist; `I` never copies; a blank copies the majority of its bit-valued neighbours (`ties→0`), and with no bit-valued neighbour stays blank (`[I]` R14; truth-table SHA-256 `3f4c5776…` in the lab matches R14 `[E]`).

**Proposition 3.1 (explicit repeated-fault kills; `[H]`/`[E]`).**
1. **`P4`, `f=3`, two epochs (prescheduled, not even adaptive).** Initial `[1,1,1,1]`. Layer 0 delete `{0,1}` → `[⊥,⊥,1,1]`; update gives `[⊥,1,1,1]`. Layer 1 delete `{1,2,3}` → `[⊥,⊥,⊥,⊥]`; no bit remains, so all later layers are blank (no spontaneous bits). This is the exact shortest witness in `results.json` (`witness_attacks=[[0,1],[1,2,3]]`, extinction depth `2`).
2. **Any finite path block `P_m` is erased with budget `f=2`.** Maintain a blank prefix: at each epoch, if the prefix has length `L<m-1`, delete the first two bit cells immediately after it (both are block cells; budget 2). After the update, the first blank has no bit neighbour and stays blank, while the second heals, so the blank prefix grows by one; when only `≤2` bit cells remain, delete them all. Extinction depth is exactly `m-1` for tested `m=4,5,6` (`3,4,5`) `[E]`.
3. **Any finite cycle `C_m` is erased with budget `f=3`.** Keep one contiguous bit interval and one blank run; delete the three bit cells at one end of the bit interval. Under `f_rep` every blank cell re-evaluates at each epoch (`[I]` R14): a blank with at least one bit-valued neighbour copies the majority of its bit neighbours (`ties→0`), while an interior blank with no bit neighbour stays blank, so boundary blanks can heal while other cells become blank and the blank run need not grow monotonically by one per epoch. The extinction depths `2,3,4,5` for `C_4,C_5,C_6,C_7` are the exact BFS values over reachable pre-attack states in the table of §3.2 (the load-bearing evidence), not the output of a monotone one-step erosion argument. With budget `f≤2` the same rule survives on any cycle: deleting one cell leaves two bit neighbours; deleting two adjacent leaves each blank with one bit neighbour; deleting two nonadjacent leaves each with two; all heal in one update `[H]`/BFS `[E]`.
4. **`Star5` (centre + 4 leaves) is erased with budget `f=2` in `4` epochs** by deleting the centre plus one new leaf each epoch; a deleted leaf has only the centre as neighbour, which is blank at every layer, so leaves stay blank until all four are gone `[E]`; with `f=1` it survives (any single deletion heals in one update) `[E]`.
5. **`K4` and `K5` survive `f=3` under `f_rep`** in the finite BFS `[E]` (consistent with the sufficient criterion below).

**Proposition 3.2 (sufficient min-degree criterion for threshold-1 `f_rep`, `[H]`).** Let `H` be a block graph whose vertices initially all hold the same bit `x∈{0,1}`, with no bit-valued outside neighbours. Under `f_rep`, if every vertex of `H` has internal degree `≥f`, then after any per-epoch deletion set `D_t` with `|D_t|≤f`, the next update restores `H` to all `x`; by induction `H` survives every repeated/adaptive campaign of budget `f` (healing in one update). Proof: a deleted vertex `v` has `deg_H(v)≥f` block neighbours; at most `f-1` other vertices are deleted in the same epoch, so at least one neighbour still holds `x`; `f_rep` copies the majority of bit-valued neighbours, which are all `x`; non-deleted bits persist. ∎ This is **sufficient**, not necessary in general; it is tight on paths (`min degree 1`: survives `f=1`, dies `f=2`), cycles (`min degree 2`: survives `f≤2`, dies `f=3`), stars (`min degree 1`: survives `f=1`, dies `f=2`), and `K_m` (`min degree m-1`: survives `f≤m-1`) `[E]`.

**Why even separated bursts are unsafe for `f_rep` (`[H]`).** Under `f_rep`, a bit is permanent. If a deletion hits an inert connector adjacent to one bit of a block, the blank sees one bit neighbour and becomes a permanent bit carrier; with a quiet epoch the block heals but the carrier stays. Repeating the deletion one connector farther can advance this carrier through inert cells one step per burst; with unbounded campaigns it can reach another block and supply a wrong bit to a later deleted block cell (the rule's bit-persistence then makes any wrong bit permanent). Thus T13-C's "heals in 3 epochs" only holds for a single burst with pristine external cells; it does **not** extend to repeated bursts even with quiet healing intervals. The `K5` construction below eliminates carriers by a threshold.

### 3.2 A carrier-proof hardened rule and exact pristine-return theorem

Define the single fixed rule `h` on `Σ={⊥,I,0,1}` (independent of `f`):
- if self `0` or `1`: output self (bits persist);
- if self `I`: output `I` (inert never copies);
- if self `⊥`: let `z,o` be counts of bit-valued neighbours (`0`,`1`); if `z+o≥2`, output majority (`1` if `o>z`, else `0`); if `z+o≤1`, output `I`.

`h` is symmetric in neighbour slots, has arity `Δ+1` when `Δ=5` (full `4^6=4096` truth table checked, SHA-256 `d46f0f9e…`, `[E]`).

**Theorem 3.3 (repeated-fault hardening; `[H]`, one-step closure verified exhaustively `[E]`).** Fix `f≥1`, `Δ=f+2`, and let the carrier contain `n` pairwise disjoint blocks, each a complete graph `K_{f+2}`. Suppose:
- every block vertex has at most one neighbour outside its block (so degree `≤(f+1)+1=f+2=Δ`);
- every non-block vertex is adjacent to at most one block vertex;
- distinct blocks are at graph distance `≥3` (when distance-2 connectors are used; sufficient to keep the preceding property).

Start from the **pristine** state: block `i` uniform `x_i∈{0,1}`, all other vertices `I`. Then for every `T` and every sequence of per-epoch deletion sets `D_0,…,D_{T-1}` with `|D_t|≤f` (adaptive allowed), after every update the state is pristine again. Moreover at the attacked layer each block still contains at least `f+2-f≥2` surviving bit cells all equal to `x_i`, so a majority/tuple decoder recovers `x` even before healing.

*Proof.* Induct on `t`. Suppose layer `t` is pristine. Delete `D_t`, `|D_t|≤f`. A block vertex `v` not deleted persists `x_i`. If `v` is deleted, `v` had `f+1` internal block neighbours; at most `f-1` of them are also deleted (since total deletions `≤f`), so at least `(f+1)-(f-1)=2` block neighbours remain `x_i`. Its other neighbour (if any) is `I` or `⊥`, never a bit (by induction and the connector property). Thus `v` is a blank with at least two bit-valued neighbours, all `x_i`, and `h` outputs `x_i`. Hence all block vertices are `x_i` after the update. A deleted non-block vertex uses the same rule: its neighbours include at most one block vertex (`x_i` or deleted) and otherwise only non-block vertices, none of which is bit-valued (before the update all were `I`, and a connector can never have been a bit by induction); so it has at most one bit-valued neighbour and `h` outputs `I`. Non-deleted non-block vertices remain `I`. Thus the layer `t+1` state is pristine. ∎

**Corollary 3.4 (local coding price).** For one bit with `f`-erasure tolerance, Singleton gives `m≥1+r_2(1,f)=f+1` (repetition length `f+1` attains). Theorem 3.3 uses `f+2` cells per block: one extra cell (`min internal degree f+1`, not merely `f`) is the cost of the threshold-2 carrier-proofing that makes unbounded repeated campaigns safe with inert connectors. Under `f_rep` (threshold 1), `K_{f+1}` already survives local repeated faults by Proposition 3.2, but carriers can leak as above. With fixed `Δ=5` and `K5` blocks the single rule `h` tolerates any repeated budget `f≤3` (since `4-(f-1)≥2 ⇔ f≤3`); `f=4` would require `Δ≥6`, `K6` blocks in this construction (`[H]`). The lab exhaustively verifies one-step pristine closure for `f=1,2,3` and `0..f+2` connectors attached to distinct block vertices: `15` connector configurations and `668` deletion actions checked in total (`4+5+6+7`, `11+16+22+29+37`, `26+42+64+93+130+176` per `f=1,2,3`), with `bad_transitions=0` in every configuration (`results.json["repeated_faults"]["hardened_one_step_closure"]`) `[E]`.

**Finite `f_rep` extinction table (`[E]`; exact BFS over reachable pre-attack states, `None` = survives; finite gadgets only):**

| gadget | `f=1` | `f=2` | `f=3` |
|---|---:|---:|---:|
| `P4` | survives | 3 | 2 |
| `P5` | survives | 4 | 2 |
| `P6` | survives | 5 | 3 |
| `C4` | survives | survives | 2 |
| `C5` | survives | survives | 3 |
| `C6` | survives | survives | 4 |
| `C7` | survives | survives | 5 |
| `Star5` | survives | 4 | 2 |
| `K4` | survives | survives | survives |
| `K5` | survives | survives | survives |

**Model-scope warning (`[A]`/`[I]`).** These are exact results for the declared blank-state, per-epoch-budget, deterministic rules and finite gadgets. They do **not** prove that no 1D bounded-alphabet rule can be repeatedly fault tolerant. Gács constructs an asynchronous 1D fault-tolerant self-organizing cellular automaton (probabilistic local transitions, unbounded hierarchy/space-time; abstract read this pass `[A]`; T6 read §1.3–1.4 `[I]`), and explicitly notes that remembering a bit in 1 dimension is nontrivial and not solved by the simple 2D technique; McCann–Pippenger classify low-fault-rate majority-vote 2D tessellations `[A]`. Our erosion statements are obstruction results for `f_rep`/local threshold-1 block templates, not universal impossibility theorems. Conversely, the hardening theorem is a sufficient construction, not a necessity classification; cross-block/time coding could tolerate `f>Δ` with growing redundancy and remains open.

---

## 4. Uniform-rule asymptotic task-forcing with repeated faults

### 4.1 Matched block blow-ups: general non-forcing theorem

**Construction 4.1 (block blow-up).** Fix `f≥1` and a connected base graph family `G_n` with `n` vertices and maximum degree `≤f+2`. Replace every base vertex by a copy of `K_{f+2}`; replace every base edge `(i,j)` by a path of three edges `port_i - w1 - w2 - port_j` through two new inert connectors, using a distinct block vertex (port) for each incident base edge. The resulting carrier `B_f(G_n)` has `N=(f+2)n+2|E(G_n)|`, and every block vertex has internal degree `f+1` plus at most one external edge, so max degree `Δ=f+2`; each connector has at most one block neighbour; distinct blocks are at graph distance `≥3` (adjacent block ports are at distance `3`). Trivially
\[
\frac{N}{2(f+2)}\ \le\ n\ \le\ \frac{N}{f+2},
\tag{4.1}
\]
because `|E(G_n)|≤(f+2)n/2`; hence `n=Θ(N)`. The supplied metric is the graph shortest-path metric of `B_f(G_n)`; it satisfies A4 with density `M≤Δ+1` (unit ball `≤Δ+1`), while its doubling constant is supplied/measured, not derived.

**Theorem 4.2 (repeated-fault non-forcing with one fixed rule and block template; `[H]`, finite corroboration `[E]`).** Fix `f=3` (so `K5`, `Δ=5`). Choose any base family with max degree `≤5` and `n→∞`. Use the single rule `h`, the single block template `K5`, the single per-epoch fault budget `3`, the repeated-fault task `𝒯_3` (pristine decoding after any adaptive sequence; distributed block anchors or a supplied decoder over a global anchor's causal cone), and supplied writes for `A-cap` capacity `n=Θ(N)`. Then every blow-up `B_3(G_n)` satisfies `𝒯_3` for all repeated adaptive campaigns (Theorem 3.3), with capacity `2^n` records and `n=Θ(N)`.
Taking **base** families (all separator values in this list are base-graph values; blow-up values are stated after the construction):
- **base path `P_n`** gave base `D=Θ(n)`, `δ_dbl` bounded (in fact `1`), base balanced separator `1`;
- **base cycle `C_n`** gave base `D=Θ(n)`, `δ_dbl` bounded (`2`), base balanced separator `2`;
- **base 2D torus `C_L×C_L`, `n=L²`** gave base `D=Θ(√n)`, `δ_dbl` bounded (cover `B(x,2r)` in `Z²` by the four balls radius `r` centred `x±(r,0),x±(0,r)`, so `λ≤4`, `δ_dbl≤2`; the finite torus is quasi-isometric), base balanced separator `Θ(√n)`;
- **base complete binary tree on `n` nodes** gave base `D=Θ(log n)`, base balanced separator `1`, and **unbounded doubling**: in the complete binary tree of height `≥2r`, the `2^r` leaves at depth `r` pairwise have distance `≤r` only when their least common ancestor has depth `≥r/2`, so any radius-`r/2` ball contains at most `2^{r/2}` such leaves; covering `B(root,r)` therefore requires `λ≥2^{r/2}→∞`;
- **base random 4-regular / expander family** (optional, standard, not proved here; finite proxy only) has `D=Θ(log n)` w.h.p. and base balanced separator `Θ(n)` w.h.p. (inherited T5/T6 `[I]`; Linial–London–Rabinovich for unbounded doubling).

Blowing up replaces each base edge by a path of constant length `3` and each block has diameter `1`, so distances between block representatives satisfy `3d−2 ≤ d_B ≤ 4d+2` for `d≥1` (a fixed quasi-isometry whose constants depend only on the fixed block template `K_{f+2}` and connector length `3`). Consequently diameter, ball-growth order, and separator order are preserved up to constants: a base separator of size `s` gives a blow-up separator of size `Θ(s)` because blocks and connector pairs have constant size and `n=Θ(N)`. Boundedness versus unboundedness of the supplied-metric doubling is preserved: from the displayed `3d−2 ≤ d_B ≤ 4d+2` distortion and the constant block/connector size one gets `λ_B ≤ λ_X^k` for a fixed `k` (equivalently `δ_dbl=log₂λ` changes by a multiplicative constant factor), hence bounded doubling stays bounded and unbounded doubling stays unbounded; the finite `n=16` table is exact and the asymptotic doubling statement remains a hand argument. Thus the **same rule `h`, same alphabet `b=2`, same `Δ=5`, same `K5` block template, same fault budget `3`, same repeated-fault task and same `n=Θ(N)` capacity** are realized on carriers with
\[
D=\Theta(N),\ \Theta(\sqrt N),\ \Theta(\log N),\ \Theta(\log N),
\]
with bounded vs unbounded supplied-metric doubling dimension, and **blow-up** balanced separators `Θ(1)` (path/tree bases), `Θ(√N)` (torus base), and (conditionally) `Θ(N)` (expander base). Explicitly, the displayed base separators `1, 2, Θ(√n), 1, Θ(n)` become `Θ(1), Θ(1), Θ(√N), Θ(1), Θ(N)` after blow-up (with the expander case conditional). **No topology, dimension, diameter exponent, separator class, or expander property is forced.**

*Caveat (essential).* The block template `K5` is **supplied by the interface**. The theorem refutes the claim that a bounded uniform rule plus repeated repair plus capacity accumulation forces a global geometry; it does not claim every bounded-degree carrier admits `K5` blocks (a path cannot contain a `K5`, and the blow-up construction adds the blocks by declaration). The forced content is local and supplied: a repeated-hardened block needs min mean internal degree `≥f+1` under threshold-2 carrier-proofing (`K_{f+2}`), and bounded `Δ` caps `f` (`f≤Δ-1`) for this construction. Subdivision/orientation/ports/metric remain supplied representation choices.

**Finite lab corroboration (`[E]`, `n=16` blocks, `f=3`, `Δ=5`, rule `h`).** Five carriers (path16, cycle16, torus4x4=`Q4`, heap binary tree16, deterministic random 4-regular16 seed `20260155`) were blown up and checked exactly:

| carrier | base N | base diam | exact sep β=2/3 | exact dbl s1 | blowup N | blowup diam | mean ball r2 | anchor ecc→blocks | 12-epoch campaign |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| path16 | 16 | 15 | 1 | 2 | 110 | 61 | 82/11 | 60 | pass |
| cycle16 | 16 | 8 | 2 | 2 | 112 | 33 | 53/7 | 32 | pass |
| torus4x4 | 16 | 4 | 5 | 3 | 144 | 17 | 9 | 16 | pass |
| heap_tree16 | 16 | 7 | 1 | 3 | 110 | 29 | 82/11 | 16 | pass |
| random4_16 | 16 | 3 | 4 | 4 | 144 | 15 | 9 | 12 | pass |

Every blow-up passed: block `K5` completeness, max degree `≤5`, block external degree `≤1`, connector block-neighbour `≤1`, pairwise block distance `≥3`, connectivity; the repeated campaign (12 epochs, budget 3, attacks on block cells and connectors, alternating record bits) decoded at every attacked layer and restored pristine after every update. `t13_b_necessary_checks`: `r_2(16,3)=6`, required cone size `≥22≤N`, degree radius lower bound `2≤anchor eccentricity`. The finite table is exact for those graphs; the asymptotic metric claims are the analytic quasi-isometry/tree-ball proof above, not inferred from `n=16`.

### 4.2 Conditional single-anchor volume–coding bound and fast-readout forcing (T13-B updated)

Keep T13-B1/B2/B3 and the A4 supplied metric. Let an `n_N`-bit record be encoded in a region and decoded by one supplied anchor `a` from the radius-`R_N` causal cone `L_a(R_N)` after any `f_N` deletions (single-anchor task; this is a **global** task clause because it names an anchor and radius/cone).

**Theorem 4.3 (updated T13-B1/B2; `[H]`).** For every `N`,
\[
|L_a(R_N)|\ \ge\ n_N+r_2(n_N,f_N)\ \ge\ n_N+f_N,
\tag{4.2}
\]
and, under A4 with supplied density `M_N` and doubling `δ_N`,
\[
M_N(2R_N)^{\delta_N}\ \ge\ n_N+r_2(n_N,f_N).
\tag{4.3}
\]
Without any metric, bounded degree `Δ_N` gives
\[
R_N\ \ge\ \log_{\Delta_N+1}\!\big(n_N+r_2(n_N,f_N)\big)-1.
\tag{4.4}
\]
*Proof.* Restrict the record code to `L_a(R_N)`. If two states differed on `≤f_N` events in the cone, deleting those events leaves identical surviving cone values; events outside the cone have no causal path of length `≤R_N` to the anchor, so by locality of the uniform rule the anchor view and supplied decoder coincide. Thus the restricted code has size `2^{n_N}` and minimum distance `≥f_N+1`; apply `A_2` definition (`r_2` minimal redundancy) and the ball/doubling volume bound of T6 A4. Degree bound follows from at most `(Δ_N+1)^R` predecessors per epoch/layer. ∎ The exact `r_2` values of §2 sharpen (4.2); the inequality `r_2≥0` already gives the order.

**Corollary 4.4 (fast-readout forcing; `[H]`).** If the task demands `R_N=O(\log n_N)`, bounded degree `Δ_N=O(1)`, and bounded density `M_N=O(1)`, then (4.3) forces
\[
\delta_N\ \ge\ \frac{\log_2(n_N/M_N)}{\log_2(2R_N)}
=\Omega\!\left(\frac{\log n_N}{\log\log n_N}\right)\to\infty,
\tag{4.5}
\]
or else `M_N→∞`. Thus a **supplied global clause** requiring logarithmic-radius single-anchor access to an unbounded record excludes every bounded-doubling supplied metric (grids/lattices/polynomial-growth metrics) and forces unbounded increasing supplied-metric doubling (or density). It does **not** force a lattice, manifold, low dimension, or a unique topology: complete binary trees and expander families satisfy fast readout with `D=Θ(log n)` and unbounded doubling; while a bounded-doubling grid has `D,R=Θ(√n)` and violates the clause. **Low diameter is not dimension.**

**Corollary 4.5 (fast-readout non-forcing within the admitted class; `[H]`, finite `[E]`).** The hardened `K5`-block carriers of §4.1 realize fast single-anchor readout when the base skeleton is a complete binary tree or an expander: place the supplied anchor at the root/fixed block; all block bits lie within radius `R=Θ(log n)` of the anchor in the causal cone (the supplied decoder reads cone events; the `h` rule need not transmit bits along inert connectors). Both carriers satisfy repeated-fault repair plus fast readout, yet the base complete binary tree has base balanced separator `1` (blow-up `Θ(1)`) and the base expander has base separator `Θ(n)` (blow-up `Θ(N)`; inherited/conditional); both have unbounded doubling. Hence even a task that forces unbounded supplied-metric doubling selects neither low dimension nor a unique global geometry. The finite lab's anchor eccentricities (`16` tree, `12` random4, `16` torus, `32` cycle, `60` path at 16 blocks) illustrate the trend; only the analytic tree/torus/path distances and standard expander facts support asymptotic claims.

**Corollary 4.6 (what would force).** A task that literally names a diameter bound, separator, degree, planarity, grid or metric-growth class has that invariant already in the supplied task/interface. Combined with T13's view-localization dichotomy (`[I]`, T6 U1/U2): local/view tasks can force only supplied local motifs; global tasks force only supplied global clauses; repair+accumulation+uniformity alone force neither topology nor dimension. Our repeated-fault hardening adds only the supplied local block-degree requirement (`min degree ≥f+1` under threshold-2, `K_{f+2}`, bounded `Δ` capping `f≤Δ-1`) and the coding/redundancy budget, never a global geometry.

---

## 5. Ledger: what is forced, exact, finite, or open

| Claim | Status | Evidence |
|---|---|---|
| Erasure recovery iff min distance `≥f+1`; parity extension `A_2(m,2t)=A_2(m-1,2t-1)`, linear equality | theorem | `[H]` Lemma 2.1–2.2; Brouwer `[R]` |
| `r_2(n,1)=1`; `r_2(n,2)=min{r:n≤2^r-1-r}`; `r_2(n,3)=1+r_2(n,2)`, linear-optimal for all `n` | exact theorem | `[H]` Thm 2.3–2.5; lab `[E]` |
| Fixed `f≥2`: `r_2(n,f)=⌊f/2⌋log₂n+O(f log f)`, linear achieved | theorem | `[H]` Thm 2.6; Hamming/BCH `[P]` |
| T13 BCH upper `⌈f/2⌉(log₂n+2)` valid as upper; tight leading coefficient for odd `f` | **false for odd f**; corrected to `⌊f/2⌋` | `[H]` §2.3 |
| T13 `Θ(f log(n/f))` for `f=o(n/log n)` follows from its BCH upper alone | **proof gap**; true for `2≤f=o(n)` via GV | `[H]` Thm 2.7, §2.4; GV `[P]` |
| Nonlinear beats linear in raw code size at `f=2,3` without changing integer-bit redundancy (`A_2(9,4)=20` vs `16`) | finite exact fact | `[R]` Brouwer; `[H]` §2.2 |
| Finite nonlinear integer-bit advantage: `r_2(8,4)=7<8=r_lin`, `r_2(8,5)=8<9=r_lin` | finite exact theorem | `[H]` Thm 2.8; NR construction `[E]`/`[P]`; codetables `[R]` |
| General `r_2(n,4/5)` exact for all `n`; growing-`f` exact constant | **open** | Hamming/GV bounds only `[H]` |
| T13-C/R14 `f_rep` `P4` survives repeated faults | **false**; dies in 2 epochs with budget 3 | `[H]` Prop 3.1; lab trace `[E]` |
| Any finite path block under `f_rep`, `f=2` survives | **false**; extinct in `m-1` epochs | `[H]`/`[E]` |
| Any finite cycle under `f_rep`, `f=3` survives | **false**; extinct in `m-2` epochs (tested) | `[H]`/`[E]` |
| `f_rep` threshold-1: block min degree `≥f` suffices for repeated survival in isolation | theorem (sufficient) | `[H]` Prop 3.2; BFS matches |
| Rule `h` (threshold 2) on `K_{f+2}` with inert connectors: pristine return after any per-epoch `f` deletions, indefinitely | theorem | `[H]` Thm 3.3; exhaustive closure `[E]` |
| Fixed `Δ=5`, `K5`, rule `h` tolerates repeated adaptive `f≤3`; local block price `f+2` cells vs Singleton `f+1` | theorem/construction | `[H]` Cor 3.4; `[E]` |
| Same `h`+`K5`+repeated task+capacity realized on path/cycle/torus/tree/random4 blow-ups with `n=Θ(N)`, while `D`, doubling, separator differ | asymptotic theorem (tree/torus/path proved; expander conditional) + finite `[E]` | `[H]` Thm 4.2; finite table `[E]` |
| Repeated hardening forces a global topology/dimension | **false** (with supplied block template and explicit task) | `[H]` Thm 4.2; `[E]` |
| Single-anchor `R=O(log n)` + bounded `Δ,M` forces unbounded supplied-metric doubling or density | conditional theorem | `[H]` Cor 4.4; T13-B3 updated |
| Fast readout forces low spatial dimension or a unique topology | **false**; tree/expander satisfy with unbounded doubling | `[H]` Cor 4.4–4.5; `[I]` |
| Low diameter implies low dimension | **false** (binary tree `D=Θ(log n)`, `δ_dbl` unbounded) | `[H]` §4.1; T5/T6 `[I]` |
| Universal 1D repeated-fault impossibility from our erosion results | **not claimed**; Gács 1D asynchronous fault-tolerant CA boundary | `[A]`/`[I]` |
| No 1D deterministic bounded-block rule can survive per-epoch `f≥2` | **open** | our results rule-specific |
| Generic rule achieves global coding-optimal `n+r_2(n,f)` redundancy | **not claimed/open**; our block construction pays `(f+2)n` | `[H]` Cor 3.4 |

---

## 6. Lab evidence and independent checks (`[E]`)

Directory `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/`:
- producer `w6c_uniform_geometry.py` writes `results.json` deterministically (`~96 KB`);
- independent tests `tests/test_w6c_uniform_geometry.py` do not import the producer; `13` unittest checks pass;
- producer records `34` independent checks, `all_passed=true`; rerun-is-deterministic test passes byte-for-byte.

Selected exact outputs:
- **Rules.** `f_rep`: alphabet 4, arity 5, 1024 truth-table entries, symmetric, bits-persist and inert-never-copy lemmas true, SHA-256 `3f4c5776d66b7dddad861d5dc9f3db6cb49cceafb6333a0c3768f5edc63c8250` (matches R14). `h`: alphabet 4, arity 6, 4096 entries, symmetric, both lemmas true, SHA-256 `d46f0f9e23f62029159f832ffe2c7c9271119249e3ddee7d2c532453507ae93e`.
- **Coding.** Shortened Hamming checks `m=1..16` all pass; extended Hamming checks `m=2..16` all pass; `[7,4,3]` and `[8,4,4]` enumerated exactly; NR from octacode `(16,256,6)` exact exhaustive pair-distance check, nonlinear witness recorded (`x=0100000001110110`, `y=0100000111011000`, `x⊕y=0000000110101110` absent); punctured `(15,256,5)`; shortened `(15,128,6)` and `(14,64,6)`; Hamming-bound maxima `154` at `m=14` for `f=4` and at `m-1=14` for `f=5` (both `<256`); exact `f=2/3` values for `n=1..64`; all `n∈{8,16,32,64}`, `f=1..6` bound rows consistent (`lower≤exact≤upper` where exact present, else `lower≤upper`).
- **Repeated faults.** Exact BFS extinction depths in the table of §3.2; exact one-step closure counts: `f=1` connectors `0..3`: `4,5,6,7` actions; `f=2` connectors `0..4`: `11,16,22,29,37`; `f=3` connectors `0..5`: `26,42,64,93,130,176`; zero bad transitions in every case.
- **Carriers.** Finite table of §4.1; base exact balanced separators `1,2,5,1,4` for path/cycle/torus/tree/random4; exact base doubling `2,2,3,3,4`; random4 deterministic seed `20260155` (adjacency SHA-256 `c97f86f5…`), edge list stored in `results.json`; all `5` repeated campaigns pass 12 epochs; all blow-up constraint checks pass; all `t13_b` checks pass.

**What the lab does not show.** Finite `n=16` carrier windows do not establish asymptotic diameters/separators/doubling; those are the analytic statements of §4. The random 4-regular graph is one deterministic instance; no expansion/doubling theorem is claimed from it. Greedy doubling bounds on blow-ups are finite proxies (upper/lower), exact only on base `n=16` graphs. No coding-optimal uniform-rule achievability is tested.

---

## 7. Failed, obstructed and corrected directions (preserved record)

1. **T13-C literal rule retained defect (inherited R14 correction confirmed).** The corrected `f_rep` (blank stays blank until a bit neighbour arrives, instead of becoming inert) is used; its hash matches R14. The literal T13-C rule fails contiguous-gap healing `[I]`/`[E]`.
2. **Repeated-fault failure of T13-C/R14.** Single-burst healing is not repeated hardening: `P4` with `f=3` is killed in two epochs by a **prescheduled** campaign (`{0,1}` then `{1,2,3}`); any path block dies under budget 2; any cycle under budget 3; star under budget 2. This is a boundary/counterexample to any reading of T13-C as a repeatedly fault-tolerant witness. Carrier leakage through permanent bits makes even quiet-interval campaigns unsafe within a finite separation.
3. **Min-degree necessity and universal 1D impossibility not claimed.** Min-degree `≥f` is sufficient for threshold-1 `f_rep`, tight on the tested paths/cycles/stars/cliques, but not proved necessary in general; Gács's asynchronous 1D fault-tolerant self-organizing CA `[A]`/`[I]` blocks any universal "1D cannot be fault tolerant" inference. Our results are about declared rules/models and finite block-local templates.
4. **T13 asymptotic proof correction.** The BCH upper bound used by T13 does not by itself yield `Θ(f log(n/f))` over the full `f=o(n/log n)` range; Gilbert–Varshamov is required (Theorem 2.7). The odd-`f` BCH upper is loose; parity extension gives the exact leading coefficient `⌊f/2⌋` (Theorem 2.6). These are corrections to reasoning, not refutations of the final order claim, which is true in the wider range `2≤f=o(n)`.
5. **Nonlinear-vs-linear nuance.** Raw `A_2` size gaps at `f=2,3` (nonlinear `20` vs linear `16` at `m=8,9`) do **not** improve integer-bit redundancy; at `f=4,5, n=8` nonlinear strictly improves integer redundancy (7 vs 8, 8 vs 9). No asymptotic nonlinear advantage over linear is proved or claimed; the leading term is linear-achieved.
6. **Repeated hardening cost.** The `K_{f+2}` block uses `f+2` cells vs Singleton-optimal `f+1` for one bit; one extra cell is the carrier-proofing threshold cost. `K4` under threshold-1 `f_rep` survives local `f=3` BFS but is not carrier-proof. Fixed `Δ=5` hardens only `f≤3` in this construction.
7. **Non-forcing scope.** The non-forcing theorem uses supplied `K5` blocks embedded in block blow-ups; it does not claim arbitrary bounded-degree graphs (e.g. paths/trees without the supplied blocks) admit the repeated-fault task for `f≥2`. The expander family is conditional/inherited; the fully analytic comparison uses path/cycle/torus/complete binary tree.

---

## 8. Unresolved problems and possible redirection

1. **Exact binary erasure redundancy `r_2(n,f)` for `f≥4`** in all parameter regimes; exact growing-`f` constant; whether nonlinear codes can improve the `O(f)` additive term for fixed `f` uniformly in `n` (the Preparata/NR examples show finite gains; general classification open). LP/MRRW bounds stronger than Hamming/Plotkin are not used here.
2. **Repeated-fault rule/task classification.** Our threshold-2 block criterion is sufficient; necessary and sufficient conditions on uniform rules + interfaces for unbounded per-epoch adaptive faults are open. Can cross-block or time-expanded coding tolerate `f>Δ` with growing redundancy? Can a deterministic bounded-block rule on a path/tree be hardened for `f≥2` with a non-block architecture? Gács's probabilistic asynchronous 1D CA is the main prior-art warning.
3. **Local coding achievability.** Our uniform-rule construction pays `(f+2)n` events for `n` bits (blockwise repetition-like); the global coding lower bound is `n+r_2(n,f)=n+O(f log n)` for fixed `f`. Whether a fixed bounded uniform local rule on a supplied geometry can achieve near-optimal *global* redundancy with local decoding/recovery—and how that interacts with geometry—is open.
4. **Anchor-state-only readout vs supplied cone decoder.** Our fast-readout construction uses a supplied decoder `D` over the anchor's radius-`R` causal view (T13 G1), while bits do not propagate through inert connectors. A stronger task requiring the anchor's *own state* to encode the record (or a local observer to reconstruct it from its own evolved state) is different and open; it may impose propagation/geometry constraints not studied here.
5. **Intrinsic metric-free geometry.** All metrics here are supplied graph metrics; cover metric changes under subdivision; doubling/diameter are representation-relative. No intrinsic dimension/distance is derived from behavior. The fast-readout forcing (4.5) is a statement about the supplied `A4` metric family, not an intrinsic geometry.
6. **Generativity vs static capacity.** The construction achieves `A-cap` capacity/unbounded record support with supplied writes; it does not achieve endogenous configuration accumulation in a fixed fabric (`A-state`, impossible T6 U4) nor genuine generativity/open-ended construction (W6-B's lane). Repeated repair of static blocks should not be promoted to generativity.
7. **Finite window limits.** Lab carriers are `n=16` blocks; the random4 base is one seed; exact doubling is only for base `n=16`; blow-up doubling is greedy bounds. Asymptotic claims rest on analytic quasi-isometry/tree-ball/torus-cover proofs plus standard (conditional) expander facts.

---

## 9. Files and exact commands

**Created (only these; no prior files modified; no commit; no staged files):**
- `notes/computation_as_spacetime/wave6/W6-C_uniform_geometry.md` (this note)
- `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/w6c_uniform_geometry.py`
- `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/tests/test_w6c_uniform_geometry.py`
- `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/README.md`
- `experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/results.json`

**Commands run (from `/home/erikg/causal-fabric`):**
```bash
python3 experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/w6c_uniform_geometry.py
python3 -m unittest experiments/computation_as_spacetime/wave6/W6_C_uniform_geometry/tests/test_w6c_uniform_geometry.py -v
git status --short
```
Producer output: `wrote .../results.json`; `independent checks: 34 all_passed= True`. Tests: `Ran 13 tests ... OK`. `git status --short` checked at the end to confirm only the five new lane files are present and nothing staged.

---

## 10. External source ledger (exact records, labels as read this pass)

1. `[P]` V. Guruswami, *Introduction to Coding Theory*, CMU Spring 2010, **Notes 4: Elementary bounds on codes**, January 2010, pp. 1–8. URL: https://www.cs.cmu.edu/~venkatg/teaching/codingtheory/notes/notes4.pdf. Read extracted full text: p. 1 Gilbert–Varshamov assertion (existence of linear codes of size `≥q^n/Vol_q(n,d−1)`) and Hamming/sphere-packing bound; **Theorem 1, p. 1** Singleton `|C|≤q^{n-d+1}`; p. 2 Corollary 2 `R≤1−δ+o(1)` and remark that MDS/Reed–Solomon require growing alphabet while fixed-alphabet codes obey substantial improvements; **Theorem 4, p. 3** binary Plotkin; **Theorem 5, pp. 3–4**; p. 4 Corollary 6 `R≤1−2δ+o(1)`; pp. 5–7 Johnson and Elias–Bassalygo (recorded, not used quantitatively).
2. `[P]` Y. S. Han, *BCH Codes*, lecture notes, National Taipei University, 35 slides. URL: https://web.ntpu.edu.tw/~yshan/BCH_code.pdf. Read: p. 2 (slide "Description of BCH Codes"): for `m≥3`, `t<2^{m−1}`, binary BCH length `n=2^m−1`, parity-check digits `n−k≤mt`, `d_min≥2t+1`; pp. 3–4 degree of generator `≤mt`; p. 5 double-error `(15,7,≥5)` and triple-error `(15,5,≥7)` examples; p. 6 single-error BCH length `2^m−1` is a Hamming code; pp. 18–21 BCH bound via Vandermonde (slide numbering as extracted).
3. `[P]` V. V. Albert & P. Faist (eds.), *The Error Correction Zoo*, "`(16,256,6)` Nordstrom–Robinson (NR) code", 2026, arXiv:2606.11484, URL: https://errorcorrectionzoo.org/c/nordstrom_robinson. Read: description (nonlinear `(16,256,6)`, "size larger than the largest possible linear code with the same length and distance"); shortened/punctured parameters; references incl. A. W. Nordstrom and J. P. Robinson, "An optimum nonlinear code", *Information and Control* 11, 613 (1967), DOI 10.1016/s0019-9958(67)90835-2, and F. J. MacWilliams and N. J. A. Sloane, *The Theory of Error-Correcting Codes* (1977).
4. `[P]` *Error Correction Zoo*, "Octacode", URL: https://errorcorrectionzoo.org/c/octacode. Read: unique self-dual linear `(8,4^4,6)_{Z_4}` code; generator matrix eq. (1) used in the lab; NR is its Gray image (citing Forney–Sloane–Trott; Hammons et al.); mod-2 reduction is extended Hamming.
5. `[P]` *Error Correction Zoo*, "Preparata code", URL: https://errorcorrectionzoo.org/c/preparata. Read: nonlinear `(2^{m+1},2^{2^{m+1}-2m-2},6)` for odd `m`; "Preparata codes contain twice as many codewords as the extended double-error-correcting BCH codes of the same length and minimum distance, and have the greatest possible number of codewords for this minimum distance"; cites F. P. Preparata, *Information and Control* 13, 378 (1968), and MacWilliams–Sloane p. 471.
6. `[P]` *Error Correction Zoo*, "Extended Hamming code", URL: https://errorcorrectionzoo.org/c/extended_hamming. Read: family `[2^m, 2^m−m−1, 4]`, `m≥2`, extensions of Hamming codes by a parity-check bit.
7. `[R]` A. E. Brouwer, *Bounds on the size of a binary code* (table), URL: https://aeb.win.tue.nl/codes/binary-1.html. Read: `A_2(n,d)` table and identity `A2(n−1,2e−1)=A2(n,2e)`; values used: `A_2(6,4)=4`, `A_2(7,4)=8`, `A_2(8,4)=16`, `A_2(9,4)=20`, `A_2(10,4)=40`, `A_2(11,4)=72`, `A_2(12,4)=144`, `A_2(13,4)=256`, `A_2(14,4)=512`, `A_2(15,4)=1024`, `A_2(16,4)=2048`, `A_2(17,4)=3072–3276`; `A_2(16,6)=256`; attributions M. R. Best (1980) and P. R. J. Östergård, T. Baicheva, E. Kolev (1999) for `A_2(9,4)`, `A_2(10,4)`, `A_2(11,4)`.
8. `[R]` M. Grassl, *codetables.de* — Bounds on linear codes over `GF(2)` (database queries fetched this pass):
   - `[16,8]`: Lb=5, Ub=5, construction `[16,8,5]`; URL https://codetables.de/BKLC/BKLC.php?q=2&n=16&k=8
   - `[15,8]`: Lb=4, Ub=4; URL https://codetables.de/BKLC/BKLC.php?q=2&n=15&k=8
   - `[15,7]`: Lb=5, Ub=5; URL https://codetables.de/BKLC/BKLC.php?q=2&n=15&k=7
   - `[16,7]`: Lb=6, Ub=6; URL https://codetables.de/BKLC/BKLC.php?q=2&n=16&k=7
   - `[17,8]`: Lb=6, Ub=6, construction `[17,8,6]`; URL https://codetables.de/BKLC/BKLC.php?q=2&n=17&k=8
   Upper bounds from Brouwer's table/Griesmer one-step, lower constructions from Magma; used to exclude linear `[15,8,5]` and `[16,8,6]`, and witness `[16,8,5]`, `[17,8,6]`, `[16,7,6]`.
9. `[A]` P. Gács, "Reliable Cellular Automata with Self-Organization", *Journal of Statistical Physics* 103(1–2), 45–267 (2001), DOI 10.1023/A:1004823720305; corrected/strengthened arXiv:math/0003117v2 (2024), URL https://arxiv.org/abs/math/0003117. Read abstract this pass: 2D solution to indefinitely remembering a bit with positive-probability local transitions; asynchronous one-dimensional fault-tolerant cellular automaton with self-organization; "remembering a bit of information in 1 dimension" and lower-dimensional computation remain hard. Full 231-page paper not re-read this pass; T6 read §1.3–1.4 (`[I]`).
10. `[A]` M. McCann, N. Pippenger, "Fault Tolerance in Cellular Automata at Low Fault Rates", arXiv:1207.5550 (2012), URL https://arxiv.org/abs/1207.5550. Abstract read this pass: majority-vote 2D tessellations, transient and combined manufacturing+transient faults, complete classification of regular 2D tessellations. Full paper not read this pass.
11. `[I]` Internal notes read this pass: `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/orientation.md`; `notes/computation_as_spacetime/wave6/WAVE6_BRIEF.md`; Wave-5 `T13_uniform_geometry_task_forcing.md`, `R14_uniform_repair_geometry.md`, `R6_repair_generativity.md` §0–§2; Wave-4 `T6_sustained_geometry_uniform_rules.md`, `R3_generativity_blind.md`; prior lab `experiments/computation_as_spacetime/wave5/R14_uniform_repair_geometry/README.md` and tests. Inherited items used as inherited only: T6's Linial–London–Rabinovich expander/doubling context, Itkis–Levin, Rule 110, Gács §1.3–1.4, T5/T6 metric dictionary.
12. Search leads not used as evidence beyond locating sources: summaries of `A_2`/linear tables, lecture PDFs, and ECC pages listed above. No novelty is claimed for standard coding bounds, Hamming/BCH codes, the octacode/Nordstrom–Robinson/Preparata constructions, the min-degree repair observation, or expander/tree doubling facts; the contribution is the explicit uniform-rule model, exact regime/correction statements, the hardened `K_{f+2}` rule/task theorem, the repeated-fault obstruction/erosion record, and the matched-carrier non-forcing theorem with finite lab.

*No other files were created or modified; no commit; no staged files; no physical/dimension/curvature/quantum-gravity/agency/selection claim.*

---

## 11. Dated correction block (2027-01-02; adversarial review MEDIUM-11)

*The live text above has been corrected in place; the original wording is preserved here for the record.*

1. **Base vs blow-up separators.** Original §4.1 sentence: “with bounded vs unbounded supplied-metric doubling dimension, and balanced separators `1/2`, `Θ(√N)`, and (conditionally) `Θ(N)`. **No topology, dimension, diameter exponent, separator class, or expander property is forced.**” The displayed `1` and `2` values are *base-graph* separators (path, cycle, tree), while the torus base separator is `Θ(√n)` and the expander base separator is `Θ(n)` (conditional); after the constant-size `K5`/connector blow-up and `n=Θ(N)`, the separators are `Θ(1)` (path/cycle/tree bases), `Θ(√N)` (torus base) and conditionally `Θ(N)` (expander base). The live §4.1 now labels base values as base, states the blow-up values `Θ(1)/Θ(√N)/Θ(N)`, and treats the doubling preservation as a hand quasi-isometry argument under `3d−2≤d_B≤4d+2` (fixed-power bound `λ_B≤λ_X^k`, so `δ_dbl` changes by a multiplicative constant factor and bounded vs unbounded is preserved), with the finite `n=16` table exact. The `Θ(1)` blow-up delimiter is a connector pair or block, not literally a base vertex value `1` or `2`. (Corollary 4.5 was likewise qualified to say base separator `1`/`Θ(n)` and blow-up `Θ(1)`/`Θ(N)`.)
2. **Cycle-erosion narrative.** Original Proposition 3.1(3) wording: “After the update the blank run grows from `L` to `L+1` (the two end blanks heal, the interior blanks have no bit neighbour), until `≤3` bits remain, then delete them.” Under `f_rep` every blank re-evaluates each epoch, so boundary blanks can heal and non-deleted blanks can become blank; the run does not grow monotonically by one. For example, on `C_5`, deleting `{0,1,2}` then `{2,3,4}` gives blank runs `{1}` then `{1,2,3}` (growth by 2). The live text now cites the exact BFS over reachable pre-attack states (depths `2,3,4,5` for `C_4–C_7`, table §3.2) as the load-bearing evidence and describes the per-epoch re-evaluation accurately.
3. **Codetables/Hamming/shortening and `R` database.** Original Theorem 2.8 linear-separation sentence: “Zero-padding shows no shorter `m` can work; thus `r_2^{lin}(8,4)=16-8=8` and `r_2^{lin}(8,5)=17-8=9`.” The exclusion is now stated as the radius-2 Hamming bound for `m≤14` (`M≤154<256`), plus the `codetables.de` records `[15,8]` `d=4` and `[16,8]` `d=5` for the boundary cases, with shortening/zero-padding as the reduction between lengths; the database entries are `[R]` records not re-proved here (the review re-confirmed the queried values `[15,8]` Lb=Ub=4, `[16,8]` 5, `[17,8]` 6 in its pass). The `A_2` raw-size values cited from Brouwer's table in §2.2 were likewise tagged as `[R]` database records. No coding result or extraction depth changes; the wording no longer presents the linear exclusion as a hand proof.

*Amendment record: only this note's live text and this dated block were changed in the 2027-01-02 correction pass. No lab content was edited; the W6-C test suite's own determinism check rewrote `results.json` byte-identically (`before == after`).*
