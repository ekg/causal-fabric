# W7-G — Coding-optimal bounds, exact binary-erasure regimes, and repeated-fault hardening classification (Wave 7)

**Program:** *Computation as Spacetime*, Wave 7, lane W7-G.
**Evidence labels:** `[P]` primary technical source read this pass; `[R]` curated database/reference record read this pass; `[A]` abstract/metadata only; `[H]` proved here (self-contained); `[I]` inherited from a prior internal note read in full this pass; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/`.

**Read this pass.** `DIRECTION.md`; `notes/computation_as_spacetime/wave7/WAVE7_BRIEF.md`; `notes/computation_as_spacetime/wave6/W6-C_uniform_geometry.md`; `notes/computation_as_spacetime/wave6/W6_CORRECTIONS_T11_T13.md`; Wave-5 `T13_uniform_geometry_task_forcing.md` (including §9 addendum) and `R14_uniform_repair_geometry.md`; `W6-C` external ledger and T6 definitions only as inherited through W6-C `[I]`. External reads are in §10. Only the files listed in §9 were created; no prior file was modified; no commit; no staged files by this pass.

---

## 0. Orientation record (required by `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What does sustained, repeated-fault-tolerant organization require of a computational fabric once local rules, interfaces, blocks and metrics are declared? Lane W7-G targets the W6-C/T13 open items: (a) exact integer-bit erasure redundancy `r_2(n,f)` beyond `f=1,2,3` and for growing `f`; (b) whether the W6-C `K_{f+2}`/threshold-2 "one extra cell" is a necessity of bounded uniform local rules or a price of the *count-blind* threshold rule class; (c) what a bounded radius-1 uniform rule can achieve for **coding-optimal** global redundancy, as opposed to block repetition. The `DIRECTION.md` separation of observable task, causal realization and supplied metric/representation is kept throughout: all graph distances, block partitions, decoders and write channels are supplied; none is derived from a rule.
2. **Alternatives and assumptions held open.** (i) `r_2(n,4)` might have an all-`n` exact formula like `f=2,3`, or only finite exact ranges/intervals (found: the latter). (ii) Growing-`f` exact constants might be open in all regimes, or exact in special fixed-`n` families and asymptotically tight in leading constant (found: both). (iii) Repeated-fault hardening might force `f+2` cells universally, or only under a restricted rule/interface class (found: the latter; an arity/blank-aware rule reaches Singleton-optimal `f+1` for `f≥2` with `Δ=f+1`). (iv) Nonlinear binary codes might beat linear only at `n=8, f=4` (found: finite separations at `n=5,6,7,8,10,11` for `f=4`). (v) A bounded uniform rule might achieve globally coding-optimal redundancy via local parity checks (found: possible at `f=1` on a clique, impossible on isolated symmetric clique blocks for `f≥2`; open on general ported carriers/multi-round healing). **No global clock, foliation, lattice, metric, dimension or topology is assumed derived from a rule.**
3. **What counts as conceptual advance, boundary result, or failure.** Advance: exact `r_2(n,f)` families/ranges with explicit proofs and counterexamples; a sharp classification separating count-blind necessity (`f+2`) from arity/blank-aware achievability (`f+1`, Singleton-optimal, lower `Δ`); the local-support/weight-gap obstruction showing symmetric clique block coding cannot approach global coding rates for `f≥2`; improved polynomial/leading bounds in the growing-`f` regime. Boundary: threshold-1 carrier leak; the f=1 connected K2/degree-2 connector indistinguishability; the `[6,2,4]` local-support-not-sufficient witness; finite database-only intervals and bounded search labels. Failure: claiming all-parameter `r_2(n,f)` from a finite table; claiming universal 1D impossibility from our gadgets (Gács boundary); claiming a derived geometry from supplied block/metric/task parameters; counting tests/checks as progress.
4. **Avoiding proxy progress.** The measure is not theorem, test, database-entry, or check counts. The load-bearing outputs are: (a) exact statements that close W6-C's explicit open questions (`r_2(n,4)` finite exact range; growing-`f` exact fixed-`n` leading constant; the `f+2` vs `f+1` classification); (b) a counterexample to a prevailing reading (one extra cell is not forced by bounded uniform local rules in general); (c) an obstruction showing symmetric clique rules cannot be coding-optimal for `f≥2`. Finite lab checks are corroboration (`207` producer checks, `507` independent checks, `12` tests), not the criterion.
5. **Unresolved and redirection.** Exact `r_2(n,4)` for all `n` remains open (interval brackets at `n=12,15,16,17`; no all-parameter claim); growing-`f` exact constant in `f=o(n)` remains open (bounds pin the normalized constant to `[1/2,1]`); necessity/classification for general (non-count-blind, ported, cross-block/time) repeated-fault architectures remains open; coding-optimal local recovery on general carriers/ports/multi-round healing remains open. Redirection: treat "carrier-proofing" as a relation between local rule, interface geometry and supplied decoder, not an intrinsic cell-count law; next cycles should test whether cross-block 2-cores (possible at `f=2`) or arity-tagged ports can beat rate `1/(f+1)`.

---

## 1. Declared model and conventions (kept explicit)

Keep T6 A1–A8 and W6-C §1 in substance `[I]`.

- **Carrier/rule.** Finite connected graph `G=(V,E)`, max degree `Δ`, `N=|V|`; layered events `(v,t)`; closed-neighbourhood predecessors `{(u,t−1):u∈N_G[v]}` with self slot distinguished; alphabet `Σ={⊥,I,0,1}` (`b=2` bits/event); one deterministic rule `ρ:Σ_⊥^{≤Δ+1}→Σ`, symmetric in the non-self neighbour arguments, bounded description length, applied at every event on every carrier. A deleted predecessor appears as the fixed blank `⊥`. `I` is inert.
- **Supplied data kept supplied.** All block partitions/templates, task decoders, write/initialization channels, fault budgets `f`, and graph metrics are supplied interface/representation choices. Graph shortest-path distance is the supplied metric where used; unit-ball density `M` and doubling `δ_dbl` are measured/supplied, not derived. Low diameter ≠ dimension; syntactic dependency ≠ effective dependence ≠ realized correlation.
- **Fault model.** `E2-rep` from W6-C: at each epoch `t`, adversary picks `D_t⊆V`, `|D_t|≤f`, possibly adaptively; deleted layer-`t` events are `⊥` at layer `t+1`; later epochs exist again. We isolate **one-step pristine return (P1)**: for every pristine configuration (blocks uniform bits `x_i`, all other supplied storage/connector cells `I`) and every `D⊆V`, `|D|≤f`, one rule update returns exactly the pristine configuration. `P1 ⇒` survival for every `T` and every adaptive campaign by induction (state is pristine after every update), so adaptivity is covered without extra assumptions. This is the property proved for W6-C's `h` and used here; it is stronger than multi-round healing and is stated as such.
- **Coding.** `A_2(m,d)` is the maximum size of a binary code of length `m`, minimum Hamming distance `≥d` (not necessarily linear); `A_2^{lin}` the linear maximum. For integer `n,f≥0`,
  \[
  r_2(n,f)=\min\{r\ge0: A_2(n+r,f+1)\ge 2^n\},\qquad
  r_2^{\rm lin}(n,f)=\min\{r\ge0:\exists\ \text{linear }[n+r,\ge n,f+1]\}.
  \]
  A code recovers every known set of `≤f` erasures iff `d_min≥f+1` (W6-C Lemma 2.1 `[I]`/`[H]`). Always `r_2≤r_2^{lin}`; `1≤n` etc.
- **Two local-recovery models, not conflated.** (i) **1-SLR** (§4): a codeword on storage vertices is restored to itself after every `≤f` deletion by one radius-1 rule update, and a supplied decoder recovers the record at the attacked layer. (ii) W6-C's **anchor-cone decoder** task: a supplied decoder reads the anchor's radius-`R` causal view; cells need not restore themselves. Results in §4 are about 1-SLR, not a retraction of W6-C's anchor-cone non-forcing theorem.

---

## 2. Exact and improved binary erasure redundancy

### 2.1 Parity identity, sphere-packing and Plotkin lower bounds

We inherit `r_2(n,1)=1`, `r_2(n,2)=min{r:n≤2^r−1−r}`, `r_2(n,3)=1+r_2(n,2)`, exact for all `n` (W6-C Thms 2.3–2.5 `[I]`/`[E]`), the erasure equivalence and parity extension/puncturing identity
\[
A_2(m,2t)=A_2(m-1,2t-1),\qquad A_2^{lin}(m,2t)=A_2^{lin}(m-1,2t-1),
\tag{2.1}
\]
and hence `r_2(n,f)=1+r_2(n,f-1)` for odd `f≥1` (and the same for `r_2^{lin}`). The identity is also recorded by Brouwer's table `[R]`.

**Theorem 2.1 (Hamming + Plotkin lower bounds; `[H]`).** For all `n,f≥1`, with `t=⌊f/2⌋`,
\[
r_2(n,f)\ \ge\ \max\!\left\{\,f,\ \left\lceil t\log_2\frac{n}{t}\right\rceil,\ \left\lceil 2(f+1)(1-2^{-n})-n\right\rceil\right\},
\tag{2.2}
\]
where the middle term applies for `1≤t≤n` and `⌊x⌋/⌈x⌉` are exact integer rounding.

*Proof.* **Singleton:** `A_2(m,d)≤2^{m-d+1}` with `d=f+1`, `m=n+r` gives `2^n≤2^{n+r-f}`, so `r≥f` (Guruswami Thm 1 p.1 `[P]`; W6-C `[I]`).
**Hamming:** disjoint radius-`t` Hamming balls: `2^n V_2(m,t)≤2^m`, so `r≥log_2 V_2(m,t)`. Since `V_2(m,t)≥C(m,t)=∏_{i=0}^{t-1}(m-i)/(t-i)≥(m/t)^t` for `m≥t`, and `m=n+r≥n`, `r≥t log_2(m/t)≥t log_2(n/t)`.
**Plotkin:** let `M=2^n` (even) and `d=f+1`. If `m=n+r≥2d`, then `r≥2d−n≥2d(1−2^{-n})−n` trivially. If `m<2d` then `d>m/2`; Guruswami Thm 4 p.3 `[P]` gives `M≤2d/(2d−m)`, i.e. `M(2d−m)≤2d`, so
\[
r\ge 2d-n-\frac{2d}{2^n}=2(f+1)(1-2^{-n})-n.
\]
Taking ceilings yields (2.2). ∎

### 2.2 Exact `r_2(2,f)` for every `f` and the fixed-`n` leading constant

**Theorem 2.2 (exact `n=1,2`, all `f`; `[H]`, finite check `[E]`).**
\[
r_2(1,f)=f\quad(f\ge0),\qquad
r_2(2,f)=\left\lceil\frac{3f-1}{2}\right\rceil\quad(f\ge1),\quad r_2(2,0)=0.
\tag{2.3}
\]
*Proof.* `n=1`: repetition code of length `f+1` has size `2`, distance `f+1`, so `r≤f`; Singleton gives `r≥f`.
`n=2`: set `d=f+1`. Upper: take the binary linear `[m,2]` code whose three nonzero codewords have weights the pair sums of the column-pattern counts `(x,y,z)` over `F_2^2\{0}`. For `d` even choose `x=y=z=d/2`, giving `m=3d/2`, weights `d,d,d`. For `d` odd choose `x=y=(d+1)/2`, `z=(d−1)/2`, giving `m=(3d+1)/2=⌈3d/2⌉` and weights `x+z=y+z=d`, `x+y=d+1`. Thus `r_2(2,f)≤⌈3d/2⌉−2=⌈(3f−1)/2⌉`.
Lower: if `m<2d`, the binary Plotkin bound with `M=4` gives `4(2d−m)≤2d`, hence `m≥3d/2`; if `m≥2d` then `m≥3d/2` trivially. Thus `m≥ceil(3d/2)` and `r=m−2≥ceil((3f−1)/2)`. (This is also the `n=2` instance of the Plotkin term in Theorem 2.1.) ∎
The two bounds coincide; the finite lab verifies the balanced linear construction and the Plotkin equality for `f=0..200` (`n2_exact_checks all_ok=True`) `[E]`. This is an **exact growing-`f` family** for arbitrarily large `f` and closes the exact-constant question for fixed `n=1,2`. It does not give a fixed-`f` leading constant (here `n` is fixed and `f→∞`).

**Theorem 2.3 (fixed `n`, growing `f`: exact leading constant; `[H]`).** For every fixed `n≥1`, as `f→∞`,
\[
r_2(n,f)=2(1-2^{-n})\,f+O_n(1),
\tag{2.4}
\]
with the same leading constant achieved by linear codes; more precisely, for all `n,f≥1`,
\[
\left\lceil 2(f+1)(1-2^{-n})-n\right\rceil
\ \le\ r_2(n,f)\ \le\ r_2^{\rm lin}(n,f)\ \le\
(2^n-1)\left\lceil\frac{f+1}{2^{n-1}}\right\rceil-n.
\tag{2.5}
\]
*Proof.* Lower is Theorem 2.1 Plotkin. Upper: let `q=⌈d/2^{n-1}⌉` with `d=f+1`, and form the binary linear code with generator matrix whose columns are each nonzero vector of `F_2^n` repeated exactly `q` times; length `m=q(2^n-1)`, rank `n`. Every nonzero linear functional `u` is `1` on exactly `2^{n-1}` of the `2^n-1` nonzero columns (half of all `2^n` vectors; `0` lies in the kernel), so every nonzero codeword has weight `q2^{n-1}≥d`. Hence `r_2^{lin}(n,f)≤m−n=q(2^n-1)−n≤2(1−2^{-n})(f+1)+2^n−1−n`, giving (2.4)–(2.5). ∎
For `n=3,4,5` and `d=2..20`, the lab explicitly verifies the repeated-simplex column weights and bound (`simplex_repetition_checks all_ok=True`) `[E]`; for `n=1,2` the sharper balanced constructions of Theorem 2.2 improve the ceiling by at most an additive `O(1)`. **No claim is made that the `O_n(1)` additive term is sharp for `n≥3`**; `r_2(n,f)` for fixed `n≥3` and growing `f` is now pinned to `O_n(1)` around `2(1−2^{-n})f`, not merely `Θ(f)`.

### 2.3 Exact `r_2(n,4)` and `r_2(n,6)` for finite ranges

Recall `r_2(n,4)` is the minimum redundancy for binary `d≥5` codes (`f=4` erasures), and `r_2(n,5)=1+r_2(n,4)` by (2.1).

**Finite database input `[R]`.** Brouwer's table (<https://aeb.win.tue.nl/codes/binary-1.html>, read 2027-01-02) gives upper/lower bounds on `A_2(n,6)` for `n=6..28` and `A_2(n,8)` for `n=8..28`, with the exact identity `A_2(n−1,2e−1)=A_2(n,2e)`. Thus `A_2(m,5)=A_2(m+1,6)`, `A_2(m,7)=A_2(m+1,8)`. The lab transcribes the bounds verbatim and computes `r_2` brackets by exact integer arithmetic (`results.json["coding"]["brouwer_A26"]`, `["brouwer_A28"]`) `[E]`. The database entries themselves are **not re-proved here**; they are labelled `[R]`.

**Theorem 2.4 (finite exact `r_2(n,4)` range and intervals; `[H]`/`[E]`/`[R]`).** The following table holds:

| `n` | `r_2(n,4)` | `r_2^{lin}(n,4)` | relation | basis |
|---:|---:|---:|---|---|
| 1 | 4 | 4 | equal | `f` formula / repetition `[H]` |
| 2 | 6 | 6 | equal | Thm 2.2 Plotkin+balanced `[H]`/`[E]` |
| 3 | 7 | 7 | equal | upper `[10,3,5]` `[E]`; lower `A_2(9,5)=6<8` `[R]` |
| 4 | 7 | 7 | equal | upper `[11,4,5]` `[E]`; lower `A_2(10,5)=12<16` `[R]` |
| 5 | 7 | 8 | **nonlinear strict** | upper `(12,32,5)` Nadler `[E]`; lower Hamming `m=11<32` `[H]`/`[E]` |
| 6 | 7 | 8 | **nonlinear strict** | upper `(13,64,5)` `[E]`; lower Hamming `m=12<64` |
| 7 | 7 | 8 | **nonlinear strict** | upper `(14,128,5)` `[E]`; lower Hamming `m=13<128` |
| 8 | 7 | 8 | **nonlinear strict** | upper `(15,256,5)` `[E]`; lower Hamming `m=14<256` |
| 9 | 8 | 8 | equal | upper QR `[17,9,5]` `[E]`; lower Hamming `m=16<512` |
| 10 | 8 | 9 | **nonlinear strict** | upper `A_2(18,5)≥1024` `[R]`; lower Hamming `m=17<1024` |
| 11 | 8 | 9 | **nonlinear strict** | upper `A_2(19,5)≥2048` `[R]`; lower Hamming `m=18<2048` |
| 12 | 8–9 | 9 | undetermined | `A_2(20,5)=3072–4096` `[R]`; `[21,12,5]` exists `[R]` |
| 13 | 9 | 9 | equal | upper `[22,13,5]` `[R]`; lower `A_2(21,5)≤6941<8192` `[R]` |
| 14 | 9 | 9 | equal | upper `[23,14,5]` `[R]`; lower `A_2(22,5)≤13674<16384` `[R]` |
| 15 | 9–10 | 10 | undetermined | `A_2(24,5)=20480–47538` `[R]`; `[25,15,5]` exists `[R]` |
| 16 | 9–10 | 10 | undetermined | `A_2(25,5)=40960–84260` `[R]`; `[26,16,5]` exists `[R]` |
| 17 | 9–10 | — | undetermined | `A_2(26,5)=81920–157285` `[R]`; `A_2(27,5)=139264–291269` `[R]` |

For `f=5`, the parity identity gives `r_2(n,5)=1+r_2(n,4)` and `r_2^{lin}(n,5)=1+r_2^{lin}(n,4)` for every row (so the nonlinear gaps persist at `f=5` for `n=5,6,7,8,10,11`; the undetermined intervals shift by 1).

*Proof and qualification.* For `n=5..9`, the upper witnesses are explicit in the lab: the octacode `(8,4^4,6)_{Z_4}` generator matrix from Error Correction Zoo eq. (1) `[P]` gives the nonlinear Nordstrom–Robinson `(16,256,6)` code by the Gray map (verified exhaustive; `d_min=6`, nonlinearity witness `x⊕y∉C`); puncturing/shortening yields `(15,256,5)`, `(14,128,5)`, `(13,64,5)`, `(12,32,5)` (`[E]`, each verified by exhaustive pairwise distance). The cyclic quadratic-residue `[17,9,5]` code is constructed from a GF(2^8) element of order 17; its parity extension `[18,9,6]` and shortened `[16,8,5]`, `[15,7,5]` are verified exhaustive `[E]`. The lower exclusions for `n=5..9` are the exact radius-2 Hamming bound at `r−1` (with `V_2(m,2)=1+m+C(m,2)`); for example `n=9,r=7,m=16`: `512·137>2^16`. For `n=3,4,10,11,13,14`, lower exclusions and (for `n=10,11`) upper existences come from Brouwer's table `[R]`; the linear values come from `codetables.de` exact linear-distance entries listed in §10 `[R]`. For `n=12,15,16,17` the table's lower/upper bounds do not meet; the bracket is exactly `[r_possible, r_guaranteed]` in the sense that no code exists below the lower end (by the database upper bound on `A_2`) and a code is guaranteed to exist at the upper end (by the database lower bound). **No all-parameter claim for `f=4` is made.**

**Theorem 2.5 (finite exact `r_2(n,6)` range; `[R]`/`[E]`).** Using `A_2(m,7)=A_2(m+1,8)` and Brouwer's `d=8` column `[R]`, for `n=1..12`:
\[
r_2(n,6)=6,9,10,10,10,11,11,11,11,11,11,11\quad (n=1,\dots,12),
\tag{2.6}
\]
and `r_2(13,6)∈{12,13}` (`r_possible=12`, `r_guaranteed=13`); `n=1,2` agree with Theorem 2.2 (`6` and `9`). The first five values also satisfy the Plotkin lower: e.g. `n=3,f=6`: `⌈2·7·(7/8)−3⌉=10`, `n=4`: `⌈14·15/16−4⌉=10`. The `n=6..12` values are database-record exact (`A_2` entries exact in the transcribed `d=8` column). The lab computes and verifies all brackets by exact integer arithmetic `[E]`. For `f=7`, `r_2(n,7)=1+r_2(n,6)`.

**Corollary 2.6 (finite nonlinear integer-bit separations; `[H]`/`[E]`/`[R]`).** For `f=4` (and by parity `f=5`), nonlinear binary codes strictly improve integer-bit redundancy at
\[
n\in\{5,6,7,8,10,11\}:\quad r_2(n,4)=r_2^{\rm lin}(n,4)-1
\]
(`7<8, 7<8, 7<8, 7<8, 8<9, 8<9`), extending W6-C's finite separation at `n=8` (`f=4`) and `n=8,f=5`. For `n≤8` and `n=9` the exact `r_2` values are proved independently of the Brouwer `f=4` entries (Hamming+explicit codes); for `n=10,11` the upper existence uses `A_2(18,5)≥1024`, `A_2(19,5)≥2048` `[R]` and the linear exclusions use `codetables.de` `[R]` (`[18,10]` max `d=4`, `[19,11]` max `d=4`, `[20,11,5]` exists). At `n=12,15,16` the linear value is known (`9,10,10`) but the nonlinear value is bracketed; no separation is claimed there. These are finite integer-bit statements; no asymptotic nonlinear advantage is claimed (both linear and nonlinear have fixed-`f` leading coefficient `⌊f/2⌋` per W6-C Theorem 2.6 `[I]`).

### 2.4 Growing `f`: improved middle-regime bounds

**Theorem 2.7 (improved GV upper and combined regime bounds; `[H]`).**
1. **Tightened Gilbert–Varshamov upper.** For `2≤f=o(n)` and all sufficiently large `n` (with the threshold depending only on the ratio `f/n→0`),
   \[
   r_2(n,f)\ \le\ f\log_2\frac{en}{f}+2f.
   \tag{2.7}
   \]
   Hence W6-C's displayed `2f log_2(en/f)+O(f)` upper is improved by a factor 2 to
   \[
   r_2(n,f)\le f\log_2\frac{en}{f}+O(f)
   \quad\text{and}\quad
   r_2(n,f)=(1+o(1))\,f\log_2\frac{n}{f}\ \text{in the upper direction},
   \]
   while the Hamming lower gives `(1/2+o(1)) f log_2(n/f)`; thus in the regime `2≤f=o(n)` the normalized constant `r_2(n,f)/(f log_2(n/f))` lies in `[1/2+o(1),\,1+o(1)]` (previously `[1/2+o(1),\,2+o(1)]`).
2. **Combined lower.** For all `n,f≥1`, the maximum of the Singleton, Hamming and Plotkin terms in (2.2) holds. In particular, for `f=αn` with `0<α≤1/2`, Hamming gives `r_2≥(αn/2)log_2(2/α)+O(n)`; for `α>1/2`, Plotkin gives `r_2≥(2α−1)n−O(1)` (while `f≥αn` and `f=Ω(n)` force `r_2=Θ(n)` with the displayed constants). Exact leading constants for `f=Θ(n)` or `f=n^α` remain open.

*Proof of (2.7).* Let `Δ=f/n`; choose `r_0=⌈f log_2(en/f)+2f⌉`, `m=n+r_0`. Since `f=o(n)`, for large `n`: (i) `f≤m/2`; (ii) `r_0/n=O((f/n)\log(n/f)+f/n)=O(\Delta\log(1/\Delta)+\Delta)→0`, so `log_2(em/f)=log_2(en/f)+\log_2(1+r_0/n)=log_2(en/f)+O(\Delta\log(1/\Delta)+\Delta)`; multiplying by `f` adds `O(f\Delta\log(1/\Delta)+f\Delta)=o(f)`. The Gilbert–Varshamov bound (Guruswami p.1 `[P]`: existence of linear codes of size `≥2^m/Vol_2(m,f)`) and the entropy estimate `V_2(m,f)≤2^{mH_2(f/m)}`, `H_2(x)≤x\log_2(e/x)` give
\[
\log_2 V_2(m,f)\le f\log_2\frac{em}{f}
 =f\log_2\frac{en}{f}+o(f)
 \le r_0-f
\]
for large `n` (since `r_0-f=f\log_2(en/f)+f`), so `r_0≥\log_2 V_2(m,f)` and a linear code of length `m` with `≥2^n` codewords and distance `≥f+1` exists. ∎
The rational inequality `V_2(m,f)(4f)^f≤(11m)^f` (using `e<11/4`) is checked exactly on declared small samples in the lab (`gv_rational_checks all_ok=True`) `[E]`, not as proof of the asymptotic statement. The proof threshold is existential (`n` sufficiently large for a given `f/n→0`); no uniform all-`n` claim is made.

---

## 3. Repeated-fault hardening: threshold vs carrier-proofing vs arity awareness

### 3.1 Rule classes and definitions

Let `B` be a block `K_m`, optionally with an inert connector interface: a non-block vertex `c` adjacent to exactly one block vertex and otherwise inert (`I`) in the pristine state. Bits persist and inert persists under all rules below (verified exhaustively on each rule's truth table where finite arity is instantiated `[E]`).

- **Count-blind (CB) rule.** A symmetric deterministic rule is count-blind if, on a blank self, its output depends only on `(k_0,k_1)`, the counts of `0`- and `1`-valued neighbours, and not on the number or types of non-bit neighbours (`⊥` vs `I`), on total arity, or on neighbour positions.
- **Threshold rule `T_t` (`t≥1`).** A CB rule: bit/inert persist; blank self with `b=k_0+k_1`: if `b≥t` output majority of bit-valued neighbours (`1` if `k_1>k_0`, else `0`, tie→`0`); if `b<t` output `I`. W6-C's hardened rule `h` is `T_2` (`[I]`).
- **General symmetric rule.** Any deterministic rule symmetric in neighbour slots, with self slot distinguished, arity `≤Δ+1`; it may use blank vs inert counts and degree/arity.
- **P1.** One-step pristine return for all `|D|≤f` as in §1. P1 is the theorem-level repeated/adaptive property.

### 3.2 Threshold classification

**Theorem 3.1 (threshold rules; `[H]`, exhaustive finite checks `[E]`).**
1. On an isolated complete block `K_m` (all cells hold uniform `x∈{0,1}`), `T_t` satisfies P1 for all per-epoch deletion sets `|D|≤f` **iff** `m≥f+t`.
2. On a carrier with a connector `c` adjacent to exactly one block vertex and any inert non-block neighbours (no other bit-valued neighbours), `T_t` on `K_m` satisfies P1 (including `c` returning to `I`) **iff** `t≥2` and `m≥f+t`. Consequently the unique smallest threshold-rule block at `t=2` is `K_{f+2}`; `T_1` on `K_{f+1}` hardens the isolated block but is **not carrier-proof**.
3. On homogeneous inputs (`x` only), any count-blind rule satisfying P1 on `K_{f+2}` with the connector interface must output `x` when `k_x∈{2,…,f+1}` and non-bit when `k_x∈{0,1}`; mixed-bit behaviour is not constrained by the uniform-block task.

*Proof.* (1) Sufficiency: a deleted block vertex has at least `m−f` surviving block neighbours all `x`; if `m≥f+t`, `m−f≥t`, so `T_t` outputs `x`; non-deleted bits persist. Necessity: if `m≤f+t−1`, first if `m≤t` delete one vertex (remaining `<t` bit neighbours → `I`); otherwise delete `v` and `m−t` of its block neighbours (total `m−t+1≤f`); `v` retains `t−1<t` bit neighbours and outputs `I≠x`. (2) At `t=1`, deleting only `c` from the pristine state gives `c` one bit-valued neighbour `x`, so `T_1` outputs `x`, making `c` a permanent bit (bits persist), violating pristine return `c=I`. At `t≥2`, a deleted connector sees at most one bit-valued neighbour, so outputs `I`; block healing is (1). (3) For a deleted `v` in `K_{f+2}` with `D` of size `≤f`, the number of surviving block bits ranges over `2,…,f+1` (delete `v` plus up to `f−1=m−3` neighbours; `m=f+2`), forcing output `x`; deleting `c` alone sees one bit and forces non-bit; deleting `c` and its port (when `f≥2`) gives `k_x=0` and forces non-bit. ∎
The lab verifies (1) on 45 `(f,t,m)` cases (`threshold_isolated all ok`) and (2) on 9 carrier cases (`threshold_carrier all ok`), and records the explicit `T_1` leak witness `[0,1,2]` edges: pristine `[1,1,I]`, delete connector `2` → output `[1,1,1]` `[E]`.

### 3.3 Necessity of `f+2` in the count-blind class

**Theorem 3.2 (count-blind carrier-proofing necessity; `[H]`, finite conflict checks `[E]`).** Let a carrier contain a complete block `B=K_m`, `m≥2`, a connector `c` adjacent to exactly one block vertex `p`, and every other neighbour of `c` non-bit (`I`/`⊥`). Under any **count-blind** deterministic rule with bit/inert persistence, if P1 holds for the pristine state (blocks uniform `x`, connectors `I`) under all deletion sets `|D|≤f`, then `m≥f+2`.

*Proof.* Suppose `2≤m≤f+1`. In pristine state with block value `x`, delete `D_1={p}∪S` where `S` is any `m−2` of `p`'s block neighbours (leaving exactly one block cell holding `x`); `|D_1|=m−1≤f`. At `p`, the previous-layer neighbour multiset has exactly one bit-valued neighbour (`x`) and `m−2` blanks plus (if `p` is a port) the connector `I`, so the count-blind input is `(k_x=1,k_{1−x}=0)`. P1 forces output `x`. Now delete `D_2={c}` alone (`|D_2|=1≤f`). At `c`, the only bit-valued neighbour is `p=x` (other neighbours pristine `I`), so the count-blind input is again `(k_x=1,k_{1−x}=0)`. Determinism forces the same output `x`, making `c` a bit and violating P1 (`c` must be `I`). Contradiction. `m=1` is impossible because deleting the sole cell (`≤f`) gives `k_0=k_1=0` for both `x=0` and `x=1`, which cannot yield both `x` values. ∎
The lab records the 20 finite `(f,m,x)` identical-count pairs (`f=1..4`, `m=2..f+1`, `x∈{0,1}`) with contradictory required outputs (`count_blind_necessity`, all conflict) `[E]`. Theorem 3.2 explains W6-C's Corollary 3.4 (`f+2` cells, one extra vs Singleton) **within the CB/threshold rule class**, and Theorem 3.1(3) identifies `T_2` as the minimal CB homogeneous-input rule.

### 3.4 Arity/blank-aware rules break `f+2`: Singleton-optimal `f+1` blocks

The extra cell is **not** a necessity of bounded uniform local rules in general. The blank-inert distinction and the arity (self+neighbours) can distinguish a block cell from a connector, because a deleted block cell in `K_{f+1}` sees `f−1` blank block neighbours in addition to its surviving bit(s), while a leaf/degree-limited connector does not.

**Rule C (one fixed arity/blank-aware rule; `[H]`/`[E]`).** On `Σ={⊥,I,0,1}`:
- self `0`/`1` → self; self `I` → `I`;
- self `⊥`: let `b=k_0+k_1`, `n=#` non-bit neighbours (`⊥` or `I`). If `b≥2` or (`b=1` and `n≥2`), output majority of bit-valued neighbours (`1` if `k_1>k_0`, else `0`); otherwise output `I`.

Rule C is symmetric in neighbour slots, bits-persist and inert-persists; its truth table is verified for arities 3,4,5,6 (`rule_C_arity*`, hashes in `results.json`, all symmetric/persistent) `[E]`.

**Theorem 3.3 (Singleton-optimal repeated-fault hardening; `[H]`, local closure `[E]`).** Fix `f≥2`, `Δ=f+1`. Let the carrier consist of `n` pairwise disjoint blocks `K_{f+1}`; every block vertex has **at most one** external neighbour, and for `f=2` every block vertex has exactly one external neighbour (the `f≥3` case allows unported block vertices with none); every external connector is a non-block vertex of degree `≤2` adjacent to at most one block vertex; distinct blocks have graph distance `≥3` (a length-2 connector path between ports gives distance 3). Start pristine (block `i` uniform `x_i`, all non-block cells `I`). Then for every `T` and every adaptive sequence `|D_t|≤f`, rule C returns the state to pristine after every update; at the attacked layer each block retains at least `(f+1)−f=1` surviving bit cell all equal to `x_i`, so a supplied decoder reading surviving block cells recovers `x` even before healing.

*Proof.* Induct on `t`. Assume layer `t` pristine and delete `D`, `|D|≤f`. Non-deleted block cells persist. For a deleted block vertex `v`, let `s` be the number of deleted internal block neighbours: `0≤s≤f−1` (v itself is deleted, leaving `≤f−1` other deletions). Then `v` has `f−s≥1` surviving internal bit neighbours all `x_i`. If `s≤f−2`, then `f−s≥2`, so `b≥2` and rule C outputs `x_i`. If `s=f−1`, then `v` has exactly one surviving internal bit, `s=f−1` blank internal neighbours, and `e∈{0,1}` external non-bit neighbours (present and `I`, or deleted and `⊥`; `e=0` if `v` has no external neighbour). Hence `n≥(f−1)+e`, which is `≥2` for `f≥3` (where `n≥f−1≥2` even when `e=0`) and for `f=2` because the exact-one hypothesis gives `e=1` and `n≥2`. Thus `b=1` and `n≥2`, so rule C outputs `x_i`. A deleted non-block connector `c` has degree `≤2`, at most one block neighbour, and its other neighbour (if any) is another non-block cell, which cannot hold a bit by induction; hence `c` sees `b≤1` and `n≤1`, so it outputs `I`. Non-deleted non-block cells remain `I`. Thus layer `t+1` is pristine. ∎
**Corollary 3.3a (the improved blow-up `B'_f` satisfies the amended hypothesis; `[H]`/`[E]`).** For every `f≥2`, the construction `B'_f(G_n)` of §3.5 has every block vertex with at most one external neighbour and, for `f=2`, exactly one (pendants on unported vertices); every connector has degree `2` and at most one block neighbour, and distinct blocks have distance `≥3`. Hence Theorem 3.3 applies to `B'_f(G_n)` for all `f≥2`. For `f≥3` and a deleted unported block vertex (`e=0`), `s=f−1` and `n=f−1≥2`, `b=1`, so the `(b=1 and n≥2)` clause of Rule C still outputs `x_i`; no pendant is needed for `f≥3`.
Rule C's local two-block interface (two `K_{f+1}` blocks joined by a length-2 connector path, pendants on remaining block vertices) was checked exhaustively over all deletion sets `|D|≤f` and all two-block bit patterns: f=2: `316` trials, f=3: `2,788` trials, f=4: `24,784` trials, zero failures (`rule_C_local_closure`) `[E]`. Moreover the carrier satisfies the Singleton lower bound for one stored bit: `r_2(1,f)=f` requires `m≥f+1` cells per uniform block (delete all cells if `m≤f`); rule C attains `m=f+1` with `Δ=f+1` and no extra cell.

**Corollary 3.4 (classification consequence; `[H]`/`[E]`).**
1. In the count-blind/threshold class, carrier-proof P1 forces `m≥f+2` and `T_2` on `K_{f+2}` is minimal (§3.2–3.3).
2. In the general symmetric rule class, `m=f+1` (Singleton-optimal) is achievable for all `f≥2` with `Δ=f+1` using rule C; the W6-C extra cell is a property of count-blind rules, not a universal local-hardening law.
3. In particular fixed `Δ=5` supports all repeated adaptive `f=4` with `K5` blocks under rule C (block internal degree `f=4` plus one external connector `=5=Δ`), improving W6-C's fixed `Δ=5, K5, f≤3` construction; similarly fixed `Δ=4` supports `f=3` with `K4` blocks.

**f=1 boundary (`[H]`/`[E]`).** For isolated `K2` blocks with pendant leaf connectors (every block vertex has one leaf), rule L (`blank self`: if `b≥1` and `n≥1` output majority, else `I`) satisfies P1 for `f=1`; the lab checks all 10 deletion cases `[E]`. However a **connected** `K2` carrier with degree-2 connectors cannot be carrier-proof for `f=1` under any symmetric 4-symbol rule: in the pristine state deleting a port block vertex `v` gives local multiset `{other block bit x, inert connector I}`, while deleting the connector `c` gives `{port bit x, inert neighbour I}` — identical symmetric multiset, but P1 requires output `x` at `v` and non-bit at `c`. The lab records this identical-multiset obstruction (`f1_boundary`) `[E]`. Connected multi-block hardening at `f=1` therefore needs either a larger block (`f+2=3`, W6-C `T_2 K3`), `Δ≥3`, or tagged alphabet/ports; we do not claim an all-interface impossibility.

**Scope of necessity claims.** Theorem 3.2 is a necessity theorem only for count-blind rules on the declared single-adjacent connector interface. We do **not** classify arbitrary symmetric rules on arbitrary ported carriers, cross-block/time-expanded codes that may tolerate `f>Δ`, or multi-round healing; those remain open (§8).

### 3.5 Improved repeated-fault non-forcing blow-up (f=3: `K4`, `Δ=4`)

**Construction 3.5 (improved block blow-up `B'_f(G_n)`; `[H]`/`[E]`).** Let `G_n` be a connected base graph with `n` vertices and max degree `≤f+1`, `f≥2`. Replace each base vertex by `K_{f+1}`; assign a distinct block vertex (port) to each incident base edge; replace each base edge by a length-2 path through two new inert connectors. Then
- block internal degree `f`; each port has one external edge, so block max degree `f+1=Δ` (non-ports have degree `f`);
- every connector has degree `2` and at most one block neighbour;
- distinct blocks have graph distance `≥3`;
- for `f=2`, attach a pendant inert leaf to every unported block vertex (so every block vertex has one external non-bit neighbour), keeping degree `≤3=Δ`; for `f≥3` unported vertices have no external neighbour (at most one external neighbour holds for all `f≥2`, and Theorem 3.3 applies by Corollary 3.3a);
- `N=(f+1)n+2|E(G_n)|` (plus `f=2` pendants), and since `|E(G_n)|≤(f+1)n/2`, `N≤2(f+1)n`, so `n=Θ(N)`.

**Theorem 3.6 (improved repeated-fault non-forcing; `[H]`, finite `[E]`; asymptotics inherited/analytic).** Fix `f=3`; use the single rule C, single block template `K4`, fault budget `3`, `Δ=4`, repeated task P1 (equivalently decoding after every adaptive campaign; supplied decoder from surviving block cells; supplied writes for `A-cap`), and base families with max degree `≤4`. Then every `B'_3(G_n)` satisfies the repeated task with `n=Θ(N)` and capacity `2^n` records. The base families path/cycle/torus4x4/heap binary tree/4-regular expander have respectively `D=Θ(N), Θ(√N), Θ(log N), Θ(log N)` (blow-up), bounded vs unbounded supplied-metric doubling (`0`-dim path/cycle, `2`-dim torus; unbounded for complete binary tree via the W6-C tree-ball argument `[I]`, and conditional for expanders), and separators `Θ(1)` (path/cycle/tree bases), `Θ(√N)` (torus base), conditional `Θ(N)` (expander base), inherited from the fixed-size quasi-isometry of W6-C Thm 4.2 `[I]` and interior/connector size `O(1)`. Thus the same task/rule/capacity/budget is realized with no topology, dimension, diameter exponent or separator class forced; the forced content is the supplied block template `K_{f+1}` and supplied local connector interface. **Finite `n=16` lab table is exact and corroborative only; asymptotic claims remain analytic/inherited, not inferred from `n=16`.**

Finite corroboration (`[E]`, `n=16` blocks, rule C; `V`, blow-up diameter, min block distance; all 12-epoch random campaigns pass):
| carrier (f=3, Δ=4, K4) | base deg max | blow-up `N` | blow-up diam | min block dist | campaign |
|---|---:|---:|---:|---:|---|
| path16 | 2 | 94 | 61 | 3 | pass |
| cycle16 | 2 | 96 | 33 | 3 | pass |
| torus4x4 | 4 | 128 | 16 | 3 | pass |
| heap_tree16 | 3 | 94 | 29 | 3 | pass |
| random4_16 (seed 20270107) | 4 | 128 | 16 | 3 | pass |

The lab additionally verifies f=4 (`Δ=5`, `K5`, same five bases; `N=110,112,144,110,144`; all campaigns pass) and f=2 (`Δ=3`, `K3` plus pendants; path/cycle/heap_tree/prism; all pass), plus f=3/f=4 k-core structure: the `f`-core of the torus blow-up is exactly the disjoint union of `K_{f+1}` blocks (`64` cells in 16 components for f=3; `80` in 16 components for f=4). For f=2 the 2-core is one component of `80` vertices versus `48` block cells on cycle16, showing connector cross-block cores exist at `f=2` (why the block-separated corollary below is stated for `f≥3`). Full data in `results.json["repeated_faults"]`.

---

## 4. Coding under bounded uniform local rules (1-SLR)

### 4.1 Local-support necessary condition

**Definition 4.1 (1-SLR code).** Let `G=(V,E)` be a carrier, storage vertices `V_s⊆V`, and `C⊆{0,1}^{V_s}` a binary code of size `2^n` (`d_min≥f+1`). Call `C` **one-step locally recoverable (1-SLR)** under a deterministic radius-1 rule if for every codeword `c∈C` and every `D⊆V` with `|D|≤f`, starting from pristine `c` on `V_s` (inert outside) and blanks on `D`, one rule update restores every `v∈V_s` to `c_v`; a supplied decoder recovers the record from surviving storage bits at the attacked layer.

**Theorem 4.2 (local-support min-degree theorem; `[H]`).** Let `C` be 1-SLR on `G` under any deterministic radius-1 rule (symmetry not used). For every two codewords `c,c'∈C` and every `v∈V_s` with `c_v≠c'_v`, the difference support `supp(c⊕c')` contains at least `f` neighbours of `v`:
\[
\bigl|N(v)\cap\operatorname{supp}(c\oplus c')\bigr|\ \ge\ f.
\tag{4.1}
\]
Equivalently, every nonzero difference word `w=c⊕c'` has `supp(w)` inducing minimum degree `≥f` in `G` (within `V_s`; for a linear code, every nonzero codeword).

*Proof.* Suppose `|N(v)∩supp(w)|=s≤f−1`. Choose `D={v}∪(N(v)∩supp(w))`, `|D|≤f`. Under `c` and `c'`, at `v` the previous-layer local input is identical: self blank; neighbours in `D` blank; neighbours outside `D` have `c_u=c'_u`. A deterministic radius-1 rule must produce the same output at `v` in both cases, so P1/restoration cannot output `c_v` and `c'_v` respectively. Contradiction. ∎

**Corollaries (`[H]`).** (i) On a forest (path/tree/star), no induced subgraph has minimum degree `≥2`; hence for `f≥2` no 1-SLR code of size `≥2` exists. (ii) On a graph of girth `g`, for `f=2` every nonzero difference support contains a cycle, hence `d_min≥g`. (iii) Every nonzero difference support contains an `f`-core (nonempty induced minimum-degree-`≥f` subgraph). (iv) The condition is **necessary, not sufficient** for symmetric rules: the `[6,2,4]` code on `K6` has all nonzero supports of size 4 (induced degree 3≥2), yet fails symmetric one-step recovery at `f=2` (`clique_conflict_pair` witness; lab `code_6_2_4_conflict` non-null) `[E]`.

### 4.2 Exact symmetric-clique characterization

**Theorem 4.3 (symmetric clique codes; `[H]`, brute-force check `[E]`).** Let `C⊆{0,1}^s` be a 1-SLR code on an isolated clique `K_s` under a symmetric deterministic radius-1 rule (self slot distinguished, bits/inert persistent; arbitrary behaviour on blank self by neighbour multiset).
1. **f≥2.** For every two distinct `x,y∈C`,
   \[
   |\operatorname{wt}(x)-\operatorname{wt}(y)|\ \ge\ f+1.
   \tag{4.2}
   \]
   Consequently
   \[
   |C|\le 1+\left\lfloor\frac{s}{f+1}\right\rfloor,\qquad
   \frac{\log_2|C|}{s}\le \frac{1}{f+1},
   \tag{4.3}
   \]
   with equality in size at `s=f+1` by the repetition code `{0^{f+1},1^{f+1}}`. Repetition on `K_{f+1}` is therefore rate-optimal among isolated symmetric clique codes for every `f≥2` (`1` bit per `f+1` cells).
2. **f=1.** `x,y∈C` is pairwise conflict-free iff their weights are not consecutive (`wt(x)−wt(y)≠±1`); equal weights are allowed. All even-weight words on `K_s` (`|C|=2^{s-1}`) are one-step recoverable by the symmetric parity rule (blank `v` outputs parity of the neighbour 1-count, since the total weight is even), giving rate `(s−1)/s→1`; with `s≤Δ+1` bounded this gives at most `Δ/(Δ+1)` per block, and with unbounded `Δ` it achieves the global optimal `r_2(n,1)=1` redundancy (`s=n+1` cells for `n` bits).

*Proof.* For `f≥2`, take `x≠y` and a vertex `v` with `x_v≠y_v`. Suppose `x_v=1,y_v=0` (the other case swaps `x,y`). Let `a=wt(x)−1`, `b=wt(y)` be the numbers of 1s among `N(v)` for `x`,`y`. Delete `v` plus `r≤f−1` neighbours; the possible surviving 1-counts form the integer intervals `I(a,r)=[max(0,a−r),\,min(a,s−1−r)]` (and `I(b,r)` for `y`). A symmetric rule sees only `(r, surviving ones)` (plus `0/1` counts) when self is blank; if the intervals intersect for some `r≤f−1`, two different required outputs (`1` vs `0`) occur on identical inputs, impossible. For `r=f−1`, `I(a,r)∩I(b,r)=∅` requires `|a−b|≥f` (if `|a−b|≤r`, the intervals overlap regardless of boundary truncation — check the endpoints `max(0,b−r)≤a` and `≤s−1−r`). Thus `|wt(x)−1−wt(y)|≥f`, i.e.
\[
\operatorname{wt}(y)\ge \operatorname{wt}(x)+f-1\quad\text{or}\quad \operatorname{wt}(x)\ge \operatorname{wt}(y)+f+1.
\]
Similarly, if some coordinate has `y_v=1,x_v=0`, swapping gives `wt(x)≥wt(y)+f−1` or `wt(y)≥wt(x)+f+1`. Combining: if both orientations occur, consistency forces one weight to exceed the other by at least `f+1`; if only one orientation occurs (nested supports), the larger weight exceeds the smaller by at least `f+1`. If no coordinate differs, `x=y` (excluded). Hence (4.2). Distinct weights separated by `≥f+1` lie in `[0,s]`, giving (4.3). For `f=1` only `r=0` is allowed; `a≠b` is required, i.e. `wt(x)−x_v≠wt(y)−y_v`; this for both orientations is equivalent to `wt(x)−wt(y)∉{±1}`. Even-weight code: for deleted `v`, `x_v = Σ_{u≠v} x_u mod2` (total weight even), a symmetric function of the neighbour 1-count; min distance of the even-weight code is 2=f+1. ∎
The lab brute-forces (4.2) and the equivalence for all pairs on `{0,1}^s`, `s=3..7`, `f=2..4` (`12` cases, up to `8,128` pairs each, zero mismatches), checks `(t+1)≤2^t` rate arithmetic, verifies the f=1 parity rule on `K_2..K_8`, and verifies repetition `K_{f+1}` for f=2..5 `[E]`.

### 4.3 Block-separated carriers and the gap to global coding optimality

**Corollary 4.4 (block-separated 1-SLR bound; `[H]`, `[E]`).** Suppose every `f`-core of the carrier is contained in a single storage block, and each block is a clique `K_{s_i}` of size `s_i` with `f+1≤s_i≤Δ+1` (`f≥2`). Then for any 1-SLR linear code, every nonzero codeword restricts in each block either to `0` or to a word of weight `≥f+1` (local-support, Theorem 4.2); hence the projection on each block is a code with `d_min≥f+1`, and the code dimension is at most `Σ_i (s_i−f)` (Singleton per block). In particular for bounded `Δ` the storage rate is at most `(Δ+1−f)/(Δ+1)<1`; for `K_{f+1}` blocks this gives the sharper `≤1/(f+1)` (`k_i≤1`), and for isolated symmetric cliques Theorem 4.3 independently gives the same `≤1/(f+1)` rate. Our `K_{f+1}` blow-ups with `f≥3` have connectors of degree 2<f, so their `f`-cores are exactly the blocks (`[E]` for f=3,4 torus blow-ups), and the rate `1/(f+1)` is attained by uniform block bits under rule C. Compare the global optimum: for fixed `f≥2`, `r_2(n,f)=O(f log_2 n)` (W6-C Thm 2.6 `[I]`/`[H]`), so global rate `n/(n+r_2)→1` as `n→∞`. Any bounded-degree symmetric-clique or block-separated 1-SLR code therefore has a **strict constant-factor storage overhead** relative to global coding optimality, and cannot achieve it in this class. The f=2 case is excluded from the block-separated statement: the 2-core crosses connectors (`[E]` cycle16 blow-up: 2-core one component of 80 vs 48 block cells), leaving open whether f=2 port/cross-block codes beat `1/(f+1)`.

**Scope.** These are statements about **one-step** local recovery with radius-1 rules on declared carriers; they are not claims about multi-round healing, W6-C's anchor-cone decoder, or arbitrary graph codes. The gap to `r_2(n,f)` shows one precise reason why a bounded uniform rule cannot automatically inherit the global coding bound: either the rule/interface must implement global parity/coupling (not blockwise), or the carrier must have large `f`-cores (requiring `Δ` or block size growing with the code length), or multiple epochs must propagate information. Which of these is achievable under `A-cap`/task constraints is open (§8).

---

## 5. Ledger: what is proved, finite, conditional, or open

| Claim | Status | Evidence |
|---|---|---|
| Erasure recovery iff `d_min≥f+1`; parity identity; `r_2(n,f)=1+r_2(n,f−1)` odd `f` | theorem | `[H]`/`[I]` W6-C §2; Brouwer `[R]` |
| `r_2(1,f)=f`, `r_2(2,f)=⌈(3f−1)/2⌉` for all `f` | exact growing-`f` theorem | `[H]` Thm 2.2; `[E]` f=0..200 |
| Plotkin lower `r_2(n,f)≥2(f+1)(1−2^{-n})−n`; fixed-`n` leading `2(1−2^{-n})f+O_n(1)` | theorem | `[H]` Thm 2.1, 2.3; `[P]` Guruswami Thm 4 p.3 |
| `r_2(n,4)` exact rows n=1..11,13,14; intervals n=12,15,16,17 | finite exact/interval | `[H]`/`[E]`/`[R]` Thm 2.4 |
| `r_2(n,6)` exact rows n=1..12, interval n=13 | finite database exact | `[R]`/`[E]` Thm 2.5 |
| Nonlinear integer-bit advantage f=4 at n=5,6,7,8,10,11 (and f=5) | finite exact (n≤9 independent of f=4 DB; n=10,11 DB upper existence) | `[H]`/`[E]`/`[R]` Cor 2.6 |
| Growing `f=o(n)` normalized constant in `[1/2+o(1),1+o(1)]` (GV coefficient improved from 2 to 1) | theorem | `[H]` Thm 2.7; `[P]` GV/Hamming p.1 |
| Exact `r_2(n,4)` all `n`; exact growing-`f` constant for `f=o(n)`; `f=Θ(n)` exact constant | **open** | intervals/brackets only |
| Threshold `T_t` isolated block hardens iff `m≥f+t`; carrier-proof iff `t≥2`; `T_2` on `K_{f+2}` minimal in CB class | theorem | `[H]` Thm 3.1; `[E]` 45+9 cases |
| Count-blind rules force `m≥f+2` on single-adjacent connector interface | necessity theorem (CB class only) | `[H]` Thm 3.2; `[E]` 20 conflicts |
| General symmetric rules achieve Singleton-optimal `K_{f+1}`, `Δ=f+1` for all `f≥2` with rule C | construction theorem | `[H]` Thm 3.3; `[E]` 27,888 local trials + campaigns |
| Fixed `Δ=5` supports repeated `f=4`; fixed `Δ=4` supports repeated `f=3` with `K_{f+1}` | corollary of Thm 3.3 | `[H]`/`[E]` Cor 3.4 |
| f=1 isolated `K2`+pendants works; connected `K2` degree-2 connector impossible for any symmetric rule | theorem/boundary | `[H]` §3.4; `[E]` |
| Improved non-forcing blow-up: f=3 uses `K4`, `Δ=4`, `N=(f+1)n+2|E|`; same base carriers | theorem + finite corroboration | `[H]` Thm 3.6; `[E]` n=16 table; asymptotics inherited/analytic |
| Symmetric clique 1-SLR: f≥2 weight gap `f+1`, rate ≤`1/(f+1)`; f=1 parity rate →1 | theorem | `[H]` Thm 4.3; `[E]` brute pairs/parity checks |
| Local-support min-degree necessary condition; fails sufficiency via `[6,2,4]` | theorem + witness | `[H]` Thm 4.2; `[E]` |
| Block-separated bounded-`Δ` 1-SLR rate `<1`; cannot match global `r_2` optimal rate | corollary (class-restricted) | `[H]` Cor 4.4; `[E]` core checks |
| Any bounded uniform rule can achieve coding-optimal global redundancy | **open** (f=1 clique yes; f≥2 isolated symmetric cliques no; general carriers/multi-round open) | §4.3 |
| Universal 1D repeated-fault impossibility | **not claimed**; Gács asynchronous 1D self-organizing CA boundary | `[A]` Gács abstract; `[I]` W6-C |
| General non-CB necessity across arbitrary ported carriers / cross-block time coding tolerating `f>Δ` | **open** | — |

---

## 6. Lab evidence and independent checks (`[E]`)

Directory `experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/`:
- `w7g_coding_hardening.py` — producer, deterministic, stdlib only; writes `results.json`; reports **207 producer checks, all passed**.
- `independent_check.py` — does not import the producer; re-derives Brouwer brackets, NR/QR codes and hashes, `n=2` construction, clique-gap brute check, rule C hashes, f=3 local closure, cycle8 blow-up campaign, structural checks; reports `{"ok": true, "checks": 507, "failures": []}`.
- `tests/test_w7g_coding_hardening.py` — **12 unittest checks pass**.
- `README.md`, `results.json` (`70,597` bytes; SHA-256 `0d811b28c1ea41e48b610eacbfc2b525d6fe4d7c95bef79aa183b1f0a6f6fee2`).

Selected exact outputs:
- **Rules.** Rule C truth-table SHA-256 (arity 3,4,5,6): `9e5dde7b…`, `7bfceaed…`, `e1e66f3b…`, `6cb40a8b…`; all symmetric, bits-persist, inert-persists. Rule T_2 arity 3 equals rule C arity 3 on the 2-neighbour domain (hash identical); they differ at arity ≥4 (rule C requires `n≥2` when `b=1`). Rule L arity3 hash `0aa5b1ab…`; parity f=1 arity5 hash `7d17bc0f…`.
- **NR/QR.** Octacode Gray image `(16,256,6)` exhaustive `d_min=6`, nonlinear witness stored; derived `(15,256,5)`, `(14,128,5)`, `(13,64,5)`, `(12,32,5)`, `(13,32,6)` all verified. QR cyclic `[17,9,5]` and extended `[18,9,6]` verified; shortened `[16,8,5]`, `[15,7,5]` verified. Exact code hashes are in `results.json` and match the independent checker.
- **Coding arithmetic.** `r2_f4` 17 rows; `r2_f6` 13 rows; `n=2` exact checks f=0..200 all pass; simplex repetition n=3..5,d=2..20 all pass; clique brute cases 12, zero mismatches; f=1 parity K_2..K_8 pass; repetition K_{f+1} f=2..5 pass; `[6,2,4]` conflict witness non-null.
- **Repeated faults.** Threshold isolated 45/45 expected; threshold carrier 9/9 expected; T_1 leak witness; 20 count-blind conflicts; rule C local closure trials `316, 2788, 24784` zero failures; 16 blow-up campaigns pass (f=2 four bases, f=3/f=4 five bases each); structural f-core checks as in §3.5.

**What the lab does not show.** Database `[R]` entries are not re-proved; finite blow-up campaigns are random 12-epoch samples, not exhaustive all-epoch proofs (the theorem P1 proof is the load-bearing argument); asymptotic metric/non-forcing claims are inherited/analytic from W6-C, not inferred from `n=16`; no general non-CB rule classification; no all-parameter `r_2(n,4)`; no coding-optimal achievability for `f≥2` on general carriers; no 1D impossibility.

---

## 7. Failed, obstructed, corrected directions (preserved record)

1. **All-`n` formula for `r_2(n,4)` not obtained; database brackets left open.** We attempted to pin `r_2(n,4)` for all `n≤17` and found the Brouwer entries do not meet at `n=12,15,16,17` (`A_2(20,5)` upper exactly `4096` at `n=12`; `A_2(24,5)`, `A_2(25,5)`, `A_2(26,5)` open ranges at 15–17). No all-parameter claim is made. The exact values for `n=5..9` are proved without the `f=4` database column; `n=3,4,10,11,13,14` are database-backed.
2. **`f+2` not necessary for general symmetric rules; earlier W6-C reading corrected.** W6-C Corollary 3.4 described one extra cell as "the cost of threshold-2 carrier-proofing" and fixed `Δ=5` as supporting `f≤3` with `K5`. That is correct for count-blind/threshold rules (we prove necessity in that class), but **not** a general local-rule necessity: rule C reaches `K_{f+1}` with `Δ=f+1` for all `f≥2` (fixed `Δ=5` supports `f=4`; `Δ=4` supports `f=3`) via the blank-vs-inert/arity distinction. Conversely the f=1 degree-2 connected boundary shows arity/blank distinction cannot always save the minimal block; the boundary is recorded, not hidden.
3. **Count-blind necessity proof did not extend to all ported interfaces.** A general rule can exploit degree/blank differences; our necessity theorem is scoped to count-blind rules with a single-adjacent connector. Cross-block/time codes might tolerate `f>Δ` with growing redundancy; unclassified.
4. **`[6,2,4]` is a counterexample to sufficiency of local-support.** The local-support min-degree condition (Theorem 4.2) is necessary for arbitrary deterministic rules but is not sufficient for symmetric rules; the symmetric clique weight-gap theorem (Theorem 4.3) is stronger and separates repeat/parity codes from weight-equal codes. This preserves the failure of the tempting "local-support ⇒ achievable" inference.
5. **GV coefficient correction/improvement.** W6-C's `2f log_2(en/f)+O(f)` upper is valid but loose; a direct entropy substitution (Thm 2.7) gives `f log_2(en/f)+2f` for large `n`, halving the normalized upper constant from 2 to 1. We did not claim exact growing-`f` constant; the Hamming/Plotkin lower and GV upper still leave `[1/2,1]`.
6. **f=1 parity does not extend to f≥2 cliques.** Although f=1 even-weight parity on a clique achieves rate →1 and global redundancy 1, the weight-gap theorem kills multi-weight symmetric clique codes for f≥2; repetition `1/(f+1)` is optimal. This is a genuine boundary between `f=1` and `f≥2`.
7. **Finite campaigns vs exhaustive proof.** The 16 blow-up campaigns use random deletion samples; they are not exhaustive. The exhaustive evidence is the local two-block closure and the local-threshold enumerations; the all-epoch guarantee follows from the P1 induction proof. Stated explicitly to avoid treating test/check counts as proof.

---

## 8. Unresolved problems and possible redirection

1. **Exact `r_2(n,4)` and `r_2(n,5)` all `n`; exact `r_2(n,6)` all `n`.** Finite intervals at `n=12,15,16,17` (f=4) and `n=13` (f=6) remain; resolving needs better nonlinear `A_2` bounds/constructions (LP/SDP/Johanson/association-scheme bounds) or explicit codes attaining the upper bracket ends.
2. **Exact growing-`f` constant.** For `f=o(n)`, bounds `[1/2+o(1),1+o(1)]` in normalized units; whether nonlinear codes can improve the additive `O(f)` term uniformly in `n` remains open (finite NR/Preparata gains do not establish asymptotic constants). For `f=Θ(n)`, exact rate-distance function is the central open problem of binary coding theory; our bounds only bracket.
3. **Classification of repeated-fault hardening across all bounded symmetric rules/interfaces.** Count-blind necessity (`f+2`) and arity-aware achievability (`f+1`) are established; open: exact necessary conditions on `(rule, connector degree, port count, alphabet, decoder)` for unbounded adaptive per-epoch faults; whether a deterministic bounded-block rule on a finite path/tree can be deeply hardened without blocks/dense cores; cross-block/time coding tolerating `f>Δ` with growing redundancy; multi-round (non-one-step) healing. Gács's probabilistic asynchronous 1D self-organizing CA remains a boundary `[A]`.
4. **Coding-optimal achievability under bounded uniform local rules.** f=1 clique parity achieves global `r_2(n,1)=1`; f≥2 isolated symmetric clique blocks cannot beat `1/(f+1)` rate (constant overhead). Open: can ported/non-symmetric-neighbourhood blocks, cross-block `f`-cores at `f=2`, or multi-epoch propagation achieve near-`r_2(n,f)` global redundancy while preserving the uniform-rule/repeated-fault task? What carrier/interface (Tanner/graph-code-like, depth, radius) is required, and what geometry/task clause does it force? Our local-support theorem gives the first necessary condition (support min-degree `≥f`); sufficiency for general rules remains open.
5. **Geometry.** All results here use supplied graph metrics/blocks/tasks. The improved blow-up theorem changes constant factors (`K4/Δ4` for f=3; `K5/Δ5` for f=4), not the W6-C non-forcing conclusion: no intrinsic topology, dimension, separator or diameter exponent is forced. Anchored-state-only readout and intrinsic metric-free geometry remain open as in W6-C §8.
6. **Finite windows.** All lab carriers are `n=16` blocks; no asymptotic claim rests on finite windows. Random4_16 is one deterministic seed; its non-forcing role is illustrative only.

---

## 9. Files and exact commands

**Created (only these; no prior files modified; no commit; no staged files by this pass):**
- `notes/computation_as_spacetime/wave7/W7-G_coding_hardening.md` (this note)
- `experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/w7g_coding_hardening.py`
- `experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/independent_check.py`
- `experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/tests/test_w7g_coding_hardening.py`
- `experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/README.md`
- `experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/results.json`

**Commands run (from `/home/erikg/causal-fabric`):**
```bash
python3 experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/w7g_coding_hardening.py
python3 experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/independent_check.py
python3 -m unittest experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/tests/test_w7g_coding_hardening.py -v
git status --short
```
Observed: producer `207/207 passed; all_passed=True`; independent checker `{"ok": true, "checks": 507, "failures": []}`; unittest `Ran 12 tests ... OK`; `results.json` SHA-256 `0d811b28…`, 70,597 bytes. `git diff --cached --name-only` was empty (no staged files). `git status --short` at the end showed our W7-G files untracked; other Wave-7 lanes created their own untracked files/directories and modified `proofs/lean/CausalFabric/{Integration.lean,README.md,CORRESPONDENCE.md}` concurrently — none of those were touched, staged or committed by this pass.

---

## 10. External source ledger (exact records, labels as read this pass)

1. `[R]` A. E. Brouwer, *Bounds on the size of a binary code*, table page, URL <https://aeb.win.tue.nl/codes/binary-1.html>, read 2027-01-02. Read: table of upper/lower bounds for `A_2(n,d)`; identities `A_2(n,d)=1` if `d>n`, `=2` if `3d/2>n`, `A_2(n−1,2e−1)=A_2(n,2e)`; exact `d=6` column values `A_2(6,6)=2`, `A_2(7,6)=2`, `A_2(8,6)=2`, `A_2(9,6)=4`, `A_2(10,6)=6`, `A_2(11,6)=12`, `A_2(12,6)=24`, `A_2(13,6)=32`, `A_2(14,6)=64`, `A_2(15,6)=128`, `A_2(16,6)=256`, `A_2(17,6)=260–340`, `A_2(18,6)=512–673`, `A_2(19,6)=1024–1237`, `A_2(20,6)=2048–2279`, `A_2(21,6)=3072–4096`, `A_2(22,6)=4096–6941`, `A_2(23,6)=8192–13674`, `A_2(24,6)=16384–24106`, `A_2(25,6)=20480–47538`, `A_2(26,6)=40960–84260`, `A_2(27,6)=81920–157285`, `A_2(28,6)=139264–291269`; `d=8` column values `A_2(8,8)=2`, `9:2`, `10:2`, `11:2`, `12:4`, `13:4`, `14:8`, `15:16`, `16:32`, `17:36`, `18:64`, `19:128`, `20:256`, `21:512`, `22:1024`, `23:2048`, `24:4096`, `25:4096–5421`, `26:4224–9275`, `27:8192–17099`, `28:16384–32151`; attributions/records noted on page (Best; Östergård–Baicheva–Kolev; Schrijver; Gijswijt–Mittelmann–Schrijver; Agrell–Vardy–Zeger; Mounits–Etzion–Litsyn; etc.). Database records not re-proved.
2. `[R]` M. Grassl, *codetables.de* — BKLC bounds on linear codes over GF(2), queries read 2027-01-02 (URL pattern `https://codetables.de/BKLC/BKLC.php?q=2&n=<n>&k=<k>`):
   - `[10,3]` Lb=Ub=5 (Griesmer); `[11,4]` 5; `[12,5]` 4 (FP); `[13,5]` 5; `[13,6]` 4; `[14,6]` 5; `[14,7]` 4; `[15,7]` 5; `[15,8]` 4; `[16,8]` 5; `[17,9]` 5 (QR); `[18,9]` 6 (extended QR); `[18,10]` 4; `[19,10]` 5; `[19,11]` 4; `[20,11]` 5; `[20,12]` 4; `[21,12]` 5; `[22,13]` 5; `[23,14]` 5 (Wagner 1965); `[24,15]` 4 (Simonis 1987); `[25,15]` 5; `[25,16]` 4; `[26,16]` 5. Used for `r_2^{lin}(n,4)` table and exclusions. Records not re-proved.
3. `[P]` V. V. Albert & P. Faist (eds.), *The Error Correction Zoo*, "Octacode", 2026, <https://errorcorrectionzoo.org/c/octacode>, arXiv:2606.11484. Read: Z_4 generator matrix eq. (1) used to build the lab code; description as unique self-dual `(8,4^4,6)_{Z_4}` code; Gray image is NR `(16,256,6)`; heptacode eq. (2); references incl. Hammons–Kumar–Calderbank–Sloane–Solé (arXiv:math/0207208) and Forney–Sloane–Trott.
4. `[P]` Error Correction Zoo, "`(16,256,6)` Nordstrom–Robinson (NR) code", 2026, <https://errorcorrectionzoo.org/c/nordstrom_robinson>. Read: nonlinear `(16,256,6)`; derivations `(15,128,6)`, `(14,64,6)`, `(13,32,6)`, `(15,256,5)`, `(14,128,5)`, `(13,64,5)`; `(12,32,5)` Nadler code; references Nordstrom–Robinson 1967 DOI `10.1016/s0019-9958(67)90835-2`, MacWilliams–Sloane 1977 pp. 74, 164, 471, 478, van Lint 1972 DOI `10.1109/tit.1972.1054904`, Goethals 1977 DOI `10.1109/tit.1977.1055665`. Lab reconstructs all claimed derived codes from the octacode generator.
5. `[P]` V. Guruswami, *Introduction to Coding Theory*, CMU Spring 2010, Notes 4: "Elementary bounds on codes", January 2010, pp. 1–8, URL <https://www.cs.cmu.edu/~venkatg/teaching/codingtheory/notes/notes4.pdf>. Read extracted full text: p. 1 Singleton Thm 1 (`|C|≤q^{n−d+1}`), Hamming and Gilbert–Varshamov assertions (`|C|≥q^n/Vol_q(n,d−1)`); p. 2 Corollary 2 and MDS/alphabet remark; **Theorem 4 p. 3** binary Plotkin `|C|≤2d/(2d−n)` for `d>n/2` (and `≤2^n` for `d≥n/2`); Theorem 5 pp. 3–4; Corollary 6 p. 4 `R≤1−2δ+o(1)`; pp. 5–7 Johnson/Elias–Bassalygo (recorded only; used in open comments).
6. `[A]` P. Gács, "Reliable Cellular Automata with Self-Organization", *Journal of Statistical Physics* 103(1–2), 45–267 (2001), DOI `10.1023/A:1004823720305`; corrected/strengthened arXiv:math/0003117v2 (2024), <https://arxiv.org/abs/math/0003117>. Abstract read this pass: positive-probability local transitions; 2D bit memory; asynchronous one-dimensional fault-tolerant self-organizing cellular automaton; remembering a bit in 1D and lower-dimensional computation remain hard. Full 231-page paper not re-read; retained as the 1D boundary warning.
7. `[I]` Internal notes read in full this pass: `DIRECTION.md`; `WAVE7_BRIEF.md`; `W6-C_uniform_geometry.md`; `W6_CORRECTIONS_T11_T13.md`; Wave-5 `T13_uniform_geometry_task_forcing.md` (§§0–9) and `R14_uniform_repair_geometry.md`. Inherited definitions/theorems: T6 A1–A8, T13 G1–G3 and T13-C/R14 conventions via W6-C; W6-C exact `f=1,2,3`, fixed-`f` leading term, NR finite advantage at `n=8`, threshold-2 `h`/`K_{f+2}` theorem, blow-up non-forcing, fast-readout bound, and Gács/McCann–Pippenger warnings. No novelty is claimed for standard coding bounds, Hamming/BCH/Plotkin/GV, NR/QR codes, Plotkin's theorem, or expander/tree facts.
8. Search leads not used as evidence beyond locating the above: web search summaries for Brouwer/codetables values and ECC pages; the `[25,16,5]` snippet from a secondary PDF was checked against the primary codetables page and found false (exact linear `[25,16]` max `d=4`); the primary codetables query is used.

*No other files were created or modified by this pass; no commit; no staged files. No physical, curvature, quantum-gravity, agency, selection or universal 1D-impossibility claim is made.*
