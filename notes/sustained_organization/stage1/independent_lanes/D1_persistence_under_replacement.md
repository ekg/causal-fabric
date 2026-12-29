# D1 — Persistence under replacement: formal replacement, substitution, re-encoding

Lane: independent adversarial dialectic, Stage 1 (design notes only; no computation run).
Labels per context.md: *proved* (elementary here), *classical* (standard, refs for lane 4),
*conjectural*, *refuted*. Evidence class: exact GF(2)/integer algebra, hand-checkable; no SVD.

## 1. Objects, vocabulary, and what "preserves function" means

- **Port signature**: `sig(C) = (P_in, P_out)`, labeled past/future ports; port `p` has
  alphabet `D_p` with `d_p = 2^{w_p}` (Boolean) or Hilbert space `C^{d_p}` (tensor).
- **Transducer** `T`: exact relation `T ⊆ ∏P_in × ∏P_out`, i.e. 0/1 matrix
  `M_T ∈ GF(2)^{|in|×|out|}` or amplitude tensor `Ψ_T`. The context's `T_F` (`y = F(x)`,
  unnormalized, `|T_F| = 2^N`) is a function-graph special case.
- **Context** `K`: transducer with a hole; `K[C]` contracts `C` along some ports and exposes
  the rest; `sig(K[C])` is set by `K`.
- **Context class** `𝒞`: the declared probes allowed to test a replacement (all linear
  contexts; nearest-neighbor causal contexts; observer-limited contexts reading a port subset).
- **Free-op group** `G`: declared boundary re-encodings — Boolean linear
  `G = GL(d_in, GF(2)) × GL(d_out, GF(2))`; nonlinear: local bijections; static convention of
  context.md: arbitrary invertible local linear maps on parties.

Everything below is relative to `(sig, 𝒞, G)`; without that triple "replacement preserves
function" is undefined (F1).

## 2. Replacement / substitution / re-encoding operations

Six distinct operations; only R1–R3 are lossless by construction.

- **R1 Gauge / local re-encoding.** Replace `M_T` by `g_out M_T g_in^{-1}` for
  `g = (g_in, g_out) ∈ G` (tensor: `(g_out ⊗ g_in) Ψ_T`). Bijective on the orbit; preserves
  all flattening ranks (§4). Lossless.
- **R2 Renaming.** Relabel ports/wires. Pure syntax; lossless; zero cost.
- **R3 Port bundling / splitting (product regrouping).** `p1, p2 ↦ D_{p1} × D_{p2}` (or split
  `D_p ≅ D_a × D_b`). Lossless *iff* the grouping is a full product bijection: the relation is
  unchanged but the signature changes. A non-product grouping ("first parity bit, rest")
  merges adversarial bits: not lossless. Formal home of the port-bundling objection (F5).
- **R4 Component substitution.** Replace sub-transducer `C` by `C'` of equal signature inside
  `K`; compare `K[C]` with `K[C']`. Lossless if `C' ∈ G·C`; otherwise collapsive (§3).
- **R5 Internalization / externalization.** Hide an internal wire (existential sum / partial
  trace) or expose one. Changes `sig`; never lossless in general (this is what separates
  internal realization from role, F4).
- **R6 Restriction / non-invertible local map** (pin an input to 0, discard an output bit,
  reset, measure-and-discard). *Outside* the static free class of context.md; canonical cause
  of collapse and of rank drops.

R1, R2 are invertible; R3 invertible iff product; R4 is the object of study; R5, R6 are the
non-invertible moves and must always be labelled as such.

## 3. Persistence of function and role

Define `C ~_𝒞 C'` iff for all `K ∈ 𝒞` (compatible boundary convention), `K[C] = K[C']` in
the same signature.

- **Token persistence** (no boundary gauge): `C' = C` as tables. Sufficient for `~_𝒞` under
  every `𝒞`; not necessary once boundary gauge is free.
- **Lossless implementation change**: `C' = g·C` for some `g ∈ G` absorbed at the boundary.
  Then `C ~_𝒞 C'` for every `𝒞`.
- **Behavioral persistence (role)**: `C ~_𝒞 C'` with *no* gauge relation required. Strictly
  weaker than lossless whenever `𝒞` is restricted.
- **Collapse**: `C ≁_G C'` but `C ~_𝒞 C'` — a structural distinction that exists at the
  boundary yet is invisible to `𝒞`. Collapse is not "different": it is a ternary relation
  (difference, context class, observer).
- **Role under substitution**: fix a finite menu `ℛ` of allowed realizations. Role persists
  iff `C, C' ∈ ℛ` with the same intended role satisfy `C ~_𝒞 C'`. Role *information* persists
  iff `role ↦ ~_𝒞-class` is injective on `ℛ`.

Three boundary conventions must be named in every claim: (i) all contexts, gauge not free →
token equality; (ii) all contexts, gauge free → gauge orbit `G·C`; (iii) restricted contexts →
coarser quotient in which a gauge orbit need not be a class.

## 4. Minimal invariants

For a component with declared signature and declared party grouping:

- **Cut-flattening ranks.** For each bipartition `A | B` of the *declared* ports, the rank of
  the flattened `M_T`/`Ψ_T` over GF(2)/rationals/`C`. Invariant under R1 within each side and
  under R2. For the calibration ring: the three cuts `A|BC`, `B|AC`, `C|AB`. Exact integer.
- **Total rank** (`P_in | P_out`). For two-party linear maps over GF(2) or `C`, rank is a
  **complete** invariant of `G`-orbits: `M' = g_out M g_in^{-1}` iff `rank M' = rank M`.
  *Proved* (Gaussian canonical form `diag(I_r, 0)`).
- **Tensor rank** (product-term number, ≥3 parties): invariant under invertible local maps
  (each product term stays a product term; apply the inverse). Incomplete but separating:
  GHZ rank 2, W rank 3.
- **Exact `G`-orbit** (the minimal complete invariant). When `G` is finite this is computable
  exactly: `d = 2` over GF(2) gives `|GL(2,2)| = 6`, so `6^3 = 216` group elements on a
  64-dim space (deferred to lane 8, not run here).
- **Cost quantities** (internal wire count, internal dimension, depth, number of non-invertible
  ports): not role invariants at all; need an explicit cost functional (F4).

Incompleteness witnesses needed to avoid false collapse claims: *cut ranks are not complete*
and *support is not a role* (E2, E4, E5).

## 5. Exact finite examples (two encodings each)

Rows = future outputs, columns = past inputs; `⊕` = XOR; exact GF(2)/C entries.

**E1 — lossless change vs genuine collapse (2-party linear, GF(2)).**
`C1: y = A x`, `A = [[0,1],[1,1]]`, `det A = 1`, rank 2. Encoding 2: `y' = B y`,
`B = [[1,1],[0,1]]`, `det B = 1`, so `A' = B A = [[1,0],[1,1]]`, rank 2. Since `A' = B A`,
this is R1 with `g = (I, B) ∈ G`: lossless, same role in every context, identical cut rank (2).
Contrast `C_low: y = [[1,0],[0,0]] x`, rank 1: never `G`-related to `A` (rank differs), so no
sequence of R1–R3 maps one to the other; substitution `C1 → C_low` has collapsed one bit of
dependence, detected by the context exposing `y1`. *Proved by hand, exact GF(2).*

**E2 — every cut looks identical, yet the encodings are inequivalent (3-party, C).**
`GHZ = |000> + |111>`, `W = |100> + |010> + |001>`. Flattening ranks:
GHZ `(A|BC, B|AC, C|AB) = (2,2,2)`; W `= (2,2,2)` (e.g. `A|BC` of W has rows `[0,1,1,0]`
and `[1,0,0,0]`, independent). Tensor rank: GHZ = 2, W = 3 (*classical*, Dür–Vidal–Cirac
2000; hand-check here). Hence no invertible local map sends GHZ to W, so a substitution
GHZ → W verified only by all cut ranks would be mislabelled lossless: coarse invariants
match, the `G`-orbit does not. This is the project's "every cut identical, multipartite
dependence still differs" claim in smallest exact form.

**E3 — collapse is context-relative (2-party Boolean, GF(2)).**
`C_id: (x0,x1) ↦ (x0,x1)`, `M = I_2`, rank 2; `C_copy: (x0,x1) ↦ (x0,x0)`,
`M = [[1,0],[1,0]]`, rank 1. Full context class: separated by the context exposing `y1`.
Observer-limited `𝒞₁` (only `y0` read): both give `y0 = x0`, so `C_id ~_{𝒞₁} C_copy`.
The same pair is collapsed under `𝒞₁` and distinct under the full class: collapse belongs to
the triple, not the pair. *Proved.*

**E4 — same support, different rank (bipartite, C).**
`M_1 = [[1,1],[1,1]]` (rank 1) vs `M_2 = [[1,1],[1,-1]]` (rank 2): identical support (all
four entries nonzero), different rank, not `G`-equivalent. Refutes any "dependency pattern /
support picture determines the role" invariant. *Proved.*

**E5 — port bundling changes the rank profile (bundling objection, exact).**
Party `A = (a1, a2)` with `d_A = 4` (two 1-bit wires), party `B` with `d_B = 2`; relation
`T = (|00> + |11>)_{a1a2} |0>_B`. Declared grouping `A | B`: coefficient matrix rows
`a ∈ {0,1}²`, one column (`b = 0`), every nonzero row in the same column → rank **1**. Split
`a1 | a2 B`: rows `a1`, columns `(a2, b)`; `a1 = 0` → `(a2=0,b=0)`, `a1 = 1` →
`(a2=1,b=0)`; two independent rows → rank **2**. Same physical relation, two declared
signatures, different profiles (1 vs 2). Cut-rank claims must carry their grouping or be
reported over all declared groupings. *Proved.*

## 6. Measure/metric proposals and their counterexamples

- **M1 exact persistence predicate.** `Pers_𝒞(C, C') = 1[∀K ∈ 𝒞 : K[C] = K[C']]`, exact
  GF(2)/integer comparison. Objective baseline. *Counterexample to sampling:* E3 needs the
  context reading `y1`; a sampled context menu that hides `y1` reports persistence 1 for a
  rank-2/rank-1 pair. Sampling cannot certify; report the explicit separating family.
- **M2 gauge distance.** `d_G(C, C') = min_{g ∈ G} |entries disagreeing between C and g·C'|`,
  exact integer; 0 iff lossless up to gauge in the same signature. *Counterexample to
  un-minimized distance:* raw Hamming distance on coefficient tables is basis-dependent
  (E1's `A` vs `A'` disagree in 3 of 4 entries while lossless). For infinite `G` use canonical
  forms, not sampling.
- **M3 rank profile / cut ranks.** Tuple of declared-cut flattening ranks plus total rank;
  exact GF(2) or rational rank. Valid *refutation certificate*: differing profiles forbid
  lossless equivalence (E1, E4). *Counterexample to completeness:* E2 (GHZ/W) and E5 (grouping
  changes the profile). Never a confirmation of equivalence.
- **M4 role-count baseline.** Fix finite menu `ℛ` and class `𝒞`; count `~_𝒞` classes (or the
  smallest context family separating them). *Counterexample:* the count depends on `ℛ` and
  `𝒞`; internal gauge gadgets inflate it (an R1 re-encoding of an *internal* wire yields a new
  menu element with the same role), and a minimal separating family is not unique. Report the
  explicit pair (classes, one separating family), not a scalar.
- **M5 collapse detector by rank drop.** Declare collapse when some `K` has
  `rank K[C'] < rank K[C]` (or reverse). Works for E1/E3. *Counterexample to reading it as
  cost improvement:* R5 internalization changes internal dimension and wire count with no
  rank change at all, and a smaller same-rank realization is a cost difference, not a
  collapse (F4).

Recommendation: use M1 or M2 as the role criterion, M3 as a cheap necessary test with the
E2/E5 caveats, never a single scalar — consistent with context.md's rule against vague scalars.

## 7. Findings, Surprises, Open questions

**Findings.**
- F1 (*proved*): persistence is a triple `(component, context class, free-op group)`, not a
  property of a component; E3 is the minimal witness.
- F2 (*proved*; E2 classical): two-party linear static-free orbit = rank (complete); for three
  parties all declared cut ranks are necessary but not sufficient (E2, E5).
- F3 (*proved*): R1/R2/R3(product) never change a declared-cut flattening rank, so a rank drop
  certifies a non-lossless change; the converse fails (E2).
- F4 (*proved*, definitional): internal resource differences (extra wires, depth, internal
  dimension) are invisible to every external `K`; role persistence says nothing about them, so
  any "cheaper equivalent replacement" needs a separate cost model.
- F5 (*proved*, E5): every cut-rank statement is relative to a declared port grouping; the
  port-bundling objection is real and formalized — splitting `(x_i, y_i)` into separate ports
  can change the profile of the same relation.

**Surprises.**
- S1 (*proved*): "lossless implementation change" (gauge) and "behavioral persistence" (role)
  can be strictly different, and the gap is exactly what a restricted observer class sees.
- S2 (*classical*): the canonical witness separating "every cut looks identical" from
  "multipartite structure differs" (GHZ vs W) is precisely the counterexample needed here —
  the central bet and this persistence problem are the same obstruction, in smallest exact form.
- S3 (*proved*, E5): party grouping hides or reveals rank; the number of available cuts is a
  property of the declared port signature, not of the physics, which constrains how the
  calibration convention (A/B/C = `(x_i, y_i)`) may be quoted.

**Open questions.**
- Q1: complete `G`-orbit classification of three-party linear tensors over GF(2), `d = 2`
  (216 group elements, 64-dim space); is the orbit table small, and does each distinction
  correspond to a natural operational task? (lane-8 finite experiment)
- Q2: fix the exact restricted context class `𝒞` for the replacement lane (port-subset
  observers; nearest-neighbor causal access only) and characterize visible distinctions: is
  there a finite canonical separating family, and how does its size scale?
- Q3: is any invariant of a relation invariant under *all* regroupings of the same physical
  ports (not just declared ones)? If only trivial ones (support size, full matrix rank)
  survive, the declared-grouping discipline (F5) is forced.
- Q4: in the calibration ring (3 cells, local dim 4, rules 90/102/170), find by exact
  enumeration a pair of rules with identical declared cut-rank profiles and no
  local-invertible map between them — the GHZ/W phenomenon realised in the classically-stated
  Boolean dynamics; this would move S2 from *classical* to *proved in the calibration model*.

Label summary: E1, E3, E4, E5 and F1–F5 are proved by hand here (elementary, exact GF(2)/C);
E2's tensor-rank values are classical; Q1 and Q4 are *conjectural* until lane 8 computes them.
Nothing here is independently reproduced yet.
