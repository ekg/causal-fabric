# Status — Spontaneous Organization Round 1 (fresh synthesis)

Date: 2026-12-31. Additive synthesis; no lane file, orientation, program brief,
Stage-1 file, or frozen prior tree was edited. No commit; no files staged.

*Correction sync (later worker, 2026-12-31): updated for the corrected G3
uniform-TC decomposition/upper bound and L-shape counterexample, corrected
path6 six-event counts (35/160 goal, 125 fail, 160 terminal, 5 all-scaffold;
L5 10/80), corrected finite fairness/bottom-SCC criterion (avoid-O reachable
closed class; Model D deterministic target hit; `FR_WF ⇒ FR_SF` with W11
converse failure), and G re-verification (verifier PASS 26 tamper probes,
pytest 14 passed, deterministic run_all hashes). Only the eight permitted
notes files were edited.*

## One-line status

Round 1 produced exact finite results, boundary counterexamples, two competing
seven-level formulations, a selection-information/fairness theorem, and a
historical noisy-probe correction — but **no blinded homogeneous discovery-world
run**, and protocol artifacts for A/F/G are incomplete. Statuses below are
honest: `theorem`, `counterexample`, `empirical/calibration` (finite prototype),
`open`, `protocol`. Counts are verification scaffolding only. A concurrent
adversarial review (`ADVERSARIAL_REVIEW_ROUND1.md`) adds blockers/cautions:
B2's global trace-independence definition is unsound as stated; no lane tests
operational self-necessitation; D1 matched-budget invariance is largely a
one-site-write lower bound; E2 obstruction citations are leads lacking a
primary-read ledger.

## Lane artifact status (current filesystem)

| Lane | Headline product | Protocol artifacts | Status / scope |
|---|---|---|---|
| A homogeneous | Team 1 exact finite pair-event semantics + G36 search on supplied `K_n`/`C_n` (`data/search_results.json`, `scaling_results.json`, `experiment_results.json`, 11 tests); Team 2 independent symmetry ledger M1–M11 + distributed-symmetry literature | **Missing** `prereg.json`, `manifest.json`, `claims.tsv`, `dispositions.md`, `evidence_record.md` | exact finite theorems T1–T6 + unblinded prototype search; ring supplied; no self-maintenance/cumulative result |
| B scheduling | Team 1 exact path6/cycle6 prototype + selection-information theorem + fairness SCCs; Team 2 trace quotient, T1/T2/T3/T5/T6/T7/T8, finite absorption–information–fairness Theorem 7.1 | Complete (`prereg`, `manifest`, `claims`, `dispositions`, `evidence_record`, deviation) | calibration-only, unblinded; theorem finite; asymptotic conjecture open; **B2 Def 1.2/Lemma 1.1 global independence unsound as stated** (path6/cycle6 footprint quotient unaffected; T1–T8 finite examples checked) |
| C self-maintenance | Team 1 rootless S4-symmetric n=4 world, decay/renew/conduct closure, supplied-potential separation, failure boundaries; Team 2 guarded-repair/type-cycle theory and counterexample matrix | Complete | exact finite empirical/counterexample + unproved Lean-ready obligations; no fair/unbounded claim |
| D geometry | Team 1 13-world topology-invariance, exact n=16/64 profiles, Q4/torus null, circulant, scalar-fit failure; Team 2 six-notion `Geo_O` theory and collapse test T3 | Complete | unblinded single worker; all adjacency supplied; exact finite; generated connectivity/asymptotics open; equal min costs largely one-site-write lower bound |
| E cumulative | Team 1 exact finite measures/controls + open-ended family boundary; Team 2 `Cap(A)` definition/obstruction note | **Missing** `prereg.json` only | declared path/type/lift prototype; not homogeneous/emergent; supplied schema; E2 strong obstruction citations are leads |
| F statistical | Team 1 exact/symbolic family study (deterministic generational + contact process), 49 checks, 15/15 tamper | **Missing** `prereg`, `manifest`, `claims`, `dispositions`, `evidence_record` | exact finite/calibration + cited asymptotics; no Monte Carlo; no full infinite-volume threshold |
| G information | Team 1 exact `L_r` calculus, static-premium trivialization, Round-32/34 audit, **corrected uniform-support TC decomposition/upper bound and L-shape counterexample** (old equality refuted); Team 2 entropy/matroid/tensor/sheaf counterexamples | **Missing** `prereg`, `manifest`, `claims`, `dispositions`, `evidence_record` | exact finite relational facts; frame-relative invariants; no single scalar; re-verified verifier PASS 26 tamper probes, pytest 14 passed, deterministic results/SVG hashes |
| H foundations | H1 DEW formalism with Propositions 1–5 and exact W0/W1/Wloop; H2 SROS sector formalism M0+/C1+/C2/C4 | Notes only (no lane directory, no protocol artifacts) | hand-designed calibration only; no discovery world; no Lean for H2 |

## Cross-lane status map

- **Seven levels:** non-total hierarchy is established as a finite
  theorem/counterexample family; canonical definitions are not settled
  (team1/team2 disagreements on L1 preparation, L3 positive vs a.s.
  typicality, L5 reachability/affectedness, L7 built-in maintenance). Finite
  fair/typical collapse criterion corrected: no bottom SCC/closed class
  disjoint from target `T` reachable from `x0` by a positive-probability path
  avoiding `T`; Model D hits `T` deterministically before entering a disjoint
  closed class (so unqualified “every reachable bottom SCC meets `T`” is
  false); `FR_WF ⇒ FR_SF`, and W11 shows `FR_SF ⇏ FR_WF`.
- **G representation correction and path6 counts:** the old general equality
  old general log-box equality and L-shape exponential-box claim are refuted; correct
  `TC(E)=Σ_i H(p_i)−log2|E| = log2(|box(E)|/|E|) − Σ_i D_KL(p_i||Uniform(π_i(E))) ≤ log2(1+L_1/|E|)`,
  equality iff every marginal is uniform on its projection, `TC=0` iff box.
  L-shape `TC=0.251629167388...` bits vs `log2(4/3)=0.415037499279...` bits.
  Path6 L6 is `35/160` goal-reaching (125 fail; 160 terminal; 5 all-scaffold),
  not the obsolete zero-of-160/all-fail reading; path6 L5 is `10/80`.
- **Scheduler information:** exact finite KL lower bound and sandwich
  `log2(1/p) ≤ c ≤ log2(1/p)+log2 N_G` established; finite absorption–Gouda
  fairness equivalence established under explicit hypotheses; asymptotic
  rarity-dominates-multiplicity open.
- **Calibration vs discovery:** all Round-1 positive organization results are
  calibration/prototype/boundary results on declared or hand-designed worlds.
  No pre-registered, blinded, homogeneous, rootless, target-free discovery
  world has been run. Discovery claims remain open.
- **Central necessity question:** no lane operationally tests that
  organization becomes *necessary* for its own continued existence; H2 M0+ is
  not self-necessitating, C2 `Guarded` is read-local not counterfactual, D2
  vital cuts are untested. Open.
- **Trace independence blocker:** B2 Definition 1.2 `(a,b)∈I_W` iff commute at
  every co-enabled reachable state is vacuous when `a` enables `b` and they
  are never co-enabled (one-site `a:0→1,b:1→2`; `ab` legal, `ba` illegal).
  Path6/cycle6 footprint quotient and B1 one-site-write independence are
  sound where explicitly diamond-checked; general Lemma 1.1/trace-quotient
  rider need repair. Open obligation.
- **Probability laws:** no lane derives an endogenous law from local causal
  structure; uniform edge/event/site/split-coin laws are declared choices;
  trace-weighted probabilities are mostly missing (A/C/D/E/F/H). Open.
- **Historical noisy probe:** false zero-error attainment clause refuted;
  `ERR-SO-NOISYPROBE-01` additive errata record; `NB5-02` valid only as
  supremum/limit, not attainment; Stage-4 finite values unchanged.
- **Physical/quantum/gravity lifts:** unclaimed; require explicit additional
  axioms (causal sets, QCA, reconstruction, observer-chain and process-matrix
  results are conditional prior art, not lifts).

## Verification scaffolding (concurrent; not a gate)

`VERIFICATION_ROUND1.md` (unblinded execution check) reports lane tests and
checkers green, Lean `SpontaneousOrganization.lean` rc 0 with standard axioms
only, and clean preservation; it also reports **A, F, G incomplete** and F
mutating during verification. Current synthesis re-checked filesystem:
A/F/G still lack the artifacts above; E lacks `prereg.json`. Manifest/tamper
counts and pytest totals are verification scaffolding, not conceptual progress
or an independent acceptance audit. No gate totals are invented here.

**Correction-sync re-verification (G only):** `python3
experiments/spontaneous_organization/lanes/g_information/verifier.py` →
`independent validation PASS (26 tamper probes, 26 caught, missed=[])`;
`pytest -q -p no:cacheprovider
experiments/spontaneous_organization/lanes/g_information/test_g_info.py` →
`14 passed in 4.57s`; `run_all.py` (twice, redirected to `/tmp`, read-only
w.r.t. repo) reproduced results SHA-256
`b0b2ec5b9e6ff1be77b5fe3a8b6aa3a9d31f7d44378be1737c6bce98999be04e` and SVG
SHA-256 `8b79e354d9f49d277be33e4b1676c8fca93250b7ed8cd0ead8c5446e9582643a`,
identical to committed files. The prior verification's 85 pytest total and
Lean rc 0 remain prior results (not rerun here); no new combined total is
claimed.

Prior concurrent records: `ADVERSARIAL_REVIEW_ROUND1.md` (17:53; blocker on B2
trace definition, necessity gap, D lower-bound caveat, E2 leads; retained as
prior review plus a sync reading/correction addendum),
`hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md` (17:57; provisional canonical
C-L1..C-L7_+ readings; now read in full), and
`next_cycle/{scheduling_theorem_plan,self_maintenance_plan}.md` (17:57–18:00;
now read in full). They are noted for parent reconciliation. Residual non-
permitted stale wording: `notes/spontaneous_organization/theorem_map.tsv`
TM-04/TM-05 omit the `O`-avoiding positive-probability reachability qualifier
(not edited in this sync; reported).

## Immediate next steps

1. Complete A/F/G/E protocol artifacts (prereg/amendments as applicable,
   manifests, claims, dispositions, evidence records) without back-dating.
2. Repair B2 Definition 1.2/Lemma 1.1 (enabled-occurrence independence with
   both orders defined, or co-enablement condition); recompute trace-weighted
   probabilities across lanes.
3. Adopt one shared canonical seven-level definition sheet resolving team1/2
   differences; add an operational self-necessitation/ablation test.
4. Run homogeneous/rootless/generated-connectivity discovery worlds with
   decay/repair closure; embed E measures; test D `Geo_O` collapse; extend F
   asymptotics; formalize load-bearing B/C/D/E/G theorems in Lean.
5. Keep physical lifts unclaimed.
6. Correct residual `theorem_map.tsv` TM-04/TM-05 wording (missing avoid-`O`
   positive-probability path qualifier) and add G's corrected decomposition/
   L-shape statement when that non-permitted file is next edited.
