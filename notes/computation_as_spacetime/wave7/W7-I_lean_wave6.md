# W7-I — Lean finite core of Wave-6 invariance and cofinality

## Stage orientation

1. **Question.** Following [DIRECTION.md](../../../DIRECTION.md), which
   properties of operational histories survive a change of causal realization,
   and what can finite histories establish about continued accumulation?
2. **Alternatives and assumptions.** Work in explicitly supplied rooted finite
   configuration families, keeping them distinct from hereditary families,
   graph covers, and observable equivalence. Compare cofinal access to good
   histories with existence of just one good branch. No global clock, metric,
   dimension, or physical interpretation is assumed.
3. **Advance/boundary/failure.** A useful result identifies exactly what unique
   past lifting preserves, or what maximal finite histories can certify. A
   boundary separates this from organized generativity and minimum-base
   uniqueness. Failure would be proving a renamed assumption or claiming
   sustained organization from cardinality or arbitrary labels.
4. **Avoiding proxy progress.** Compilation, theorem counts, and axiom probes
   measure proof coverage only. Concrete witnesses and a statement-by-statement
   operational correspondence determine the conceptual content.
5. **Unresolved/redirection.** Infinite organized generativity, stronger carrier
   bridges, and uniqueness of minimum bases remain open. Findings will be used
   to delimit the next objective rather than impose a fixed theorem ladder.

## Result and scope

This lane formalizes two requested Wave-6 cores in the new
`proofs/lean/CausalFabric/Wave7Formal.lean`: **(b)** configuration-fibre
invariance under explicit anchored lifting and restriction hypotheses, and
**(c)** finite cofinal witness and finite positive-data certificate obstructions.
It also checks a boundary of the set-only interpretation of W6-E. These results
concern histories and their presentations; they do not establish an operational
criterion of sustained organization.

The existing verifier is unchanged. Existing mathematical modules, all prior
wave notes/labs, and the manuscript are unchanged. Only the explicitly
authorized integration root and current Lean documentation are updated.
No commit or staging is performed.

## Definitions and exact results

### 1. Configuration fibres (W6-E)

The carrier is the existing `ConflictStructures.ConfStruct`: a finite family
of finite event sets containing the empty history. Arbitrary-subset heredity
is not assumed. `Anchored.Fibration P B` supplies:

- an event map `p` injective on every admitted source configuration;
- preservation and coverage of admitted base configurations;
- **restriction closure:** if `D` is an admitted base configuration contained
  in `p(C)`, then `{x ∈ C | p(x) ∈ D}` is admitted in the source;
- **anchored unique event lifting:** from each nonempty source history `C`,
  every admitted new-event extension of `p(C)` has exactly one admissible
  extension by an event mapping to that new base event.

The fibre over `D` is `{C ∈ Conf(P) | p(C)=D}`. The restriction map is the
actual filter on source events. `Step B D E` adds one fresh base event with
both endpoints admitted; `Path` is its reflexive-transitive closure.

| Lean declaration (under `CausalFabric.Wave7Formal`) | Exact content | Correspondence |
|---|---|---|
| `Anchored.Fibration.image_restrict` | Image of restriction is the target when it lies inside the image | Set-level restriction calculation in W6-E Theorem 1 |
| `Anchored.Fibration.decompose` | A history over `D ∪ {b}` is its restriction to `D` plus its unique event over `b` | Uses configuration injectivity; not global injectivity |
| `Anchored.Fibration.restriction_bijective_step` | Restriction over an admitted one-event extension is bijective for nonempty `D` | Kernel of W6-E Theorem 1's lifting induction |
| `Anchored.Fibration.restriction_bijective_path` | Restriction is bijective along every finite admitted one-event path from nonempty `D` | Composes the actual restrictions and proves their composition law |
| `Anchored.Fibration.fiber_card_eq_of_path` | Endpoint configuration fibres have equal cardinalities | Finite cardinal consequence of that bijection |

This does not encode labelled posets or derive a one-event path from every
poset-prefix inclusion. For W6-E's PES theorem, local orders establish that a
prefix pulls back to an admitted source configuration, and a linear extension
of the finite difference supplies the path. Those two carrier arguments are
**not** formalized here. The explicit set restriction condition is stronger
than preservation of actual poset prefixes when an admitted subset is not a
downset. This is a declared specialization, not a silently weakened or fully
general formalization of A1–A4. Event surjectivity for unused events, labels,
properness, history-surjectivity, minimum-base uniqueness, and observer
recoverability are not claimed.

**Nonvacuity and anchoring.** `forkFibration` is W6-E §5 W1 on named finite
carriers: base histories `∅,{0},{0,1}`; source histories
`∅,{0},{1},{0,2},{1,2}`; event map `0,1 ↦ 0`, `2 ↦ 1`.
All fibration fields are kernel checked. `fork_fiber_counts` proves configuration
fibre counts `1,2,2`; `fork_event_fibers_differ` proves event fibre counts `2,1`.
`fork_restriction_bijective` instantiates the path theorem.
`empty_restriction_not_injective` exhibits two distinct singleton histories
with the same empty restriction. Thus neither constant event fibres nor an
unanchored restriction theorem follows.

**New finite boundary.** `rooted_lifting_not_enough` uses source histories
`∅,{0},{0,2},{1,3}` and the map `0,1 ↦ 0`, `2,3 ↦ 1` to the same base.
Configuration injectivity, image preservation, coverage, and anchored unique
event lifting all hold, but the fibres over `{0}` and `{0,1}` have sizes `1`
and `2`. Restricting `{1,3}` to `{0}` produces the unadmitted `{1}`. Rootedness
alone therefore cannot replace the prefix argument in the PES theorem. This
does not refute that theorem; it locates a missing hypothesis in transporting
it to unrestricted rooted set systems.

### 2. Cofinality and finite data (W6-B)

`Cofinality.finite_directed_has_top` proves that every nonempty finite directed
subset of an arbitrary preorder has a member above all its members. The
consequence `no_finite_proper_cofinal_family` applies to a finite family of
possibly infinite histories on **any** event carrier: directedness and coverage
of all events force a member equal to the entire carrier, contradicting
properness. `no_finite_proper_cover` is the finite-event/finite-history
specialization. This proves that W6-B §2.1's proper directed cofinal witness
cannot be finite; it does not prove the full countable `CofAcc ↔ CofScheme`
characterization or its positive existence criteria.

`CofAcc T` is a sequence `h : ℕ → Set ℕ` of admitted histories satisfying,
at every index, inclusion in the next history and existence of a fresh event,
and whose union covers every natural-number event. The index orders the
witness; it is not a global physical clock. This is **global** cofinality,
not a quantifier over each maximal conflict branch.

A `Datum` is a finite family of finite subsets of `ℕ`, all declared admitted.
`Realizes T data` requires those subsets to belong to `T`; `Rooted T` requires
the empty history. For every datum, `no_finite_positive_certificate` gives two
rooted completions on the **same infinite event carrier** `ℕ`, both containing
the entire carrier:

- `Tplus = P(ℕ)`: initial segments `{e | e < n}` witness `CofAcc`.
- With `K` the finite union of all observed histories,
  `Tminus = P(K) ∪ {ℕ}`: any purported cofinal chain must contain an event
  outside `K`, hence must reach `ℕ`, which has no strict successor. Thus
  `¬CofAcc`.

This is a universal theorem over finite positive data, not an enumeration of
small examples. `positive_datum_witness` checks the nonempty, non-rooted datum
`{{0,1},{2}}`; its negative completion is rooted and admits both observations.
It preserves W6-B's correction that an observed datum need not itself be rooted.

**Correspondence limits.** The target is W6-B Definition 3.1/Theorem 5's
positive-data obstruction, specialized to natural-number event names, using a
simpler jump completion. The Lean statement does not prove topological
closedness, require infinitely many admitted histories (the negative completion
has finitely many), or use W6-B's specific disjoint-tail construction. It proves
neither FPA+PD nor SC+PP criteria, arbitrary finite negative constraints,
computability/noncomputability, Martin–Löf randomness, innovation rate, ULRF
compilation, or organized generativity. A finite rule code or global assumption
is not merely a finite positive observation; the theorem does not prohibit
proofs from such stronger data.

## Evidence and verification

Targeted compilation passes with no warnings after proof-development repairs.
Intermediate targeted attempts failed on namespace resolution, dependent
rewrites, and decidability synthesis for a bundled finite witness. These were
repaired by correcting proofs and splitting the finite conjunction; no theorem
was admitted or deleted. Four targeted draft invocations failed and the final
targeted invocation passed; the authoritative full verifier passed on its first
run after those repairs.

**Full verifier: PASS, exit 0.** JSON `generated_utc` is
`2027-01-02T04:46:20Z` (the verifier's start timestamp):

| Gate | Result |
|---|---|
| Discovered/compiled modules | **21/21**, including `Wave7Formal` and `Integration` |
| Audited constants | **1871** |
| Theorem constants (includes generated/private helpers) | **1116** |
| Public-theorem `#print axioms` probes | **861 requested / 861 observed** |
| Compile failures/errors | **0 failed modules / 0 errors** |
| New-module warnings | **0**; compile output empty |
| Static forbidden/advisory tokens, proof-hole warnings | **0 / 0 / 0** |
| Integration | 20 imports, no missing imports, audit pass |
| Dependency topology | Pass; no missing dependencies or cycles |
| Axiom violations | **0**; only `propext`, `Classical.choice`, `Quot.sound` allowed |
| Overall failures | `[]` |

Relative to the preserved Wave-6 snapshot (20/1795/1069/826), this adds one
module, 76 audited constants, 47 theorem constants, and 35 public probes.
Generated declarations explain why these are not source theorem counts. The
counts are audit coverage only. Existing modules retain their earlier linter
warnings; none is a proof-hole warning. The final JSON is the source for the
README's compact snapshot; the detailed machine output remains in `/tmp`.

Exact commands from the repository root, unless noted:

```sh
# Targeted check, cwd proofs/lean_mathlib; uses pre-existing local dependency build:
LEAN_PATH=/tmp/cf_w6_build lake env lean --root=../lean -o /tmp/cf_w6_build/CausalFabric/Wave7Formal.olean ../lean/CausalFabric/Wave7Formal.lean

# Authoritative fresh full build, audit, and public-theorem probes:
python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py --json-out /tmp/cf_verify_w7.json > /tmp/cf_verify_w7.log 2>&1

git diff --check
git diff --cached --name-only
```

The full verifier builds all dependencies afresh in a temporary directory; it
does not depend on the targeted build cache. No prior laboratory producer is
rerun, and no lab JSON is extracted or mechanically connected to these proofs.
The final whitespace check passes and the index contains no staged files.

## Synthesis and next objective

The original question remains in view: a realization map preserves certain
history distinctions only when its prefix and lifting semantics justify that
preservation; a finite observation cannot establish indefinite accumulation.
The configuration/event-fibre distinction and the rooted-prefix counterexample
are the conceptual content of the fibration core. The two cofinal completions
show the limits of observation without prescribing an organization criterion.
Audit counts quantify formal coverage only.

The next fibration objective should prove a bridge from labelled poset prefixes
to these restriction/path hypotheses, or change the carrier to retain local
orders; it should not assert the set-only generalization from rootedness alone.
The next generativity objective still needs operational persistence, repair,
and constructional organization. Neither finite cardinality nor a freely
growing family is enough.

## File manifest and coordination

- New: `proofs/lean/CausalFabric/Wave7Formal.lean`.
- New: `notes/computation_as_spacetime/wave7/W7-I_lean_wave6.md`.
- Updated: `proofs/lean/CausalFabric/Integration.lean` (import and explicit
  public-theorem axiom anchors; audit logic unchanged).
- Updated: `proofs/lean/CausalFabric/README.md` and `CORRESPONDENCE.md`
  (current snapshot and exact correspondence/gaps).
- Temporary evidence: `/tmp/cf_verify_w7.json`, `/tmp/cf_verify_w7.log`.

Tool discovery found no `contact_supervisor`/Intercom tool in this session.
No scope decision was needed; the requested work proceeded within the explicit
authorization. No subagents, external messages, new plugins, or commits were
used. The pass is timeboxed to the compiling finite core above, not the full
Wave-6 theorem set or the overall research program.
