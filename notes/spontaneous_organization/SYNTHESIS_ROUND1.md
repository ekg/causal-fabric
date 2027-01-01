# Spontaneous, Self-Maintaining Organization — Round 1 Synthesis

*Fresh synthesis investigator record, 2026-12-31. Additive only. This file
reports on Round 1 lane artifacts; it does not edit any lane, orientation,
program brief, Stage-1 or frozen prior artifact. No commit was made and no
file was staged.*

*Seventh-auditor sync note (later worker, 2026-12-31): **original agent read
compliance was not documented and is NOT relied upon**. The current
synthesis has been freshly revalidated by a worker who read `AGENTS.md`,
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
`manuscript_necessary_fabric.md` in full before reading any prior notes (this
sync did so), with all retained claims rechecked against the corrected
lane/hierarchy evidence. Prior inventories are historical records only and
are not relied upon. This sync corrected (i) cycle6/path6/grid2x3 scheduling
probabilities and law labels (cycle6 L6 word-uniform 212/624=53/156 is
reported separately from enabled-event 11/32; no reversed fraction), (ii)
the arbitrary-weight full-box total-correlation criterion (`TC=0` iff the
distribution factorizes as its marginals; product
`[[1/3,1/3],[1/6,1/6]]` has exact `TC=0`; non-product
`[[2/5,1/10],[1/10,2/5]]` has `TC=13/5−log2 5>0`; uniform-on-support `TC=0`
iff support is the full box, and non-full-box support forces `TC>0`) plus G
verification counts (verifier PASS 29 tamper probes, pytest 15 passed,
deterministic results SHA-256
`82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5`, SVG
SHA-256 `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`),
(iii) the fairness distinction (finite collapse is for run-level Gouda
transition strong fairness GF; event/site SF gives only `FR_SF ⇒ T`, not the
converse; no transfer to the every-linearization trace convention;
`FR_WF ⇒ FR_SF ⇒ FR_GF` strict at both steps), and (iv) the
scheduler-information theorem's general binary-event bound
`D_KL(P_sigma||P) ≥ d_2(p||q)` for arbitrary success probability `p`, with
`log2(1/p)` only the `p=1` forcing special case and not equivalent to a.s.
success. Only the nine permitted notes files were edited in this sync
(including `theorem_map.tsv`); no commit.*

*Prior correction-sync note (historical, 2026-12-31): this file was updated to
synchronize the corrected Lane G uniform-total-correlation identity/upper bound
and L-shape counterexample, the corrected path6 six-event counts (35/160 goal,
125 fail, 160 terminal, 5 all-scaffold), and the corrected finite hierarchy
fairness/bottom-SCC criterion (including Model D and `FR_WF ⇒ FR_SF`). The
reading inventory in §0.1 and the verification update in §8 are this sync's
record; prior-round inventories are retained as prior records, not
retroactively amended.*

## Report (≤250 words)

Round 1 is exact but largely calibration-based; no blinded homogeneous
discovery-world run exists yet. A gives finite symmetry boundaries and a G36
search on supplied K_n/C_n, not self-maintenance. B gives the
conditional selection-information/KL theorem (general D_KL ≥ d_2(p||q);
D_KL ≥ log2(1/p) only at a.s. forcing p=1; sandwich
log2(1/p) ≤ c ≤ log2(1/p)+log2 N_G), exact path6/cycle6 rarities and fairness
failures; a concurrent adversarial review finds B2's global trace-independence
definition unsound as stated, though path6/cycle6 footprint quotients remain
valid. C gives a rootless S4-symmetric decay/repair world (ring 8/8, tree 7/7
restoration), potential separation (K4 3, C4 5, P4/2K2 unrecoverable) and
extinction boundaries. D finds matched-budget maintenance minima
topology-invariant — largely a one-site-write lower-bound artifact — plus
Q4≅torus and diameter≠dimension. E separates accumulation from
replication/differentiation/computation/retention ablation. F gives exact
family/scaling results, law-dependent typicality and finite-absorption
warnings. G proves L1 coarse-graining monotonicity, r≥2 failures, zero static
premium, the corrected uniform-support TC decomposition/upper bound, the
full-box `TC=0` iff product-marginals criterion, an L-shape counterexample,
and no single scalar.
H gives DEW and SROS formalisms. The seven
levels are not total; team1/team2 disagree on preparation (L1), positive vs
a.s. typicality (L3), repair reachability (L5), and maintenance in L7. No
lane operationally tests organization being necessary for its own
continuation. The noisy-probe zero-error claim is refuted; sup=1 is not
attained. Physical lifts are unclaimed. Next: canonical definitions, blinded
discovery worlds, trace repair, and A/F/G artifacts.

---

## 0. Orientation record (AGENTS.md requirement)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can a
   universe of locally interacting, initially interchangeable components
   spontaneously develop persistent, differentiated, cumulative organization
   that becomes necessary for its own continued existence? What does such
   organization require of its causal fabric, and what causal geometry does it
   generate in return, with time endogenous to causal relationships?
2. **Alternatives, competing formulations, assumptions.** Apparent
   organization may be supplied by: declared potential connectivity; a
   privileged root/site/index or activation orientation; a hand-designed
   scaffold, type ladder or seed; a favourable scheduler/planner history;
   linearization counts mistaken for causal histories; a static snapshot
   invariant; a scalar count of sites/types/events; a measurement/observer
   frame; or a supplied target shape. Competing organizations in Round 1:
   Team 1's finite event-world hierarchy, Team 2's independent
   preparation/fairness formulation, DEW recurrent supports (H1), SROS
   sectors (H2), COT/RAF/CAF, self-stabilization and closure of constraints.
   Assumptions are declared per lane; all physical/quantum/gravity lifts
   require additional axioms and remain unclaimed.
3. **What counts as advance, boundary, failure.** Advance: a precise
   implication/counterexample map across the seven levels with weakest side
   conditions; a general theorem relating scheduling information/causal
   equivalence to organization; a genuinely rootless homogeneous
   decay/repair-closed mechanism with generated connectivity; matched-budget
   geometry and cumulative measures; asymptotic families; representation
   invariants; cross-formalism comparison. Boundary: exact non-implications,
   schedule dependence, finite/infinite collapses and separations, supplied-
   structure limits. Failure: encoding target shape, mistaking supplied
   geometry/seed/scheduler for spontaneous organization, conflating
   linearizations with causal histories, reducing organization to a static
   count, or claiming physical lifts without axioms.
4. **Avoiding count/checklist progress.** Theorems, tests, tamper probes,
   exact enumerations and checker passes are verification scaffolding only.
   Round 1's conceptual output is the map of distinctions, exact boundaries,
   and the honest identification of what remains calibration rather than
   discovery. No single scalar is accepted as "organization".
5. **Unresolved and redirection.** Canonical level definitions; asymptotic
   scheduler information; fair/typical repair; seedless/generated-connectivity
   self-maintenance; whether maintenance geometry adds content; non-count
   unbounded capacity; exact infinite-volume statistics; frame-independent
   invariants; blinded cross-formalism discovery worlds; full Lean
   formalization. Findings redirect the next cycle away from refining one
   six-site calibration world toward genuinely homogeneous discovery worlds
   and cross-lane shared benchmarks.

### 0.1 Reading inventory (historical records; not relied upon for orientation compliance)

**Mandatory-orientation status (seventh-auditor sync, 2026-12-31).**
Original agent read compliance was not documented (the original inventory
below did not list `AUTONOMOUS_ORGANIZATION_AGENDA.md` or
`manuscript_necessary_fabric.md`) and is **NOT relied upon**. The current
synthesis has been freshly revalidated by a worker who read `AGENTS.md`,
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
`manuscript_necessary_fabric.md` in full before reading any prior notes (this
sync did so), then read the corrected `programs/G_information_team1.md`,
`programs/B_scheduling_team1.md`, `programs/B_scheduling_team2.md`,
`hierarchy/{team1.md,team2.md,SYNTHESIS_AND_COUNTEREXAMPLES.md}`, the nine
permitted Round-1 notes files, and the G lane verifier/tests/run_all
read-only; all retained claims were rechecked against the corrected
lane/hierarchy evidence. The prior inventories below are historical records
only and are not relied upon.

**Prior correction sync (historical, later worker, 2026-12-31).** Before
editing, that worker read in full:
`AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, and
`notes/spontaneous_organization/orientation.md`. I also read in full all
required Round-1 notes used for this sync: `programs/G_information_team1.md`;
`hierarchy/{SYNTHESIS_AND_COUNTEREXAMPLES.md,team1.md,team2.md}`; the eight
Round-1 note files `SYNTHESIS_ROUND1.md`, `ADVERSARIAL_REVIEW_ROUND1.md`,
`STATUS.md`, `claims.tsv`, `evidence_record.md`, `discoveries.md`,
`dispositions.md`, `VERIFICATION_ROUND1.md`; and
`next_cycle/{scheduling_theorem_plan.md,self_maintenance_plan.md}`. For the
G re-verification I read `g_information/{verifier.py,test_g_info.py,run_all.py}`
in full and inspected `data/results.json` via exact SHA-256 and a deterministic
redirection rerun (no lane file written).

**Prior-round inventory (historical record only; original read compliance not
documented and not relied upon).** `evidence_record.md` §2 records the
original synthesis's stated reads: `AGENTS.md`;
`DIRECTION.md`; `SPONTANEOUS_ORGANIZATION_PROGRAM.md`;
`notes/spontaneous_organization/orientation.md`, `protocol.md`,
`HISTORICAL_CORRECTION_NOISY_PROBE.md`, `VERIFICATION_ROUND1.md`; hierarchy
`team1.md`/`team2.md`; `programs/*.md`; `literature/01–03`; lane files; and
states that the concurrent `hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md` was
then read in sections 1, 2 and 6 and the two `next_cycle/*.md` plans were
skimmed at headings only. That earlier inventory did not include
`AUTONOMOUS_ORGANIZATION_AGENDA.md` or `manuscript_necessary_fabric.md`; I do
not attribute those full reads (or the full hierarchy/next_cycle reads) to the
prior round. This sync's orientation record above follows the AGENTS.md /
`SPONTANEOUS_ORGANIZATION_PROGRAM.md` / `orientation.md` requirements and
cites `DIRECTION.md`.

---

## 1. Evidence labels, status vocabulary, and calibration-vs-discovery audit

Status terms follow `protocol.md` §9: **theorem**, **counterexample**,
**empirical** (exact finite computation), **calibration**, **protocol**,
**refuted**, **open**. "Bounded" results are recorded as `empirical` or
`counterexample` with explicit finite scope; they are not general theorems.
No physical, quantum, gravity, agency, novelty or priority claim is made.

**Calibration vs discovery (protocol §3).** Calibration worlds (path6,
cycle6, hand-designed scaffolds/type ladders/DEW/SROS examples) validate
instruments and exact enumeration; they are never evidence of spontaneous
organization. Discovery worlds require homogeneity, explicit symmetry
accounting, no encoded target, declared supplied-vs-generated connectivity,
and no special structure-installation action, with three-role separation
where feasible.

| Lane | What was run | Classification | Protocol completeness |
|---|---|---|---|
| A | exact pair-event worlds on supplied `K_n`/`C_n`; G36 structural rule search n=4,5,6 (+ selected scaling n≤10) | finite exact theorems + unblinded prototype search on supplied graphs; ring supplies 1D geometry | **incomplete:** no prereg, manifest, claims, dispositions, evidence_record |
| B | exact path6/cycle6 calibration; trace quotient; fairness SCCs; T1–T8 abstract worlds | calibration-only, unblinded, declared deviation; finite theorems/counterexamples | complete |
| C | exact K4/C4/P4/2K2 n=3,4 rootless symmetric decay/repair world; hand-designed rules | finite exact calibration/prototype; supplied potential P; seed initial asymmetry | complete |
| D | exact 13 n=6/8 worlds, n=16/20/64 profiles; supplied adjacency | unblinded single-worker provisional; exact finite boundary map; all adjacency supplied | complete |
| E | exact finite path/type/lift prototype n≤6,K≤5; open family d≤6 | declared-schema prototype/boundary; not homogeneous/emergent | **incomplete:** missing `prereg.json` |
| F | exact/symbolic generational families + contact-process family | calibration + declared interacting-particle specialization; exact finite/asymptotic results | **incomplete:** no prereg, manifest, claims, dispositions, evidence_record |
| G | exact finite relational calculus; read-only Round-32/34 audit | finite relational facts from committed certificates; not discovery worlds | **incomplete:** no prereg, manifest, claims, dispositions, evidence_record |
| H | H1 DEW W0/W1/Wloop; H2 SROS M0+/C1+/C2/C4 | hand-designed calibration only; competing formalisms | notes only (no lane directory/protocol artifacts; no Lean for H2) |

**Conclusion of audit:** no pre-registered, blinded, homogeneous, rootless,
target-free discovery-world run exists in Round 1. All positive organization
results are calibration/prototype/boundary evidence except exact structural
theorems that hold over declared finite model classes. This is the central
honest qualification of the round.

**Concurrent adversarial review.** `ADVERSARIAL_REVIEW_ROUND1.md` (written
17:53 by a concurrent read-only reviewer; not modified here) accepts the
round as calibration/boundary/synthesis but records blockers/majors:
(i) B2 Definition 1.2/Lemma 1.1 global causal-trace independence is unsound
as stated (one-site counterexample `a:0→1`, `b:1→2`; `ab` legal, `ba` illegal,
yet `(a,b)∈I_W` vacuously); path6/cycle6 footprint quotients used explicit
diamond checks and are unaffected; (ii) Team 1 W6 vs Team 2 U direct conflict
on L7→L5; (iii) the central "organization necessary for its own continued
existence" condition is operationalized nowhere; (iv) A/E/F/G lack required
protocol artifacts; (v) D1 matched-budget invariance is largely a
one-site-write lower-bound artifact; (vi) E2's strong obstruction citations
lack a primary-read ledger and should be downgraded to leads. The reviewer's
note that F's program note is absent is stale in the current filesystem:
`F_statistical_team1.md` exists (17:49) and was read; F's README link now
resolves. All other blocker/caution findings are incorporated below. The
reviewer did not rerun tests or recompute numbers; these findings are
provisional like the round.

---

## 2. Seven-level hierarchy: provisional implication/counterexample map

### 2.1 Team 1 and Team 2 formulations

**Team 1** (`hierarchy/team1.md`) works with local-event systems
`U=(V,(X_v),A,(R_a,W_a,r_a),x_0)`, no primitive clock, causal traces by
declared independence, and levels:
L1 planner-achievable; L2 legally reachable;
L3 `Typ^{a.s.}_mu` (with `Typ^+` separately);
L4 `FR_F` over declared fair causal histories;
L5 `SM_∃` = reachability + affectedness + D-closure of the legal attractor;
L6 `SE` = no-bypass gateway + new capability;
L7 `Cum-∃` = infinite development chain with gateway, retention and unbounded
non-count behavioural `Cap`. It proves finite end-component collapses and
W1–W11 non-implications, and gives Lean-ready statements.

**Team 2** (`hierarchy/team2.md`) works with `U=(X,→,x_0,K,δ)`, preparation
`I`, fairness = trace-fair (Mazurkiewicz classes, not linearizations),
terminal runs counted, and levels:
P planner-achievable (exists `x∈I`, `x→*O`; preparation-dependent);
R finite `x_0→*O`;
T `P_K(limsup X_t∈O)>0` (positive recurrence probability);
F every fair maximal run from `x_0` visits `O`;
M `∃∅≠C⊆O, ∀c∈C,d∈δ, ∃d(c)→*C` (existential repair; unreachable allowed);
S `∃C⊆O, q∈O′: x_0→*C→*q, q∉Reach_{U\C}(x_0)` (conduit/gateway);
U infinite `x_0`-run with nested M-sets `C_1⊊C_2⊊…`, unbounded repair-depth
`ρ`, each S-conduit to next. It gives exact models A/B/D/F/E and warnings
(∃ repair hides scheduler; F depends on weak/strong/trace fairness;
conduit-trivial if O,O′ arbitrary; fixed-X ceiling definition-dependent).

**Concurrent hierarchy synthesis note.** `hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md`
(17:57, concurrent; outside the original mandatory input list; read-only)
independently aligns the two formulations and proposes provisional canonical
readings: C-L1 `Prep(I)`, C-L2 legal reach, C-L3 a.s. typical, C-L4 `FR_{γ,S}`,
C-L5 strong `SM_∃`, C-L5_loc Team 2 `M`, C-L6 `SE`, C-L6_gw Team 2 `S`,
C-L7 behavioural `Cap`, C-L7_M nested M/ρ (`U`), C-L7_+ `C-L7 ∧ C-L5` bridge.
It also flags Team 2 model E as under-specified (`⊤→c`, `K(fail)=1`, index/O/C_k
not fully defined) and gives a unified W1–W11/A–F cross-reading. The map below
is consistent with that note; parent should reconcile the two before Round 2.

### 2.2 Disagreements between Team 1 and Team 2 (recorded, not papered over)

1. **Planning/preparation (L1 vs P/R).** Team 1's unrestricted-legal-event
   planner is definitionally L2; Team 2's P allows a preparation class `I`
   and separates P from R (model A: P and M, not R). This is a definitional
   disagreement about planner powers, resolved only by declaring whether
   initial-state/preparation choice counts as planning; Team 1 already keeps
   exogenous `L1^C` separate.
2. **Meaning of "typical" (L3 vs T).** Team 1's L3 is almost-sure typicality;
   Team 2's T is merely positive probability of `limsup` recurrence. Under
   full support and finite-time hit, positive probability collapses to legal
   reachability (`Typ+ ⇔ L2`), so Team 1 uses a.s. as the first genuinely
   typical notion; Team 2's T can hold while a fair avoiding run exists
   (e.g. C4: T but not weak-fair). The word "typical" must not cover both.
3. **Self-maintenance reachability/affectedness (L5 vs M).** Team 1's `SM_∃`
   requires nonempty reachable organization, affectedness and D-closure of
   the legal attractor; Team 2's M allows an unreachable static `C` and does
   not include affectedness or activity (model A is P,M,¬R; C1+ is active
   restoring but undifferentiated). Team 2 explicitly warns that `∃ w`
   repair hides a repair scheduler; Team 1's L5 also hides one (choice of
   repair word) and must be paired with fair/typical repair modes.
4. **Unbounded development and maintenance (L7 vs U).** Team 1's L7 is
   one-way unbounded capability growth and does **not** imply L5 (W6:
   `one_way_unbounded` is L7 but not L5/FR/T). Team 2's U builds in M, S and
   R by definition (U⇒M,S,R) and adds unbounded repair-depth `ρ`; a finite X
   cannot have nested sets. These are different predicates:
   *unbounded one-way growth* vs *unbounded self-maintaining cumulative
   development*. Both agree counts are not capacity and finite state forbids
   L7/nesting.
5. **Fairness convention.** Team 1 defines both run-level fairness and a
   separate every-linearization trace convention (`FR^{tr}`); Team 2 defines
   trace-fairness directly on Mazurkiewicz classes. Both agree fairness
   granularity is substantive; B Team 2 T7 proves linearization-level
   fairness is not trace-invariant, and B T3/T5/T8 give exact finite
   separations of site/weak/label-strong/Gouda. Transition-level Gouda
   fairness is defined on runs; no transfer of a run-level GF collapse to
   the every-linearization trace convention is claimed (T7).
6. **Finite conversion statements.** Team 1: finite full-support branching,
   for **run-level Gouda transition strong fairness** GF (every transition
   from a recurring state occurs infinitely often),
   `T(hit) ⇔ FR^{run}_{GF} ⇔` no bottom SCC (closed recurrent class) disjoint
   from `O` is reachable from `x₀` by a positive-probability path avoiding
   `O` (equivalently, after stopping/absorbing at `O`, every reachable bottom
   SCC meets `O`); `T(persist) ⇔ FR^{run}_{GF}(persist) ⇔` all reachable
   bottom SCCs `⊆ O` in the unstopped chain. Event/site/process strong
   fairness is strictly weaker as a run condition: it gives only
   `FR^{run}_{SF} ⇒ T`, and the converse is false even in finite full support
   (W12/T8 label-strong avoiding run). `FR^{run}_{WF} ⇒ FR^{run}_{SF} ⇒
   FR^{run}_{GF}` strict at both steps (W11; W12/T8). Team 2: `R→T` iff
   reachable bottom class meets O; `R→F` iff no fair trap outside O (O
   closed; every reachable state can reach O; finite sufficient condition is
   transition-level Gouda fairness, not event/site SF); `M→R` needs
   `C∩Reach(x0)≠∅`; `S→U` needs unbounded `ρ`. Model D (`x₀→c→q⇒q`,
   `O={c}`) hits the target deterministically before entering the disjoint
   closed class `{q}`, so the unqualified criterion “every reachable bottom
   SCC meets O” is false; the `O`-avoiding-path qualifier is essential. These
   are compatible once Team 2's positive-probability T is distinguished from
   Team 1's a.s. T; direct combination is provisional.

### 2.3 Provisional implication/counterexample map

`✓` = holds by definition or proved; `✗` = refuted by exact counterexample;
`cond` = needs stated side condition; `open` = definitional or unresolved.

| Relation | Team 1 | Team 2 | Synthesis status / weakest condition |
|---|---|---|---|
| L1 ↔ L2 | ✓ definition (unless exogenous C) | P vs R distinct (preparation) | **open/definitional**; declare preparation class; report `L1^C` separately |
| L2 → Typ+ | ✓ under full support | — | ✓; positive finite-hit probability adds no level |
| L2 → L3(a.s.) | ✗ | R→T only reachable bottom class meets O | **cond**: finite full-support no bottom SCC/closed class disjoint from O reachable from x₀ by a positive-probability path avoiding O (Model D: deterministic target hit before a disjoint closed class; unqualified “every reachable bottom SCC meets O” false); infinite trap criteria fail (W1, W2, W6, W9) |
| L3(a.s.) ↔ FR^{run}_{GF} | ✓ finite full-support (F1); ✗ infinite (W2) | finite Gouda equivalence under absorbing G | **cond**: finite + full support + target closure + run-level Gouda transition strong fairness (every transition from recurring state occurs infinitely often) + no avoid-O reachable closed end component; event/site SF gives only `FR_SF ⇒ T` with converse false (W12/T8); `FR_WF ⇒ FR_SF ⇒ FR_GF` strict at both steps (W11; W12/T8); no transfer to every-linearization trace convention (T7); `T⇏FR` infinite (W2) |
| FR^{run}_{SF} → L3 | ✓ finite full support (implication only); ✗ if μ not a.s. fair (W9) | — | **cond**: finite full support gives `FR_SF ⇒ T`; converse false (W12/T8); for general μ require a.s. fairness (W9's `inc^ω` is GF-fair, so not a GF separation) |
| FR_WF → FR_SF | ✓ | — | ✓ (`SF ⊆ WF`); `FR_SF ⇏ FR_WF` even finite (W11, T5) |
| FR_SF → FR_GF | ✓ finite full support | finite Gouda sufficient | ✓ (GF-fair runs are event/site SF in finite state); strict: W12/T8 has `FR_GF` true and `FR_SF` false; no transfer to every-linearization convention (T7) |
| FR → organization | ✗ without closure | ✗ | **cond**: closed target + weak stabilization (Gouda Thm 8) or fair repair closure; all-VAC lasso/T3/T5/T8/W8 |
| L5 → L2 | ✓ by definition | M→R needs C∩Reach | **disagreement**: Team 1 includes reachability; Team 2 M allows unreachable static C |
| L2 → L5 | ✗ | — | **cond**: D-closure + affectedness; W3; no_decay static persistence excluded |
| L5 → L3/L4 | ✗ (base SM∃) | ✗ | **cond**: SM_F/SM_μ for repair + no forming trap; W8 |
| L3/L4 → L5 | ✗ | ✗ | **cond**: disturbance closure/repair closure; W3 |
| L2 → L6 | ✗ | — | **cond**: no-bypass gateway + new behavioural capability |
| L5 → L6 | ✗ | M↛S | W4 repair_static; M0+ (M not S) |
| L6 → L5 | ✗ | S↛M | W5 consume_pipeline; need repair closure |
| L5∧L6 → L7 | ✗ | — | **cond**: unbounded non-count Cap/resource; W10 finite caps |
| L6 → L7 | ✗ | U⇒S but S alone not U | finite/bounded chain; S→U needs unbounded ρ |
| L6 → L4/L3 | ✗ | S↛T | W6 fair abort; team2 model F (M,S; ¬T,U) |
| L7 → L5 | ✗ (W6) | U⇒M by definition | **definitional disagreement**: split one-way growth vs self-maintaining cumulative |
| L7 → L6,L2 | ✓ | U⇒M,S,R | ✓ |
| L7 → FR/T | ✗ | U↛F,T | W6; fair abort/positive decay hazard; both agree |
| L4/T → L7 | ✗ | — | W7 tick_tock; recurrence/noise not accumulation |
| finite state → L7 | ✗ | fixed-X nesting impossible | ✓ impossible; unbounded state not sufficient (W2/W6/W7) |
| L1/L5/L6/L7 → L2 | ✓ | R follows where reachability declared | ✓ for finite/chain formation clauses; M alone does not imply R |
| representation invariance | ✓ item 13 | trace quotient | finite relabeling/trace transport ✓; general intrinsic simulation open |

**Seven-level statuses.** Exact theorem/counterexample: non-total hierarchy,
finite end-component collapse for run-level GF, `FR_WF ⇒ FR_SF ⇒ FR_GF`
strictness (event/site SF only `FR_SF ⇒ T`; no every-linearization transfer),
W2/W6/W9 infinite
separations, W3–W11, team2 models. Open: canonical definitions; general
asymptotic L7 and fair/typical repair. This map supersedes no frozen file.

---

## 3. Lane A–H headline results and scopes

### A. Homogeneous universes

**Team 1** (`A_homogeneous_team1.md`; `experiments/.../a_homogeneous/`):
finite homogeneous pair-event universes `(V,E,Q,K,π_E,μ_0)` with supplied
`E=K_n` (no geometry) or `E=C_n` (declared 1D geometry), swap-equivariant
pair kernel, no target shape/root/site. Exact results T1–T6:
- **T1 finite distribution symmetry:** if `μ_0` is `G_law`-invariant and `P`
  equivariant, every finite-time state/path law is `G_law`-invariant; explicit
  equivariance checks 0 violations (n=4,5 exact Fractions; n=6 cycle).
- **T2:** a deterministic swap-equivariant pair kernel cannot split an equal
  pair (`K(q,q)=(r,r)`); the `XX-stay` fair local split coin is a genuine
  asymmetry source.
- **T3:** operational measures (composition entropy, spatial order,
  defect counts, behavioral-partition entropy/ARI) are relabeling-invariant,
  not role counts.
- **T4:** on `K_n`, `spatial_order=0` identically for every state; count
  heterogeneity is not spatial order.
- **T5:** `XX-stay` on `C_n`: equal-edge count `e` non-increasing; even n has
  two alternating absorbing states (from all-0 absorption 1/2 each; expected
  times C4 7.0, C6 22.8077, C8 53.3627); odd n has a `2n` one-defect
  irreducible cycle; on `K_n` count birth-death chain on `{1,...,n−1}` with
  stationary weights proportional to `C(n−1,k−1)C(n−2,k−1)/k`, active
  coexistence with `spatial_order=0`.
- **T6:** G36 = all 36 binary swap-equivariant structural pair rules (equal
  action stay/flip-both/fair-split; mixed action stay/swap/copy0/copy1); no
  rule mentions site/root/shape. Search (36 rules × n=4,5,6, 108 instances per
  graph): 12 rules static from all-0; on C_n 24/108 active spatial order,
  14/108 clustering, 10/108 frozen spatial order; on K_n 55/108 active
  heterogeneous coexistence, all `spatial_order=0`.
- Controls: pure reset noise maximizes behavioral entropy (mean `H_Q=0.866`
  on C6) with no spatial order; voter reaches consensus; deterministic
  `FF-stay` on even rings is active with negative mean spatial order and does
  not reach alternation; noise melting reduces `spatial_order` .4000→0 and
  `H_Q` 1.0→.86483; single-site perturbation repair probability at h=40
  .89997→.03125 as noise increases.
**Scope/boundaries:** finite exact calibration/prototype; supplied ring;
state-level order/repair, not structural decay, role memory, boundary,
generated connectivity or cumulative organization. Prior art: anti-voter /
zero-temperature antiferromagnetic pair dynamics, anonymous population
protocols, randomized symmetry breaking. Missing protocol artifacts.

**Team 2** (`A_homogeneous_team2.md`): independent analytic formulation;
four symmetry layers plus target symmetry; Prop 2.1 deterministic no-free-SSB
(Earman Curie form); Prop 2.2 nondeterministic event-set invariance; Prop 2.3
equivariant stochastic path-law symmetry; Prop 2.4 orbit uniformity and
selection entropy `log2[Γ:Stab]`; Cor 2.5 asymmetry ledger. Exact models
M1–M11: M1 asymmetric fixed points unreachable; M2 seed erased; M3 minimal
stochastic SSB (symmetric distribution, every realization asymmetric, 1 bit);
M4 symmetric distribution from asymmetric seeds; M5 reachability vs typical
vs site-fair (site-fair round-robin avoids target); M6 uniform local rule ≠
interchangeable (path not transitive); M7 symmetric sustained oscillation
without symmetry breaking; M8 leader election impossible deterministically,
`log2 n` orbit entropy; M9 IDs don't remove locality lower bounds (Linial);
M10 law asymmetry confined (all symmetric trajectory); M11 invariant target
probability 1/2. Primary distributed-symmetry literature record (Angluin;
Johnson–Schneider; Yamashita–Kameda; Boldi et al.; Itai–Rodeh; Fraigniaud et
al.; Linial; Earman; Fraser; SEP). No code; no novelty claim.

### B. Informational cost of scheduling

**Team 1** (`B_scheduling_team1.md`, `b_scheduling/REPORT.md`): exact
`Fraction` calibration on path6/cycle6 (supplied graphs; declared read/write
independence). Stage-1 counts reproduced: path6 L5 10/80=1/8; L6 35/160=7/32
(125 fail; all 160 terminal without disruption; 5 all-scaffold dead ends);
cycle6 L5 26/256=13/128; L6 word-uniform 212/624=53/156 (enabled-event and
enabled-site 11/32, distinct from the word-uniform value). All
disruption-free L6 words terminal; goal monotone. Trace classes: path6 L5 32 (16×1, 16×4; 4 goal), L6
32 (all×5; 7 goal), class↔endpoint bijection; cycle6 L5 80 (goal 9), L6 184
(80×4,64×1,40×6; goal 63), endpoints 32, bijection fails. Per-word
`P_UE=P_US` disruption-free; with disrupt actions they diverge (path n=5
P_UH=5/10471, P_UE=433/2240000, P_US=5/629856; TV(UE,UH)≈0.3194,
TV(UE,US)≈0.2077). Fairness: 706-state path / 690-state cycle event-strong-fair
non-goal SCCs with explicit closed walks (lengths 306/246); all-VAC lasso
after `disrupt_0,disrupt_2` is weakly, strongly and Gouda-transition fair and
avoids goal; disruption-free finite dead ends 125/412. Forcing interventions:
3 controlled steps growth-only, 5 full-actions. Theorem 1: for finite
prefix-free histories, baseline `q=P_UE(G)` and any policy with success
probability `p'=P_sigma(G)`, `D_KL(P_sigma||P_UE) ≥ d_2(p'||q) =
p'log2(p'/q)+(1−p')log2((1−p')/(1−q))`; the a.s.-forcing case `p'=1` gives
`D_KL ≥ log2(1/q)` with equality iff `P_sigma=P_UE(.|G)`, and
`E_P[I]≥log2(1/q)+H(P)`; deterministic plan info
`log2(1/q) ≤ c ≤ log2(1/q)+log2 N_G`; exact certificates `b_min·p=14` (path6
terminal), `176` (cycle6); asymptotic rarity-dominates-multiplicity conjecture
open. The general KL lower bound/minimum is not equivalent to a.s. success
(exact `p'=q=1/2`, success `1/2`, 1-bit non-a.s. counterexample, B2 Remark
3.4; T4). Proposition 2: scalar rarity does not determine scheduler
information (path6 n=5 all 1/8 yet word TV 7/20, class TV 7/16; cycle6 n=6
enabled-event 11/32 vs word-uniform 53/156 vs class-uniform 63/184).
Proposition 3: fairness alone insufficient.

**Team 2** (`B_scheduling_team2.md`): exact trace quotient on path6: L5 32
classes (16×1, 16×4; 4 goal); L6 32 classes (all×5; 7 goal); L5 P_E class
masses singleton 1/256, size-4 15/256; goal classes are two of each, so P_E
puts 15/16 of goal mass on size-4 classes vs word-uniform 4/5 and
trace-uniform 1/2; L6 all classes 1/32. T1(k): k independent required events
plus poison; `P_W(goal)→1/e` (info saturates log2 e) while `P_T=1/2^k` and
`P_E=1/(k+1)`. T2 enabled-event vs enabled-site ratio unbounded as n/m→∞; T3
site/weak-fair failure with typical a.s. success; T4 one-shot opportunity
missed by Gouda fairness; T5 weak vs strong; T6 distinct sites need not
commute (`(0,1)→(1,1)` vs `(0,0)`); T7 linearization fairness not
trace-invariant (`aabb` vs `abab`); T8 label-strong vs Gouda. Candidate
Theorem 7.1: finite absorption–information–fairness equivalence under
H1–H4 (finiteness; full-support P_E; finite maximal runs fair; **run-level**
Gouda transition strong fairness); drops of each hypothesis give exact
counterexamples (infinite one-shot garden, non-absorbing G, biased baseline,
terminal failure, site/weak/label-strong/T8, unsound syntactic independence).
The KL bound is a separate conditional statement (Prop 7.2; general binary
bound `d_2(p'||q)`, `I_sel` at `p'=1`) and is not an absorption-equivalence
condition; no run-level GF collapse is transferred to every-linearization
trace fairness (T7). Path6 trace classes↔endpoints at fixed L5/L6 is
calibration-specific.

**Concurrent-review blocker (B2 Definition 1.2/Lemma 1.1).** Defining
`(a,b)∈I_W` iff `a,b` commute at every reachable state at which both are
enabled is vacuous when one event enables the other and they are never
co-enabled. One site `s∈{0,1,2}`, `a:0→1`, `b:1→2`: no state enables both, so
`(a,b)∈I_W`, yet `ab` is legal from 0 and `ba` is not; the general Lemma 1.1
claim that every word in a trace is legal and endpoint-equal is false as
stated. Fix for Round 2: define independence on enabled occurrences with both
two-step orders defined at the actual state, or require a
co-enablement/no-enabling-dependence condition; keep footprint independence as
a separate sufficient relation. The path6/cycle6 trace computations used
footprint independence and explicit diamond checks on all 94 reachable
disruption-free states (60 simultaneously enabled independent pairs, 0
failures), and B1's one-site-write read/write independence is sound there;
T1(k), T2–T8 abstract examples remain exact finite counterexamples where
independence is checked. The trace-quotient rider and any general
trace-soundness theorem in B2 need reproof. Theorem 7.1's finite absorption
equivalence is on the state graph and survives; its "zero scheduler
information" in item (5) is shorthand for zero *selection* information
relative to declared baseline `P_E` (`P_E` itself is a stochastic scheduler),
so report baseline entropy, law symmetry and policy description complexity
alongside `I_sel`/KL.

### C. Self-maintaining causal fabric

**Team 1** (`C_self_maintenance_team1.md`, `c_self_maintenance/`): finite
symmetric local-event world n=3,4; binary node activity; edge lifetime 0..2;
supplied potential pair registers P∈{K4,C4,P4,2K2}; generated connectivity
`E(s)={p∈P: edge register active}`, initially empty. Rules grow (symmetric
XOR boundary: exactly one endpoint active → lifetime 1), conduct (both
directions; active source + active pathway → target active), renew (both
endpoints active → lifetime L), decay_node/decay_edge disturbances.
- K4 is S4-equivariant: 24 permutations, 9,517,824 state/action checks, 0
  mismatches; C4 is D4-equivariant 248,832 checks 0; P4 order-2 16,416 checks 0.
- All four K4 single-seed initials identical: 11,664 reachable states, 716
  reachable closed collectives, min 2 events (seed is initial asymmetry, not
  law privilege). All-inactive has zero enabled actions.
- Closed/regenerative full-lifetime ring S_cycle: 8/8 single active-site
  decays restored in exactly 1 constructive event (node→conduct, edge→renew);
  tree S_tree 7/7. Distinct-site bursts k=1..3 all recoverable; k=4 has 1/70
  unrecoverable (all four nodes decayed); k=8 1/1 unrecoverable. P4 bridge
  edge exhausted after 2 decays is constructively unrecoverable; C4 edge loss
  keeps `closed_collective` true (cost 0) but `cycle_core` false and no
  constructive repair (predicate sensitivity).
- Identical damaged state (active {0,1}, no edges): constructive repair K4 3
  (`grow_02,grow_12,conduct_0_to_2`), C4 5, P4/2K2 unrecoverable; allowing
  decay as repair makes all four min 3 by shrinking active set (sensitivity,
  not maintenance). K4 base damage over 716 collectives/5652 cases:
  {0:2550,1:2760,3:54,unrec:288}; all-actions {0:2550,1:3048,3:54};
  no_grow/no_conduct/grow_both_active reach 0 goals; no_renew L=2 is
  isomorphic to base L=1; no_decay has 0 damage cases (static persistence
  negative); no_edge_decay 2688 node cases all cost 1.
- Matched controls: retain-vs-remove (cost 2) budget 2 success/failure (total
  min 2 vs 4); maintain-vs-decay (cost 3) budget 3 success/failure (min 3 vs
  6). Finite-horizon n=3 K3 uniform enabled-event: planner min 2; visit goal
  by H=1..4 probability 0,1/6,1/6,29/126; all-inactive 1/3,1/3,5/9,5/9.
- Read-only adaptive-model contrast: adaptive has initial node 0 only, highest
  seed 3 goal unreachable, pair 01 only lower-active/higher-inactive, no
  renew/decay; lane C removes these features without refuting the adaptive
  model. No fair-schedule/unbounded/geometry/Lean claim.
**Team 2** (`C_self_maintenance_team2.md`): circular dependence across
commitments; guarded production condition (every event creating a T-role must
locally read a surviving T-role); T1 no role from none under guardedness;
T2 nonempty finite internally closed T forces a type-level production cycle
(realized as ordered token spiral, no instantaneous cycle); distinctions
type closure / constructibility / guarded repair / renewal / fair repair;
counterexample matrix (empty set, free setter, RAF-not-CAF, reversible decay
pair, hydrologic cycle, flame, Rule-184 pattern, path6, Dijkstra ring, Gács,
von Neumann/Langton, Rosen). Lean-ready obligations not yet proved;
`RepairClosed` is existential/planner-level, `FairRepairClosed` distinct and
open.

### D. Emergent geometry

**Team 1** (`D_emergent_geometry_team1.md`, `d_geometry/FINDINGS.md`):
unblinded single worker, 13 finite n=6/8 worlds (path, cycle, grid, star,
complete, K3,3, cube_Q3, Wagner M8), supplied adjacency labelled, base rules
nucleate τ=2/grow/role/disrupt, matched budgets.
- Formation min 5 on all 13; every valid raw pair sharing a common neighbour
  admits 5-event witness; single raw inert on all 13 (zero enabled non-disrupt
  actions, goal unreachable ≤5); removal prefix cost 2 → total min 7; single
  core damage all 5 cost 1; double all 10 cost 2; environment-ablated 1/2;
  triple-scaffold extinction unreachable on all 13. Matched-budget
  self-maintenance is topology-invariant.
  **Caveat (review SC-1):** the equal minima (formation 5, single 1, double 2)
  are largely forced by one-site writes and the five-organized-site goal; any
  five-write witness costs at least 5, single repair writes at least 1, double
  at least 2. The non-tautological content is the variation in accessible
  goal-state multiplicity (3→560) and producer redundancy (6→14), plus the
  rule-degree/single-raw boundaries. State D1 invariance as a one-site-write
  lower-bound lemma plus operational-profile variation, not as a
  geometry-invariance theorem about organization.
- Operational profile differs: budget-5 goal states path8 3 → complete8 560;
  producer_sum all goal states star8 {6:210} → complete8 {14:560}; n=6 path 3
  to complete 60; 13 worlds all identical min costs. Relabeling invariance
  (site permutation + state bijection 0↔3,1↔2) 10/10 on path6, star6,
  grid2x4, cube_Q3. Behavior influence graph `E_beh` equals declared
  symmetric adjacency on all 13 (n=6 per-event exhaustive).
- n=16 exact isoperimetry: torus4x4 and cube_Q4 identical (m=8 boundary
  6,8; balls 5,11,15); circulant16(1,2) same n=16, degree 4, 32 edges, diam 4,
  λ=κ=4 but balls 5,9,13 and m=8 boundary 4,6; cube_Q4≅torus4x4 explicit
  Gray map `(r,c)↦(Gray(r),Gray(c))` (preregistered C8 refuted as null);
  expander16 m=8 edge boundary 6 > grid4x4 4 but < torus/Q4 8; n=20 grid 5,
  expander 6, torus 10.
- n=64: star64 diam 2 and complete64 diam 1 saturate; cube_Q6 diam 6 has
  mean balls 7,22,42 and m=4 boundary 15,16 vs torus8x8 diam 8 balls
  5,13,25 boundary 8,8; binary_tree64 diam 11 λ=1; scalar k=1..3 log-log
  slopes path .986, cycle 1.0, grid 1.455, torus 1.626, cube_Q6 1.756,
  expander 1.714, tree 1.331 — not a dimension estimator.
- Rule-degree boundaries: path6 τ=3 max scaffold 0/unreachable; grid2x3,
  star8, complete6 τ=3 with three raws reach goal 5; path6 τ=1 single raw
  reaches 5; no-grow max scaffold 1/max role 6 unreachable; direct_raw first
  role 1 but goal unreachable. No generated connectivity; n≤64; no
  typicality/asymptotic; provisional.
**Team 2** (`D_emergent_geometry_team2.md`): pre-experimental six geometry
notions (supplied `G_sup`, recoverable `G_rec(I,B)`, intrinsic `G_int`,
necessary `G_nec(C)`, emergent `G_em`, representation-invariant `G_inv`);
non-implication ledger (supplied ⇏ recoverable; recoverable ⇏ intrinsic-unique;
intrinsic ⇏ bounded recoverable; necessary ⇏ emergent; emergent ⇏ necessary;
etc.); `Geo_O=(X_O,K_O,H_O,c_O)` via restoration cost, vital cut hypergraph
(robustness margin κ, cut hypergraph handles redundancy), repair hypergraph,
role quotient/bisimulation, diagnostics D1–D6, T1–T5 tests including decisive
T3 collapse test. No experiment run; no physical lift; causal set/network
geometry/Kleinberg/local-observer prior art recorded. T3 open.

### E. Cumulative organization

**Team 1** (`E_cumulative_team1.md`, `e_cumulative/report.md`): declared
finite path n sites, types `0..K`, lift schema; exact BFS and controls.
- `n=6,K=5`, `chain(3)`=[1,2,3,0,0,0] vs `copies(3)`=[1,1,1,0,0,0] (cost 3
  each): target 4 costs 1 vs 3 (raw 4; gain 3 vs 1); novel one-step `{4}` vs
  `{2}`; frontier gain +3 vs +1; bundle profiles 4 vs 2; max distinct within
  b=1: 4 vs 2; recovery from single-site disruption 1 vs not breadth state.
- Replication: 64 reachable states, 6 copies type1, max distinct 1, novel 0,
  capacity gain 0. Differentiation: 46,656 states, 5 primitive types supplied
  by menu, novel 0, gain 0. Mealy M4: 4 residual functions/capacity 4, output
  `{0,1}`, 296 distinct I/O traces at L=10 (trace growth not capacity).
- Retention ablation: label-sum potential gives breadth cost 1,3,6,10,15 for
  types 1..k vs cumulative 1..5; same one-step gain k and novel target `k+1`
  but sustained novelty `[]`; recovery up to k vs 1; at budget 5 cumulative
  holds 5 types, ablation 2. Raw reach tautological at matched total work
  (if s reachable in c events, `B_b(s)⊆B_{c+b}(raw)`); same multiset equal
  cost can differ in effect (`[1,1,2]`: `[1,3]` vs `[1,2,3]`).
- Dependency-rewire exhaustive: full coverage `(K−2)!/K^{K−1}` = 1/9, 2/64,
  6/625, 24/7776 for K=3..6. Uniform random constructive play (n=5,K=4):
  39 terminals all full, `P(contains 4)=299/9000`, `E[max]=2.19627`,
  `P(all type 1)=6431/81000`; n=5,K=5 `P(contains 5)=1/300`.
- Open family d=1..6: chain cost d, next cost 1 vs raw d+1, gain d, novel
  `{d+1}`, frontier gain d, breadth cost d+1; fixed K=5 saturates; schema
  supplied, domain-relative, not emergent. Theorems E-C1 (chain/gain),
  E-C2 (rewire count), E-C3 (label-sum potential), E-C6 (finite saturation).
**Team 2** (`E_cumulative_team2.md`): theory only; operational `Cap(A)` by
tasks/refinement/cost; distinguishes accumulation, replication, computation,
differentiation, open-endedness relative to observer model, unbounded
family; minimal conditions (organizational closure, RAF, coupled
metabolism-template-membrane, universal constructor, heredity/variation/
selection, quasispecies fidelity); obstructions (fixed finite deterministic
recurrence; Banzhaf finite systems; Chaitin/Holloway–Marks; logical depth;
Löbian obstacle). No empirical claim; sufficiency open. **Caveat:** several
strong obstruction citations in E2's short note (e.g. Hernández-Orozco et al.
2018 Thm 21/Cor 22; Yudkowsky–Herreshoff 2013; Eigen et al. 1988) lack a
primary-read ledger in this round; treat them as leads until verified.
Holloway–Marks 2018 and finite-state recurrence were primary-read and remain.

### F. Statistical and asymptotic theory

**Team 1** (`F_statistical_team1.md`, `f_statistical/results.json`): exact
integer/rational/symbolic study, no Monte Carlo.
- Deterministic generational: reproduces path6 calibration (L5 10/80=1/8;
  L6 35/160=7/32 goal-reaching, 125 failing; all 160 terminal without
  disruption; 5 all-scaffold; histogram
  `(6,0):5,(5,1):25,(4,2):50,(3,3):50,(2,4):25,(1,5):5`). Termination bound:
  every disruption-free run on n sites ≤n events; n=6 L=6 terminal stats equal
  eventual probabilities. Min goal: path/cycle/grid/complete 5; star
  unreachable (244 states explored).
- Scaling: path/cycle saturate at n=L+1 in computed range; star goal 0 for
  all n,L (no 4-vertex simple path), totals `16(n−1)…(n−4)=384·C(n−1,4)`
  (L5) and `32(n−1)…(n−5)=3840·C(n−1,5)` (L6); complete exact degree-5/6
  polynomials, goal fractions →43/136≈0.3162 (L5) and 45/88≈0.5114 (L6)
  (decreasing with n at L6: 0.6474 n=6, 0.6085 n=8, 0.5601 n=12); grid2x3 L5
  goal/total 172/1040=43/260, L6 1054/2456=527/1228.
- Typicality laws: path6 L5/L6 word=event=site (1/8,7/32); cycle6 L5
  26/256=13/128; cycle6 L6 word-uniform 212/624=53/156 vs enabled-event and
  enabled-site 11/32 (distinct); grid2x3 L5 splits word/event/site 43/260,
  2123/12960, 107/648; grid2x3 L6 527/1228, 327853/777600, 13109/31104.
  Negative regimes: θ=3,
  single raw inert; no catalysis goal 0; scaffold_only 17/1, 25/5.
- Disturbance: path4 reduced goal exact harmonic probabilities; h(1/4)≈.6451,
  h(1/2)≈.4525, h(1)=6139/23860≈.2573, monotone decreasing, d*∈(1/4,1/2).
- Contact process: finite ε=0 absorbs a.s.; complete graph exact
  birth-death; n=6 rational `E_1=(120λ^5+144λ^4+90λ^3+40λ^2+15λ+6)/6`
  (λ=1/3: 1705/486); λ=c/n: c<1 `E_1→−log(1−c)/c`, c=1 Θ(log n), c>1
  `(1/n)log E_1→log c−1+1/c` (slow convergence: c=2,n=120 0.1810 vs 0.1931).
  Nucleation ε>0 exact stationary product form; n=6,c=1/2,ε=1/20
  π(k≥3)=984503/38784503≈0.0254; finite-n thresholds drift
  0.560881→0.599045→0.624503 (c=1/2,n=6→10). Star ladder times approach Jo
  exponent `2log(1+λ)−log(1+2λ)` (λ=1: 0.28768; N=10 exact 0.2696); path/
  cycle n≤7 only trends. No sharp finite-n threshold; finite recurrence with
  nucleation is not infinite persistence. Negative/caution list §4.
- Literature: Jo 2025 EJP 30 Thm 2.1; Huang–Durrett 2020 ALEA 17 §1.3–1.4;
  Mountford et al. 2016 SPA 126 Thms 1.1–1.3; Cator–Van Mieghem 2013 PRE 87
  p.1; Pemantle 1992 via Huang–Durrett; Darroch–Seneta 1965; Evans 1993.
  Established asymptotics prior art; exact family synthesis not claimed as
  new general mathematics.

### G. Information, tensor geometry and representation

**Team 1** (`G_information_team1.md`, `g_information/README.md`): finite
relations `E⊆∏S_i`, `J_r` closures, `L_r=|J_r(E)|−|E|`, Boolean box-cover
`br(E)`, operations, exact `int`/`Fraction`.
- **G1:** `L_1` non-increasing under surjective local quotients,
  marginalization, conditioning; invariant under local bijections/residual
  relabeling; every `L_r` non-increasing under conditioning. For `r≥2`,
  quotient/marginalization monotonicity fails: triangle `L_2:0→1`; 3×2×2
  census 240/4096 quotient violations, 0 `L_1`; 0 conditioning violations.
  Duplication identity `L_1(dup_i E)=|π_i(E)|·|box(E)|−|E|` (675 strict
  increases, 0 decreases in binary ternary census); residual merging
  non-monotone (28 up, 96 down, 132 same over ordered 2×2 pairs).
- **G2:** static transition-free/mask-free premium identically 0: unrestricted
  and lossless minima both `min{n_1+n_2:n_1n_2≥R}` (R=1..12; R=7→6). With
  masks, Round-32 snapshot has 5 `(output,mask)` classes (residual pairs 1,2
  and 3,4 snapshot-identical but dynamically distinct); SSR min 5 (2,3
  witness), operational unrestricted 6, operational lossless 9, replicated
  14; operational minimum fiber loss `L_1=1` at q=5 (L-shape); support
  intersection at (2,2) `{5,6}` realized 6.
- **G3 (corrected):** for nonempty finite support `E` uniform on `E`, with
  coordinate marginals `p_i` and `U_i=Uniform(π_i(E))`,
  `TC(E)=Σ_i H(p_i)−log2|E| = log2(|box(E)|/|E|) − Σ_i D_KL(p_i||U_i)
  ≤ log2(1+L_1(E)/|E|)`. Equality holds iff every coordinate marginal is
  uniform on its projection; for this **uniform-on-support** law,
  `TC(E)=0` iff `E=box(E)` iff `L_1(E)=0` (for nonempty `E`). The earlier
  general equality of `TC` with the log support-box ratio, and its L-shape
  exponential-box instance, are **false and refuted**: L-shape
  `E={(0,0),(0,1),(1,0)}` has `L_1=1` and
  `TC=log2 3−4/3=0.251629167388...` bits, strictly below
  `log2(4/3)=2−log2 3=0.415037499279...` bits; the gap is
  `10/3−2log2 3=0.163408331891...` bits >0 (`3^6=729<1024=2^10`). Magnitudes
  still separate: parity `E_k` has `L_1=2^{k−1}` and depth k but `TC=1` bit
  for all k≥2 (verified k=2..6); diagonal m has `L_1=m²−m` and `TC=log2 m`.
  For **arbitrary weights on a full box**, `TC=0` iff the distribution
  factorizes as the product of its coordinate marginals: the nonuniform
  product law `[[1/3,1/3],[1/6,1/6]]` (marginals `(2/3,1/3)` and
  `(1/2,1/2)`, all four entries equal to row×column products) has `L_1=0`
  and exact `TC=0`; the non-product law `[[2/5,1/10],[1/10,2/5]]` (all four
  entries mismatch product marginals `1/4`) has `L_1=0` and exact
  `TC=13/5−log2 5≈0.278071905113>0`. Thus full-box support alone does not
  force positive TC; any distribution whose support `E` is not a full box
  (`E≠box(E)`) forces `TC>0`. Exhaustive uniform-TC checks on 15 (2×2), 255
  (2×2×2), 4095 (3×2×2) nonempty relations have 0
  identity/equality/zero-mismatches; equality counts are 11/15, 55/255,
  173/4095. Re-verified in the seventh-auditor sync: G `verifier.py` reports
  PASS (29 tamper probes, 29 caught, missed=[]); G pytest `15 passed`;
  `run_all.py` reproduced results SHA-256
  `82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5` and SVG
  SHA-256 `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`
  deterministically (both runs), identical to the committed files.
- **G4:** `L_1=0` iff nonempty relation single box (Boolean rank 1); on 2³,
  `(L_1,L_2,depth)=(4,0,2)` occurs with Boolean rank 2 and 3; Boolean rank 2
  occurs with `L_1=1..6`; Round-32 component-0 support faces
  `{0,3,4},{2,5},{1,5,6}` (17 independent subsets) fail matroid exchange in
  40 cases (sample `I={2,5}, J={0,3,4}`; `I={0}, J={1,5}`), non-uniform.
- **G5:** 91 budgets `b_1+b_2≤14`: unrestricted 45 feasible `b_1,b_2≥3`
  (principal, Pareto (3,3)); lossless 36 feasible `(6,3),(3,6)` nonconvex
  (midpoint (4.5,4.5) excluded), 9-budget hole; premium peak/total 3 states;
  minimal operational `L_1=1`, so premium not determined by loss magnitude.
- **G6:** no static snapshot invariant determines operational premium; no
  frame-independent projection-loss scalar; open exact lossless support
  minimum and extensive premium family.
**Team 2** (`G_information_team2.md`): behavior functor `B:C^op→Prob`;
operational equivalence fibers; five exact counterexample families:
James–Crutchfield dyadic/triadic pair identical subset entropies
`(2,2,2,3,3,3,3)` but pairwise-join loss 0 vs 8, local coarse-graining makes
both uniform product; matroid `U_{2,3}` vs dual `U_{1,3}` identical cut
`λ≡1` but rank functions `(0,1,2,2)` vs `(0,1,1,1)` (strong map/quotient);
GHZ/W all six bipartition flattening ranks 2 but reduced spectra `I/2` vs
`diag(2/3,1/3)`; 2-state/duplicated 4-state toggles same output traces
(state count not bisimulation-invariant); sheaf odd-parity triangle no global
section removed by outcome coarse-graining. Load-bearing axioms A1–A5
(context class, encoding class, presentation/cost class, linearity/uniformity,
multi-time transition). Repo comparison: static quantities incomplete;
Round-32/34 SSR 5 < operational 6 < lossless 9. Both teams converge: static
invariants are presentation/frame-relative and insufficient without
transitions; no single scalar.

### H. Independent foundational approaches

**H1** (`H_foundations_team1.md`): Distinction-Event Worlds (DEWs): finite
distinction types, event schemas multisets, marking `m_0`, ambient `F`; no
sites/roles/graph/clock. Operational definitions: recurrent profile
`P_∞,Q_∞,E_∞,S_∞`, turnover core, productive closure vs product closure,
self-maintaining execution, seed-free/spontaneous, support profiles across
ND/WF/SF/stochastic, fault/repair grades, law vs realization differentiation,
self-enabling/cumulative chain. Propositions: **Prop 1** COT organizations
are periodic-financing relaxations (flux scaling argument); **Prop 2**
W_loop (`a+b→2a`, `a+b→2b`, `m_0={s}`, `F=∅`) has COT self-maintaining
`{a,b}` unreachable from `{s}`; **Prop 3** product-closed organization cannot
generate outside `S∪F` (self-enablement needs productive closure without
product closure); **Prop 4** deterministic equivariant dynamics from G-fixed
state stays G-fixed; **Prop 5** finite D,E bound strict cumulative support
depth. Exact calibration **W0** (6 tokens `u`, rules R1–R7): 47 reachable
markings; one 27-state bottom SCC; SF forces support `{a,b,c}`, WF permits
`{a,b}` via `a+b→2a→a+b`; COT active organization `{a,b,c}` (plus inert
`∅,{c}`); 6 balanced buffers, repair 15/15 one-token, 25/25 two-token, 18/18
type-extinction; across 27 recurrent states 60/62 one-token, 84/89 two-token,
65/81 extinction; fatal single deletions leave `5c`. **W1** adds `d`:
118 reachable, one 80-state bottom SCC, every bottom state can reach all four
types, strict chain `{a,b}→{a,b,c}→{a,b,c,d}`; COT active only
`{a,b,c,d}`. Shared-protocol comparison schema and pre-registered toy
predictions for DEW/COT/RAF/CAF/self-stabilization/constraint closure;
negative controls and adversarial checks listed; not yet executed.
**H2** (`H_foundations_team2.md`): SROS — operationally read-out,
symmetry-differentiated, disturbance-restoring sectors; conditional
enablement; contrasts with H1/constraint closure/thermodynamic/algorithmic/
autopoietic/self-stabilization; D1–D6 definitions (O-sector, legal safety,
component differentiation, guaranteed r-restoration, SROS organization =
D1–D4 + activity, levels P/R/T/F/M/S/U); exact 2-site calibration M0+:
`V={1,2}`, `Q={0,1}`, supplied `I={{1,2}}`, `G_L=S_2`, `x_0=(0,0)`; `E`
equal → uniform split one (disabled if unequal), `F` complements both; `M0`
only E (crystals), `M0+` E+F: invariant sets `∅, C={01,10}, Q^V`; C active
(F-cycle), S2-differentiated, 1-restoring under full resets, satisfies
P,R,T,F,M, fails S/U. P(C by t): event-type law `1−2^{−t}`, transition law
`1−3^{−t}`; unfair `00↔11` avoids C. C1+ consensus `{00,11}` active restoring
undifferentiated; C2 index-directed fails true G_L; C4 T but not weak-fair
(and F_strong). Components/prior art (COT, viability kernels, self-
stabilization, Wallace sectors, semantic information, Halpern causation);
no Lean; no site-level S witness/U; calibration only; novelty unverified.
Team 2 model E in `hierarchy/team2.md` is under-specified (shorthand `⊤→c`,
`K(fail)=1`, index/O/C_k unclear); use W6 as the fully specified one-way
unbounded witness, and C-L7_M as the nested-repair reading of U.

---

## 4. Cross-lane counterexample and boundary register

1. **Schedule/rarity:** path6 L5/L6 calibration; trace-class weight factor 15
   (P_E) / 4 (word) vs trace; T1(k) word→1/e; T2 site/event divergence;
   P_UE=P_US only disruption-free.
2. **Fairness:** all-VAC Gouda-fair lasso; 706/690 event-strong non-goal SCCs;
   W11 WF vs SF; T3 site-fair; T5 weak; T8 label-strong vs Gouda; finite
   disruption-free dead ends; fairness does not imply organization without
   target closure.
3. **Seven levels:** W1–W11; Lean `no_total_hierarchy`; team2 A/B/D/F/E.
4. **Homogeneity:** K_n zero spatial order; deterministic equal-pair
   non-splitting; supplied ring; M3/M4 distribution vs realization; M8 leader
   election; M9 locality; M10 law asymmetry confined.
5. **Self-maintenance:** no_decay 0 damage; all-actions shrinking; no_renew L2
   ≅ L1; P4 bridge exhaustion; all-node burst extinction; guarded
   no-role-from-none; type-cycle necessity; W_loop COT grounding gap.
6. **Geometry:** topology-invariant matched-budget success; single raw inert;
   Q4/torus null; circulant16; expander finite reversal; scalar slope;
   rule-degree threshold; star/complete saturation.
7. **Cumulative:** replication/differentiation/Mealy/retention ablation/raw
   reach/fixed saturation; dependency-rewire rarity.
8. **Statistical:** star topological zero; θ=3/single raw inert; no catalysis
   zero; scaffold-only reduction; no sharp finite-n threshold; nucleation
   finite recurrence; slow convergence; law dependence.
9. **Representation:** r≥2 coarse-graining failure; static premium 0; support
   loss vs TC corrected decomposition/upper bound and L-shape counterexample
   (`TC=0.251629...` vs `log2(4/3)=0.415037...`, old equality refuted);
   matroid exchange failure; James–Crutchfield; U2,3/U1,3; GHZ/W;
   bisimulation; sheaf.
10. **Historical observer:** no a.s.-terminating zero-error noisy-probe policy;
    tail singularity is not finite-time attainment.

---

## 5. Literature and historical noisy-probe correction

### 5.1 Literature axes and prior-art discipline

Three primary-source review notes cover: **01 artificial life/autopoiesis**:
Langton, von Neumann/Burks, Codd, Sayama, Bedau, Banzhaf et al., Holloway &
Marks, Varela–Maturana–Uribe, Maturana, McMullin, Di Paolo, Mossio et al.,
Montévil–Mossio, Rosen/Letelier et al., Eigen–Schuster, Kauffman, Gánti,
Hordijk–Steel RAF/CAF, Vasas et al., Krakauer et al., Walker–Davies, assembly
theory critiques, Doubrovinski preprint; **02 distributed systems/IPS/
nonequilibrium**: views/symmetricity/fibrations, randomized symmetry breaking,
self-stabilization, fairness/justness, contact/voter/majority, Vicsek and its
first-order correction, MIPS, SOC, absorbing-state transitions, stochastic
thermodynamics, Galton–Watson/QSD/stochastic persistence, fixation on graphs;
**03 causal sets/intrinsic simulation/AIT/reconstructions/observers**: causal
sets, Malament, Bombelli–Henson–Sorkin, order invariants, CA intrinsic
simulation, causal graph dynamics, anonymous networks, AIT/logical depth/
causal states, Hardy/CDP/Masanes–Müller/Müller–Masanes/QCA/information
causality, process matrices/time-delocalized realizations, Knuth–Bahreyni/
influence theory, Wolfram Institute as program vision.

**Established prior art (not program discoveries):** fairness definitions and
hierarchies (Apt–Olderog 1983 p.68; Apt–Francez–Katz 1988 pp.191–195;
van Glabbeek–Höfner 2019 Defs.13.1/14.1, Thm15.1); Gouda 2001 Thm 8
pp.120–121; Mazurkiewicz trace theory (1995 §§1.3–1.6); partial-order
reduction (Clarke et al. 1999 p.281); KL control cost (Todorov 2006 eq.4);
Touchette–Lloyd 2000 Thm2; distributed symmetry breaking (Angluin 1980;
Itai–Rodeh 1990 Thm2.1; Linial 1992 Thm2.1; Yamashita–Kameda 1996 Thm1;
Boldi et al. 1996 Thm2/§10.3; Fraigniaud et al. 2021 Thm4.1–4.2); anti-voter
alternating order (Aldous §14.4 Prop14.19; Gantert et al. 2005 Prop1.1);
population protocols (Angluin et al. 2007); autopoiesis/RAF/CAF etc.;
contact-process and extinction asymptotics (Mountford et al. 2016; Jo 2025;
Huang–Durrett 2020; Cator–Van Mieghem 2013; Bezuidenhout–Grimmett 1990);
causal sets and intrinsic simulation; AIT limits (Chaitin 1974; Bennett 1988;
Holloway–Marks 2018); quantum reconstruction extra axioms (Hardy; CDP 2011;
Masanes–Müller 2011; Müller–Masanes 2013; D'Ariano–Perinotti 2017;
Pawłowski et al. 2009); process matrices/observer chains (Oreshkov et al.
2012; Oreshkov 2019; Wechs et al. 2023; Knuth–Bahreyni 2014; Knuth–Walsh
2019; LeMaitre–Perche 2026).

**Not located in reviewed literature (candidate contributions only, no
novelty claim):** the packaged seven-level implication/counterexample map;
the scheduler-information/causal-equivalence/KL package for organization; a
rootless, homogeneous, decay/repair-closed fabric with generated connectivity
and exact potential separation; maintenance-required geometry `Geo_O` and its
collapse test; a non-count, representation-invariant unbounded cumulative
capability measure; an intrinsic-simulation theory for endogenous event
fabrics. Read-status qualifications are preserved in the literature notes
(e.g. Maturana–Varela 1980 scan; Rosen 1991 and Montévil–Mossio abstract/
secondary in some lanes; Angluin 1980 inaccessible; Norris 1995 via
Yamashita–Kameda; Gács 2001 abstract; Macocco et al. methods; Doubrovinski
preprint). No physical lift is asserted anywhere.

### 5.2 Historical correction: noisy-probe infinite-horizon zero-error claim

`HISTORICAL_CORRECTION_NOISY_PROBE.md` (`ERR-SO-NOISYPROBE-01`, additive;
frozen files untouched) corrects the sentence at
`experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/infinite_horizon_pomdp.py:53`
and its generated copies: *"a sequential confidence-threshold stopping policy
attains almost-sure correct classification"* is false.

**Corrected theorem.** Let `0<p<1`, observations under `H_0` i.i.d.
Bernoulli(p) and under `H_1` i.i.d. Bernoulli(1−p), so every finite word has
positive probability under both hypotheses (finite-stage mutual absolute
continuity). Let `τ` be an a.s.-finite stopping time adapted to
`F_n=σ(Y_1,...,Y_n)` and `δ` an `F_τ`-measurable decision. Then:
(i) no a.s.-terminating policy has `α=β=0`; (ii) if `α=0` and `τ<∞` a.s.
then `β=1` (and symmetrically); (iii) if both hypotheses are classified
correctly with positive probability then `α>0` and `β>0`; (iv) for `p≠1/2`,
`sup_policy P(correct)=1` but it is not attained; for `p=1/2` the maximum is
`1/2`; at `p=0` or `p=1` a finite separating event yields zero error.
Randomization does not help (condition on the seed). Proof: each event
`{τ=n,δ=1}` is a finite union of finite cylinders; zero `P_0`-measure forces
it empty, hence `β=1`. Generalizes to finite-stage mutual absolute continuity.

**Why the old sentence fails / boundaries.** A finite confidence threshold
stops a.s. but has strictly positive error (at posterior threshold 3/4 with
p=1/4, stopping after one probe already has error 1/4). A threshold at
certainty never stops at finite n because both hypotheses assign positive
probability to every finite word. Growing thresholds can make error →0 but
not 0 at one policy. Fixed-n majority has positive error at every finite n
(Stage-4 p=1/4 horizon values 1/2,1/2,3/4,3/4,27/32; Stage-5 exact majority
values e.g. n=1 3/4, n=3 27/32, n=15 131895783/134217728). Finite-time perfect
separation requires a finite disjoint-support atom (e.g. p=0; Polyanskiy–Wu
§16.3 p.267's exclusive-atom example); for full-support symmetric noise,
Polyanskiy–Wu Theorem 7.7(a), printed p.95 eq. (7.17),
`min_φ {P[φ(X)=1]+Q[φ(X)=0]}=1−TV(P,Q)`, shows zero error requires
`TV=1` (mutual singularity). Kakutani's theorem (1948; Bell–Rodgers 2023
Theorem 2.3 p.3, Corollary 2.10 p.9) makes full product measures equivalent
or orthogonal; i.i.d. distinct Bernoulli factors are orthogonal. Here the
separating event is a tail event (limiting frequency 1/4 vs 3/4 under SLLN),
outside every finite `F_n`; an ideal non-terminating observer could classify,
but no a.s.-terminating policy can. SPRT finite boundaries (Wald 1945/1947;
Polyanskiy–Wu Thm 16.4 pp.267–268) keep both errors positive. `NB5-02`
remains correct as a supremum/limit statement, not attainment; finite Stage-4/5
computations are unaffected.

**Forward requirement.** Separate four notions everywhere in current
observer/measurement work: (1) arbitrarily reliable finite-time classification
(`sup=1`); (2) a.s. termination; (3) zero error/a.s. correctness; (4)
identification by a non-terminating ideal observer from a tail event. A
zero-error finite-time observer requires a finite separating event or supplied
perfect pre-damage information, not merely limiting reliability. This
constrains claims about detecting, repairing or reproducing organization from
noisy finite probes and about "identification in the limit".

---

## 6. Calibration vs discovery worlds, open questions, and status honesty

**Discovery-world status:** none of the Round-1 positive results is a
blinded homogeneous discovery-world result. Exact theorems (finite symmetry
obstructions, selection-information/KL, finite absorption–Gouda equivalence,
trace invariance, G coarse-graining, H1 propositions, noisy-probe
nonattainment) hold over their declared classes; finite empirical results are
calibration/prototype/boundary evidence. The honest headline is therefore a
validated instrument suite and conceptual map, not a demonstrated spontaneous
origin of organization.

**Open questions.**
1. Canonical seven-level definitions and weakest side conditions; resolve
   L1 preparation, L3 positive vs a.s., L5 reachability/affectedness, L7
   maintenance-inclusion, trace fairness convention.
2. Asymptotic scheduler-information theory (rarity vs multiplicity), trace-
   level scheduler policies/memory, growing-system information rates.
3. Fair/typical repair closure; `FairRepairClosed` vs `RepairClosed` witness;
   rootless, seedless, generated-connectivity self-maintenance with decay.
4. Whether `Geo_O` (D Team 2) is contentful beyond operational distance
   (T3 collapse); generated geometry; separator/horizon asymptotic scaling;
   coarse-graining invariance.
5. Unbounded non-count cumulative capacity in a family not hand-supplied;
   embedding E battery in A/C worlds; distinguish accumulation, replication,
   computation, differentiation, open-endedness.
6. Exact infinite-volume thresholds, justified distributions, growing-family
   persistence vs finite recurrence; avoid finite-n phase-transition claims.
7. Frame-independent representation invariants; exact lossless-support
   minimum; entropy/matroid/tensor/sheaf limits; coarse-graining and repair.
8. Blinded cross-formalism benchmark (DEW/SROS/COT/RAF/CAF/self-stabilization/
   closure-of-constraints/viability kernels) on shared instances.
9. Complete protocol artifacts for A/F/G (and E prereg), blinded replication,
   and an independent conceptual audit rather than execution checks.
10. Lean extension to load-bearing B/C/D/E/G finite theorems and the
    operational-model correspondence; currently only a finite five-level core
    is formalized.
11. All physical/quantum/gravity lifts: open/unclaimed, requiring explicit
    axioms; contemporary reconstructions and causal-set results do not
    establish them from self-maintenance.
12. **Operational self-necessitation:** no lane tests that organization is
    *necessary* for its own continuation rather than merely present,
    self-restoring or sufficient. H2 notes M0+ is not self-necessitating;
    C2's `Guarded` is read-local not counterfactual; D2 vital cuts are
    untested. Define and run ablation/intervention tests where removing the
    organization makes continuation fail or require external intervention.
13. **Justified endogenous law:** no lane derives a probability law from local
    causal structure; uniform edge/event/site/split-coin choices are declared
    modeling choices. A measure-selection principle (or explicit comparison
    and sensitivity) is needed, and trace-weighted probabilities are missing
    in most lanes (A/C/D/E/F/H).

---

## 7. Successor/next-cycle recommendations

1. **Adopt one canonical level-definition sheet** resolving team1/team2
   disagreements, with explicit statuses for positive-probability vs a.s.,
   existential vs fair vs typical repair, and one-way vs maintained unbounded
   growth. Rerun W1–W11/team2 models under both definitions to produce a
   single cross-referenced implication map.
2. **Complete missing protocol artifacts** for A, F, G (prereg/retrospective
   declarations, manifest, claims, dispositions, evidence records) and E
   prereg, without back-dating; keep existing deviations explicit.
3. **Run a genuine homogeneous discovery-world search:** rootless, seedless
   or minimally-stochastic-symmetric, no encoded target; random simple local
   rules with matched rule-description budgets; decay/unavailability and
   repair closure; generated connectivity rather than supplied P; full
   generator/observer/evaluator separation and held-out labels. This combines
   A/C/C-team2 and replaces path6 refinement.
4. **Make fairness causal and quantitative:** use trace-level fairness,
   Gouda transition fairness, and selection-information/KL accounting
   together; find exact finite `RepairClosed` vs `FairRepairClosed`
   separation; test the rarity-dominates-multiplicity conjecture in growing
   families.
5. **Test the geometry program directly:** implement D Team 2's `Geo_O`, T1–T5
   on calibration and discovery worlds, run the T3 collapse test, and compare
   generated-connectivity fabrics against matched low-diameter controls at
   larger n/asymptotic families; report profiles, never a scalar "dimension".
6. **Embed cumulative measures in generated/homogeneous worlds:** run E's
   marginal-reach/cost/frontier/sustained-novelty/recovery battery where no
   type ladder is supplied; demand unbounded family capacity and record
   saturation/workspace/typicality boundaries.
7. **Extend statistical theory carefully:** justified endogenous laws,
   growing-family thresholds, exact rational or rigorous asymptotic bounds;
   preserve finite-n cautions, definition-dependent thresholds and negative
   regimes; no Monte Carlo-only phase claims.
8. **Cross-formalism benchmark:** put H1 DEW, H2 SROS, COT, RAF/CAF,
   self-stabilization, closure-of-constraints and viability kernels on the
   same instances under protocol controls; report disagreements (grounding,
   activity, symmetry, repair, boundary) as counterexamples.
9. **Lean the load-bearing definitions**, not theorem counts: selection-
   information/KL and finite fairness equivalence, guarded-repair/type-cycle,
   cumulative membership/reachability, retention/novelty, and a proved
   correspondence to the operational model. Standard Mathlib axioms only.
10. **Keep physical lifts unclaimed:** require explicit additional axioms for
    any causal-set/QCA/quantum/gravity/observer lift; do not convert network
    connectivity, schedule dependence or geometry profiles into physical
    curvature, quantum structure or agency.
11. **Repair the B2 trace lemma and recompute trace-weighted probabilities:**
    replace global `I_W` with operational enabled-occurrence independence
    (both two-step orders defined at the actual state) or add a co-enablement/
    no-enabling-dependence condition; re-prove Lemma 1.1/trace-quotient rider;
    recompute trace-weighted probabilities in A/C/D/E/F/H alongside
    word/event/site/stutter/rate laws and flag reversals.
12. **Add the operational necessity/self-necessitation test** across C1/D1/
    H1/H2 calibration worlds: define `Nec(T)` as failure of every declared
    legal/fair/typical continuation preserving the target capability when `T`
    is ablated or must pass through `T`; strengthen `Guarded` with a
    counterfactual clause or report its weakness.

---

## 8. Verification scaffolding, preservation, and residual risks

- **Preservation:** this seventh-auditor sync edited only the nine permitted
  notes files: `SYNTHESIS_ROUND1.md`, `ADVERSARIAL_REVIEW_ROUND1.md`,
  `STATUS.md`, `claims.tsv`, `evidence_record.md`, `discoveries.md`,
  `dispositions.md`, `VERIFICATION_ROUND1.md`, and `theorem_map.tsv`. No lane
  code/data/notes, hierarchy note, program brief, orientation, Stage-1 file,
  `next_cycle` file, or frozen prior tree was edited; no commit; no files
  staged. The original synthesis wrote seven files; prior correction syncs
  are historical records; this sync updates `theorem_map.tsv` as well.
- **Verification status:** `VERIFICATION_ROUND1.md` is an unblinded execution
  check. It reports lane tests/checkers green, Lean
  `SpontaneousOrganization.lean` rc 0 with only standard axioms, and clean
  preservation, while also reporting A/F/G incomplete and F mutating during
  verification. Current filesystem re-check confirms A/F/G missing protocol
  artifacts and E missing prereg. These are scaffolding results, not gate
  totals or conceptual acceptance; no counts are invented here.
  In the seventh-auditor sync, only Lane G was re-verified: `verifier.py`
  PASS (29 tamper probes, 29 caught, missed=[]), G pytest `15 passed` in
  4.58s, and `run_all.py` deterministic results SHA-256
  `82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5`/SVG
  SHA-256
  `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`
  identical to committed files (both runs, see §3 G3 and
  `VERIFICATION_ROUND1.md`). The prior verification's 85 pytest total and
  Lean rc 0 are retained as prior results and were not rerun in this sync;
  prior G (11 tests/16 tamper probes) is historical; no new combined total is
  claimed.
  `ADVERSARIAL_REVIEW_ROUND1.md` is the prior concurrent review (retained
  with a sync addendum); its B2 trace-definition blocker, central-necessity
  gap and other cautions are incorporated above. Its "F program note absent"
  observation is stale: the note exists now and was read.
- **Other concurrent records:** `hierarchy/SYNTHESIS_AND_COUNTEREXAMPLES.md`
  (998 lines; read in full in this seventh-auditor sync) independently aligns
  team1/team2 and proposes provisional canonical readings C-L1..C-L7_+
  consistent with this synthesis; `next_cycle/scheduling_theorem_plan.md`
  (647 lines) and `next_cycle/self_maintenance_plan.md` (626 lines) were read
  in full in this sync (the prior round had only skimmed them at headings).
  These are other workers' files, not edited here; parent should reconcile
  them before acceptance.
- **Lean scope:** finite `LocalEvent`/`LocalWorld` core proves first-writer/
  accumulation/repair lower bounds, trace soundness and `no_total_hierarchy`
  for five finite proxies; levels 3/7, fairness classes, C Team 2 guard
  theorems, and G/D/E theorem correspondences remain unformalized. No
  `sorry`/`admit`/`native_decide`/`unsafe`/custom axioms.
- **Residual risks:** definitional ambiguity across team1/team2; unblinded
  lanes; supplied topology/potential/type ladders; finite-n extrapolation;
  read-status qualifications in literature; trace independence
  representation-dependence; no conceptual audit yet; no physical lift.

---

## Appendix A — primary-source evidence ledger (key locators)

- **Gouda, M. G. (2001).** "The Theory of Weak Stabilization." WSS 2001,
  LNCS 2194, pp.114–123, DOI 10.1007/3-540-45438-1_8. Read primary PDF:
  strong fairness definition p.120; Theorem 8 pp.120–121 (finite-state weak
  stabilization + strong fairness ⇒ stabilization; P closed). URL:
  https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf
- **Kakutani, S. (1948).** "On equivalence of infinite product measures."
  Ann. of Math. 49(1):214–224, DOI 10.2307/1969123. Read exposition: Bell, S.
  and Rodgers, O. (2023), "A modern exposition of Kakutani's criterion for
  equivalence of product measures," Theorem 2.3 p.3 (equivalence iff
  `∏ρ>0` iff `∑−logρ<∞`), Corollary 2.10 p.9 (equivalent or orthogonal);
  Proposition 3.2 p.11 (Bernoulli product equivalence/orthogonality).
  https://www.math.mcgill.ca/atserunyan/Research_notes/Undergrad.2023S%20-%20Kakutani%20measure%20equivalence.pdf
- **Polyanskiy, Y. and Wu, Y.** *Information Theory: From Coding to
  Learning*, Cambridge University Press (2022 draft/2025 edition). Theorem
  7.7(a), printed p.95, eq. (7.17): `min_φ {P[φ(X)=1]+Q[φ(X)=0]} = 1−TV(P,Q)`;
  Remark 7.8 p.98 (Kakutani dichotomy); §16.3 p.267 (no zero-error finite
  test if `P` not orthogonal to `Q`); Theorem 16.4 pp.267–268 (SPRT finite
  boundaries positive error). Exact locators are recorded in
  `HISTORICAL_CORRECTION_NOISY_PROBE.md` §5 from the primary text; this
  synthesis's own PDF export fetch reached only front matter/first 100 pages,
  so it relies on that recorded check for these page-specific theorems.
  https://people.lids.mit.edu/yp/homepage/data/itbook-2022.pdf
- **Wald, A. (1945).** "Sequential tests of statistical hypotheses." Ann.
  Math. Statist. 16(2):117–186, DOI 10.1214/aoms/1177731118; *Sequential
  Analysis* (Wiley, 1947), Ch. III. SPRT finite boundaries and error
  relations; no finite-boundary zero error in full-support case.
- **Mazurkiewicz, A. (1995).** "Introduction to Trace Theory," in *The Book
  of Traces*, World Scientific, Ch.1, DOI 10.1142/9789814261456_0001;
  §§1.3–1.6 (trace congruence eq.1.4, dependence graphs, linear extensions).
- **Apt, K. R. and Olderog, E.-R. (1983).** "Proof Rules and Transformations
  Dealing with Fairness," Sci. Comput. Program. 3:65–100, p.68 (weak/strong
  fairness; finite terminating/failing sequences fair).
- **Apt, K. R., Francez, N. and Katz, S. (1988).** "Appraising fairness in
  languages for distributed programming," Distrib. Comput. 2(4):226–241,
  pp.191–195 (equivalence robustness; only Strong Process fairness both
  equivalence-robust and liveness-enhancing in CSP).
- **van Glabbeek, R. and Höfner, P. (2019).** "Progress, justness, and
  fairness," ACM Comput. Surv. 52(4):69, arXiv:1810.07414, Defs.13.1/14.1,
  Thm15.1, p.30 (justness equivalence-robust; weak/strong fairness not).
- **Hart, S., Sharir, M. and Pnueli, A. (1983).** "Termination of
  probabilistic concurrent programs," ACM TOPLAS 5(3):356–380, p.360
  (strictly fair vs fair), pp.366–367 (fair schedule probability 0 vs
  strictly fair positive), Thm3.5 p.378 (symmetric shared-memory protocol).
- **Todorov, E. (2006).** "Linearly-solvable Markov decision problems,"
  NIPS 19:1369–1376, eq. (4) KL control cost.
- **Clarke, E. M., Grumberg, O., Minea, M. and Peled, D. (1999).** "State
  space reduction using partial order techniques," STTT 2:279–287, §3 p.281
  (independence = enabledness+commutativity; n! vs n+1).
- **Yamashita, M. and Kameda, T. (1996).** "Computing on anonymous networks,
  Part I," IEEE TPDS 7(1):69–89, Def.1 view, Def.2 symmetricity, Thm1
  (`σ(G)=1` iff leader election with topology known), Prop5 p.33 (stars/
  regular graphs counterexamples to automorphism intuition), Thm22 common
  cover.
- **Boldi, P., Shammah, S., Vigna, S., Codenotti, B., Gemmell, P. and Simon,
  J. (1996).** "Symmetry breaking in anonymous networks: characterizations,"
  ISTCS 1996, pp.16–26, Thm2 (election iff not properly fibred), §10.3
  Thms1–2 (randomized `O(log n)` bits w.h.p./`Ω(log n)` lower).
- **Fraigniaud, P., Gelles, R. and Lotker, Z. (2021).** "The topology of
  randomized symmetry-breaking distributed computing," PODC 2021,
  arXiv:2105.11713, Thm4.1 (blackboard single-party source iff solvable),
  Thm4.2 (message passing iff `gcd(n_i)=1`).
- **Linial, N. (1992).** "Locality in distributed graph algorithms," SIAM J.
  Comput. 21(1):193–201, Thm2.1 p.195, Thm2.2 p.196 (2-coloring `2n`-cycle
  `n−1` rounds), Cor2.1 p.197 (randomization does not help coloring);
  Krebs–Verbitsky (2015) arXiv:1407.3175 truncated-cover depth linear bounds.
- **Aldous, D.** *Reversible Markov Chains and Random Walks on Graphs*,
  Ch.14 §14.4 "The antivoter model," Prop14.19; Gantert, Löwe & Steif (2005)
  Ann. IHP 41(4):767–780, Prop1.1 pp.768–769. Alternating/bipartite order is
  established prior art.
- **Angluin, D., Aspnes, J., Eisenstat, D. and Ruppert, E. (2007).**
  "The Computational Power of Population Protocols," Distrib. Comput.
  20(4):279–304, arXiv:cs/0608084, §2.1–2.2 (all-pairs least power; uniform
  random pair replaces fairness).
- **Varela, F. G., Maturana, H. R. and Uribe, R. (1974).** "Autopoiesis: the
  organization of living systems, its characterization and a model,"
  BioSystems 5(4):187–196, DOI 10.1016/0303-2647(74)90031-8, §3 p.188,
  §5 (reproduction not constitutive), §6 model, §9 six-point key.
- **Langton, C. G. (1984).** "Self-reproduction in cellular automata,"
  Physica D 10:135–144, pp.136–137 (active/passive; transcription+translation),
  §2 loop; **Burks, A. W. (1969)** TR 08226-11-T (von Neumann universal
  constructor/copier; trivial infection counterexample; quiescent restriction);
  **Sayama, H. (1999)** Artif. Life 5(4):343–365 (evoloop; finite-space
  collapse, fixed fitness landscape); **Bedau, M. A. (1998)** Artif. Life
  4(2):125–140; **Banzhaf et al. (2016)** Theory Biosci. 135:131–161
  (Type-0/1/2 novelty; finite-system limits); **Holloway & Marks (2018)**
  ICAISC LNAI 10841:395–404 (Chaitin bound on unbounded novelty detection).
- **Dittrich, P. and Speroni di Fenizio, P. (2007).** "Chemical Organisation
  Theory," Bull. Math. Biol. 69(4):1199–1231, DOI 10.1007/s11538-006-9130-8,
  Defs.3/6/10/13, Ex.10 (reversible decay pair semi-self-maintaining not
  self-maintaining).
- **Steel, M. and Hordijk, W. (2018).** arXiv:1801.03953 §1.1 (CRS/RAF/CAF;
  Fig.1 RAF not CAF); **Hordijk, W. and Steel, M. (2004)** J. Theor. Biol.
  227(4):451–461 (maxRAF polynomial); **(2018)** Life 8(4):62 (necessary not
  sufficient; no experimental hypercycle/chemoton); **Hordijk, Steel &
  Dittrich (2018)** New J. Phys. 20:015011 (closed RAF ↔ chemical
  organization); **Vasas, Szathmáry & Santos (2010)** PNAS 107(4):1470–1475
  (GARD composomes lack evolvability); **Letelier et al. (2006)** J. Theor.
  Biol. 238(4):949–961 ((M,R) cardinality restriction; autocatalytic ≠
  organizationally invariant).
- **Mossio, M., Saborido, C. and Moreno, A. (2009).** BJPS 60(4):813–841,
  pp.825–828 (flame/hurricane closure without function; differentiation);
  **Montévil, M. and Mossio, M. (2015)** J. Theor. Biol. 372:179–191,
  Defs.1–4, fn.25 (hydrologic cycle vs closure), strict closure;
  **Di Paolo, E. A. (2005)** Phenomenol. Cogn. Sci. 4:429–452 (autopoiesis
  doesn't imply adaptivity/agency; fortuitous self-maintenance).
- **Dijkstra, E. W. (1974).** "Self-stabilizing systems in spite of
  distributed control," Comm. ACM 17(11):643–644; EWD426 (legitimate-state
  conditions 1–4; self-stabilization under central daemon; distinguished
  bottom machine; "not all machines could be identical").
- **Beauquier, J., Gradinariu, M. and Johnen, C. (2007).** "Randomized
  self-stabilizing and space optimal leader election under arbitrary
  scheduler on rings," Distrib. Comput. 20(1):75–93, Thms9/10/12/15
  (`O(log m_N)` bits; cross-over fair service + randomized local choice);
  **Burns & Pachl (1989)** ACM TOPLAS 11(2):330–344 (prime/composite rings,
  abstract-level).
- **Mountford, T., Mourrat, J.-C., Valesin, D. and Yao, Q. (2016).**
  "Exponential extinction time of the contact process on finite graphs,"
  Stoch. Process. Appl. 126(7):1974–2013, arXiv:1203.2972, Thms1.1–1.3;
  **Jo, Y. (2025)** Electron. J. Probab. 30, arXiv:2405.09501, Thm2.1
  (star Eyring–Kramers exponent `2log(1+λ)−log(1+2λ)`);
  **Huang & Durrett (2020)** ALEA 17:159–182, §1.3–1.4 (finite-graph
  subcritical/supercritical scaling; star threshold caution);
  **Cator & Van Mieghem (2013)** Phys. Rev. E 87:012811, p.1 (star
  `τ_c=√(½log N+3/2 log log N)`; `τ=C/√N` dies exponentially);
  **Bezuidenhout & Grimmett (1990)** Ann. Probab. 18:1462–1482 (critical
  contact process dies out); **Darroch & Seneta (1965)** J. Appl. Probab.
  2(1):88–100 (QSD).
- **Bombelli, L., Henson, J. and Sorkin, R. D. (2009).** "Discreteness without
  symmetry breaking: a theorem," Mod. Phys. Lett. A 24:2579–2587,
  arXiv:gr-qc/0605006, Thm1 p.4 and finite-valency corollary p.5;
  **Malament, D. B. (1977)** J. Math. Phys. 18:1399–1404 (causal order →
  conformal geometry); **Surya, S. (2019)** Living Rev. Relativ. 22:5,
  §2 Thm2.1, §4.1 (order invariants/O-Hauptvermutung), §4.3 (spacelike
  distance failures); **Rideout & Wallden (2009)** CQG 26:155013.
- **Ollinger, N. (2009).** EPTCS 1:199–204 (intrinsic vs Turing
  universality; undecidable; Rule 110 open); **Ríos-Wilson & Theyssier
  (2022)** arXiv:2209.09527, Defs.5/7/13, Thm18 (no strong universality
  with polynomial ball growth); **Arrighi & Dowek (2013)** Inf. Comput.
  223:78–93 (causal graph dynamics); **Martiel & Martin (2016)**
  arXiv:1602.01352 Def.3 (intrinsic simulation of CGD).
- **Chiribella, G., D'Ariano, G. M. and Perinotti, P. (2011).** Phys. Rev. A
  84:012311, arXiv:1011.6451, Axioms1–5 + Postulate1 purification (classical
  theory satisfies five axioms); **Hardy, L. (2001)** arXiv:quant-ph/0101012,
  Axioms1–5 (continuity excludes CPT); **Masanes & Müller (2011)** NJP
  13:063001, requirements1–5; **Müller & Masanes (2013)** NJP 15:053040,
  arXiv:1206.0630 (assumes d spatial dimensions); **D'Ariano & Perinotti
  (2017)** Front. Phys. 12:120301, arXiv:1608.02004 (free QFT from supplied
  QCA graph, unitarity/homogeneity/locality/isotropy); **Pawłowski et al.
  (2009)** Nature 461:1101–1104 (information causality).
- **Oreshkov, O., Costa, F. and Brukner, Č. (2012).** Nat. Commun. 3:1092,
  arXiv:1105.4464, Eqs.(4)–(6) p.4; **Oreshkov (2019)** Quantum 3:206
  (time-delocalized realizations); **Wechs, Abbott & Branciard (2023)** Nat.
  Commun. 14:1471; **Knuth & Bahreyni (2014)** J. Math. Phys. 55:112501,
  arXiv:1209.0881 (observer-chain flat Minkowski kinematics with
  coordination assumptions); **Knuth & Walsh (2019)** Ann. Phys. 531:1800091,
  arXiv:1803.09618 (influence theory); **LeMaitre & Perche (2026)**
  arXiv:2611.03596 (learning agent in supplied 1+1 Minkowski, external
  lightcone/conformal readout; authors call result unsurprising); **Wolfram
  Institute** "Causality, Observers and Computation" project page (vision/
  open questions, no theorem used).
- **Aho, Beeri & Ullman (1979)** SIGMOD pp.107–112 (lossless join; Thm1
  `O(n^4)` test; Thm4); **Chandran, Issac & Karrenbauer (2016)** IPEC
  LIPIcs 63 11:1–11:13 p.11:2 (Boolean rank = biclique cover); **Oum (2005)**
  JCTB 95:79–100 (cut-rank/rank-width; Prop3.1/Cor3.2); **Watanabe (1960)**
  IBM J. Res. Dev. 4(1):66–82 (total correlation; metadata verified, formula
  via dit docs); **James & Crutchfield (2017)** Entropy 19:531 Table1
  pp.3–5 (dyadic/triadic identical entropies, different loss); **Heunen &
  Patta (2015)** arXiv:1512.01390 Lemma2.8 p.5 (matroid strong map);
  **Abramsky, Mansfield & Barbosa (2011)** arXiv:1111.3620 §6 pp.8–9 (sheaf
  contextuality odd-parity triangle).
- **Earman, J. (2004)** Int. Stud. Phil. Sci. 18:173–198 (Curie principle;
  §2 pp.4–5; §3 pp.6–7 bead-on-hoop); **Fraser, J. D. (2016)** Phil. Sci.
  83(4):585–605 (finite SSB; pp.585–587, 593–596, 600–603); **SEP** "Symmetry
  and Symmetry Breaking" (rev.2023) §1/§3/§4 (ensemble symmetry).
- **Doubrovinski, K. (2026).** arXiv:2611.31293 [PRE] (intervention-based
  algorithmic-information self-reproduction; Props 9–14; not peer-reviewed;
  provisional).

---

## Appendix B — preservation statement

All evaluation was read-only with respect to lane files and frozen trees. The
original synthesis wrote seven files: `SYNTHESIS_ROUND1.md`, `STATUS.md`,
`dispositions.md`, `claims.tsv`, `evidence_record.md`, `discoveries.md`, and
`theorem_map.tsv`. The seventh-auditor sync edited only the nine permitted
notes files (`SYNTHESIS_ROUND1.md`, `ADVERSARIAL_REVIEW_ROUND1.md`,
`STATUS.md`, `claims.tsv`, `evidence_record.md`, `discoveries.md`,
`dispositions.md`, `VERIFICATION_ROUND1.md`, `theorem_map.tsv`); no lane
code/data, hierarchy note, program brief, orientation, Stage-1 or `next_cycle`
file was touched. No commit was made; `git diff --cached --name-only` is
empty. Pre-existing working-tree changes under
`experiments/spontaneous_organization/` (Lane G and hierarchy/program notes by
other workers) and `experiments/autonomous_organization/` /
`notes/autonomous_organization/` pre-existed this sync and were not touched.
