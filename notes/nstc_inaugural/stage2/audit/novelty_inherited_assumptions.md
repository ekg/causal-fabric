# Stage-2 Audit: Novelty and Inherited-Claims — Inherited Assumptions

**Lane:** Novelty / inherited-claims audit (discharges the interrupted wave-1 lane listed in `ROSTER.md` "Novelty/inherited-claims audit — none completed").
**Auditor:** independent reviewer (glm-5.3), inspection only.
**Method:** read-only inspection of `NECESSARY_SPACETIME_PROGRAM.md`, `manuscript_necessary_spacetime.md`, `notes/nstc_inaugural/{ROSTER.md,claims.tsv,audit/audit_status.md,audit/adversarial_review_glm.md,critique/foundational_critique.md,prior_art/*}`, `experiments/nstc_inaugural/exact_lab/{README.md,report.md,prior_art.md}`, `proofs/lean_mathlib/NecessarySpacetime/README.md`, `ASSUMPTIONS.md` (full), and the inherited Round-32/34/37 manuscripts and Round-37 novelty ledger. No code, tests, `lake` builds, verifiers, or web fetches were executed; numerical anchors were verified by cross-artifact inspection and direct file reads (cited below).

## 1. Inherited Round-32/34/37 claim scope (verified anchors)

The three headline items the program brief names as "Existing foundation" all live in one
narrow universe class. Scope frame (verified against `critique/foundational_critique.md` §2
H-A1–H-A7 and the manuscripts): **two point-like components, every action shared by both,
deterministic total transition specs with stuttering, environment-driven interleaving action
words (time = word index), atomic simultaneous multi-participant firing at zero charged cost,
uncharged global AND-enabledness, uncharged all-zero initialization agreement, and an
omniscient observer who reads availability masks directly; binary component outputs;
reachable-only state counts.**

- **Round-32** (`manuscript_round26_round32_refinement.md` §1, lines 7–11): the k=2
  "joint realizability at distinct-support marginal minima implies an all-pair guard-correlation
  marginal family pair" proposition is **refuted** by the certified `k=2, R=7, A=7` all-shared
  spec (masks `[126,62,62,94,94,30,31]`, outputs `[[1,1],[0,1],[0,1],[1,0],[1,0],[0,0],[0,0]]`,
  all 9 local-state pairs reachable): marginal minima `(3,3)` are jointly realizable while all
  four marginal-minimum option pairs fail all-pair guard correlation. Real, certified,
  instructive — and strictly two-component/all-shared/box-fiber-model-scoped.
- **Round-34** (`notes/round26_round32_round33_round34_manuscript.md` lines 14–30): for that
  **single** R=7, A=7 spec, all 91 budget pairs `b1+b2≤14` are classified: unrestricted feasible
  iff `b1,b2≥3` (total 6 states); lossless (per-residual box fibers `E_q = A_q×B_q`) feasible iff
  `(6,3)` or `(3,6)` (total 9); "premium" peak `6−3=3` and total `9−6=3` states; deltas `+1`
  state bit, `+21` table entries, `+84` table bits; `output/interface/internal/sync = 2/5/0/0`
  with sync bits hardcoded 0. The premium is **n=1 at spec level**: the only systematically
  surveyed family (Round-35's 150 specs, all derived from one audited R=3, A=3 regression by
  reassigning five successor entries; all 1182 layouts `n1,n2≤3`) shows
  `specs_no_lossless_at_profile = 0` at all nine profiles — no spec-level premium.
- **Round-37** (`notes/round26_round32_round33_round34_round35_round36_round37_manuscript.md`
  lines 15–40): fixed-point elimination over partial assignments of size ≤ k to reusable
  decision keys `(i,s,a)`; Lean `accept_arbitrary_width_nesting` (monotone nesting),
  `accept_card_iff_exists_total_viable` / `full_width_accept_iff_exists_total_covering`
  (width-`|D|` characterization), and the genuinely valuable constructive bridge
  `total_viable_implies_genuine_lossless` / `full_width_accept_implies_genuine_lossless`.
  The eight width-2 unrestricted-only survivors (all `|D|=14`, domains four size-2 + ten
  size-1, full-width product 82944) all reject at width 4; survivor counts
  `937/835/833/833/825`; "least benchmark-sufficient width is 4" — a statistic of one
  150-spec sibling family, equal to the family's minimal-obstruction size (rejection
  certificates have max depth 4).

**Scope disclaimers that invert under natural reading.** Round-34 line 30 and R37 scope prose
assert "no global clock/tick/free synchronization … introduced," yet in-scope every firing
simultaneously updates both components and the residual (critique H-A2/O3), and "endogenous
local commitment/pass ordering" prose has no executable counterpart in the lanes' code
(critique H-A1/O5). Program-level "endogenous time" / distributed-geometry readings of
Rounds 32–37 are currently unearned; the inaugural manuscript and NSTC1-07 already quarantine
this correctly — the residual risk is inheritance by stage-2+ syntheses that cite the brief's
wording instead of the manuscripts' scopes.

## 2. Prior-art overlaps

### 2.1 CSP bounded consistency (Round-36/37)
The width-k elimination fixed point is structurally bounded/k-consistency (Freuder 1978,
*Synthesizing constraint expressions*, CACM 21(11), DOI 10.1145/359642.359654; Freuder 1982,
JACM 29(1), DOI 10.1145/322290.322292; Dechter 1992, *From local to global consistency*,
AIJ 55:87–107, DOI 10.1016/0004-3702(92)90043-W) applied to a CSP whose variables are decision
keys `(i,s,a)` with one reachability-coupled viability constraint. **Verified defect:** the
Round-37 novelty ledger
`sources/round26/round32/round33/round34/round35/round36/round37/source_validation.json`
contains exactly **11 records, all inherited from the Round-33 projection-loss line**
(R33-AHO-BEERI-ULLMAN-1979, R33-FAGIN-1977, R33-BEERI-FAGIN-HOWARD-1977, R33-RISSANEN-1977,
R33-ABRAMSKY-BRANDENBURGER-2011, R33-KOLDA-BADER-2009, R33-MIETTINEN-2011,
R33-METZLER-MIETTINEN-2015, R33-PEARL-2009, R33-AMARI-NAGAOKA-2000, R33-PNUELI-ROSNER-1990 —
record IDs verified by direct read) — **zero CSP-consistency records**, while the same file's
novelty matrix claims "own extension … arbitrary-width bounded consistency." The classical
results are also the classical explanation of the benchmark statistic (least sufficient width
= minimal obstruction size; Freuder 1982 width/consistency interaction).

### 2.2 Machine decomposition (Round-26–34 availability line)
Strip the veto semantics and availability realization at profile `(n0,n1)` is the classical
parallel/subdirect decomposition question for sequential machines: Hartmanis 1960
(Information and Control 2(4), DOI 10.1016/s0019-9958(60)90744-0); Hartmanis–Stearns 1966
(*Algebraic Structure Theory of Sequential Machines*; pair algebra 1964); Demlová–Demel–Koubek
1981 (subdirect irreducibility ⟺ no nontrivial parallel decomposition, DOI
10.1051/ita/1981150100231); Masunaga–Noguchi–Oizumi 1976 (JCSS 13(1)); Zielonka 1987
(asynchronous automata, DOI 10.1051/ita/1987210200991 — shared-action firing moves all
participants, but processes may learn partners' states, which the corpus model forbids).
Round-30/31 cite Zielonka/Mazurkiewicz/Bruschi–Pighizzini–Sabadini but **not** the
Hartmanis–Stearns/subdirect line for the same question shape. The genuinely novel-looking
element is the **veto semantics** (partial local guards; AND-enabledness; collective refusal
stutter), which should be isolated and tested as the delta (critique E8b).

### 2.3 Poset log reconstruction / process mining (exact_lab adjacency)
The inaugural exact lab's inverse question (recover poset structure from the set of
linear-extension type-words) has classical and applied ancestors, honestly recorded in
`exact_lab/prior_art.md` §2/§5: poset = intersection of its linear extensions (standard;
tertiary PlanetMath source + Studený–Kratochvíl 2025 preprint arXiv:2511.11785);
Fernandez–Heath–Ramakrishnan et al., *Mining posets from linear orders* (2013, DOI
10.1142/S1793830913500304); Heath–Nema, *Poset cover problem* (2013); process mining:
Leemans–van Zelst et al., partial-order process mining survey (KAIS 2022, DOI
10.1007/s10115-022-01777-3); Folz-Weinstein–Bergenthum–Beecks, partially ordered event logs
and concurrency oracles (AWPN 2024, DOI 10.18420/awpn2024-01); Armas-Cervantes–Dumas–La Rosa,
local concurrency detection in event logs (ACM TOSEM 2019, DOI 10.1145/3289181) — the last
highlights exactly the type-vs-occurrence conflation the lab's census makes exact. The
`inverse_realization` memo also cites van der Aalst's process mining (SoSyM 2008, DOI
10.1007/s10270-008-0106-z; CACM 2012). None inspected states the exact finite
identifiability/interchangeability census (`n≤5,k≤3`, six properties, forced/ambiguous/refuted
tick modalities), but the search is self-described as modest; the applied literature differs
mainly in completeness/guarantee models (sampled, noisy logs vs complete noiseless log
language).

### 2.4 Trace theory
Classical and load-bearing for both the exact lab and the Lean file: Mazurkiewicz trace theory
(*Book of Traces* 1995, §1.3 Eq 1.4, §1.4 dependence graphs, §1.7 Eq 1.43; Diekert 1990 LNCS
454; Aalbersberg–Welzl 1986), including the classical caveat that a language need not
determine a unique independence alphabet — matching the lab's `L={abc}` witness where
`I_L={(a,c)}` while all three type pairs are event-comparable; Lamport 1978 (CACM 21(7), DOI
10.1145/359545.359563) happened-before vs linearizations; Winskel/Nielsen event structures.
The `prior_art/automata_residuals.md` memo (§0 items 4–5) documents two further risks: (i) two
unrelated "trace" notions (LTS interleaving trace equivalence vs Mazurkiewicz traces) —
`a(b+c)` vs `ab+ac` is trace-equivalent but not bisimilar — and (ii) Moore 1956 p. 133
explicitly declares the global step-clock a convention. The Lean README itself scopes
`TraceEq` to fixed process-label independence, "not the full Mazurkiewicz trace theory."
Zielonka's theorem realizes recognizable trace languages but takes the distributed alphabet
as given and yields no canonical minimum — the real gap the program targets (cost-aware,
partial-order, architecture-general residual theory).

## 3. Assumption ledger gaps

**Verified:** `ASSUMPTIONS.md` (207 lines) ends at the heading "Round-23 assumptions and scope
(G26)". Rounds **24–37** — including everything the brief lists under "Existing foundation"
(Cadence clock-free realization, Round-32 counterexample, Round-34 premium, Round-37 width
characterization) — have **zero entries**, despite the file's own "Ledger discipline": "Any
theorem/claim must name the assumptions it consumes. If an assumption is withdrawn or
falsified, corresponding claims move to conditional/refuted." The inaugural stage-1 lanes
(exact_lab, Lean Inaugural, NSTC1-*) are also absent from the census; their scopes currently
live in `exact_lab/README.md` ("Exact conventions and scope"), the Lean README ("Limits and
non-goals"), and `claims.tsv` caveat columns — good per-artifact practice, but the
corpus-level instrument was abandoned fourteen rounds ago (critique T6, confirmed by the GLM
stage-1 audit). Practical consequence: any consumer of `ASSUMPTIONS.md` (e.g., a stage-2
worker checking whether withdrawing an assumption affects inherited results) will find no
trace of the flagship line's exogenous-word time, free rendezvous, AND-enabledness,
initialization, or observer assumptions there.

## 4. Novelty boundaries

### 4.1 Defensible within scope (keep; cite with qualifiers)
- **Inherited:** Round-32 certified GC-necessity separation with Lean-checked witness; Round-34
  exact-profile lossless budget classification for the R=7 spec (witnesses *and* exclusion
  certificates); Round-35 separation ladder (static → refined → operational → lossless) with
  minimality under a declared ordering; Round-37 **Lean constructive semantic bridge**
  (`full_width_accept_implies_genuine_lossless` — the round's real theorem); the verification
  infrastructure pattern (independent verifiers reconstructing from raw inputs, mutation
  tests, blinded filter isolation, additive errata).
- **Inaugural:** the exact finite identifiability census (15 settings, 3018 language classes,
  2366 proper; 13 minimal proper witnesses; forced/refuted/ambiguous tick-layered modalities);
  injective-label recovery (Prop 1, checked on all 4231 n=5 labelled posets); silent-event
  unbounded depth/width plus the induced-subposet invariance proof; the `I_L` vs
  event-comparability divergence (0 trace-closure violations; 1947 ternary miss records;
  0 reverse); Lean no-global-clock renderings (exact order-reflecting Nat clock; weak-order
  layered tick) with compiled witnesses; canonical separated residual quotient uniqueness;
  equal-cardinality residual-identical non-isomorphic witness.
- **Program-level novelty of the prior-art memos:** each of the three completed memos closes
  with an explicit novelty boundary (e.g., `causal_inference_contextuality.md`: SCM/do-calculus
  answers *given a graph, what interventional quantities are computable*, not NSTC's inverse
  machine-realization question — though the "identifiability" term collision must be managed;
  `tensor_geometry_ca.md`: contraction graphs encode factorization not temporal order, rank is
  not compositional, CA classification is not algorithmically total, causal-set order→conformal
  results hold only under distinguishing hypotheses).

### 4.2 At-risk / conditional (do not inherit without action)
1. **"Arbitrary-width consistency characterization" (R36/37)** vs Freuder/Dechter — no ledger
   records; equivalence with strong k-consistency unproved/unrefuted (E8a). Until then the
   claim should read: "k-consistency-style fixed point on a new decision-CSP encoding, plus a
   Lean constructive bridge; classical ancestry unrecorded."
2. **Availability realization framework** vs Hartmanis–Stearns subdirect decomposition — veto
   semantics is the plausible delta, unisolated (E8b).
3. **"Correlation-elimination memory premium"** — n=1 spec, one box-fiber definition, one
   cost coordinate (state count; +1 bit / +21 entries / +84 table bits in other metrics);
   definition-relative until E2's rival-definition census and E6's observer-relativization run.
4. **"Least benchmark-sufficient width 4"** — benchmark-indexed (minimal obstruction size of
   one 150-spec sibling family); not a general consistency-depth constant.
5. **"No simultaneous update / endogenous pass ordering" scope prose** — inverts under
   natural reading in the all-shared scope (critique O3/O5).
6. **Box-losslessness** — a representation-repair without a fixed operational scenario;
   trivially attainable by diagonal replication in-scope; known to fail exactly where locality
   begins (private/proper-subset actions, Round-33 negative test).
7. **Exact-lab census** — bounded (`n≤5,k≤3,m≤4`), omniscient complete-log observer,
   conflict-free posets; process-mining/poset-mining adjacency only modestly searched.
8. **"Spacetime" title** — inherited flagship universe is spatially vacuous (no topology,
   distance, or address exists in-scope); the genuine spatial content lives in the CA line
   (Rounds 9–18) under incommensurable cost ontologies. Every future synthesis must re-derive,
   not inherit, any spacetime reading (critique T2/O8).

## 5. Concrete recommendations

1. **Rewrite the Round-36/37 novelty ledger (additive) and run E8a.** Append
   Freuder 1978/1982, Dechter 1992 records to the round-37 `source_validation.json`; prove or
   refute "width-k acceptance = strong k-consistency on the decision CSP with
   reachability-coupled viability." Either outcome is publishable and rewrites the "own
   arbitrary-width bounded consistency" novelty-matrix row.
2. **Run E8b and isolate the veto.** Add Hartmanis 1960/1966, Demlová–Demel–Koubek 1981,
   Masunaga et al. 1976 records; characterize whether collective refusal creates
   decomposability that classical subdirect theory forbids (Round-30 chain family is the
   natural first test).
3. **Backfill `ASSUMPTIONS.md`.** Minimal additive fix: grouped stubs `G27` (Round-26–31
   availability/joint-cover semantics: exogenous action-word time, free rendezvous,
   AND-enabledness, all-zero init, mask-oracle observer, binary outputs, reachable-only
   counts), `G28` (Round-32/34 box-fiber lossless and budget semantics), `G29`
   (Round-35/36/37 benchmark family and width-filter scope), `G30` (exact-lab finite log
   model), `G31` (Lean Inaugural abstract models) — each pointing to the authoritative
   per-round sections. Restore the ledger discipline rule for stage-2: every lane adds its
   entry at lane start.
4. **Amend the brief's "Existing foundation" paragraph** (smallest edit, highest leverage):
   qualify the Round-34 premium as "one certified spec, one correlation-elimination
   definition (per-residual box fibers), one cost coordinate; no spec-level premium in the one
   surveyed 150-spec family," qualify Round-37 as "benchmark-relative least sufficient
   width 4," and add "synchronous two-component all-shared product" to the model description.
5. **Gate inheritance of the premium on E1–E6**, with **E4 (Cadence message-passing
   re-derivation of the R=7 spec) as the single highest-priority experiment for program
   coherence**: if the premium survives endogenous time, the T1 tension is harmless; if not,
   the headline is universe-relative.
6. **Before any stage-2 priority claim on the census question**, commission a dedicated
   literature scout on process mining / concurrency inference / poset mining (beyond the
   modest `exact_lab/prior_art.md` search), and cite/distinguish Armas-Cervantes 2019,
   Fernandez et al. 2013, Heath–Nema 2013, Leemans et al. 2022 in any partial-observation
   extension.
7. **Keep trace-theory scoping pinned**: in all stage-2 prose, name which "trace" notion is
   meant (LTS interleaving vs Mazurkiewicz), and keep the Lean caveat (fixed process-label
   independence) adjacent to any trace claim; note Zielonka takes `(Σ, dom)` as given.
8. **Cross-model audit for inherited flagship claims**: the persisted Round-35/36/37 audits
   are all deepseek-4.1-flash-family (critique T8); any stage-2 claim that leans on
   Round-32/34/37 should get a non-deepseek independent check.
9. **Complete the remaining interrupted prior-art lane** (distributed synthesis / partial
   order): the inherited ledger's only distributed-theory record is Pnueli–Rosner 1990; the
   I/O-automata / trace-theory / epistemic-knowledge survey is still queued and is the largest
   missing prior-art coverage for the program's declared distributed direction.
10. **Terminology**: replace "correlation-elimination memory premium" with
    "box-fiber marginal-reconstructibility state-count premium" (or earn the old name via
    E2/E6); keep "identifiability" disambiguated from SCM/causal-inference and
    Bellman–Åström structural identifiability (three distinct notions now circulating).

## 6. Status of this lane

- This audit discharges the "Novelty/inherited-claims audit" paused lane for the inherited
  Round-32/34/37 scope and the assumption-ledger gap. It does **not** replace the still-open
  distributed-synthesis/partial-order prior-art survey, the E8a/E8b mathematical experiments,
  or the E1–E6 falsification program; it also does not re-verify external citations by web
  fetch (Freuder/Dechter/Hartmanis DOIs are carried from the critique lane's verified session
  searches; process-mining/trace-theory citations from the memos' own verification tags).
- No repo files were edited; findings are recorded here for the stage-2 synthesis to consume.

**Findings:** inherited claims are exact and certified **within** the two-register all-shared
synchronous scope; the corpus's own instruments (novelty ledger, assumption census) have not
kept pace with the claims' prominence; two classical-theory overlaps (CSP consistency,
machine decomposition) are unrecorded in the ledger and formally unresolved; the inaugural
exact-lab/Lean results are honestly bounded, with process-mining adjacency the main
residual search risk.
```

---

## Review

- **Correct:** Inaugural stage-1 artifacts are internally consistent and honestly scoped — manuscript, `claims.tsv` (NSTC1-01..10), and `exact_lab/report.md` agree on all census numbers; hidden assumptions are inventoried rather than smuggled (`report.md` §8, Lean README limits); the interrupted novelty-audit lane is now discharged by the artifact above. Verified: Round-37 ledger has exactly 11 records, all R33-inherited, zero CSP entries (`source_validation.json` lines 60–198); `ASSUMPTIONS.md` ends at Round-23 (G26); Round-32/34/37 anchor numbers match the manuscripts.
- **Finding (P1, inherited, not caused by stage-1 diff):** Round-36/37 novelty matrix claims "own arbitrary-width bounded consistency" with zero CSP-consistency records in the ledger — unchecked rediscovery risk (Freuder 1978/1982; Dechter 1992). Smallest fix: E8a + additive ledger records (artifact §5.1).
- **Finding (P1, inherited):** `ASSUMPTIONS.md` stops at Round-23; Rounds 24–37 (everything the brief names as foundation) have no census entries, violating the file's own ledger discipline. Smallest fix: stub entries G27–G31 (artifact §5.3).
- **Finding (P2):** Brief's "Existing foundation" wording overgeneralizes the single-spec Round-34 premium and the benchmark-indexed width-4 statistic; "no simultaneous update" scope prose inverts under natural reading. Smallest fix: scope qualifiers (artifact §5.4).
- **Finding (P2):** Exact-lab prior-art search is self-described as modest; process-mining/poset-mining adjacency needs a dedicated scout before any stage-2 priority claim (artifact §5.6).
- **Merge verdict:** **OK with notes** — the audit artifact is complete and evidence-backed; the P1 items are inherited-corpus governance gaps, not stage-1 regressions, and are queued as stage-2 actions. Artifact returned above for persistence at `notes/nstc_inaugural/stage2/audit/novelty_inherited_assumptions.md`; no other files were edited.
