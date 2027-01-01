# Report — Round 2 Program C1 blinded homogeneous pair-rule search

*2027-01-01. Governing question: `DIRECTION.md`; program C of
`notes/spontaneous_organization/round2/orientation.md`. Additive artifacts
under `experiments/spontaneous_organization/round2/c_autonomous_discovery/c1_rule_search/`.
No audit loop; one pre-registered exact run plus a lean contract test.*

## What was run

The outstanding blinded homogeneous-world rule search is implemented as three
separate role files: `generator.py` (G), `observer.py` (M, stdlib-only, reads
public cards only), and `evaluator.py` (E, independent truth + scoring). G
enumerates all 360 swap-equivariant binary pair kernels with declared outcome weights in {0,1/2,1} (H360,
strictly containing the 36-rule G36 family), splits 90 rules out by an
outcome-independent SHA256 ordering, and writes anonymous public world cards
(no rule names, roots, target shapes, privileged sites, roles or outcome labels).
M reconstructs the declared pair-event semantics, quotients exactly by
`Aut(E) × G_Q` via strong lumpability, and commits exact rational predictions
for 576 query/control cards. E reimplements the rule class and quotient
independently (combinatorial count-orbit quotient for `K_n`, orbit enumeration
for `C_n`), verifies the split/public cards, scores every committed field, and
runs the exhaustive prevalence summary and controls over n=4..8.

## Exact results

- **Out-of-sample score:** 576/576 query/control worlds exact; 33,408/33,408
  pre-registered fields match; 0 mismatches. All six controls PASS. Source
  audit: stdlib-only observer, 0 forbidden references/hits; public leak check
  clean; deterministic regeneration match `True`.
- **Exact checks:** 2,106 complete-graph quotient evaluations, 2,106 cycle
  quotient evaluations, 1,038 complement-lumpability checks, 13,964 exact
  complete-graph orbit spatial-order-zero checks; H360 row-sum and
  swap-equivariance violations 0; 360/360 kernels distinct; 24/360
  complement-symmetric (6/36 in G36).
- **Prevalence, n=6 (`iid_uniform` / `all0`):**
  - `K_6`: iid active-heterogeneous 284 (263 nonuniform stationary, 21 uniform
    stationary), frozen-only 76; all0 active-heterogeneous 262 (253/9),
    frozen-only 98. Complete-graph expected spatial order is **exactly 0/1 in
    every world** (284/284 active have zero spatial order).
  - `C_6`: iid active-heterogeneous positive/negative/zero = 112/98/53,
    frozen-only 97 (31 frozen-positive, 66 frozen-zero), nonuniform active 242;
    all0 active pos/neg/zero = 110/102/29, frozen-only 119 (26 frozen-positive,
    93 frozen-zero), nonuniform active 232.
  - No active homogeneous SCC occurs in any H360 world at any tested n.
  - Parity effect: odd-cycle `iid_uniform` gives active pos/neg/zero =
    131/98/55 and frozen-only 76 (n=5,7), versus 112/98/53 and 97 at even
    n=4,6,8; complete all0 n=5,7 gives 266 active / 94 frozen versus 262/98 at
    even n. Finite-n parity effect, not an asymptotic claim.
  - G36 subset n=6 `K_6` iid: 23 active-heterogeneous (20 nonuniform, 3
    uniform), 13 frozen-only; `C_6` iid: active 7 pos/4 neg/9 zero, frozen 7
    pos/9 zero. H360\G36 adds 261/63 active/frozen on `K_6` and 105/94/44 active
    pos/neg/zero on `C_6`.
- **Controls (exact):** identity is frozen-only everywhere, with active
  probability 0 and expected spatial order 0; from iid uniform `K_6` its
  stationary distribution is uniform (TV=0) yet frozen (76 frozen-only rules
  include this). `random_reset` has one sink SCC, active-heterogeneous
  probability 1/1, exact stationary TV=0, expected spatial order 0, expected
  disagreement 1/2. Voter has one sink SCC of frozen homogeneous consensus,
  expected disagreement 0. `constant0` is deterministic consensus extinction.
  `split_anti` (G36 XX-stay) on `K_6` is active-heterogeneous with expected
  spatial order 0 and disagreement 5/9; on even `C_6` it is frozen
  heterogeneous with expected spatial order 2/5; on odd `C_5` it is active
  heterogeneous with spatial order 1/5 (quotient macro-frozen 1/1).
- **Representative discovered rule:** `H360:e0=1:e1=2:mix=1` (00→11, 11→split,
  mixed→11) has a single active heterogeneous SCC on both fabrics; on `K_6`
  spatial order 0, TV 32979/69856, heterogeneity mass 7533/8732; on `C_6`
  active spatial order 28803/1160243, TV 2575765/5303968, heterogeneity mass
  143458/165749. It is a simple local rule found by exhaustive search with no
  target-shape term; it is persistent coexistence/anti-alignment, not
  self-maintenance or cumulative organization.

## Interpretation and boundaries

The search does not produce rootless, target-free self-maintaining or
cumulative organization in this simple pair-event class. Persistent active
heterogeneity is common (284/360 on K6 iid), but on `K_6` it has zero spatial
order and no role structure; on `C_6` positive/negative spatial order is a
minority regime driven by supplied ring adjacency and pair anti-alignment /
clustering. `K_n` and `C_n` are matched on n, alphabet, rule-table budget and
uniform pair-event law, but not on edge count (`n(n-1)/2` vs `n`); the
complete-vs-cycle contrast therefore includes interaction structure and event
count, and neither graph is generated. Frozen heterogeneous states (e.g. `H360:e0=0:e1=1:mix=2`, which
absorbs on the ring from iid uniform to no-adjacent-1 configurations with
spatial order 7/144 at n=6) are static, not self-maintaining; from all0 the
same rule stays frozen homogeneous. `random_reset` has maximal activity and
zero spatial order/uniform stationary; `identity` from iid uniform also has
TV=0 but is frozen, so no single activity or uniformity scalar separates
organization from noise/static. Prior art (population protocols, anti-voter,
anonymous networks, lumpability, CA rule-space surveys) is recorded in
`LITERATURE.md`; no novelty claim is made for the pair dynamics themselves.

## Residual risks

- Mechanically role-separated single-worker run, not independent human-team
  triple blinding; held-out rule identities/outcomes were withheld from the
  observer input and predictions were hashed before evaluator reveal, but the
  same worker wrote all roles.
- `K_n` and `C_n` are supplied potential interaction sets; no generated
  connectivity, decay, repair or role memory.
- Finite n≤8 exact enumeration; no asymptotic or continuum claim.
- The rule class is the finite H360 binary pair-kernel class only; larger alphabets,
  higher-order events or history-dependent local states are outside scope.
