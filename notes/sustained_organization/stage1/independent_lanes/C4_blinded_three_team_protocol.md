# C4 — Blinded three-team laboratory for sustained organization

Lane: `notes/sustained_organization/stage1/independent_lanes/`
Status: protocol (pre-registration draft; no results claimed yet)
Labels used below: **proved** (argument given), **protocol** (procedure only), **conjectural**, **refuted**.

## 0. Question under test

Does a finite spacetime region exhibit *sustained organization* — a property that
survives repeated composition and cannot be reproduced by port bundling, frame choice,
or a bounded-memory shortcut? The laboratory must separate (a) the property itself,
(b) its boundary description (transducer), and (c) the frame/operation convention
under which it is measured. A negative answer (collapse to baseline) is a success and
must be reported as such.

Object convention follows `context.md`: finite region as transducer, boundary ports
only, ring of three cells with parties A/B/C grouping `(x_i, y_i)` of local dimension 4,
Boolean dynamics over GF(2) with `f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1`,
static free operations = arbitrary invertible local linear maps on parties (not a
causal model), graph tensors normalized by `2^(-N/2)` only when entropies are computed.
Every numeric claim states exact rational / modular / numerical-SVD and its tolerance.

## 1. Why three teams

We want a measurement of sustained organization that cannot be produced by the
researcher who designs the system. Three teams, blinded from each other:

- **Generator (G):** constructs families of transducers/instances and the invariants
  under test. Chooses which instances are in the public set and which are held out.
- **Observer (O):** sees only boundary-accessible data (input/output traces, tensor
  restricted to ports, small-ring/direct-access probes) and the public specification.
  Commits a prediction before any held-out evaluation.
- **Evaluator (E):** holds the held-out truth, runs scoring, publishes all metrics and
  all negative results. E never edits G's instances or O's predictions.

Separation is organizational and is checked by a **leakage checklist** (§6), not by
trust. One team may wear two hats in a quick smoke run, but a claim may only be
labelled *independently reproduced* after a full three-team run.

## 2. Isolation requirements (protocol)

1. Three isolated working directories, driven from the same tagged commit hash.
   Each directory contains only what that team is entitled to read.
2. G writes instance specifications; O reads only the *public* half of the split.
   The held-out half is written by G and opened by E only, after O's prediction is
   committed (§3).
3. No shared mutable state, no shared caches, no shared RNG seed across teams. Seeds
   are drawn by E and reported with the run manifest.
4. Communication is by signed, append-only handoff files (`G->E`, `O->E`) with
   content hashes. Edits after commit are visible in the hash and fail the run.
5. E's scoring script is frozen before the run; its hash is part of the manifest.
6. Compute budgets per team are logged (wall, RAM, GPU) and reported; a claim that
   depends on an unbounded search is *conjectural* until the budget is stated.

## 3. Committed predictions before reveal (protocol)

- O must write `prediction.json` containing: predicted invariants with uncertainty
  labels, the operational baseline it expects to match or beat, and the exact form of
  the decision it will make (`unique_recovery`, `compatible_set`, `abstain`).
- `prediction.json` is hashed and timestamped; E *refuses* to reveal held-out labels
  until the hash is recorded in the run manifest.
- O may also pre-register a falsifier: a single counterexample that would settle a
  universal claim (per `context.md`, one counterexample settles; a small-size fit
  cannot establish an exponent).
- Post-reveal amendments are allowed but must be archived, not overwritten; the
  scored prediction is always the pre-reveal one.

## 4. Held-out and unseen families

The public split may include the calibration set (rules 90, 102, 170 on the ring;
three-site graph tensor; `t = 2^k`, `N = 3t` scaled instances). The held-out split
must contain at least:

- **Unseen rule families:** rules not in the calibration trio, including nonlinear
  (non-GF(2)-affine) update maps and rules with differing propagation speed/parity.
- **Unseen sizes/frames:** `t` not seen in public, and the three frames required by
  the open target: fixed laboratory frame, best moving frame (output translation and
  reflection given zero cost), worst frame.
- **Unseen boundary groupings:** alternative party partitions and compositions of two
  regions where the seam is internal, to test replacement under composition and
  whether a gap survives optimization over frames.
- **Adversarial instances:** systems engineered to look "sustained" under a naive
  metric but that are a known bounded-size triple or a flat bundling
  (see §5b).

G is required to declare, per held-out family, the intended *stress axis* (size,
nonlinearity, frame, composition depth) so E can report where the method breaks.

## 5. Provable non-identifiability and adversarial alternatives

The laboratory must be able to *prove* that some targets are not recoverable, and
must actively try to break its own positive claims.

**(a) Provable non-identifiability (goal: proved where possible).**
- *Gauge / local-invertible freedom:* static free operations (arbitrary invertible
  local linear maps on A/B/C) preserve certain invariants; any O that claims to
  recover a frame-dependent quantity must be shown to fail, or must declare which
  gauge orbit it reports.
- *Port-bundling alternative:* the strongest objection in `context.md` is that all
  distinctions come from how ports are bundled. Construct pairs of transducers that
  differ in apparent organization but are equivalent under rebundling; a correct
  method must either abstain or report a compatible set (§6).
- *Observer-access asymmetry:* separately accessible past and future is a different
  information model; build instances where past-only data is provably insufficient
  (a lower bound via counting compatible transducers, or an explicit pair with
  identical past-observations and different future behaviour). This is a *proof*
  obligation, not a numerical claim.

**(b) Adversarial alternatives (must be in every held-out split).**
1. A transducer that is exactly a repeated bounded-size triple in the original
   dependency graph — the target must *not* be scored as sustained.
2. A high-entropy random instance that inflates naive complexity metrics but has no
   sustained structure (tests for a decorative metric; per `context.md`, never rank
   rules by a vague scalar "complexity").
3. A bounded-memory causal-state instance: worst-case persistent bit cost is
   `ceil(log2(max class count))` with free clock/layer transitions — compare against
   retaining all `w` bits, linear observability rank, ordinary time-cut rank, and
   query caching, counting transition storage and runtime separately.
4. Fixed open-chain minimal contiguous MPO bond dimension (flattening ranks) as a
   baseline that no invariant may claim to beat for the same task.
5. Alice/Bob one-message apex prediction: exact message count = number of distinct
   truth-table rows; any bridge from a tensor bound to a protocol must be proved, not
   assumed.
6. Linear-sensor grouped-trace alternative: grouped traces charged once vs individual
   spacetime observations; small grouped instances solved exactly before any greedy
   method is scored.

## 6. Metrics: unique recovery vs compatible-set ambiguity vs abstention

Score every prediction on three *separate* axes; never collapse them into one scalar.

- **Unique recovery:** O names the exact class (rule/family/frame/transducer) and it
  matches held-out truth. Report exact per-class rates with counts.
- **Compatible-set ambiguity:** O returns a set `S` of consistent transducers.
  Score (i) whether truth ∈ `S` (soundness), (ii) `|S|` (ambiguity), (iii) whether `S`
  is provably minimal or merely a subset of the true compatible set. A large but
  sound `S` is not a failure of the method if non-identifiability is *proved*.
- **Abstention:** O may decline with a stated reason (`nonidentifiable`,
  `budget-exhausted`, `model-mismatch`). Abstention is scored separately and is
  preferred to an unsound guess; an abstention with a *proof* of non-identifiability
  is a positive result.

Additional reporting rules: always state exact-integer-rational vs modular vs
numerical-SVD; modular ranks are lower bounds on rational rank; numerical SVD needs
a tolerance sweep and is not a certificate by default. Exact, border, and asymptotic
rank are reported separately and parameterized by `omega` where relevant. Compare
every candidate invariant to the cheap baselines of §5b before calling it predictive;
if a metric is algebraically determined by a baseline, stop benchmarking it as an
independent predictor.

## 7. Leakage checklist (E verifies before any reveal)

- [ ] O received only the public split; held-out paths absent from O's filesystem.
- [ ] Shared seeds: none; E drew seeds and reported them.
- [ ] No back-channel (shared notes, terminal history, environment variables, cache).
- [ ] `prediction.json` hash recorded before any held-out label is opened.
- [ ] Scoring script frozen and hashed before reveal; no post-hoc metric edits.
- [ ] Public split excludes any instance whose invariants were derived from held-out
      labels (e.g. calibration frames not reused as held-out frames).
- [ ] Calibration trio (rules 90/102/170) not used to report generic complexity, a new
      matrix-multiplication algorithm, or a CA runtime bound.
- [ ] Free operations not conflated: static local invertible maps vs nearest-neighbor
      causal realization (wiring/translation has explicit cost) vs past/future access
      vs classical probability/entropy vs tensor amplitudes. Each claim names which
      model it is in.
- [ ] No price assigned to an arbitrary nonlinear tensor from a picture of its wires.
- [ ] All negative results and contradictions preserved in the report.

## 8. Visualizations (generated by E from the frozen run, not hand-tuned)

1. **Recovery/ambiguity/abstention bars** per held-out family, three axes side by side.
2. **Ambiguity vs size**: `|S|` (and log `|S|`) against `t` and `N`, with exact vs
   border vs asymptotic markers.
3. **Frame sweep**: fixed, best moving (translations/reflections free), worst frame —
   shows whether a gap survives optimization over frames; second panel with translations
   charged under a concrete nearest-neighbor wiring model.
4. **Baseline overlay**: candidate invariant vs MPO flattening rank, causal-state
   `ceil(log2 max class))` bit cost, linear observability rank, time-cut rank, grouped
   sensor traces. If two series coincide algebraically, the plot is labelled redundant.
5. **Adversarial panel**: each adversarial instance of §5b with pass/fail and the exact
   counterexample hash.
6. **Leakage audit table**: checklist items with pass/fail and evidence hashes.

## Findings

- Protocol only; no empirical finding yet. Structural finding from the design pass:
  the `context.md` requirement that "a precise impossibility/collapse result is
  success" forces abstention and compatible-set ambiguity to be first-class metrics;
  a scalar accuracy score would invert the research bet.
- The three frames (fixed / best moving / worst) are not a robustness add-on: they
  are the operational test of the port-bundling objection, so they belong in the
  held-out split, not in a post-hoc sensitivity check.

## Surprises

- The strongest constraint on a positive claim comes not from hard instances but from
  the *baselines*: exact minimal contiguous MPO bond dimension is optimal for the
  fixed-chain task, and the causal-state bit cost is exact for the free-clock model.
  Any "sustained organization" signal must live in a gap that survives both, which
  narrows the search space more than adversarial rules do.
- Blinding forces the generator to reveal intended stress axes, which partly leaks
  structure; we accept this because it is the only way for the evaluator to report
  *where* a method fails rather than only that it failed.

## Open questions

1. Is sustained organization a property of a single transducer or of a *family under
   composition*? The protocol currently treats both (single instance + composed seam)
   and may need to choose one as the primary label.
2. Can we prove non-identifiability for the rebundling alternative in general, or only
   for constructed pairs? A general proof would make abstention a theorem, not a guess.
3. How should compatible sets be compared when they are sound but not minimal? A
   canonical minimal-compatible-set certificate is needed before E can score "provably
   minimal" without trusting O.
4. Does the moving-frame convention (translations/reflections free) hide a real wiring
   cost that reappears when we charge nearest-neighbor realization? Needs a concrete
   causal model before the frame sweep can be interpreted operationally.
5. What is the right operational task that makes a frame choice appropriate (the
   `context.md` open target)? Candidate: sensor placement and state-retention decisions,
   but no task is fixed yet.
