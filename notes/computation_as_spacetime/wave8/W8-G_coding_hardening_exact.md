# W8-G — Exact growing-`f` coding families, extended finite brackets, and repeated-fault / coding-optimal classification

**Program:** *Computation as Spacetime*, Wave 8, lane W8-G.
**Evidence labels:** `[P]` primary external source read this pass; `[R]` curated database/reference record read this pass; `[A]` abstract/metadata only; `[H]` proved here (self-contained); `[I]` inherited from a prior internal note read in full this pass; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/`. **Audit revision:** edited after the independent Wave-8 adversarial review to correct the `n=5` residue-class headline (10 exact all-`f` classes `f mod16=6..15` plus six exact small `f≤5` values at `q=0`, not 12 of 16) and the local-support neighbour-pattern weight wording in the proof of Theorem 5.2; see `W8_AUDIT_FIXES.md`.

**Read this pass.** `DIRECTION.md`; `notes/computation_as_spacetime/wave8/WAVE8_BRIEF.md`; `notes/computation_as_spacetime/wave7/W7-G_coding_hardening.md`; `notes/computation_as_spacetime/wave6/W6-C_uniform_geometry.md`; `notes/computation_as_spacetime/wave6/W6_CORRECTIONS_T11_T13.md`. External reads are listed in §11. Only the files in §10 were created; no prior file was modified; no commit; no staged files by this pass.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal/computational fabric provide for sustained, repeated-fault-tolerant organization, and which apparent “necessities” are artefacts of a supplied interface, coding model or bounded-degree restriction? W8-G targets the W7-G open items: (a) exact integer-bit erasure redundancy `r_2(n,f)` beyond `n≤2` and finite brackets; (b) exact growing-`f` constants or tighter brackets; (c) necessity/classification of count-blind vs port-aware repeated-fault hardening; (d) what bounded uniform one-step rules can and cannot achieve relative to global coding-optimal redundancy. The `DIRECTION.md` separation of observable task, causal realization and supplied representation is kept: graph metrics, block partitions, connectors, decoders and write channels are supplied; none is derived or claimed emergent.
2. **Alternatives and assumptions held open.** (i) Fixed-`n` growing-`f` constants might be open for all `n≥3` or exact beyond `n=1,2` (found: exact all-`f` formulas for `n=3` and `n=4`, and 10 of 16 all-`f` residue classes `f mod 16 ∈ {6,…,15}` for `n=5`, plus six exact small values `f=0,1,2,3,4,5` at `q=0`; tight width-1/2 brackets for the remaining residues). (ii) Finite `r_2(n,4)`/`r_2(n,6)` brackets might be closed by coset doubling (tested: covering radius 4 blocks a simple doubling route; intervals remain, but new exact value `r_2(23,4)=10` and extensions to `n=29` / `n=17` obtained). (iii) W7’s `K_{f+2}` count-blind necessity might hold for all count-blind carriers or depend on port arity (found: exact interval classification; Singleton-optimal `K_{f+1}` is count-blind-achievable with high-arity bus connectors `t≥2f`, and port-aware-achievable with bridge connectors `t=2` via a new rule C2). (iv) W7’s `f=1` connected-`K2` obstruction might be universal (found: interface-specific; bridge connectors `t=2` admit a connected `Δ=2` singleton-optimal f=1 rule R1). (v) Coding-optimal global redundancy might be achievable by bounded-degree one-step local rules (found: f=1 forces complete storage graph `Δ=n`; bounded-degree linear 1-SLR has rate bounded away from 1; general nonlinear bounded-degree and unbounded-port/multi-round remain open).
3. **What counts as conceptual advance, boundary result, or failure.** Advances: exact all-`f` `r_2(3,f)` and `r_2(4,f)` formulas with explicit constructions; 10/16 exact all-`f` residue classes for `r_2(5,f)` (`f mod 16=6..15`) plus six exact small values `f≤5` at `q=0`; a full count-blind interval theorem; port-aware bridge constructions R1/C2; f=1 complete-graph necessity and bounded-degree linear 1-SLR rate obstruction. Boundaries: W7 Rule C fails on bridge connectors; the W7 f=1 obstruction is local to one-port+inert interfaces; W7’s `m≥f+2` count-blind claim is false for general port arity (high-arity bus); finite database intervals persist; fixed-`f` global optimum cannot be met by bounded-degree one-step linear/symmetric classes. Failure: claiming an all-`n` `r_2(n,4)` formula from finite table rows; treating a finite P1 scan as an all-epoch proof; calling supplied blocks/interfaces intrinsic; quoting a search snippet against the primary table; claiming 1D universal impossibility (Gács boundary retained).
4. **Avoiding proxy progress.** The measure is not theorem/test/database-entry counts. The load-bearing outputs are: exact formulas that settle fixed-`n` growing-`f` values for `n≤4` (and most of `n=5`), a classification that removes a false overgeneralization of W7, interface-dependent counterexamples to two purported boundary statements, and a clean coding-optimal obstruction for bounded-degree one-step linear rules plus exact f=1 complete-graph necessity. Finite checks corroborate; they are not the criterion. Failure for this lane would be overstating database brackets as proved codes or generalizing bounded finite scans.
5. **Unresolved and redirection.** Exact `r_2(n,4)` all `n` and `r_2(n,6)` all `n` remain open at the listed intervals; the exact normalized constant for `f=o(n)` remains in `[1/2,1]` and for `f=Θ(n)` open; general nonlinear bounded-degree 1-SLR rate bounds, multi-round healing, cross-block/time codes tolerating `f>Δ`, and unbounded-Δ/ported coding-optimal achievability remain open. Redirection: the “hardening price” is a relation between rule class, connector port count/interface and fault budget, not a universal cell-count law; coding-optimal local achievability is constrained by the storage graph’s degree/closed-neighborhood structure, not just `r_2(n,f)`.

---

## 1. Declared models and scope (kept explicit)

Keep T6 A1–A8, W6-C §1 and W7-G §1 in substance `[I]`.

- **Carrier/rule.** Finite connected graph `G=(V,E)`, max degree `Δ`; layered events `(v,t)`; closed-neighbourhood predecessors with self slot distinguished; alphabet `Σ={⊥,I,0,1}`; one deterministic rule symmetric in the non-self neighbour arguments; bits `0,1` and inert `I` persist under the rules constructed below. A deleted predecessor appears as `⊥`. **P1** is one-step pristine return for every pristine record configuration and every deletion set `|D|≤f`; P1 implies survival for all `T` and every adaptive per-epoch campaign by induction (state pristine after every update), so adaptive campaigns are covered.
- **Coding.** `A_2(m,d)` maximum size of a binary length-`m` code of minimum distance `≥d` (not necessarily linear); `A_2^{lin}` linear maximum. For `n,f≥0`,
  \[
  r_2(n,f)=\min\{r\ge0:A_2(n+r,f+1)\ge2^n\},\qquad
  r_2^{\rm lin}(n,f)=\min\{r\ge0:\exists\ \text{linear }[n+r,\ge n,f+1]\}.
  \]
  Recovery of every known `≤f`-erasure set is equivalent to `d_min≥f+1` (W6-C Lemma 2.1 `[I]`). `r_2≤r_2^{lin}`. No all-parameter claim is made from finite database rows.
- **Repeated-fault classes.** A **block-separated carrier** has disjoint storage blocks `B_i=K_m`; pristine state gives block `i` uniform `x_i∈{0,1}` and all non-block vertices `I`; no edges between distinct blocks. A non-block vertex is a **connector** `c` with port count `t(c)=` number of block neighbours (it may have other non-bit neighbours). A **count-blind (CB)** rule on a blank self depends only on `(k_0,k_1)`, the counts of `0`- and `1`-valued neighbours, not on blanks/inerts/arity/positions; bits/inert persist. A **port-aware/interface-aware** symmetric rule may use `k_0,k_1` and the number `n` of non-bit (`⊥` or `I`) neighbours (arity), still symmetric in neighbour slots.
- **Two local-recovery models.** **1-SLR** (§5): a codeword on storage vertices is restored to itself after every `≤f` deletion by one radius-1 rule update; a supplied decoder recovers the record at the attacked layer. W6-C’s anchor-cone decoder task (cells need not restore themselves) is distinct and is not retracted.
- **Supplied data.** Blocks, connectors, templates, decoders, fault budgets and graph metrics are supplied. Low diameter ≠ dimension; syntactic dependency ≠ effective dependence ≠ realized correlation. No global clock, foliation, lattice or metric is derived.

---

## 2. Exact growing-`f` redundancy: `r_2(n,f)` for `n=1,2,3,4` all `f` and `n=5` most residues

### 2.1 Universal lower bounds (average Plotkin and parity)

Let `M=2^n` and `c_n=2(1-2^{-n})=(2^n-1)/2^{n-1}`.

**Lemma 2.1 (average Plotkin bound; `[H]`).** For any binary code of size `M=2^n`, length `m`, minimum distance `d`,
\[
m\ \ge\ c_n\,d.
\tag{2.1}
\]
*Proof.* Sum pairwise Hamming distances over `C(M,2)` pairs: lower `C(M,2)d`. Each coordinate with `a` ones and `M-a` zeros contributes `a(M-a)≤M^2/4` to the sum, so `mM^2/4≥M(M-1)d/2`, giving `m≥2(1-1/M)d`. (Compare Guruswami Thm 4 p. 3 `[P]` for the equivalent `d>m/2` statement.) ∎

**Lemma 2.2 (parity extension refinement; `[H]`).** (i) If `d` is odd, appending one parity bit to every codeword gives an even-distance code of length `m+1` and distance `≥d+1`; hence
\[
m\ \ge\ \lceil c_n(d+1)\rceil-1\qquad(d\text{ odd}).
\tag{2.2}
\]
(ii) For even `d=2t`, the minimal length `m_{2^n}(2t)` satisfies
\[
m_{2^n}(2t)=m_{2^n}(2t-1)+1.
\tag{2.3}
\]
*Proof.* (i) Apply (2.1) to the extended code. (ii) Parity extension gives `m(2t)≤m(2t-1)+1`; puncturing any length-`m` distance-`2t` code drops distances by at most one, giving `m(2t-1)≤m(2t)-1`. ∎

**Lemma 2.3 (simplex replication; `[H]`).** The binary simplex code `S_n` has size `2^n`, length `2^n-1`, and every two distinct words at distance `2^{n-1}`. If `C` is any code of size `2^n`, length `m`, minimum distance `d`, and `φ:C→S_n` is any bijection, then
\[
C^{(q)}=\{(c,\underbrace{\varphi(c),\dots,\varphi(c)}_{q}):c\in C\}
\tag{2.4}
\]
has size `2^n`, length `m+q(2^n-1)`, and minimum distance `≥d+q2^{n-1}`. ∎

Thus an explicit base code plus simplex replication yields an infinite family whose parameters match (2.1)–(2.3) whenever the base is tight.

### 2.2 Exact formulas for `n=1,2,3,4`

`n=1,2` are inherited from W7-G Theorem 2.2 `[I]`/`[H]` (re-verified in the lab, `f=0..200` `[E]`):
\[
r_2(1,f)=f,\qquad
r_2(2,f)=\Big\lceil\frac{3f-1}{2}\Big\rceil\ (f\ge1),\quad r_2(2,0)=0.
\tag{2.5}
\]

**Theorem 2.4 (exact `r_2(3,f)` for every `f≥0`; `[H]`, constructions `[E]`).** With `m_8(d)` the minimal length for `8` codewords and distance `d`:
\[
r_2(3,f)=
\begin{cases}
7q,& f=4q,\\
7q+1,& f=4q+1,\\
7q+3,& f=4q+2,\\
7q+4,& f=4q+3.
\end{cases}\qquad(q\ge0)
\tag{2.6}
\]
*Proof.* Lower: apply (2.1)–(2.3) with `c_3=7/4`; for `d=4q+1` the parity extension gives `m≥ceil(7(4q+2)/4)-1=7q+3`; for `d=4q+2`, (2.3) adds 1; for `d=4q+3`, parity gives `7q+6`; for `d=4q+4`, adds1. Upper: base codes:
- `d=1` (`q=0`, `f=0`): all `8` words length `3`; `d=2` (`q=0`, `f=1`): parity extension length `4`.
- `d=3` (`q=0`, `f=2`): `[6,3,3]` obtained by shortening `[7,4,3]`; replicate simplex `[7,3,4]` `q` times → length `6+7q`, distance `3+4q` for `d=4q+3`.
- `d=5` (`q=1`, `f=4`): `[10,3,5]` (simplex `[7,3,4]` plus basis columns `1,2,4`, verified `[E]`); replicate simplex `q-1` times → length `10+7(q-1)=7q+3`, distance `5+4(q-1)=4q+1` for `d=4q+1`, `q≥1`.
- Even `d` are parity extensions of the preceding odd-`d` code, adding one to length and distance; simplex replication for even `d=4q+4` also gives `7q+7` via the `d=4q+3` construction plus parity.
All lengths equal the lower bounds. ∎

**Theorem 2.5 (exact `r_2(4,f)` for every `f≥0`; `[H]`, constructions `[E]`).** With `c_4=15/8`:
\[
r_2(4,0)=0,\quad r_2(4,1)=1,
\]
and for `f≥2` writing `f=8q+r` (`0≤r≤7`),
\[
r_2(4,f)=
\begin{cases}
15q-1,& r=0,\ q\ge1,\\
15q,& r=1,\ q\ge1,\\
15q+3,& r=2,\\
15q+4,& r=3,\\
15q+7,& r=4,\\
15q+8,& r=5,\\
15q+10,& r=6,\\
15q+11,& r=7.
\end{cases}
\tag{2.7}
\]
*Proof.* Lower: (2.1)–(2.3) with `c_4=15/8` give, for `d=8q+s` (`s=1,\dots,7`), `m≥15q+3,15q+4,15q+7,15q+8,15q+11,15q+12,15q+14` for odd `s` and even via (2.3); for `d=8q+8` this is `15q+15`; for `d=8q` (`q≥1`) it is `15q`. These equal the lengths implied by (2.7) plus `n=4`.
Upper explicit bases:
- `d=3,m=7`: `[7,4,3]` Hamming (Plotkin sum construction `[8,4,4]` punctured).
- `d=5,m=11`: `[11,4,5]` (Plotkin sum of `[6,3,3]` and `[6,1,6]`, then puncture; verified `[E]`).
- `d=7,m=14`: punctured simplex `[15,4,8]`.
- `d=9,m=18`: the normalized Paley Hadamard matrix `H_{20}` gives `20` binary words of length `19` at pairwise distance `10`; puncturing one coordinate gives `20` words length `18` distance `≥9`; selecting `16` gives `(18,16,9)` (verified `[E]`).
- Replicate simplex `[15,4,8]` `q` times for `d=8q+3,8q+5,8q+7` from the bases `d=3,5,7`, and `q-1` times for `d=8q+1` (`q≥1`) from `d=9`; parity-extend odd-`d` codes to obtain all even residues (`d=8q+2,8q+4,8q+6,8q+8`); `d=8q` (`q≥1`) is the parity extension of the `d=8q-1` code. All lengths match the lower bounds. ∎

### 2.3 Exact `r_2(5,f)` on 10 of 16 all-`f` residue classes plus six small values, with width-1/2 brackets elsewhere

**Theorem 2.6 (exact `r_2(5,f)` for `f mod 16 ∈ {6,\dots,15}` and small `f`; `[H]`, constructions `[E]`).** Let `c_5=31/16`. The following are exact:
- small: `r_2(5,0)=0, r_2(5,1)=1, r_2(5,2)=4, r_2(5,3)=5, r_2(5,4)=7, r_2(5,5)=8` (W7/table exact; constructions below `[E]`).
- For `f=16q+r` with `r∈{6,7,8,9,10,11,12,13,14,15}`,
\[
r_2(5,16q+r)=
\begin{cases}
31q+10,&r=6,\\
31q+11,&r=7,\\
31q+14,&r=8,\\
31q+15,&r=9,\\
31q+18,&r=10,\\
31q+19,&r=11,\\
31q+22,&r=12,\\
31q+23,&r=13,\\
31q+25,&r=14,\\
31q+26,&r=15.
\end{cases}
\tag{2.8}
\]
*Proof.* Lower: (2.1)–(2.3) with `c_5=31/16`. For `d=16q+s` (`s=7,9,11,13,15`) parity gives `m≥31q+15,31q+19,31q+23,31q+27,31q+30`; even `s+1` adds 1 by (2.3), giving `31q+16,20,24,28,31`; `d=16q+16` gives `31q+31`; `d=16q` (`q≥1`) is the parity extension of `d=16q-1=16(q-1)+15`, giving `31(q-1)+30+1=31q`. These equal `m=n+r` from (2.8).

Upper explicit bases (all verified `[E]`):
- `(15,32,7)` from Plotkin sum `[15,5,7]` (Plotkin sum `[8,4,4]` and `[8,1,8]` → `[16,5,8]`, puncture);
- `(19,32,9)` by selecting `32` words from `H_{20}` rows (length `19`, distance `10`) and their complements (`40` words length `19`, pairwise distance `≥9`);
- `(23,32,11)` from `H_{24}` rows length `23` distance `12` plus complements (`48` words, distance `≥11`);
- `(27,32,13)` from `H_{28}` rows length `27` distance `14` plus complements (`56` words, distance `≥13`);
- `(30,32,15)` by puncturing the `[31,5,16]` simplex; `(31,32,16)` simplex itself.
Replicate simplex `[31,5,16]` `q` times for the odd bases `d=16q+7,9,11,13,15`; parity-extend to the even residues; `d=16q+16` is simplex repeated `q+1` times; `d=16q` (`q≥1`) is parity extension of `d=16q-1`. All lengths match the lower bounds. Small `f=2,3,4,5` use `[9,5,3]`, its parity extension `[10,5,4]`, the Nordstrom–Robinson-derived Nadler `(12,32,5)`, and its parity extension `(13,32,6)` (constructed explicitly in the lab from the octacode `[P]`/`[E]`). ∎

**Theorem 2.7 (brackets for the remaining `n=5` residues; `[H]`/`[E]`).** For `q≥0`, using the base codes of Theorem 2.6 plus simplex replication (and the known small codes for `f=0..5`), one has the explicit upper lengths and lower bounds:
\[
\begin{array}{c|c|c}
f & m=n+r_2(5,f)\text{ lower} & m\text{ upper}\\
\hline
16q & 31q+3\ (q\ge1) & 31q+5\\
16q+1 & 31q+4 & 31q+6\\
16q+2 & 31q+7 & 31q+9\\
16q+3 & 31q+8 & 31q+10\\
16q+4 & 31q+11 & 31q+12\\
16q+5 & 31q+12 & 31q+13
\end{array}
\tag{2.9}
\]
with exact small values for `q=0` in `f=2,3,4,5`. Thus the remaining `n=5` bracket widths are `≤2` in length (`≤2` in redundancy), and all are attained up to at most one/two extra cells; no claim is made that the bracket ends are sharp. ∎

**Corollary 2.8 (fixed-`n` growing-`f` constants; `[H]`).** Combining `n=1..5`, for fixed `n≤4` (all `f`) and for `n=5` on the stated residues,
\[
r_2(n,f)=2(1-2^{-n})\,f+O_n(1),
\tag{2.10}
\]
and the additive term is now *exactly* specified on those residue classes (not merely an unspecified `O_n(1)`). For `n=1..4` the leading constant is attained with bounded additive error by explicit codes; for `n=5` it is attained on the 10 of 16 all-`f` residues `f mod 16 ∈ {6,…,15}` and at six isolated small values `f=0,1,2,3,4,5` (`q=0`), and bracketed to width `≤2` on the remaining six residues `f mod 16 ∈ {0,…,5}`. This does not settle the `f=o(n)` normalized constant (W7 leaves `[1/2,1]`) or the `f=Θ(n)` rate–distance function. ∎

---

## 3. Finite `r_2(n,4)` and `r_2(n,6)` brackets: extensions and a new exact row

**Database input `[R]`.** Brouwer’s binary-code table (`https://aeb.win.tue.nl/codes/binary-1.html`, read 2027-01-02) was read this pass. The `d=6` and `d=8` columns agree with the W7-G transcription (`A_2(m,5)=A_2(m+1,6)`, `A_2(m,7)=A_2(m+1,8)`). Values used: `D6[6..28]` and `D8[8..28]` as in `results.json`; e.g. `A_2(21,6)=3072–4096`, `A_2(25,6)=20480–47538`, `A_2(26,6)=40960–84260`, `A_2(27,6)=81920–157285`, `A_2(28,6)=139264–291269`; `A_2(26,8)=4224–9275`, `A_2(27,8)=8192–17099`, `A_2(28,8)=16384–32151`. The table itself is not re-proved here.

**Linear-code database input `[R]`.** `codetables.de` queries (read 2027-01-02) give exact linear distances: `[20,12]:4`, `[21,12]:5`, `[22,12]:6`, `[24,15]:4`, `[25,15]:5`, `[26,16]:5`, `[27,17]:5`, `[26,17]:4`; `[25,13]:6`, `[26,13]:7`, `[27,14]:7`, `[28,14]:8`, `[28,15]:6`, `[29,15]:7`, `[30,16]:7`, `[31,17]:7`; and witnesses `[28,18,5]`, `[29,19,5]`, `[30,20,5]`, `[31,21,5]`, `[32,22,5]`, `[33,23,5]`, `[35,24,5]`, `[36,25,5]`, `[37,26,5]`, `[38,27,5]`, `[39,28,5]`, `[40,29,5]`. Records are not re-proved. (A search-summary conflation of `A_2(20,5)` with `A_2(20,6)` was ignored; the primary table and identity were used.)

**Theorem 3.1 (extended `r_2(n,4)` table `n=1..29`; `[H]`/`[E]` arithmetic, `[R]` database/linear records).** The table is:

| `n` | `r_2(n,4)` | `r_2^{\rm lin}(n,4)` | status/basis |
|---:|---:|---:|---|
| 1–4 | 4,6,7,7 | equal | Thm 2.2/2.4/2.5 `[H]`/`[E]` |
| 5–8 | 7 | 8 | nonlinear strict (NR/punctured NR; W7 `[E]`/`[H]`) |
| 9 | 8 | 8 | `[17,9,5]` QR + Hamming `[E]` |
| 10–11 | 8 | 9 | nonlinear strict; upper `A_2(18,5)≥1024`, `A_2(19,5)≥2048` `[R]` |
| 12 | **8–9** | 9 | `A_2(21,6)=3072–4096` (`2^12=4096` at upper end); `[22,12,6]`/`[21,12,5]` `[R]` |
| 13–14 | 9 | 9 | `[22,13,5]`/`[23,14,5]` and database upper `[R]` (W7) |
| 15–17 | **9–10** | 10 | r=9 possible via `A_2(25,6)…A_2(27,6)` upper ends; r=10 linear `[26,16,5]`/`[27,17,5]` (n=17 linear filled from `—` to 10 via `[27,17,5]` and `[26,17]:4`) `[R]` |
| 18–22 | **9–10** | 10 | r=9 possible via `A_2(28,6)`/shortening upper; r=10 linear witnesses `[28,18,5]`…`[32,22,5]` `[R]`; Hamming allows r=9 |
| 23 | **10** (exact) | 10 | Hamming at `m=32` excludes r=9 (`2^23·529>2^32`); `[33,23,5]` exists `[R]` |
| 24–29 | **10–11** | 11 | Hamming excludes r=9; r=10 possible via shortening upper; r=11 linear `[35,24,5]`…`[40,29,5]` `[R]` |

Rows `n≤17` agree with W7-G Theorem 2.4 except that linear `n=17` is now filled as `10`. New exact row: `r_2(23,4)=10`. New interval rows `n=18..22,24..29`. **No all-parameter claim is made; `n=12` remains open between 8 and 9.**

**Theorem 3.2 (extended `r_2(n,6)` table `n=1..17`; `[H]`/`[E]` arithmetic, `[R]` records).**
\[
r_2(n,6)=6,9,10,10,10,11,11,11,11,11,11,11\quad(n=1,\dots,12)
\]
(unchanged W7); and for `n=13..17`:
\[
r_2(13,6)\in\{12,13\},\quad
r_2(14,6)\in\{12,13\},\quad
r_2(15,6)\in\{13,14\},\quad
r_2(16,6)\in\{13,14\},\quad
r_2(17,6)\in\{13,14\}.
\tag{3.1}
\]
The linear values are `r_2^{\rm lin}(13,6)=13`, `=13` at `n=14`, `=14` at `n=15,16,17` (from `[25,13]:6`, `[26,13,7]`, `[26,14]:6`, `[27,14,7]`, `[28,15]:6`, `[29,15,7]`, `[29,16]:6`, `[30,16,7]`, `[30,17]:6`, `[31,17,7]` `[R]`). Basis of intervals: `r=12` at `n=15..17` is excluded by the shortening upper bound `A_2(m,8)≤2^{m-28}A_2(28,8)≤2^{m-28}·32151` (e.g. `n=17,r=12` requires `A_2(30,8)≥131072`, but `4·32151=128604`); `r=13` remains possible via the displayed upper bounds; `r=14` is guaranteed by the linear witnesses. For `n=13,14`, `r=12` is allowed by the database upper `A_2(27,8)=8192–17099` / `A_2(26,8)=4224–9275` while `r=13` is guaranteed by the database lower/linear code. **No all-parameter claim; intervals at `n=13..17` remain open.**

**Remark 3.3 (failed coset-doubling route; preserved).** We tested whether a simple nonlinear doubling `C∪(v+C)` closes `n=12,15,16,17` (`f=4`): the shortened linear `[24,14,5]`, `[25,15,5]`, `[26,16,5]`, `[27,17,5]` codes from the stored `[33,23,5]` generator each have covering radius `4` (exact BFS on all `2^{10}` syndromes), so no coset has minimum weight `≥5`; `[18,3,10]` has covering radius `8`, so no `(18,16,9)` doubling either. These are obstructions to that doubling route, not to other nonlinear constructions. (The `(18,16,9)` base used for `n=4` is instead obtained from `H_{20}`, §2.)

---

## 4. Repeated-fault hardening: exact count-blind classification and port-aware bridge rules

### 4.1 Count-blind interval theorem

**Theorem 4.1 (count-blind block-separated classification; `[H]`, exhaustive checks `[E]`).** Fix `f≥1`, `m≥2`, and a block-separated carrier with blocks `K_m` and connectors whose port counts are `t(c)`. A count-blind deterministic rule with bit/inert persistence satisfies P1 iff
\[
m\ge f+1\quad\text{and}\quad
\text{for every connector }c:\quad
t(c)\le m-f-1\ \ \text{or}\ \ t(c)\ge m+f-1.
\tag{4.1}
\]
Equivalently, the reachable pure bit-count interval `J_t=[\max(0,t-f+1),\,t]` of a deleted connector is disjoint from the forced block interval `K_m=[m-f,\,m-1]`.

*Proof.* **Necessity of `m≥f+1`:** if `m≤f`, delete all `m` block cells of a block; every remaining cell has zero bit-valued block predecessors (connectors are non-bit), so the all-blank local input is identical for pristine block values `0` and `1`, impossible. **Conflict if `J_t∩K_m≠∅`:** pick `k` in the intersection and set every block adjacent to the chosen connector to the same `x`; delete a block cell `v` plus `s=m-1-k≤f-1` internal block neighbours (`D` size `1+s≤f`), forcing count `(k_x=k,k_{1-x}=0)` at `v`, so P1 forces output `x`. Independently delete connector `c` plus `t-k` of its block neighbours (`|D|=1+t-k≤f` since `k≥t-f+1`), leaving the same pure count `k`; P1 forces output `I` at `c`. Count-blindness makes the two inputs identical: contradiction. **Sufficiency:** define the count-blind rule (bits/inert persist; blank self): output `0` if `k_1=0` and `k_0∈K_m`; output `1` if `k_0=0` and `k_1∈K_m`; otherwise `I`. A deleted block cell sees a pure count in `K_m` (surviving internal block cells `m-f…m-1`; connectors non-bit) and outputs `x`. A deleted connector sees either a mixed pair (output `I`) or a pure count in `J_t`, which by (4.1) is outside `K_m` (output `I`). Non-deleted cells persist; induction gives P1 for all epochs and adaptive campaigns. ∎

**Corollary 4.2 (Singleton-optimal count-blind trade-off; `[H]`).**
1. `m=f+1` is count-blind achievable iff every positive-port connector has `t≥2f`; hence count-blind **can** achieve Singleton-optimal `K_{f+1}` blocks with high-arity bus connectors (e.g. a connector adjacent to all cells of two blocks, `t=2(f+1)`). W7-G Theorem 3.2 (`m≥f+2`) is the special case `t=1`: it is **not** a count-blind necessity for arbitrary port count.
2. `m=f+2` is count-blind achievable iff every connector has `t≤1` or `t≥2f+1`; the W7 threshold-2 `K_{f+2}`/single-adjacent interface is one point of this classification, not universal.
3. Equivalently, for a given connector port count `t`, the minimal block size in the count-blind class is the smallest `m≥f+1` satisfying `m≥t+f+1` or `m≤t-f+1`; the classification (4.1) is the exact minimax condition, giving a genuine trade-off between block size and connector port arity.

Exhaustive lab confirmation: f=2 high-arity count-blind `K3` with one bus connector adjacent to all six block cells (`t=6≥2f`) passes all `116` P1 states/deletions; f=3 `K4` with `t=8≥2f` passes `520`; `m=f+2,t=1` passes `224`/`1,196` checks for f=2/3 `[E]`.

### 4.2 Port-aware bridge interface: W7 boundaries are interface-specific

**Lemma 4.3 (structural necessities for any P1 rule; `[H]`).** For any deterministic rule with bit persistence satisfying P1 on a block-separated carrier:
1. `m≥f+1`; every block cell `v` has total degree `deg_G(v)≥f` and internal block degree `deg_{B}(v)≥f`. If `deg_G(v)≤f-1`, delete `v` and all its neighbours (`|D|≤f`); if `deg_B(v)≤f-1`, delete `v` and all its internal block neighbours (`|D|≤f`; external neighbours are connectors and non-bit). In either case `v` sees all non-bit predecessors, identical for pristine block values `0,1`, impossible.
2. In a connected multi-block carrier with `m=f+1`, every block is `K_{f+1}` internally (internal min degree `f`), and at least one block cell has an external neighbour, so that cell has total degree `≥f+1` and `Δ≥f+1`. Thus any Singleton-optimal `m=f+1` connected hardening has `Δ≥f+1`; Rule C2 below attains equality.

**Theorem 4.4 (bridge interface; `[H]`, exhaustive P1 checks `[E]`).**
1. **f=1 bridge rule R1.** Let blocks be `K_2`; each block cell has at most one external edge; every connector has degree `2` and is adjacent to exactly two block cells (a bridge between two blocks; blocks may be connected by a base multigraph with two ports per block). Start pristine (blocks uniform `x_i`, connectors `I`). Define R1: bits/inert persist; on blank self, if the number of bit-valued neighbours `b=1`, output that bit; else output `I`. Then for every pristine state and every `D` with `|D|≤1`, one update returns pristine. In particular a connected `Δ=2` carrier with `K_2` blocks and bridge connectors is repeatedly f=1 hardened with Singleton-optimal 2 cells per bit.
   *Proof.* A deleted block cell has its internal partner `x` and (if ported) a connector `I`; `b=1`, outputs `x`. A deleted connector has two block-cell neighbours, neither deleted (`|D|=1`); `b=2` (equal or mixed), outputs `I`. Non-deleted cells persist. ∎
2. **Port-aware bridge rule C2 for all `f≥2`.** Let blocks be `K_{f+1}`; every block cell has exactly one external connector slot; every connector has degree `2` and is adjacent to exactly two block cells (bridge connectors; the block base multigraph is `(f+1)`-regular with each block cell a port). Define C2: bits/inert persist; on blank self let `b=k_0+k_1` and `n=#` non-bit neighbours (`⊥` or `I`); if
\[
(b\ge2\ \text{and}\ n\ge1)\quad\text{or}\quad(b=1\ \text{and}\ n\ge2),
\]
output the majority bit of the bit-valued neighbours (`1` if `k_1>k_0`, else `0`); otherwise output `I`. Then P1 holds for every pristine state and every `D` with `|D|≤f`. The block size is `m=f+1` (Singleton-optimal) and the carrier has `Δ=f+1` (block cell degree `f+1`, connector degree `2`), independent of `f≥2` for the single rule C2.
   *Proof.* Induct on epoch. A deleted block cell `v` has `f` internal block neighbours; let `s` of them be deleted (`0≤s≤f-1`). Surviving internal bits are `k=f-s∈[1,f]`, all `x`. Its connector slot is one non-bit neighbour (intact `I` or deleted `⊥`), and the `s` deleted internal neighbours are blanks, so `n=s+1=f+1-k`. If `k≥2`, then `b=k≥2` and `n=f+1-k≥1`; if `k=1`, then `n=f≥2`. Thus C2 outputs `x`. A deleted connector `c` has at most two block neighbours; if `r∈{0,1,2}` of them are deleted, `b=2-r` and `n=r`, giving `(b,n)∈{(2,0),(1,1),(0,2)}`; in every case C2’s condition fails and it outputs `I`. Non-deleted cells persist. ∎

**Corollary 4.5 (interface dependence and W7 boundary qualification; `[H]`/`[E]`).**
1. W7-G’s f=1 connected-`K_2` obstruction is specific to a connector with **one** block neighbour and one inert neighbour: deleting the port block cell and deleting that connector both give local multiset `{x,I}`, so no symmetric rule can output `x` vs `I`. With bridge connectors (two block neighbours), R1 succeeds (Theorem 4.4(1)); the obstruction is not universal for f=1 or for `Δ=2`.
2. W7-G Rule C fails on the bridge interface: for f=2, `K_3` blocks bridged by a connector `c` with both adjacent blocks equal `x`, deleting `c` gives `(b,n)=(2,0)`, which satisfies W7 Rule C’s `b≥2` clause and outputs `x` (making `c` a permanent wrong bit) instead of `I`. The lab records the first failure (`D=[12]`, state all `0`; connector outputs `0`) `[E]`. Thus C2’s `n≥1` guard on the `b≥2` branch is necessary; rule and interface cannot be separated.
3. For f=2 bridge interface, if a block cell is **unported** (no external non-bit neighbour), no symmetric rule satisfies P1: deleting that cell gives multiset `{x,x}` (two internal bit neighbours), identical to deleting a bridge connector between two equal blocks (`{x,x}`), which must output `I`; contradiction. Thus all block cells must be ported in this interface. (C2’s proof uses the port slot; W7 unported cells were allowed because its connectors had at most one block neighbour and its rule/interface avoided this multiset.)
4. **Comparison of Singleton-optimal classes:** count-blind `K_{f+1}` requires high-arity connectors `t≥2f` (§4.1), whereas port-aware C2 needs only degree-2 bridge connectors (`t=2`) but requires every block cell to be ported and a symmetric arity-aware rule; both use `m=f+1` and `Δ=f+1` on block cells (count-blind’s connector degree can be `2(f+1)` or larger, so overall `Δ` can exceed `f+1`). Neither construction is a necessity theorem for arbitrary symmetric rules/interfaces; those remain open.

Finite exhaustive evidence `[E]`: f=1 bridge R1 on a 4-block cycle (`12` vertices, `208` states×deletions); f=2 C2 on 4 `K_3` blocks with `K_4` base (`18` vertices, `2,752` checks); f=3 C2 on two `K_4` blocks with four parallel bridge connectors (`12` vertices, `1,196` checks); all zero failures. W7C fails on the f=2 carrier as above.

---

## 5. Coding-optimal one-step achievability and obstructions

### 5.1 f=1: exact positive result and complete-graph necessity

**Theorem 5.1 (f=1 1-SLR classification; `[H]`/`[E]`).** For `n≥1`, `r_2(n,1)=1`.
1. **Achievability:** on the complete storage graph `K_{n+1}`, the even-weight code `C={c∈{0,1}^{n+1}:wt(c) even}` has size `2^n` and `d_min=2`; the symmetric parity rule (blank self: output parity of the number of `1`-neighbours) restores every deleted vertex in one update for every codeword and every single deletion. Thus a 1-SLR code achieves the global optimum redundancy `1` with `Δ=n` and one rule description (parity of neighbour count, arity-independent).
2. **Necessity:** any 1-SLR code of length `m=n+1`, size `2^n`, `d_min≥2` is an (affine) parity class, and its storage graph must be the complete graph `K_{n+1}`, so `Δ≥n`. Hence no bounded-degree (`Δ=O(1)`) 1-SLR code attains the global f=1 optimum.
*Proof.* `A_2(m,2)=2^{m-1}`, so `m≥n+1`; a code of size `2^{m-1}` with min distance `≥2` is an independent set of size `2^{m-1}` in the hypercube `Q_m`. Since `Q_m` is connected and `m`-regular with `m2^{m-1}` edges, every edge must cross the independent set and its complement; thus the code is a bipartition class (even or odd weight). By the local-support condition (W7-G Theorem 4.2 `[I]`, or directly: if two codewords at distance 2 differed at `u,v`, deleting `u` leaves identical surviving storage values at `u` and `v` under both codewords, so no one-step rule can restore both), the two coordinates of every weight-2 difference must be adjacent. Even/odd parity code contains every weight-2 set as a difference, so all pairs of storage vertices are adjacent: `K_{n+1}`. ∎

The lab verifies parity 1-SLR for `K_s`, `s=3..6`, and brute-forces small `m≤4` hypercube maximal codes (only two parity classes) `[E]`.

### 5.2 f≥2: bounded-degree linear 1-SLR rate obstruction

**Theorem 5.2 (linear local-support projection and rate; `[H]`, arithmetic `[E]`).** Let `C≤F_2^{V_s}` be a **linear** 1-SLR code with `d_min≥f+1` on a carrier of max storage degree `Δ`, and let `A⊆V_s` be the set of active coordinates (those not identically zero on `C`), `N_a=|A|`. Then:
1. For every `v∈A`, with `d_A(v)=|N_A(v)|` (storage neighbours in `A`), the projection rank satisfies
\[
\dim\pi_{\{v\}\cup N_A(v)}(C)\ \le\ d_A(v)+1-f,
\tag{5.1}
\]
equivalently the dual code `D=C^⊥` contains a subspace of dimension `≥f` supported inside `{v}∪N_A(v)`.
2. If the active storage graph is `Δ`-regular, then
\[
\dim C\ \le\ N_a\Big(1-\frac{f}{\Delta+1}\Big).
\tag{5.2}
\]
3. For arbitrary max storage degree `Δ`,
\[
\dim C\ \le\ N_a\Big(1-\frac{f}{\Delta^2+1}\Big).
\tag{5.3}
\]
Consequently, for fixed `Δ` and fixed `f≥2`, no linear 1-SLR code on a bounded-degree carrier attains a rate approaching `1`; but global coding-optimal fixed-`f` redundancy `r_2(n,f)=O(f log n)` has rate `n/(n+r_2)→1` (W7-G Theorem 2.6 `[I]`/`[H]`).
*Proof.* Let `W=π_{\{v\}\cup N_A(v)}(C)`, `W_0={w∈W:w_v=0}` of dimension `t`. Since `v` is active, `W_1={w∈W:w_v=1}` is a nonempty affine coset of `W_0` in the affine hyperplane `{w_v=1}`; identify `{w_v=1}` with `F_2^{d}` (`d=d_A(v)`) by dropping the `v`-coordinate. Every projected vector `w∈W_1` arises from a codeword with `v=1`; local-support (W7 Thm 4.2) applies to the **neighbour pattern** (the `d` coordinates in `N_A(v)`, after dropping the `v`-coordinate) and says that neighbour-pattern weight is `≥f`; the full projected `(d+1)`-vector `w` therefore has weight `≥f+1`. Hence the coset in `F_2^{d}` has minimum weight `≥f`, so the covering radius of `W_0` is `≥f`. A `t`-dimensional subspace of `F_2^d` has covering radius at most `d-t` (put its generator in systematic form; every coset has a leader of weight `≤d-t`), so `t≤d-f` and `dim W=1+t≤d+1-f`. Orthogonal complement identity gives `dim(D∩F^{\{v\}\cup N_A(v)})≥f`.
For (5.2), apply Shearer’s inequality to a uniform codeword `X` on the linear code `C`: `log_2|C|=dim C≤(1/(Δ+1))Σ_{v∈A} H(X_{\{v\}\cup N_A(v)})`, because each active coordinate belongs to exactly `Δ+1` closed neighbourhoods in a `Δ`-regular graph; each local entropy is `dim π_{\{v\}\cup N_A(v)}(C)≤d_A(v)+1-f=Δ+1-f`. Summing gives (5.2). For (5.3), choose a maximal set `P⊆A` of vertices pairwise at graph distance `≥3` (so closed neighbourhoods are disjoint). The subspaces `D_v=D∩F^{\{v\}\cup N_A(v)}` for `v∈P` have disjoint coordinate supports and each dimension `≥f`, hence `dim D≥f|P|`. Maximality of `P` implies every active vertex is within distance `2` of some `v∈P`; each radius-2 ball has size at most `1+Δ+Δ(Δ-1)=Δ^2+1`, so `|P|≥N_a/(Δ^2+1)`, and `dim C=N_a-dimD≤N_a(1-f/(Δ^2+1))`. ∎

**Corollary 5.3 (coding-optimal achievability boundary; `[H]`).** (i) For `f=1`, global optimum `r_2(n,1)=1` is achieved by parity on `K_{n+1}`, but forces `Δ=n` (unbounded); no bounded-`Δ` 1-SLR achieves it. (ii) For `f≥2`, symmetric-clique 1-SLR has rate `≤1/(f+1)` (W7-G Theorem 4.3 `[I]`), and bounded-degree linear 1-SLR has rate `≤1-f/(Δ^2+1)<1` (Theorem 5.2); both are bounded away from `1`, whereas global coding-optimal rate tends to `1`. (iii) Positive achievability of globally coding-optimal redundancy for `f≥2` under a bounded uniform rule remains **open**; possible routes not excluded here: unbounded `Δ` with non-clique port structure, nonlinear general rules on bounded-degree carriers, cross-block `f=2` cores (W7 noted connectors cross at `f=2`), or multi-epoch propagation. (iv) These are one-step 1-SLR statements; they do not retract W6-C’s anchor-cone decoder results. ∎

The lab checks the dual identity `dim π_S(C)+dim(C^⊥∩F^S)=|S|` on deterministic small linear codes, verifies (5.2)–(5.3) arithmetic, and rechecks parity f=1 small cases `[E]`.

---

## 6. Ledger: proved, finite, database, open

| Claim | Status | Evidence |
|---|---|---|
| Average Plotkin `m≥2(1-2^{-n})d`; parity refinement `m≥ceil(c_n(d+1))-1` for odd `d`; even-`d` identity | theorem | `[H]` Lemma 2.1–2.2 |
| `r_2(1,f), r_2(2,f)` exact all `f` | exact theorem | W7 `[I]`/`[H]`; lab `[E]` |
| `r_2(3,f)` exact all `f` formula (2.6) | exact theorem + explicit constructions | `[H]` Thm 2.4; `[E]` |
| `r_2(4,f)` exact all `f` formula (2.7) | exact theorem + explicit constructions (incl. `H_{20}` base) | `[H]` Thm 2.5; `[E]` |
| `r_2(5,f)` exact small `f≤5` and 10 residue classes `f mod16=6..15`; width-1/2 brackets for other residues | theorem + explicit constructions + brackets | `[H]` Thm 2.6–2.7; `[E]` |
| Fixed-`n` leading constant exact with specified additive term for `n≤4` (and most `n=5`); `f=o(n)` normalized constant `[1/2,1]`, `f=Θ(n)` exact constant | partial advance / open | `[H]` Cor 2.8; W7 Thm 2.6–2.7 |
| `r_2(n,4)` table `n=1..29`; new exact `r_2(23,4)=10`; intervals persist | finite exact/interval + database | Thm 3.1; `[R]` Brouwer/codetables; `[E]` |
| `r_2(n,6)` exact `n=1..12`, intervals `n=13..17`; linear values filled | finite database/linear | Thm 3.2; `[R]`; `[E]` |
| Coset doubling of shortened `[24,14,5]…[27,17,5]` would close `f=4` rows | **false for those codes** (covering radius 4) | `[E]` failed-route record |
| Count-blind P1 iff `m≥f+1` and each connector `t≤m-f-1` or `t≥m+f-1` | exact classification theorem | `[H]` Thm 4.1; `[E]` |
| Count-blind `m=f+1` achievable iff `t≥2f` (high-arity bus); W7 `m≥f+2` is t=1 special case | corollary + counterexample to overbroad reading | `[H]` Cor 4.2; `[E]` |
| W7 f=1 connected-`K_2` obstruction is interface-specific; bridge R1 works with `Δ=2` | theorem/boundary qualification | `[H]` Thm 4.4(1); `[E]` |
| Port-aware Rule C2: bridge `K_{f+1}`, `m=f+1`, `Δ=f+1`, P1 for all `f≥2` | construction theorem | `[H]` Thm 4.4(2); `[E]` f=2,3 |
| W7 Rule C fails on bridge connectors (`(b,n)=(2,0)` turns connector into bit) | counterexample/witness | `[H]` Cor 4.5(2); `[E]` |
| Any P1 rule has `m≥f+1`, `deg(v)≥f`, connected Singleton-optimal `Δ≥f+1` | necessity theorem | `[H]` Lemma 4.3 |
| f=2 bridge unported block cell impossible (identical multiset `{x,x}`) | necessity | `[H]` Cor 4.5(3); `[E]` conceptual |
| f=1 global optimum `r_2(n,1)=1` achieved by parity; any 1-SLR optimum forces storage `K_{n+1}`, `Δ≥n` | exact classification | `[H]` Thm 5.1; `[E]` |
| Linear 1-SLR on Δ-regular storage: rate `≤1-f/(Δ+1)`; max-degree Δ: `≤1-f/(Δ^2+1)` | theorem | `[H]` Thm 5.2; `[E]` arithmetic/dual identity |
| Bounded-degree linear 1-SLR achieves global coding-optimal rate→1 for fixed `f≥2` | **false** | `[H]` Thm 5.2/Cor 5.3 |
| General nonlinear bounded-degree 1-SLR coding-optimal achievability; unbounded-Δ/ported/multi-round coding-optimal achievability | **open** | — |
| Universal 1D repeated-fault impossibility | **not claimed**; Gács asynchronous 1D self-organizing CA boundary | `[P]`/`[A]` Gács; W6-C `[I]` |

---

## 7. Lab evidence and independent checks (`[E]`)

Directory `experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/`:
- `w8g_coding_hardening.py` — producer, deterministic stdlib; writes `results.json`; reports **1021 producer checks, all passed**.
- `independent_check.py` — does not import producer; independent Hadamard/Paley and GF(27) builds, code distance checks, bracket arithmetic, P1 exhaustive scans, parity 1-SLR and hypercube checks; reports `{"ok": true, "checks": 377, "failures": []}`.
- `tests/test_w8g_coding_hardening.py` — **11 unittest checks pass**.
- `README.md`, `results.json` (`147,188` bytes; SHA-256 `343f35f936f358fa962ce6c9d0a807da850b4f425a77b429fd3468d66f85aa11`).

Selected exact outputs:
- Base parameters verified: `H20/H24/H28` Hadamard orthogonal; binary codes `(20,19,10)`, `(24,23,12)`, `(28,27,14)`; unions with complements `d=9,11,13`; `p18_select16` `d=9`; simplex `(8,7,4)`, `(16,15,8)`, `(32,31,16)`; `[7,4,3]`, `[6,3,3]`, `[11,4,5]`, `[14,4,7]`, `[15,5,7]`, `[30,5,15]`, `[10,3,5]`, `[9,5,3]`, Nadler `(32,12,5)`, NR `(256,16,6)` all as expected.
- Exact `n=3,4` formula samples `f=0..20` match lengths and lower bounds; `n=5` samples `f=0..25, 31..38, 47` match where exact; `n=1,2` arithmetic `f=0..200`.
- Bracket spot/full checks: `f=4` `n=1..29` values (new rows in Thm 3.1); `f=6` `n=1..17` values (Thm 3.2).
- Repeated fault: `f1_bridge_R1` `208` checks; `f2_bridge_C2` `2,752`; `f3_bridge_C2` `1,196`; `countblind_higharity_f2` `116`; `f3` `520`; `countblind_single_f2` `224`; `f3` `1,196`; `f2_bridge_W7C` fails at check `14` (`bits=[2,2,2,2]`, `D=[12]`, connector output `2` instead of `I=1`); interval conflict scans match (4.1); 20 finite `(f,m,t)` overlap examples recorded.
- Coding optimal: parity 1-SLR `K3..K6` passes; hypercube `m=2..4` has exactly 2 maximum codes, both parity classes; dual identity checks pass; rate bounds strict `<1` for `f=1..5, Δ=f..8`.

**What the lab does not show.** Database entries are not re-proved; finite P1 scans are corroboration of analytic induction proofs; no all-parameter `r_2(n,4)/r_2(n,6)`; no exact `f=o(n)` or `f=Θ(n)` constant; no general nonlinear bounded-degree 1-SLR impossibility; no 1D universal impossibility; no claim that bridge or bus constructions are necessary for all interface classes.

---

## 8. Failed, obstructed and corrected directions (preserved record)

1. **Coset doubling did not close finite `f=4` intervals.** Shortened `[24,14,5]`, `[25,15,5]`, `[26,16,5]`, `[27,17,5]` all have covering radius `4` on their `2^{10}` syndromes; no coset of minimum weight `≥5` exists, so `C∪(v+C)` cannot produce the needed size-doubled distance-5 codes. `[18,3,10]` has covering radius `8`; its doubling cannot produce a `(18,16,9)` code (the base used instead is Hadamard `H20`). This is an obstruction to that simple route, not a lower bound on `A_2`.
2. **All-`n` `r_2(n,4)` not obtained; intervals remain.** `n=12` (`8/9`), `n=15..22` (`9/10`), `n=24..29` (`10/11`), and `r_2(n,6)` `n=13..17` remain open; the exact `r_2(23,4)=10` uses a Hamming lower plus a codetables linear existence record `[R]`. No all-parameter claim.
3. **W7 count-blind necessity is not universal for arbitrary connector port count.** The high-arity bus construction `m=f+1,t≥2f` is count-blind and Singleton-optimal; W7 Theorem 3.2 (`m≥f+2`) is correctly the `t=1` instance. The corrected statement is the interval classification Theorem 4.1.
4. **W7 f=1 boundary was interface-specific.** The one-block-neighbour + inert-neighbour connector genuinely yields identical local multisets `{x,I}`; bridge connectors with two block neighbours do not, and R1 works with `Δ=2`. Neither a universal f=1 impossibility nor a universal requirement of `K3` is asserted.
5. **W7 Rule C is not bridge-compatible.** Its `b≥2` clause outputs `x` for a deleted bridge connector seeing two equal bit neighbours (`(b,n)=(2,0)`), creating permanent connector bits. Rule C2 adds `n≥1` on that branch and requires every block cell ported; the lab records the failure witness. This is a rule/interface correction, not a refutation of W7’s theorem under its at-most-one-block-neighbour connector hypothesis.
6. **Naive entropy/Shearer bound for nonlinear 1-SLR codes not claimed.** The local-support condition alone does not give `H(X_{N[v]})≤d_v+1-f` for nonlinear codes (a projection set may be much larger than a linear subspace); Theorem 5.2 is explicitly for linear codes (dual coset/covering-radius proof), plus W7 symmetric-clique nonlinear weight-gap and the new nonlinear f=1 complete-graph necessity. General nonlinear bounded-degree rate remains open.
7. **Search summary error ignored.** A web-search summary equated `A_2(20,5)` with `A_2(20,6)` (`2048–2279`); the primary Brouwer table and parity identity give `A_2(20,5)=A_2(21,6)=3072–4096`. Only primary table/codetables records are used.
8. **Gács boundary retained.** Nothing here proves a universal 1D repeated-fault impossibility; our results are rule/interface/degree scoped. Gács’s asynchronous 1D fault-tolerant self-organizing CA remains the explicit boundary `[A]`/`[I]`.

---

## 9. Unresolved problems and possible redirection

1. **Finite coding intervals.** Close `r_2(12,4)` (`A_2(20,5)=A_2(21,6)` at the exact upper `4096`), `r_2(15..22,4)`, `r_2(24..29,4)`, and `r_2(13..17,6)` via nonlinear code constructions or stronger LP/SDP/shortening bounds. The routine coset-doubling test failed on standard shortened codes; other nonlinear constructions or improved upper bounds are needed.
2. **Growing-`f` constants.** Exact `r_2(5,f)` on the remaining six residues `0,1,2,3,4,5 mod16` (currently width-≤2 brackets), `r_2(n,f)` exact residue formulas for `n≥6`, and the `f=o(n)` normalized constant (currently `[1/2,1]`) / `f=Θ(n)` rate–distance function remain open.
3. **Repeated-fault classification.** Classify arbitrary symmetric rules on arbitrary ported/multi-port interfaces, not only count-blind or the bridge class; determine necessity of all-cells-ported beyond f=2; cross-block/time codes tolerating `f>Δ` with growing redundancy; multi-round (non-one-step) healing. The bridge R1/C2 and high-arity count-blind constructions show several W7 boundaries are interface-specific.
4. **Coding-optimal uniform rules.** Decide whether any bounded uniform rule (unbounded `Δ`, nonlinear general, cross-block `f=2` cores, or multi-epoch propagation) can achieve globally coding-optimal redundancy for fixed `f≥2`; or prove a general nonlinear bounded-degree impossibility or an exact degree/port price. f=1 is fully classified: complete storage graph `K_{n+1}`, `Δ=n`, parity rule attains.
5. **Geometry/task.** All constructions use supplied block templates, connectors, metrics and decoders; no topology, dimension, separator or diameter exponent is derived. The W6-C/W7-G non-forcing conclusions are unchanged; the new results refine the local/interface price, not a global geometry.

---

## 10. Files and exact commands

**Created (only these; no prior files modified; no commit; no staged files by this pass):**
- `notes/computation_as_spacetime/wave8/W8-G_coding_hardening_exact.md` (this note)
- `experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/w8g_coding_hardening.py`
- `experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/independent_check.py`
- `experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/tests/test_w8g_coding_hardening.py`
- `experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/README.md`
- `experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/results.json`

**Commands run (from `/home/erikg/causal-fabric`):**
```bash
python3 experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/w8g_coding_hardening.py
python3 experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/independent_check.py
python3 -m unittest experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/tests/test_w8g_coding_hardening.py -v
git status --short
git diff --cached --name-only
```
Observed: producer `{"all_passed": true, "producer_checks": 1021}`; independent checker `{"checks": 377, "failures": [], "ok": true}`; unittest `Ran 11 tests ... OK`; `results.json` 147,188 bytes, SHA-256 `343f35f9…`. `git diff --cached --name-only` empty (no staged files). Only our Wave-8 files were created by this pass; prior wave files untouched.

---

## 11. External source ledger (exact records, labels as read this pass)

1. `[R]` A. E. Brouwer, *Bounds on the size of a binary code*, table page, <https://aeb.win.tue.nl/codes/binary-1.html>, read 2027-01-02. Read: `d=6` column `A_2(6..28,6)` values including `A_2(17,6)=260–340`, `A_2(18,6)=512–673`, `A_2(19,6)=1024–1237`, `A_2(20,6)=2048–2279`, `A_2(21,6)=3072–4096`, `A_2(22,6)=4096–6941`, `A_2(23,6)=8192–13674`, `A_2(24,6)=16384–24106`, `A_2(25,6)=20480–47538`, `A_2(26,6)=40960–84260`, `A_2(27,6)=81920–157285`, `A_2(28,6)=139264–291269`; `d=8` column `A_2(8..28,8)` including exact values through 24 and `25:4096–5421`, `26:4224–9275`, `27:8192–17099`, `28:16384–32151`; identities `A_2(n-1,2e-1)=A_2(n,2e)` and `A_2(n,d)=2^{n-1}` for `d=2`. Database records not re-proved. Page notes 2026 improvements used in W7: `A_2(26,8)≥4224` (M. Piñeiro Feick, email 2026-12-21), `A_2(21,6)≥3072`, `A_2(27,6)≥81920`, `A_2(28,6)≥139264` (Z. Chen, 2026-10-21), etc.
2. `[R]` M. Grassl, *codetables.de*, BKLC bounds over GF(2), queries read 2027-01-02 (<https://codetables.de/BKLC/BKLC.php?q=2&n=N&k=K>). Read exact linear distances used: `[20,12]:4`, `[21,12]:5`, `[22,12]:6`, `[24,15]:4`, `[25,15]:5`, `[26,16]:5`, `[27,17]:5`, `[26,17]:4`, `[25,13]:6`, `[26,13]:7`, `[27,13]:8`, `[26,14]:6`, `[27,14]:7`, `[28,14]:8`, `[28,15]:6`, `[29,15]:7`, `[30,16]:7`, `[31,17]:7`, `[27,18]:4`, `[28,19]:4`, `[29,20]:4`, `[30,21]:4`, `[31,22]:4`, `[32,23]:4`, `[34,24]:4`, `[35,25]:4`, `[36,26]:4`, `[37,27]:4`, `[38,28]:4`, `[39,29]:4`; witness existences `[28,18]:5`, `[29,19]:5`, `[30,20]:5`, `[31,21]:5`, `[32,22]:5`, `[33,23]:5`, `[35,24]:5`, `[36,25]:5`, `[37,26]:5`, `[38,27]:5`, `[39,28]:5`, `[40,29]:5`; also `[13,5]:5`, `[15,5]:7`, `[16,5]:8`, `[11,4]:5`, `[14,4]:7`, `[7,4]:3`. Records not re-proved. One secondary snippet claiming `[25,16,5]` was false against the primary page (W7-G already recorded), so primary pages control.
3. `[P]` V. V. Albert & P. Faist (eds.), *The Error Correction Zoo*, “Octacode”, 2026, <https://errorcorrectionzoo.org/c/octacode>, arXiv:2606.11484. Read: generator matrix eq. (1) used to build the octacode `(8,4^4,6)_{Z_4}`; Gray image is NR `(16,256,6)`; description and references (Conway–Sloane; Hammons et al.).
4. `[P]` Error Correction Zoo, “(16,256,6) Nordstrom–Robinson (NR) code”, 2026, <https://errorcorrectionzoo.org/c/nordstrom_robinson>. Read: NR `(16,256,6)`; derivations including `(13,32,6)` and the `(12,32,5)` Nadler code; MacWilliams–Sloane references; `(15,256,5)` punctured NR. Lab reconstructs NR from the octacode and shortens/punctures to Nadler.
5. `[P]` V. Guruswami, *Introduction to Coding Theory*, CMU Spring 2010, Notes 4: “Elementary bounds on codes”, January 2010, pp. 1–8, <https://www.cs.cmu.edu/~venkatg/teaching/codingtheory/notes/notes4.pdf>. Read: p. 1 Singleton Thm 1 (`|C|≤q^{n-d+1}`), Hamming and Gilbert–Varshamov assertions; p. 3 Plotkin Thm 4 (`|C|≤2d/(2d-n)` for `d>n/2`); pp. 5–7 Johnson/Elias–Bassalygo recorded but not used. Our average bound Lemma 2.1 is the elementary pairwise-distance argument; no novelty claimed.
6. `[A]` P. Gács, “Reliable Cellular Automata with Self-Organization”, *Journal of Statistical Physics* 103(1–2), 45–267 (2001), DOI `10.1023/A:1004823720305`; corrected/strengthened arXiv:math/0003117v2 (2024), <https://arxiv.org/abs/math/0003117>. Abstract read this pass: positive-probability local transitions; 2D bit memory; asynchronous one-dimensional fault-tolerant self-organizing cellular automaton; remembering a bit in 1D remains hard. Full 231-page paper not re-read; retained as the 1D boundary warning.
7. `[I]` Internal notes read in full this pass: `DIRECTION.md`; `WAVE8_BRIEF.md`; `W7-G_coding_hardening.md`; `W6-C_uniform_geometry.md`; `W6_CORRECTIONS_T11_T13.md`. Inherited definitions/results: T6 A1–A8; T13 G1–G3; W6-C exact `f=1,2,3`, fixed-`f` leading constant, anchor-cone bound, threshold-2 `h`/`K_{f+2}` and non-forcing; W7-G exact `n=1,2`, finite tables `n≤17`/`n≤13`, threshold/count-blind/carrier-proofing and 1-SLR clique/local-support theorems. No novelty claimed for standard coding bounds, Paley/Hadamard constructions, simplex codes, Hamming/NR/Nadler codes, or expander/tree facts.
8. Search leads not used as evidence: web summaries for `A_2(20,5)` and `A_2(26,8)` (one conflated `d=5` with `d=6`; primary page used); arXiv/codetables metadata used only to locate primary entries above.

*No physical, curvature, quantum-gravity, agency, selection or universal 1D-impossibility claim is made. No all-parameter coding claim is made from finite table rows or bounded scans.*
