# Wave-9 W9-F — Operational premium/coding: complete-multipartite count-blind 1-SLR family, nonlinear block-separated bound, bridge port-necessity correction, exact tensor optima, bounded R34 partition scan

*Wave-9 lane W9-F (research-worker). Read `DIRECTION.md` in full, `WAVE9_BRIEF.md`, W8-F, W8-G, W7-D, W7-G, W6-A, W6_CORRECTIONS_T11_T13 (T11), and the frozen W8-F core. Wrote only this note and `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/`; copied the frozen W8-F core/helper as `_w7d_core.py`/`_w8f_lib.py` (SHA-256 `8382bbd0…`/`582244f4…`, prior files unchanged); no commit; no staged files. Finalized under an explicit parent timebox (~10 minutes at the consolidation point); bounded/incomplete explorations are recorded as such.*

**Evidence labels.** **[D]** proof/derivation in this note; **[C]** exact finite computation in the W9-F lab (`experiment.py` → `results.json`, canonical hash and file SHA-256 in §8; `independent_check.py`, 20 checks, 0 failures; 8 unittests); **[W8F]/[W8G]/[W7D]/[W7G]/[W6A]** preserved baselines; **[B]** bounded/ad hoc diagnostic only; **[R]** inherited database record (not re-proved here); **[O]** open.

**Audit-fix note.** This note was corrected in the Wave-9 audit-fixes pass for the minor finding that the complete multipartite `K_{f,…,f}` family has diameter 2 only for `f≥2`; for `f=1` (`G=K_m`) its diameter is 1. See `W9_AUDIT_FIXES.md`.

---

## 0. Orientation record (`AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Which global compatibility/factorization and redundancy structures are *forced* in admissible realizations of sustained, repeated-fault-tolerant computation, and which apparent necessities are artifacts of a declared carrier, local-rule/interface class, cost model, or encoding? W9-F attacks the W8-F/W8-G open items: exact conditional tensor behavior under local common stutter or sharper counterexamples; an improved optimal operational-premium asymptotic ratio or `k≥3` lossless/cost cases; and remaining coding questions (`r₂(n,4)` intervals, growing-`f` constants, count-blind/port-aware repeated-fault necessity, coding-optimal uniform-rule bounds).
2. **Alternatives and assumptions held open.** Competing explanations: (a) the operational premium is an intrinsic factorization obstruction; (b) it is a cost/synchronization artifact with smaller realizations than product constructions; (c) block-separated/clique repeated-fault rate bounds are universal for all symmetric local rules; (d) all cells must be ported in port-aware bridge hardening; (e) coding-optimal local rules cannot beat `1/(f+1)`. Assumptions are only the declared finite strict functional-chart class (W7-D/W8-F) and the declared graph/rule/alphabet/block/coding models (W7-G/W8-G §1). No clock, geometry, metric, dimension, topology, quantum or physical claim is installed.
3. **Advance / boundary / failure.** Advance obtained: a single symmetric **count-blind** rule `R_f` (`blank self → ⌈k₁/f⌉ mod 2`) on the complete multipartite carrier `K_{f,…,f}` (m parts of f cells) achieves a 1-SLR (hence repeated adaptive P1) code of size `2^{m−1}`, length `fm`, rate `(m−1)/(fm)→1/f`, for every fixed `f≥1`; for `f≥2` this strictly beats the previous `1/(f+1)` block-separated/symmetric-clique rate; for `f=1` it recovers the W8-G parity optimum. Exact upper bound `|C|≤2^{m−1}` for equal-part complete multipartite carriers under any symmetric rule. Nonlinear block-separated 1-SLR rate `≤1−fB/N_s` (Singleton projection), showing no nonlinear advantage in that class. Exact correction of W8-G Cor. 4.5(3): all-cells-ported necessity in the degree-2 bridge interface holds **only at f=2**; explicit symmetric rule works with unported cells for every `f≥3` (and f=1). Exact tensor optima: for the W8-F stutter spec `S`, `S⊗S` has exact `P_u=P_l=2, T_u=T_l=4` (zero premium) with a strict lossless `(2,2)` witness; the W8-F peak-optimal product `W_good⊗W_good` has profile `(4,4)`, so even under local common stutter the synchronized product of optimal-profile witnesses need not be tensor-optimal, while an orientation-balanced product of total-optimal `(2,1)`/`(1,2)` witnesses attains `(2,2)`; exact grid optima for `C₂(R)+e` and its tensor products. Bounded scan of all 35 `(3,4)` output partitions of the fixed R34 masks/steps: only the two R34 output classes admit minimum valid-cover size 3. Boundaries: the `(3/14)R`/`(3/7)R` operational-premium asymptotic ratios are **not improved**; no all-parameter `r₂(n,4)/r₂(n,6)` or growing-`f` constant is settled; dense complete multipartite carriers have unbounded `Δ`; general nonlinear bounded-degree non-block 1-SLR remains open. Failure would be claiming a universal rate/interface law from one construction, claiming the multipartite construction has bounded degree, treating the filter-level R34 isolation diagnostic as strict, or claiming premium-ratio progress.
4. **Avoiding proxy progress.** Check/test/lane counts are audit evidence only. The load is carried by the exact quantifiers in Theorems 1–6 (all `f`, all `m`; all symmetric rules on the declared multipartite class; all nonlinear codes on block-separated carriers; all adaptive campaigns via P1) and by explicit failures/corrections of previous readings.
5. **Unresolved / redirection.** The ratio gap `[3/14,1]`/`[3/7,2]` stands; no orientation-breaking block with strict witnesses was completed; `k≥3` lossless and action/output cost optima remain `[O]`; prime `r₂(n,4)/r₂(n,6)` intervals and exact `r₂(5,f)` remaining residues are untouched beyond inherited records; whether bounded-degree (`Δ=O(1)`) nonlinear 1-SLR can beat `1/(f+1)` or reach rate `→1` remains `[O]`; the complete-multipartite family is a dense-carrier phenomenon (`Δ=f(m−1)`, low diameter: 1 for `f=1`, 2 for `f≥2`), so low diameter still does not imply emergent geometry/dimension and is not silently equated with it.

---

## 1. Declared models and scope (kept explicit)

Keep W7-D/W8-F strict functional-chart semantics for §3–§4 and W7-G/W8-G §1 models for §2 (finite connected graph `G`, alphabet `{⊥,I,0,1}`, one deterministic symmetric radius-1 rule; 1-SLR code `C⊆{0,1}^{V_s}` of size `2^n`, `d_min≥f+1`, restored in one update after every deletion set `|D|≤f`; P1 = one-step pristine return, implying survival under every adaptive per-epoch campaign by induction). Blocks, partitions, decoders, fault budgets and graph metrics are supplied. Low diameter ≠ dimension; syntactic dependency ≠ effective dependence ≠ realized correlation. The complete-multipartite graph is a declared carrier, not a derived topology.

---

## 2. Coding and repeated-fault results

### 2.1 Complete multipartite count-blind 1-SLR family (all `f≥1`) [D, C]

**Theorem 1 (multipartite parity code and rule `R_f`).** Fix `f≥1`, `m≥2`; let `G=K_{f,f,…,f}` be the complete `m`-partite graph with `m` independent parts of size `f` (`N=fm`), all vertices storage. Let `C_{f,m}⊆{0,1}^N` be the code of configurations constant on each part with an even number of parts equal to `1` (`|C_{f,m}|=2^{m−1}`, capacity `n=m−1` bits). Define the symmetric, count-blind rule `R_f`: bits persist; on a blank self, with `k₁` the number of `1`-valued neighbours, output `1` iff `⌈k₁/f⌉` is odd, else `0`. Then every codeword is restored after every deletion set `|D|≤f` by one update, so P1 and all adaptive repeated campaigns hold. The storage rate is `(m−1)/(fm)→1/f`.

*Proof.* All vertices have the same neighbourhood structure by part: `N(v)=V\setminus\text{part}(v)`, and all `f` vertices of a part have identical neighbours. For `v` in part `p` with pristine part bit `x=b_p`, let `j` be the number of other parts equal to `1`; the pristine number of `1`-neighbours is `t=fj`. If `v∈D`, at most `f−1` further vertices are deleted, so the surviving `1`-neighbour count `b` satisfies `fj−(f−1)≤b≤fj` (and `b=0` if `j=0`). Hence `f(j−1)<b≤fj`, so `⌈b/f⌉=j`; the rule outputs `j mod 2`. Since the total number of active parts is even, `b_p+j≡0 (mod 2)`, so `b_p=j mod 2`, exactly `c_v`. Non-deleted storage bits and inert symbols persist. ∎

*Exact checks [C].* Exhaustive P1 over all codewords and all `|D|≤f` for `(m,f)=(2..6,1)`, `(2..4,2)`, `(2..3,3)`, `(2,4)` (3,556 deletion-vertex checks, all pass); see `results.json["multipartite_countblind_1slr"]`.

*Reading.* For `f=1`, parts have size 1 and `G=K_m`; the code is the even-weight code and `R_1` is the parity rule of W8-G Theorem 5.1 (global optimum `r₂(n,1)=1`, rate `→1`). For `f≥2`, `1/f>1/(f+1)`: a single count-blind symmetric rule on a non-block-separated carrier beats the `1/(f+1)` block-separated/symmetric-clique bound. This settles positively the W7-G/W8-G open question whether cross-block `f=2` cores can beat `1/(f+1)` (here `f=2` rate `1/2`). The carrier has unbounded `Δ=f(m−1)` and diameter 2 for `f≥2` (diameter 1 for `f=1`, where `G=K_m`), so this does **not** give a bounded-degree construction.

**Theorem 2 (upper bound on equal-part complete multipartite carriers) [D].** Let `G=K_{f,…,f}` with `m` parts of size `f≥1`, and let `C` be any binary code that is 1-SLR under a symmetric deterministic radius-1 rule (P1 at least for `D={v}`). Then `|C|≤2^{m−1}`.

*Proof.* For any two vertices `v,v'` in the same part, `N(v)=N(v')=V\setminus\text{part}`; with `D={v}` and `D={v'}`, the neighbour multiset is the same function of the word's coordinates outside the part, and the rule is symmetric with the same arity. Hence `c_v=c_{v'}` for every codeword, so `C⊆{0,1}^m` (part bits). For each part `p`, with `D={v}` at any `v∈p`, the neighbour multiset is determined by the number `k₁` of 1-valued neighbours (zeros determined by arity). Thus there is `φ` with `c_v=φ(k₁)` for every codeword `c` and every part `p`. If codeword part-weight `w` occurs (`1≤w≤m−1`), at a zero part `k₁=fw` forces `φ(fw)=0`, and at a one part `k₁=f(w−1)` forces `φ(f(w−1))=1`. Consecutive weights `w,w+1` contradict each other at input `fw`; weight 0 and weight 1 collide at input `0`; weights `m−1,m` collide at `f(m−1)`. Therefore occurring part-weights contain no two consecutive integers. Pair each vector `b∈{0,1}^m` with `b⊕e_1` (weights differ by 1); at most one of the pair can be a codeword, so `|C|≤2^{m−1}`. ∎

*Checks [C].* Exact DP (and independent brute force for `m≤8`) verifies max binomial-layer union with no consecutive weights equals `2^{m−1}` for `m=1..12`. The rate of Theorem 1 is therefore exactly optimal within the declared equal-part complete multipartite carrier class (`log₂|C|/N=(m−1)/(fm)→1/f`), while `Δ` is unbounded. Whether bounded-`Δ` carriers can achieve `>1/(f+1)` for `f=2` or rate `→1` remains open.

### 2.2 Nonlinear block-separated 1-SLR rate bound [D]

**Theorem 3.** Let a carrier be block-separated: storage vertices `V_s` partitioned into blocks `B_1,…,B_B`, no edges between distinct blocks, non-storage vertices inert. Let `C⊆{0,1}^{V_s}` be any (not necessarily linear) 1-SLR code under any deterministic radius-1 rule. If every block is active (some two codewords differ on it) and has size `s_b≥f+1`, then
`|C|≤∏_b 2^{s_b−f}=2^{N_s−fB}`, hence rate `log₂|C|/N_s≤1−fB/N_s`.
In particular, if every block has `s_b≤Δ+1` then `B≥N_s/(Δ+1)` and rate `≤1−f/(Δ+1)<1`; for `K_{f+1}` blocks rate `≤1/(f+1)`.

*Proof.* Local-support (W7-G Theorem 4.2, valid for arbitrary deterministic rules): if `c,c'` differ at `v` and fewer than `f` neighbours of `v` differ, delete `D={v}∪(N(v)∩supp(c⊕c'))`, `|D|≤f`; the local input at `v` is identical under `c,c'`, contradicting restoration of both. Thus every difference support induces min degree `≥f`. In a block-separated carrier, difference coordinates lie only in storage blocks and have no cross-block storage edges; if a block projection differs, the difference support inside that block is nonempty and induces min degree `≥f`, hence has size `≥f+1`. So each projection `C_b` is a binary code of minimum distance `≥f+1`; the Singleton bound for arbitrary codes gives `|C_b|≤2^{s_b−f}`. Since `C` injects into `∏_b C_b`, the bound follows. ∎

*Reading.* This extends W7-G Cor. 4.4/W8-G Cor. 5.3 to **nonlinear** codes on general block-separated carriers (not only linear or symmetric cliques). Combined with Theorem 1 it shows the block-separated hypothesis is essential: the non-block complete multipartite family achieves rate `1/f>1/(f+1)` with a count-blind rule and a nonlinear/linear parity code. Arbitrary bounded-degree graphs outside block-separated carriers remain `[O]` for nonlinear codes.

### 2.3 Degree-2 bridge interface: all-cells-ported necessity holds only at `f=2` [D, C]

**Declared interface.** Blocks `K_{f+1}`; every connector has degree exactly 2 and is adjacent to exactly two block cells (a bridge); every block cell has at most one external neighbour; connectors have no other neighbours. Pristine state: blocks uniform `x_i`, connectors `I`; P1 for all `|D|≤f`. This is the W8-G bridge interface except that porting need not be total.

**Theorem 4 (port-necessity classification in the bridge interface) [D, C].**
1. (`f=2`) Every block cell must be ported. If an unported block cell `v` exists, deleting `v` in an all-`x` block gives the local multiset `{x,x}` at arity 2; deleting a bridge connector between two `x`-blocks gives the identical local multiset `{x,x}`, but P1 requires output `x` at `v` and `I` at the connector. No symmetric rule can satisfy both.
2. (`f≥3`) Unported block cells are allowed. Define `R_f^{br}`: bits/inert persist; on blank self, if the neighbours contain both `0` and `1`, or no bit, output `I`; else they are all `x∈{0,1}`, with `b` bit neighbours and `n` non-bit neighbours (`I` or `⊥`), output `x` iff `b+n≥3`, else `I`. Then P1 holds for every pristine block-uniform state, every `|D|≤f`, and any porting pattern.
3. (`f=1`) The W8-G bridge rule `R1` (`b=1` outputs the bit, else `I`) also works with unported block cells (`K_2` blocks, degree-2 bridge connectors).

*Proof of (2).* A deleted block cell `v` has `f` internal block neighbours; let `s≤f−1` be its deleted internal neighbours, so it sees `b=f−s≥1` surviving internal bits, all `x`. If `v` is ported, its external connector contributes exactly one non-bit predecessor (intact `I` or deleted `⊥`), so `n=s+1` and `b+n=f+1≥4≥3`; if unported, `n=s` and `b+n=f≥3`. No mixed bits occur, so `R_f^{br}` outputs `x`. A deleted connector has degree 2, so its two neighbours (both block cells) contribute `b+n=2` (each surviving block bit or blank); if both survive with different bits it is mixed and outputs `I`, otherwise `b+n=2<3` or `b=0` and it outputs `I`. Non-deleted bits and inert connectors persist. ∎

*Exact checks [C].* Exhaustive P1 on two-`K_4` blocks with two bridges (`ports=[0,1]`, cells 2,3 unported), `f=3`: 704 checks pass; two-`K_5` blocks, `f=4`: 3,176 checks pass; two-`K_2` with one bridge, `f=1` `R1`: 24 checks pass; explicit `f=2` unported-cell/connector collision recorded (`results.json["bridge_port_necessity"]`). This corrects the overbroad reading of W8-G Cor. 4.5(3) ("all block cells must be ported"): it is exact only at `f=2` in the degree-2 bridge interface. Count-blind rules still cannot achieve `K_{f+1}` on bridge connectors (`t=2<2f` for `f≥2`, W8-G Theorem 4.1); the port-aware arity total `b+n` is what distinguishes block cells from degree-2 connectors for `f≥3`.

---

## 3. Exact tensor optima and sharper counterexamples

### 3.1 Exact optima of the W8-F stutter tensor square [D, C]

Let `S` be the W8-F stutter spec (`R=2`, full masks, actions `a:0→1,1→1` and `e=id`, constant outputs). Recall `W_good` is the singleton-support lossless profile `(2,2)` realization; W8-F showed `W_bad⊗W_bad` fails and `W_good⊗W_good` is strict/exactly synchronized.

**Theorem 5 (tensor exact optima and product non-optimality) [D, C].** `S⊗S` (`R=A=4`, full masks) has exact optima
`P_u^{peak}=P_l^{peak}=2`, `T_u=T_l=4`, `Δ_peak=Δ_total=0`.
Moreover:
(i) the W8-F product `W_good⊗W_good` is strict with profile `(4,4)` (total 8), not tensor-optimal;
(ii) the product of a lossless `(2,1)` witness and a lossless `(1,2)` witness of `S` is strict, exactly synchronized, and has profile `(2,2)` (total 4), attaining the tensor optima.

*Proof.* Any strict realization on `R=4` residuals satisfies `n_0n_1≥4`, so `max(n_0,n_1)≥2` and `n_0+n_1≥⌈2√4⌉=4`. The lab exhibits a strict lossless `(2,2)` witness (`F0=(5,10)`, `F1=(3,12)` in tensor residual bits, 4 reachable pairs, join loss 0), so `P_l^peak≤2, T_l≤4`; combined with the universal bounds and `P_l≥P_u`,`T_l≥T_u` all four optima equal `2` (peak) and `4` (total). The two product profiles follow from the tensor construction and are directly strict-verified (`results.json["tensor_stutter_exact"]`). ∎

*Reading.* This sharpens W8-F's conditional tensor theorem: local common stutter guarantees the synchronized product is a valid strict realization, but even using *peak-optimal* lossless witnesses (`W_good` has `l_peak=2`) the product profile can be far from the tensor optimum (`(4,4)` vs `(2,2)`). Exact tensor optima can be strictly smaller than products of scalar optima and depend on which orientation/profile of optimal witness is composed. The balanced product uses the total-optimal profiles `(2,1)` and `(1,2)` and matches the optimum here.

### 3.2 Constant-map + stutter class: exact grid optima and tensor behavior [D, C]

**Theorem 6 (constant-map-plus-stutter class and tensor products) [D, C].** Let `C₂(R)+e` be the `k=2` all-shared full-mask constant-output spec on `R` residuals with all constant maps `a_j` plus one identity action `e` implemented as local identity. Then under strict semantics
`P_u^{peak}=P_l^{peak}=⌈√R⌉`, `T_u=T_l=min{p+q:pq≥R}=⌈2√R⌉` (zero premium).
Consequently `(C₂(R₁)+e)⊗(C₂(R₂)+e)` has exact optima `⌈√(R₁R₂)⌉` and `min{p+q:pq≥R₁R₂}`, hence zero premium. Exact multiplicativity fails: for `R=2`, `P_l(C₂(2)+e⊗C₂(2)+e)=2<4=P_l^2` and `T_l=4<9=T_l^2`; `R=2` tensor square has exact profile optimum `(2,2)` (peak 2, total 4).

*Proof.* Lower bounds `n_0n_1≥R`, `n_0+n_1≥⌈2√R⌉` apply to all realizations. Upper: choose `p,q≥1` with `pq≥R` and place residuals injectively in a `p×q` grid so every row and column is nonempty (possible for the minimizing pairs and all `p,q` with `q≤R`, `(p−1)q<R`); take row supports for component 0 and column supports for component 1, action `a_j` maps every support to the row/column of `j`, and `e` is the identity on every support. Full masks make the guard hold; the witness is lossless with profile `(p,q)`. Adding the identity action adds no constraint because `e` is enabled everywhere and is local identity in any witness. Tensor contains all constant maps `(a_j,a_j')` and `(e,e)` and is again in this class, so the same exact grid optima apply with `R₁R₂`. ∎

*Checks [C].* Exact strict lossless grid witnesses verified for `(R;p,q)=(2;2,1),(2;1,2),(5;2,3),(5;3,2),(7;2,4),(7;4,2)` (all `pq=R` in these checks; pairs equal `R`); `C₂(2)+e` tensor square `(2,2)` lossless witness verified with 4 pairs, zero join loss. Exact multiplicity values: `R=5` peak `3`, total `5`; `R=7` peak `3`, total `6`.

---

## 4. Bounded R34 output-partition scan and failed routes (preserved)

**Bounded scan [C], [B] (exact finite box only).** Fix the R34 masks and steps (`R=7,A=7`, frozen W8-F core) and scan all `35` output partitions of type `3+4` per component (choose the 3-element class). For each partition compute the minimum valid target-closed cover size (a necessary cover condition for any strict realization). Histogram: `{3:2, 4:4, 5:12, 6:13, 7:4}`. The only partitions with minimum valid cover size 3 are the two R34 output classes `7={0,1,2}` and `25={0,3,4}`. Hence no asymmetric `(3,4)` output-partition variant of the fixed R34 masks/steps preserves both components' minimum cover size 3; with these masks/steps, both components' size-3 covers require the two complementary partitions, so the R34 composite's two lossless orientations remain available and orientation mixing is not broken by output-partition tweaks of this type. This is a bounded statement over 35 partitions of one fixed mask/step table; it is not a claim over all `R=7` specs or all masks/steps. (`results.json["r34_partition_scan_type_3_4"]`; 8th unittest and independent checker re-verify the two winners.)

**One-component connector isolation lemma [D] and bounded filter diagnostic [B].** If an action `c` has `parts[c]={0}` and source set `S(c)={q:c∈m(q)}`, the guard `c∈m(q) ⇔ c∈R^{(0)}_X` plus exact support projection forces every component-0 support `X` to satisfy `X⊆S(c)` or `X∩S(c)=∅`. In particular a one-component connector enabled at a single residual `q*` isolates `{q*}` in component 0 (any comp0 support containing `q*` must equal `{q*}`). This gives a proper-subset non-inert coupling mechanism, but in an ad hoc filter-level diagnostic with R34 masks/steps and `S={0}`, comp0 valid-cover sizes become `{5:7,6:61,7:203}` and lossless-filter pairs include `(6,3)` as minimal (no `(5,3)`), so the constrained unrestricted cover lower bound rises from 3 to 5 and the potential peak/total gap shrinks (e.g. `6−5=1` per `R=7`), not improving `(3/14)/(3/7)`. This diagnostic was ad hoc (not committed/independently verified) and no strict optimum or asymptotic claim is made from it.

**Other failed/impossible routes recorded.**
- `R=4` total premium via unrestricted `(2,2)` is impossible: any strict realization with `n_0n_1=R` is automatically lossless (W6-A product-tight observation; `R_0` is a bijection on boxes), so `Δ_total=0` at `T_u=4`. Nonzero total premium at `R=4` would need `T_l≥6` with unrestricted total ≤5; no candidate was found in a bounded random sample and no theorem is claimed.
- The `(3/14)R`/`(3/7)R` asymptotic ratios are **not improved** here. The R34 partition scan and isolation diagnostic close two natural output/connector orientation-breaking routes without producing a better strict family.
- All inherited finite coding intervals (`r₂(n,4)` at `n=12,15..22,24..29`; `r₂(n,6)` at `n=13..17`; `r₂(5,f)` six bracketed residues) remain open; no new database `[R]` values were queried or re-proved this pass. The W8-G `[R]` Brouwer/codetables records are inherited, not re-proved.

---

## 5. Ledger: proved, finite, bounded, open

| Claim | Status | Evidence |
|---|---|---|
| Complete multipartite `K_{f,…,f}` even-parity part code with `R_f`: 1-SLR/P1 all `f≥1`, size `2^{m−1}`, rate `(m−1)/(fm)→1/f` | theorem + exhaustive small checks | `[D]` Thm 1; `[C]` 3,556 checks |
| Any 1-SLR code under symmetric rule on equal-part complete multipartite `K_{f,…,f}` has `|C|≤2^{m−1}` | exact upper-bound theorem | `[D]` Thm 2; `[C]` layer DP |
| `f≥2` count-blind symmetric rate `1/f>1/(f+1)` on non-block dense carrier; `f=2` rate `1/2` | theorem/corollary | `[D]` Thm 1; `[C]` |
| Any nonlinear 1-SLR code on block-separated carrier: `|C|≤2^{N_s−fB}`; bounded-degree rate `<1`; `K_{f+1}` rate `≤1/(f+1)` | theorem | `[D]` Thm 3 |
| Degree-2 bridge interface: all-cells-ported necessary only at `f=2`; rule `R_f^{br}` works with unported cells for all `f≥3`; `R1` f=1 | classification theorem + exhaustive checks | `[D]` Thm 4; `[C]` 704+3,176+24 checks; collision |
| `S⊗S` exact `P_u=P_l=2,T_u=T_l=4`; `W_good⊗W_good` profile `(4,4)`; balanced product `(2,1)⊗(1,2)→(2,2)` exact | exact theorem + checks | `[D]` Thm 5; `[C]` |
| `C₂(R)+e` exact grid optima `(⌈√R⌉,⌈2√R⌉)`, zero premium; tensor products same; exact multiplicity fails | theorem + checks | `[D]` Thm 6; `[C]` `R=2,5,7` |
| R34 masks/steps, all 35 `(3,4)` partitions: only two R34 classes have min valid-cover size 3 | bounded exact scan `[B]` | `[C]` histogram `{3:2,4:4,5:12,6:13,7:4}` |
| One-component connector isolation lemma | theorem | `[D]` §4 |
| R34 isolation filter diagnostic (`S={0}` cover sizes `{5:7,6:61,7:203}`) | ad hoc bounded filter `[B]` | §4; not committed |
| Improve `(3/14)R`/`(3/7)R` ratio; `k≥3` lossless; action/output cost global optima; exact tensor optima for R34/tensor powers | **open** | §0/§4 |
| Exact `r₂(n,4)`/`r₂(n,6)`, exact growing-`f` constants beyond W8-G; general nonlinear bounded-degree non-block 1-SLR rate; coding-optimal uniform rule rate→1 | **open** | inherited W8-G `[O]` |
| Bounded-degree nonlinear 1-SLR rate `>1/(f+1)` for `f=2` | **open** (Thm 1 has unbounded `Δ`) | — |

---

## 6. Prior art / external sources

No new external primary source or database record was read in this pass (timeboxed to the exact internal/lab results above). Inherited W8-G records (`[R]` Brouwer table, `codetables.de`, Error Correction Zoo, Guruswami notes; Gács boundary `[A]`) are unchanged and not re-proved here. The complete-multipartite count-blind code is a standard-looking parity/repetition construction combined with a local rule; **no novelty or priority claim is made** and a primary-source search for local-repair/availability-code or distributed local-rule overlap remains a residual task. No physical, curvature, quantum-gravity, dimension, geometry, selection, agency or universal 1D-impossibility claim is made.

---

## 7. Files and exact commands

**Created (only these; no prior files modified; no commit):**
- `notes/computation_as_spacetime/wave9/W9-F_premium_coding.md` (this note)
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/_w7d_core.py` (verbatim copy of frozen W8-F core)
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/_w8f_lib.py` (verbatim copy of frozen W8-F helper)
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/w9f_lib.py`
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/experiment.py`
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/independent_check.py`
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/tests/test_w9f.py`
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/README.md`
- `experiments/computation_as_spacetime/wave9/W9_F_premium_coding/results.json` (generated)

**Commands run (repo root, explicit timeouts):**
```bash
timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/experiment.py
timeout 120 python3 experiments/computation_as_spacetime/wave9/W9_F_premium_coding/independent_check.py
timeout 180 python3 -m unittest experiments/computation_as_spacetime/wave9/W9_F_premium_coding/tests/test_w9f.py -v
git diff --cached --name-only
```
Observed: experiment `{"all_checks_ok": true, "sha256": "d7db137dc77ca7c981da263f478280d069cf30e12648a84f04a8a27eb48256bc", "bytes": 6499}`; written `results.json` SHA-256 `d5c4b84c618a47609b4544e4bab6afe7c33f8f8f057a7ac2d3fa8dad2209a10f`; independent checker `{"ok": true, "checks": 20, "failures": []}`; unittest `Ran 8 tests ... OK`; `git diff --cached --name-only` empty. (Working tree also contains other lanes' concurrent Wave-9 untracked/modified files, not touched by this pass.)

---

## 8. Residual risks, limits, unresolved

1. **Dense carrier/degree.** Theorem 1's family has `Δ=f(m−1)` growing with `m` and diameter 2 for `f≥2` (diameter 1 for `f=1`); `1/f` rate does not establish bounded-degree achievability or emergent geometry. Bounded-degree nonlinear 1-SLR rate for `f≥2` remains open.
2. **Class scope.** Theorem 2 upper bound is for equal-part complete multipartite carriers under symmetric rules; unequal parts/other graphs may differ. Theorem 3 is block-separated only; non-block graphs remain open. Theorem 4 is the degree-2 bridge interface only (connectors may not have extra inert neighbours).
3. **Finite checks.** Multipartite P1 exhaustive checks cover listed small `(m,f)` only; the all-`f,m` guarantee is the analytic induction in Theorem 1. Bridge P1 checks cover the declared finite two-block carriers; analytic proof covers declared interface. R34 partition scan is bounded to 35 `(3,4)` partitions of fixed R34 masks/steps. The R34 one-sided isolation diagnostic is ad hoc/filter-level only and not committed/independently verified.
4. **Premium.** `(3/14)R`/`(3/7)R` are not improved; `k≥3` lossless, proper-subset non-inert strict optima, global action/transition/incidence cost optima, and exact tensor optima of R34/tensor powers remain open. Tensor exact optima proven only for the W8-F stutter spec and the constant-map+stutter class.
5. **Coding database/open items.** No new `[R]` database/codetables reads this pass; inherited W8-G intervals and growing-`f` constants remain open and database records are not re-proved. No external novelty search was performed; no novelty claim.
6. **Overall program.** Not completed; no physical/geometry/quantum-gravity/dimension/agency/selection claim.

*No other files were created or modified by this pass; no commit; no staged files. No physical, curvature, quantum-gravity, agency, selection or universal 1D-impossibility claim is made.*
