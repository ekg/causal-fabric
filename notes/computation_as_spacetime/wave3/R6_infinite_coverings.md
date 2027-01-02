# R6 — Infinite / locally finite causal fabrics, finite-witness vs cofinal obstructions, covering twins and causal horizons

*Wave 3 research note, Computation as Spacetime. Evidence labels: `[E]` exact finite computation recorded in `experiments/computation_as_spacetime/wave3/R6_infinite_obstructions/results.json`; `[H]` exact finite check in code / independent recomputation check; `[S]` explicit symbolic statement with algebraic certificate (not a machine-checked infinite proof); `[P]` primary source read. No physical, relativity, quantum-gravity, dimensionality or novelty claim.*

## Orientation record (per `DIRECTION.md`)

1. **Conceptual question.** Wave-3 priority 3 presses finite-witness obstruction results beyond finite-valued finitary CSPs, toward rooted/non-hereditary families, infinite local state, maximality/cofinal constraints and operator-valued sections. Priority 6 adds acyclic conflict-fabric covering/fibration twins. The operational question: what do locally finite and covering fabrics separate, and what is invisible to a passive rooted causal past?
2. **Alternatives and assumptions.** (a) Local finiteness + finite-domain finitary constraints force finite witnesses; (b) infinite local state or an infinitary cofinal condition admits only cofinal/infinite-witness obstruction; (c) covering twins share every rooted past view while differing globally (event count, maximal events, configurations); (d) two fabrics can share every finite-stage past view yet differ only beyond an unobservable horizon. Fabrics are finite/symbolic posets and acyclic conflict fabrics; no global clock, metric, lattice or dimension is assumed.
3. **Advance / boundary / failure.** Advance: 9-family locally-finite window table with exact symbolic certificates `[E,S]`; exact triangle/odd-cycle finite witnesses `[E]`; two explicit escapes from finite-witness compactness (`N`-valued decrement and cofinal `FIN` on `2^N`) `[E,S]`; exact 2-/3-sheet acyclic conflict-fabric covers of the diamond with identical rooted past views and independent bijection witnesses `[E]`; horizon-limit pairs and depth-truncated past view classes `[E,S]`. Boundary: finite-domain finitary class obeys Cowen's CCT `[P]`, while infinite local domain and cofinal conditions escape it; passive past views cannot read future horizon. Failure: treating finite windows as proofs of infinite claims, or cover twins as physically distinct spacetimes.
4. **Avoiding proxy progress.** Family and check counts are not progress. Load-bearing content is the exact separations, exhaustive enumerations, algebraic certificates, and explicit controls (twisted view map rejected; no global configuration; boundary artifact in finite tree truncation).
5. **Unresolved.** Infinite statuses are symbolic; `P_fin_N` is countable, directed, past-finite and cofinally chained, showing the usual finite-domain compactness route fails without a cofinal obstruction. The stored cover conflict relation is oriented/asymmetric (see caveat). Whether cofinal obstructions admit a resource-indexed finite-witness hierarchy beyond the `FIN` example is open.

## Exact results `[E]`

`r6_infinite_obstructions.py` (stdlib only; deterministic) writes `results.json`
(SHA-256 `64153be3b03ba1488620a8efb23f1fed20a90c6f9855fb74c1b95e4455c0d694`,
27,387 bytes); 10 independent checks all passed `[H]`.

### 1. Locally finite / infinite-family separations

Windows `N=5,7,9` (`P_fin_N`: `3,4,5`), exact poset metrics (n, relations, links, max interval, max cover valency, max comparability degree):

| family | N=5/P_fin=3 row | symbolic `[S]` |
|---|---|---|
| `N_chain` | 5, 10, 4, 5, 2, 4 | LF, PF; every interval finite but comparability degree unbounded; no terminal event |
| `Z_chain` | 11, 55, 10, 11, 2, 10 | LF not PF; infinite past and future for every element |
| `N_with_top` | 6, 15, 5, 6, 2, 5 | not LF; terminal limit `T` above all `n`, no immediate predecessor in limit |
| `parallel_fan` | 7, 11, 10, 7, 5, 6 | not LF; covers generate order; cover valency unbounded |
| `merged_binary_tree` | 65, 323, 96, 65, 33, 64 | not LF; bounded cover valency; `[x,y]` infinite |
| `infinite_antichain` | 5, 0, 0, 0, 0, 0 | LF, PF; no influence |
| `infinite_fence` | 11, 10, 10, 2, 2, 2 | LF, PF, connected, bounded valency/comparability, height 2, no infinite chain |
| `N_x_N_product` | 25, 200, 40, 25, 4, 24 | LF, PF; past size `(i+1)(j+1)-1` unbounded; width unbounded |
| `P_fin_N` | 8, 19, 12, 8, 3, 7 | LF, PF, countable directed, cofinal chain |

Separations: cover-generation does not imply LF (`parallel_fan`);
bounded cover valency does not imply LF (`merged_binary_tree`); LF does not
imply PF (`Z_chain`); LF+PF+bounded valency does not imply an infinite chain
or unbounded width (`infinite_fence`); past sizes can be incommensurable
(`N_x_N_product`). Parallel-fan cover closure equals the order on all three
windows and `[x,y]` sizes are `7,9,11`. Merged-tree finite windows show the
truncation artifact: `y`'s lower links are `b` plus all `2^d` boundary leaves
(depth 1: `b,t0,t1`), while `b`'s only lower link is `x`; in the infinite tree
`y` has unique lower link `b`.

### 2. Finite witnesses and their escape

- **Triangle** on binary domains: 8 subsets checked, exactly `[0,1,2]`
  unsatisfiable; minimal unsat size 1 `[E]`.
- **Odd cycles** length 4, 6, 8 (odd cycle of `!=` plus equality): one minimal
  unsat witness equal to the whole cycle in each case; no smaller finite
  witness `[E]`. This matches Cowen's CCT for finitary constraints over finite
  domains `[P]`.
- **Decrement counter** `q_{n+1}=q_n-1` on `N`: windows with 2–10 edges, every
  finite subset satisfiable, no global assignment (`q0 < N` fails, `q0 = N`
  succeeds, valuation unique given `q0`) `[E,S]`.
- **Cofinal `FIN`**: local `x_n = 1` plus finiteness condition. Windows
  `N=3,5,7` verify `15,63,255` proper subsets all satisfiable; `FIN_c`
  satisfiable iff `c >= N`; globally `{n: x_n=1}` is infinite so no section
  exists `[E,S]`. No finite witness exists; the obstruction is cofinal.

### 3. Covering / fibration twins of the diamond `[E]`

Base diamond: 4 events, 6 configurations, past-view codes
`a=(1,(),())`, `b=c=(2,(0,),(0,))`, `d=(4,(0,0,0,0,0,0),(0,0,0,0,0,0))`.

| cover | events | causal rels | conflict pairs | configs | maximal events |
|---|---:|---:|---:|---:|---:|
| 2-sheet | 8 | 10 | 16 | 11 | 2 |
| 3-sheet | 12 | 15 | 48 | 16 | 3 |

All rooted past views equal the base image; independent explicit bijection
witness passes for every event; fibres all size 2/3; configuration count
`1 + sheets*(|Con(base)|-1)` = 11/16 recomputed by brute force; twisted map
`(0,d)->a` rejected; no configuration contains all events yet every event is
in some configuration (11 total). Cover construction follows only the
definitional notion of fibration/covering (unique lifting; covering =
fibration + opfibration) from Boldi–Vigna `[P]`; no graph theorem is
transferred. Covering-view motivation from Krebs–Verbitsky `[P]` (their
`C_6` covers `C_3`, infinite path is universal cover of both).

**Caveat (exact committed flag).** `conflict_hereditary = False` for both
covers because the stored `conflict` set keeps only oriented pairs
`((i,x),(j,y))` with `i<j`; the checker requires symmetry, while
`conflict_free_downsets` symmetrizes internally. This is a representation
artifact, not a claim that the intended cross-sheet conflict fails heredity.

### 4. Causal-horizon limits `[E,S]`

Finite extension pairs `C2..C6` at the same endpoint have identical past views
in all 5 pairs, past sizes `2,3,4,5,6`, outside-horizon 0 vs 1. The infinite ray
`(N,<)` matches the finite chain endpoint view at every `n=2..6`; the finite
fabric has a terminal event, the ray does not. Depth-truncated past view
classes for `h=0..4`: `C4@3` 1, `C5@3` 1, `fan@y` 2, `crownC8@max0` 2.
Passive past observation cannot distinguish future continuation; horizon
bounds are limits on what any past-only view can certify.

## Primary sources read `[P]`

- R. Cowen, *A compactness theorem for infinite constraint satisfaction*,
  Reports on Mathematical Logic 32 (1998), 97–107. Theorem 3.1 (p. 99): CCT
  for finitary constraints over finite domains; Theorem 3.5 (p. 101): CCT
  implies BPI. <https://rml.tcs.uj.edu.pl/rml-32/cowen.pdf>.
- A. Krebs and O. Verbitsky, *Universal covers, color refinement, and
  two-variable counting logic: Lower bounds for the depth*, LICS 2015,
  689–700; arXiv:1407.3175v2. Sec. 2.1 `U_x(G)`; Lemma 2.1 (cover of tree is
  iso); Lemma 2.7 (depth `2n-1` suffices for connected graphs on `<= n`
  vertices); Fig. 1 caption.
- S. Surya, *The causal set approach to quantum gravity*, Living Reviews in
  Relativity 22 (2019); arXiv:1903.11544v2. Causal set = locally finite poset
  (every order interval finite); Sec. 6.1 past-finite `Omega_g`.
- P. Boldi and S. Vigna, *Fibrations of graphs*, Discrete Mathematics 243
  (2002), 21–66. Fibration = unique lifting along fibres; covering = fibration
  + opfibration.

## Scope

Exact finite computations cover all table rows and checks; infinite statuses
are symbolic and backed by explicit certificates, not finite approximation.
No physical, quantum-gravity, dimensional or agency claim is made. The
TypeError repair (`key=str` in `downset`/`interval`, `(str,str)` key in
`covers`) preserved exact set semantics and only changed sorting order; see
lane `README.md` for the fix record.
