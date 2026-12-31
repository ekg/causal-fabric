# Adversarial Review — Spontaneous Organization Round 1

*Fresh adversarial review, 2026-12-31. Read-only review of the Round 1 corpus;
this file is the sole artifact written. No experiments were re-run and no other
file was edited.*

*Seventh-auditor sync note (later worker, 2026-12-31): **original
agent/reviewer read compliance was not documented and is NOT relied upon**. The current
review has been freshly revalidated by a worker who read `AGENTS.md`,
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`, and
`manuscript_necessary_fabric.md` in full before reading any prior notes (this
sync did so), with all retained claims rechecked against the corrected
lane/hierarchy evidence. Prior inventories below are historical records only
and are not relied upon. See §8 for the seventh-auditor corrections (G
full-box `TC=0` iff product criterion and verification counts; scheduling
probabilities; run-level GF vs event/site SF; general binary-event KL bound;
mandatory-orientation evidence). Only the nine permitted notes files were
edited in this sync.*

*Prior correction-sync note (historical, 2026-12-31): the review text above and
through §6 is retained as the prior reviewer's record. A later sync added the
reading inventory and correction addendum in §7; it read AGENTS.md,
DIRECTION.md, AUTONOMOUS_ORGANIZATION_AGENDA.md and
manuscript_necessary_fabric.md in full before that sync (see §7), and did not
attribute those reads to the original reviewer. That prior sync edited only
eight permitted notes files; the seventh-auditor sync edited nine (including
`theorem_map.tsv`).*

## 0. Evidence read and scope

Read: `AGENTS.md`; `DIRECTION.md`; `SPONTANEOUS_ORGANIZATION_PROGRAM.md`;
`notes/spontaneous_organization/orientation.md` and `protocol.md`;
`notes/spontaneous_organization/programs/*.md` (A–E, G, H; **Lane F program note
is absent**); `notes/spontaneous_organization/hierarchy/team1.md` and
`team2.md`; all three `literature/*.md` notes; `HISTORICAL_CORRECTION_NOISY_PROBE.md`;
and the lane README/FINDINGS/REPORT/report files under
`experiments/spontaneous_organization/lanes/`. I inspected selected source lines
for definition checks (notably B2 Definition 1.2/Lemma 1.1 and A1
`spatial_order`). This review does not accept any lane's unverified numerical
claims as independently reproduced.

**Bottom line.** Round 1 contains genuine conceptual synthesis and useful exact
boundary counterexamples, but almost none of it is a discovery-world result
under the shared protocol. The strong claims that survive are mostly negative
boundaries, definitional separations, and calibration/null results. Three
findings are blockers for synthesis as written: (i) the general causal-trace
independence definition in B_scheduling_team2 is unsound as stated; (ii) the two
hierarchy-team seven-level formulations are not one map and disagree on whether
L7 implies L5; and (iii) the central "organization becomes necessary for its own
continued existence" condition is not operationally tested anywhere. Four lanes
(A, E, F, G) lack required protocol artifacts; no lane reports a complete
independent three-role blinded run.

---

## 1. Red-team ledger

Severity: **BLOCKER** = must be fixed before synthesis; **MAJOR** = affects
scope/interpretation; **MINOR/OK** = precision or caution.

### 1.1 Hidden planner, root, supplied connectivity, index-directed activation

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| HP-1 | Every Round 1 world supplies connectivity. A1 supplies `E=C_n` or `K_n`; B1 supplies path6/cycle6; C1 supplies potential pairs `P` (K4/C4/P4/2K2); D1 supplies adjacency and its "behavioural influence graph" `E_beh` is computed from those supplied read sets and equals declared adjacency; E1 supplies a path and lift schema; F1 supplies named graphs and raw sites; H1 supplies well-mixed meeting; H2 supplies the single pair. C1 generates `E(s) ⊆ P` but never new potential pairs. No lane demonstrates genuinely generated connectivity. | C1 note; C1 `claims.tsv` C-EXACT-06; D1 `FINDINGS.md` §1 and §7; D2 §7; E1 report §2/§7; F1 README; H1/H2. | MAJOR |
| HP-2 | C1, D1, E1 and F1 are seed-/preparation-driven, not rootless spontaneous formation. C1's single active seed is an initial-condition asymmetry; D1 starts from a canonical two-raw preparation; E1's seed rule supplies type 1; F1's raw sites are named/supplied. Their positive results must not be cited as spontaneous organization. C1 says so; D1 and F1 are less explicit in their headline framing. | C1 note; C1 C-EXACT-02; D1 `FINDINGS.md` §1; F1 README "Initial raw sites are supplied and named"; E1 report §2. | MAJOR |
| HP-3 | C1's "self-maintaining causal fabric" is one-step repair of a seeded full-lifetime `L=2` ring/tree, not sustained self-maintenance. All-node decay and repeated same-edge decay fail; fair/typical long-horizon behavior is untested. The caveats are present in C1's brief note and claims, but the lane title and some synthesis language outrun them. | C1 note; C1 C-EXACT-03/04/05; C1 ORIENTATION §4/§5. | MAJOR |
| HP-4 | D1's lane title "emergent geometry" is misleading: all adjacency is supplied and every geometry coordinate is a functional of the supplied graph plus hand-designed rules. D1 itself admits this in `FINDINGS.md` §7, but "operational geometry" should be renamed "operational profiles of supplied graphs." | D1 `FINDINGS.md` §1, §7. | MAJOR |
| HP-5 | The Stage-1 adaptive model's `initial_active_node=0` and `i<j` bond direction are correctly identified as supplied-root/index privilege and removed in C1's K4 world; no Round 1 lane reintroduces an explicit privileged index in its discovery worlds. A1/B1/C1/D1/E1 use uniform local rules relative to their supplied graph, but non-transitive graphs (path, C4, P4, 2K2, star) still break component interchangeability through supplied adjacency. | C2 §1.3; A2 §2/M6; D1; E1. | OK with labelling |
| HP-6 | H2's `M0^+` starts from `x_0=00` and `E` splits equal sites. It is a genuine two-site symmetry-breaking oscillator, but it is 2-site calibration; H2 labels it dead-end and not discovery. Its repair is syndrome-triggered, not organization-triggered. | H2 §3 items 3, 5, 6. | OK (calibration) |

### 1.2 Linearization versus causal history

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| LH-1 | **B2 Definition 1.2 is unsound as a global independence relation.** It defines `(a,b) ∈ I_W` iff `a,b` commute at every reachable state at which *both* are enabled. If `a` enables `b` and they are never co-enabled, the condition is vacuous, so `(a,b) ∈ I_W`, yet `ab` can be legal and `ba` illegal. Minimal counterexample: one site `s∈{0,1,2}`, `a:0→1`, `b:1→2`; no state enables both; `ab` legal from 0, `ba` illegal. Lemma 1.1 then falsely claims every word in a trace is legal/same endpoint. Fix: define independence on enabled occurrences with both two-step orders defined at the actual state, or require a co-enablement/no-enabling-dependence condition; keep footprint independence as a separate sufficient relation. Path6/cycle6 enumerations appear to use footprint independence and explicit diamond checks, but the general theorem/rider cannot stand as written. | B2 §1.2 Definition 1.2, Lemma 1.1, §1.2 proof; B2 §4.3/§9 validation says footprint independence was used for path6. | **BLOCKER** |
| LH-2 | Trace-weighted probabilities are not computed in most lanes. A1 reports event-word absorption/repair/noise-melting probabilities without reweighting by trace class; C1's finite-horizon control is event-word based; D1 uses event-cost BFS; E1 uses event-instance and successor-state schedules; F1 uses word/event/site DP without a trace quotient. Only B1/B2 compute trace classes (and B1's path6 class-size/endpoint coincidences are explicitly calibration-specific). Thus "uniform schedule" rarity claims across lanes are not comparable until trace reweighting is done. | B1 §3/§4; B2 §4.3; A1 §3/§4; F1 README. | MAJOR |
| LH-3 | B1's static footprint independence (distinct write sites, no cross-read) is sound for its one-site-write events and is checked on path6/cycle6. B2's T6 correctly shows "different sites" alone is unsound if read sets cross. Keep these two relations distinct in synthesis. | B1 §1/§3; B2 T6. | OK |
| LH-4 | Hierarchy team1's footprint `Dep(e,f)` and C2's read-after-write causal order are sound for one-site writes; H1's token-multiset independence requires both orders legal and same marking, which avoids the B2 vacuity bug. | Hierarchy team1 §1.2; C2 §1.1; H1 Def 2. | OK |

### 1.3 Scalar and count proxies

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| SC-1 | D1's headline "matched-budget self-maintenance is topology-invariant" is largely a one-site-write lower-bound artifact. Goal needs five organized sites; any legal five-write witness costs 5; single repair writes one site (cost 1); double repair writes two (cost 2). Thirteen worlds with the same hand-designed monotone rule naturally share these minima. The non-tautological part is the variation in reachable goal multiplicity (3–560) and producer redundancy (6–14), which D1 reports. State the lower bound as a lemma, not as an empirical geometry-invariance theorem; then test residual variation in formation probability, fair/typical robustness, and repeated/burst repair. | D1 `FINDINGS.md` §1 ("one-site writes"), §2; §2 table. | MAJOR |
| SC-2 | A1's `spatial_order` is a two-point edge-disagreement statistic minus the hypergeometric baseline (`homogeneous_universe.py:590–617`); it is 0 on complete graphs and positive for alternation. It is a useful diagnostic, not a geometry or dimension measure; A1 mostly says this. Behavioral-partition entropy/ARI are MC-exploratory with fixed seed/window/lag, not exact; A1 labels them exploratory. | A1 §1 T3, §4.4; code lines 590–617. | MINOR |
| SC-3 | C1's counts are labeled-state counts; K4 has S4 law symmetry, so "716 reachable closed collectives" should be accompanied by orbit counts to avoid reading symmetry-related relabelings as distinct organizations. The raw counts remain correct as provenance. | C1 C-EXACT-02/07; C1 law-symmetry claims. | MINOR |
| SC-4 | F1's "exact scaling laws verified exactly for n=5..12" are exact finite-n word-count polynomials, not asymptotic organization scaling or thresholds. Star goal=0 follows from star geometry (no 4-vertex simple path); contact-process finite-n extinction times are standard birth–death facts. F1's cautions say much of this; rename "scaling laws" to "finite-n formulas/calibration" unless a proof for all n is supplied. | F1 README "Headline exact results" and "Boundaries and cautions"; F1 README cites missing program note. | MAJOR |
| SC-5 | E1's observer battery is explicitly anti-scalar and shows ranking reversals; the "no-free-reach" lemma is a tautology (if `s` reachable in `c`, profiles from `s` in `b` are reachable from raw in `c+b`), correctly used as a boundary. Its "novel outcome" is observer/type-label relative (E1 says so). | E1 report §3, §5, §6, §7, §8. | OK with scope |
| SC-6 | G1/G2 provide a strong anti-scalar case: parity vs diagonal support loss vs Shannon TC, Boolean rank independence, matroid exchange failure, resource nonconvexity. "Static state-count premium is identically 0" is a definitional/static-semantics theorem, not a claim about dynamic organization; G1 says this. | G1 §2 G2/G3/G4/G5; G2 counterexamples. | OK |

### 1.4 Schedule selection, fairness, and scheduler information

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| SS-1 | **"Zero scheduler information" in B2 Theorem 7.1(5) is shorthand, not literal.** `I_sel(G;P_E)=0` means zero *selection* information relative to the declared baseline `P_E`; `P_E` itself is a stochastic scheduler choosing an enabled event at each step. A biased full-support baseline can also have `I_sel=0` while hiding scheduler/planner bias (B2 itself notes this under "Drop H2"). Restate as "zero selection information relative to the declared endogenous baseline"; report baseline entropy, law symmetry, and policy description complexity alongside `I_sel` and KL cost. | B2 §3.2; §7 Theorem 7.1(5); §7 "Drop H2". | MAJOR |
| SS-2 | B1's "physically natural causal-class baseline is `P_UC`" is a normative modeling choice, not derived from clocklessness. B1/B2 correctly distinguish word-, trace-, enabled-event-, enabled-site-, and local-rate laws; keep all as declared alternatives and require a justification for whichever is called endogenous. | B1 §2/§3; B2 §2, §4.3, §10 item 3. | MAJOR |
| SS-3 | B1's finite selection-information theorem and B2's absorption–information–Gouda-fairness equivalence are standard KL/partial-order/SCC/fairness results packaged for organization; B2 labels components standard and calls it a candidate synthesis. Their finite hypotheses and infinite counterexamples (W2/W6/W9 in hierarchy team1; one-shot garden in B2) are useful boundaries. Do not present the package as a new general theorem until independent review. | B1 Theorem 1; B2 §3.2, §6, §7. | OK with novelty caveat |
| SS-4 | Fairness granularity conflicts: hierarchy team1 uses `FR_WF`/`FR_SF` and Gouda; B1/B2 use weak/strong/Gouda/event/site; team2 uses trace fairness; H1 uses ND/WF/SF; H2 uses weak/strong/unfair. The finite collapse is to strong (Gouda/transition) fairness, not weak; site fairness can fail (M5/T3). Synthesis must name `(granularity, WF/SF/Gouda/trace, finite-deadlock convention)` on every L4 claim. | Hierarchy team1 §1.3, §3.3; B1 §5; B2 §5; team2; H1 §1; H2 §3. | MAJOR |
| SS-5 | A1's event-law asymmetry experiment (edge weights near site 0) and fixed-single-edge schedule correctly show scheduler asymmetry changes trajectories; it is excluded from spontaneous homogeneous organization. B1's disruption-enabled `P_US` vs `P_UE` separation is a genuine measure-sensitivity result, not a general free-energy law. | A1 §4.2; B1 REPORT "Disruption-enabled policy comparison". | OK |

### 1.5 Measure and probability assumptions

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| MP-1 | No lane derives an endogenous probability law from local causal structure. A1 chooses uniform edge events plus fair split coins; B1/B2 choose uniform enabled events/traces/sites; C1 uses uniform enabled events only on a small finite-horizon control; D1 uses existential BFS; E1 uses uniform enabled event instances and reports one successor-state comparison; F1 distinguishes word/event/site. The program brief requires a justified distribution, not merely an assumed one. Round 1 shows sensitivity; it does not supply the justification. | Protocol §2/§8; B2 §2/§10 item 3; A1 §1; F1 README. | MAJOR |
| MP-2 | A1's "stationary distribution is G_law-invariant" needs a precise object: XX-stay on even rings has multiple absorbing states/classes; "stationary" should mean the limiting absorption mixture or a specified recurrent class stationary law. A1 also reports a `<1e-15` numeric check alongside an exact-by-symmetry argument; label the numeric check as verification, not proof. | A1 §4.1 E1. | MINOR |
| MP-3 | Historical correction `ERR-SO-NOISYPROBE-01` is mathematically sound as written: under positive probability of every finite cylinder, no a.s.-terminating policy attains zero error; if one error is zero the other is 1; randomized policies do not help; tail singularity is not finite-time attainment. It correctly separates supremum, a.s. termination, zero error, and infinite-tail identification. | HISTORICAL_CORRECTION_NOISY_PROBE.md §2–§4. | OK (strong) |
| MP-4 | The finite/infinite contact-process and QSD discussion in F1 is appropriately cautious about no sharp finite-`n` transition and slow convergence of `log E/n`; keep this caution when summarizing "threshold" results. | F1 README; literature 02 §3. | OK |

### 1.6 Measurement leakage and protocol compliance

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| ML-1 | No lane reports a complete independent three-role (G/M/E) blinded discovery run. D1 and B1 explicitly label unblinded single-worker runs; A1, C1, E1, F1, G1 are single-worker/prototype lanes; H1/H2 are theory/calibration. Protocol §1 says one person may hold two roles only in a smoke run labelled unblinded, and §2 requires prereg before discovery runs. Therefore all Round 1 empirical claims are provisional/calibration, not independently reproduced discovery evidence. | Protocol §1–§2; D1 `FINDINGS.md` §5; B1 REPORT "Protocol status"; lane manifests. | MAJOR |
| ML-2 | Four lanes lack required common protocol artifacts: A1 has no `prereg.json`, `claims.tsv`, `evidence_record.md`, `dispositions.md`, or `manifest.json`; E1 lacks `prereg.json`; F1 lacks all five; G1 lacks all five (C1, B1, D1 have the full set). F1's README points to `notes/spontaneous_organization/programs/F_statistical_team1.md`, which does not exist. | File listing under `experiments/spontaneous_organization/lanes/`; `find notes/spontaneous_organization/programs`; F1 README. | MAJOR |
| ML-3 | Hand-designed rules/goals are close to the target in several calibration worlds: D1's goal counts match rule outputs; F1's alternating path goal matches the scaffold/role rules; E1's lift ladder encodes accumulation; H1's `W0` rules are designed for exact separation. These are labelled calibration in several places, but the synthesis must not aggregate them with any discovery-world evidence. | D1 `FINDINGS.md`; F1 README; E1 report §7; H1 §4 (explicit calibration). | MAJOR |
| ML-4 | Lane goals differ: A1 alternating ring, C1 closed collective/cycle core, D1 scaffold≥3/role≥2, E1 type-chain/capacity, F1 alternating path length 4, H1 recurrent support, H2 sector restoration. Do not compare "goal success" or "formation time" across lanes. | Per-lane definitions. | MAJOR |
| ML-5 | Leakage checklist/hash manifests exist for B1/C1/D1 only; no shared cross-lane leakage audit exists. | Lane directories. | MINOR |

### 1.7 Finite-to-infinite overreach

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| FI-1 | C1's L=2 one-step repair closure cannot establish sustained self-maintenance. Its own boundaries show all-node decay and repeated bridge decay fail; fair/typical infinite-horizon repair is open. Keep C1 as a finite repair-closure boundary result. | C1 note; C1 C-EXACT-04/05; C1 ORIENTATION §5. | MAJOR |
| FI-2 | D1's n≤64 operational profiles cannot establish emergent dimension or asymptotic geometry; Q4≅torus4x4 is a finite isomorphism; the n=16 expander reversal is a finite-size effect. D1 states this, but "emergent geometry" language should be reserved for a proved scaling family with a declared coarse-graining limit. | D1 `FINDINGS.md` §3, §7; D2 §2.3. | MAJOR |
| FI-3 | E1's growing family `n=K=d+2` with a uniform lift schema is supplied; fixed finite `(n,K)` saturates. It establishes a domain-relative finite battery, not unbounded emergent open-endedness. Combine with H1 Proposition 5 (finite type/event vocabulary bounds cumulative depth) to state a explicit resource-dependence theorem: any unbounded cumulative chain must increase vocabulary, state space, rule description, or external supply. | E1 report §7; H1 §3.5. | MAJOR |
| FI-4 | F1's exact finite-n word-count polynomials and contact-process extinction times are not asymptotic phase-transition theorems; F1 says finite n has no sharp transition and the `log E/n` limit is slow. Rename "scaling laws" and add explicit infinite-volume hypotheses or label conjectures. | F1 README. | MAJOR |
| FI-5 | A1's T1 is a finite distribution-symmetry theorem; it does not rule out non-unique stationary measures/ergodicity breaking in infinite-volume or phase-coexistence senses. A1 qualifies finite dynamical SSB; preserve the Fraser/SEP distinction. | A1 T1 and §5; A2 §4.4; literature 01. | OK with precision |
| FI-6 | B1/B2 explicitly separate finite absorption from infinite W2/W6/W9/one-shot garden; H1/H2 provide infinite boundary examples where needed. This is the best finite/infinite discipline in Round 1. | B1/B2; hierarchy team1 W2/W6/W9; H1. | OK |
| FI-7 | H2's entire empirical content is 2-site and abstract 4-state; no site-level `N>2` or U family. H2 says so. Do not upgrade to general organization. | H2 §3, §5, residual risks. | OK (calibration) |

### 1.8 Novelty and literature labels

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| NL-1 | Path6/cycle6 schedule-dependence counts are calibration reproductions, not a discovery about spontaneous organization. B1/B2/F1 say calibration; the synthesis should not cite them as general evidence. | B1 REPORT "Calibration reproduction"; B2 §9; F1 README; literature 02 §5. | MAJOR |
| NL-2 | A1's `XX-stay` ring alternation is a two-site anti-alignment rule; alternating absorbing states, odd-ring frustration, and complete-graph birth–death coexistence are established anti-voter/zero-temperature antiferromagnet/population-protocol phenomena. A1 explicitly disclaims novelty; keep that. "Exhaustive G36 search" is exhaustive only over a 36-rule structural template (3 equal actions for 00 × 3 for 11 × 4 mixed actions), not all binary pair kernels. | A1 §3, §5; code `prototype_search.py` header. | OK with precision |
| NL-3 | B1's KL selection theorem is standard relative-entropy/data-processing/control accounting; B2's finite absorption–fairness equivalence packages standard trace/fairness/Markov results; both say no novelty. Keep "candidate synthesis," not "new theorem." | B1 Theorem 1; B2 §8 prior-art status. | OK |
| NL-4 | E2's short note cites strong results (Hernández-Orozco et al. 2018 Thm 21/Cor 22; Holloway–Marks 2018; Yudkowsky–Herreshoff 2013; Eigen et al. 1988) without a primary-read ledger or exact locators. Downgrade to leads or verify them; do not let E2's obstructions carry synthesis weight until checked. | E2 note; literature 01 for Holloway–Marks only. | MAJOR |
| NL-5 | D2's "no peer-reviewed established theory of the specific form" is search-relative and explicitly no priority claim; keep that wording. D2's Geo_O is an untested proposal; T3 collapse test must be run before it is a result. | D2 §6, §7. | OK |
| NL-6 | G1/G2 exact relation examples are finite relational facts; static premium 0 is a definitional/static-semantics result; no dynamic organization claim. G1/G2 label this. | G1 §2, §6; G2. | OK |
| NL-7 | H1's COT flux–schedule bridge is exact but only to a financing marking `m*` that may be unreachable and arbitrarily large; H1 says so. W0/W1/W_loop are calibration; the groundedness counterexample is a useful boundary, not a generic theorem. | H1 §3.1–§3.3, §4. | OK |
| NL-8 | The three literature notes are unusually careful about read status and novelty; no global novelty claims. Use them as the prior-art baseline, but record search dates/query scope for "not located" claims. | literature 01–03. | OK |

### 1.9 Physical, quantum, and gravity claims

| ID | Finding | Evidence | Severity |
|---|---|---|---|
| PQ-1 | No Round 1 lane claims a physical, quantum, or gravity lift; all disclaim. D2/G2/H2 keep HKMM, BHS, quantum reconstruction, and causal-order results explicitly conditional on additional axioms. No violation found. | All lane notes; D2 §4.1, §6–§7; G2; H2 §7; literature 03. | OK |
| PQ-2 | Language caution: "emergent geometry", "horizon", "boundary", "autopoietic core", "spatial order", and "causal fabric" can be read physically. Keep all definitions operational/representational and place any Lorentz/curvature/quantum/gravity discussion in a clearly separated conditional-lift register; never identify supplied graph connectivity or low diameter with physical geometry/curvature. | D1 title; D2 §2–§4; A1; C2. | MINOR |
| PQ-3 | D2's BHS theorem is a no-go for finite-valency equivariant graphs under Poisson sprinkling in full Minkowski space, not a theorem that our worlds are Lorentzian; D2 says this. G2's classical controls (CPT satisfies most quantum axioms; purification/continuity do the work) are correctly used as anti-overclaim controls. | D2 §4.1; G2; literature 03 §4. | OK |

---

## 2. Cross-lane level conflicts (must be resolved before synthesis)

The two hierarchy teams and H1/H2 define the seven levels differently. This is
not merely terminology; several purported implications/non-implications are
definition-dependent.

| Level | Hierarchy team1 | Hierarchy team2 | H1/H2 / other | Conflict / required decision |
|---|---|---|---|---|
| L1 Planner | `PlannerAchievable` = ∃ legal word; findings **L1≡L2** unless exogenous intervention class `C` is declared (`L1^C`) | `P`: ∃x∈I, x→*O (`I` preparation; `I={x0}⇒P=R`; `I=X⇒P⇔O≠∅`) | H2 SROS `P` external sequence; program brief lists planner-achievable separately from legally reachable | Decide whether L1 means legal existential reachability (collapse) or exogenous preparation/intervention (`P` with declared `I`/`C`). Do not use both silently. |
| L2 Reach | ∃ finite legal history x0→*O | `R`: finite x0→*O | Common | Agree; assign `L1^C` separately if used. |
| L3 Typical | `Typ^{a.s.}_μ` central; `Typ^+` = positive; finite full-support `Typ^+⇔L2` | `T`: `P_K(limsup X_t∈O)>0` (positive recurrence/limsup) | H2 typical: hit>0 or a.s.; team2 warning T ignores rarity/cost; H1 stochastic classes | Align `Typ^+` vs `Typ^{a.s.}` vs `limsup>0`; the same word "typical" currently names three different properties. |
| L4 Fair | `FR_F`: all F-fair causal histories; finite `T(hit)⇔FR^{run}_{GF}` (run-level Gouda transition fairness), event/site SF gives only `FR_SF ⇒ T`, `FR_WF ⇒ FR_SF ⇒ FR_GF` strict at both steps (W11; W12/T8); trace-level convention separate (T7) | `F`: all fair maximal runs; fairness granularity parameter; Gouda transition fairness sufficient for finite closed O | H1 ND/WF/SF; B2 Gouda transition-fair; B1 weak/strong/Gouda/event/site; H2 weak/strong/unfair | Publish one fairness lattice with granularity, weak/strong/Gouda/trace, and finite-run convention. Do not call "fair robust" without the subscript; no GF collapse transfer to every-linearization traces (T7). |
| L5 Self-maintaining | `SM_∃`: `D`-closure of `Attr_U(O)` + affectedness; `SM_F`, `SM_μ` strengthenings | `M`: ∃ nonempty C⊆O, ∀c∈C,d∈δ, ∃d(c)→*C (∃ repair; C may be unreachable) | C2: `Guarded`, `RepairClosed` (existential), `FairRepairClosed`, `LocalPolicyRepair`; H1 productive self-maintaining execution; H2 D4 guaranteed all-outcome restoration, fair/μ variants; D2 `∀h∈O` restoration under (D,S) | These are genuinely inequivalent: existential repair vs guaranteed all-outcome repair vs fair-robust vs guarded production vs productive recurrence. Need a crosswalk and separating counterexamples; do not let one stand for all. |
| L6 Self-enabling | `SE(U,O1,O2)` = gateway through O1 + no-bypass + new declared capability | `S`: ∃C⊆O,q∈O′: x0→*C→*q, q∉Reach_{U\C}(x0); team2 warns conduit-trivial if O,O′ arbitrary | H1 self-enabling support extension; H2 SROS enablement gain; team1 §2 | No-bypass helps, but "new capability" is declared; team2's S can be trivial by arbitrary O′. Need a non-triviality condition (capability profile refinement/operational independence) and a shared witness. |
| L7 Unbounded cumulative | `Cum-∃`: infinite chain with gateway, retention, unbounded `Cap`; **W6 shows L7 ⇏ L5** (one-way growth irreparably damaged) | `U`: infinite run with nested **M-sets** C1⊊C2⊊..., unbounded repair-depth ρ, each S-conduit to next; **U⇒M,S,R** | E1/E2 capacity/open-ended family; H1 Prop 5 finite-type bound; H2 nested M/S sets; F1 statistical/asymptotic | **Direct contradiction:** team1's L7 does not imply L5; team2's U implies M by definition. Resolve by naming two variants: (a) *capability cumulative development* (may be maintenance-free, team1 W6) and (b) *maintained cumulative development* (requires nested M-sets, team2 U). Then state implications for each; do not report "L7 vs L5" as one result. |

Additional cross-lane definitional mismatches: H1's `P∞/Q∞` recurrent support is
history-relative (same world has support `{a,b}` or `{a,b,c}` under different
schedulers), whereas team1/team2 L5 are state-predicate-relative; H2's
`O`-sector is state-set-relative. C2's `Guarded` is read-local but not
counterfactual: an event can read an unrelated role and create any role, so it
does not establish "organization's own operations are necessary." D2's
`Geo_O` is `(X_O,K_O,H_O,c_O)`; T3 collapse test is not run. A canonical
crosswalk table is a prerequisite for Round 2 synthesis.

---

## 3. Genuine contributions vs calibration/rediscovery vs open gaps

### 3.1 Genuine conceptual contributions (pending independent replication)

1. **Seven-level implication/non-implication map as a conceptual synthesis**
   (after resolving the conflicts in §2): explicit witnesses W1–W11 for L3/L4/L5/L6
   and infinite/incomparability; L1≡L2 boundary; finite strong-fairness collapse;
   L5/L6 incomparability; L7 separation from L5/L4/T. The mathematics is
   elementary, but the organization-specific organization of the cases is useful.
2. **Scheduler-information accounting:** baseline-relative selection information,
   KL control cost, policy-description complexity; exact word/trace/enabled-event/
   enabled-site distinctions; T1 word-vs-trace rarity distortion family; B1/B2
   trace-quotient condition and exact path6/cycle6 class weights; finite
   absorption–information–Gouda-fairness equivalence (candidate package).
3. **Symmetry accounting:** four layers (law, initial condition, realization,
   distribution); deterministic no-free-symmetry-breaking; target-orbit lower bound
   `[Γ:S0]≥[Γ:H]`; minimum asymmetry ledger; "uniform local rule ≠ interchangeable
   components" (M6); target-property vs witness distinction. Elementary/known
   facts, but a clean operational ledger.
4. **Self-maintenance/closure separation package:** no-role-from-none under
   guardedness; type-level cycle vs token-level temporal spiral; RAF/CAF vs
   constructibility; existential vs fair vs local-policy repair; active
   undifferentiated vs differentiated sectors (H2 C1+); repair-by-shrinking control.
   Most ingredients are known; the finite separation package is useful.
5. **Geometry six-notion ledger and explicit non-identifiability:** supplied vs
   recoverable vs intrinsic vs necessary vs emergent vs representation-invariant;
   Q4≅torus4x4 null; degree+diameter matched circulant control; star boundary/cut
   caveat; anti-scalar vector. The proposed `Geo_O` is untested; the null and
   profile separations are genuine finite operational artifacts, not emergent
   geometry.
6. **Cumulative organization measurement battery:** operational accumulation,
   replication, computation, differentiation, open-endedness; matched-count/placement/
   dependency/schedule controls; retention ablation; no-free-reach boundary; Mealy
   trace-growth counterexample; exact `(K-2)!/K^(K-1)` rewire rarity. A useful
   finite measurement framework; no homogeneous spontaneous emergence.
7. **Information/representation boundary calculus:** L_r monotonicity for
   conditioning and r≥2 quotient/marginalization failures; static-premium
   trivialization; support-loss vs Shannon-TC separation; Boolean-rank/matroid
   independence; nonconvex resource geometry. Exact finite relational facts; several
   are definitional/standard but the package is a strong caution against scalar
   organization measures.
8. **Historical correction `ERR-SO-NOISYPROBE-01`:** exact non-attainment theorem,
   randomized-policy extension, tail-singularity vs finite-time separation. A
   genuine, reusable correction to prior claims and observer/measurement theory.

### 3.2 Calibration / rediscovery (not discovery evidence)

- Path6/cycle6 schedule counts 10/80, 35/160, 26/256, 212/624: calibration
  reproductions of a standard existential-vs-typical/fair distinction.
- A1 `XX-stay` alternating ring, odd-ring defect, complete-graph birth–death
  coexistence: established anti-voter/zero-temperature antiferromagnet/population-
  protocol physics; prior art correctly cited.
- A1 G36 search: exhaustive only within a 36-rule structural template; not all
  binary swap-equivariant pair kernels.
- C1 K4/C4/P4/2K2 symmetry and repair counts: seeded, supplied-P, L=2 one-step
  repair; calibration.
- D1 13-world min formation/repair table: largely one-site-write lower bounds;
  Q4≅torus and standard ball/isoperimetry facts; finite profiles.
- E1 path/lift/type schema: declared hand-designed measurement prototype; chain
  gain is encoded by the lift schema; growing family supplied.
- F1 path6/cycle6/grid word counts, star/complete polynomials, contact-process
  exact times: finite-n calibration/standard birth–death/IP formulas; no sharp
  finite threshold.
- H1 `W0/W1/W_loop`: hand-designed calibration; `W_loop` is an exact COT
  groundedness counterexample, not a generic discovery.
- H2 `M0^+`, C1+, C2, C4: 2-site/abstract calibration; explicitly small,
  supplied-support, and (except the symmetry-breaking oscillator) not discovery.
- B1/B2 T1–T8, path6/cycle6 traces, fairness lassos: calibration/counterexamples
  using standard trace/fairness/KL/SCC results.
- G1/G2 finite relation examples: finite exact facts; static premium 0 is static
  semantics; no dynamic claim.
- D2 `Geo_O`, B2 asymptotic rarity conjecture, C2 Lean obligations, E2 open-
  endedness conditions: proposals/conjectures, not results.
- D2's six-notion ledger and literature synthesis: aligns with `DIRECTION.md`;
  conceptual, not an emergent-geometry theorem.

### 3.3 Open gaps

1. One canonical level crosswalk; resolve L7→L5 vs U⇒M, L1 collapse, L3 typical
   variants, L4 fairness granularity, L5 variants, L6 non-triviality.
2. Operational **necessity/self-necessitation** condition: no lane establishes that
   organization is necessary for its own continuation rather than merely present,
   self-restoring, or sufficient. H2 explicitly notes `M0^+` is not self-
   necessitating; C2's guard is read-local not counterfactual; D2's vital cuts
   are untested.
3. Genuinely generated connectivity without supplied potential adjacency.
4. Justified endogenous probability law (or a declared measure-selection principle);
   trace-weighted probabilities in A/C/D/E/F/H; no baseline-free "probability of
   spontaneous organization."
5. Surviving fair-schedule/adversarial repair and typicality under repeated decay
   (C1/D1), not just a single repair step.
6. Rule-ensemble and matched-description-budget controls for C/D/E/F; currently
   mostly hand-designed rules.
7. Asymptotic geometry/identifiability families; D2 T3 collapse test; finite-to-
   infinite scaling with proofs rather than polynomial interpolation.
8. Unbounded cumulative development without a supplied growing vocabulary/ladder;
   a general "no-free-ladder" resource theorem.
9. Independent three-role blinded replication, prereg/claims/evidence/dispositions/
   manifest for A/E/F/G; missing F program note; F README dangling reference.
10. Physical/quantum/gravity lifts: unclaimed and unearned; keep a separate
    conditional register and do not import conditional literature as results.

---

## 4. Concrete corrective experiments and obligations

Priority order; each is small enough to run in Round 2.

1. **Crosswalk and repair the level map.** Publish a single table giving canonical
   definitions for L1–L7 with named variants (`L1^C` vs `L1≡L2`; `Typ+` vs
   `Typ^{a.s.}` vs `limsup`; fairness lattice; `SM_∃/SM_F/SM_μ/Guarded`;
   `L7_cap` vs `L7_maint`). Map every Round 1 claim/witness to a cell; record the
   team1 W6 vs team2 U conflict explicitly. Do this before any synthesis claim.
2. **Fix B2 Definition 1.2/Lemma 1.1.** Replace global `I_W` on co-enabled states
   with a sound local enabledness+commutation relation (or an explicit
   co-enablement/no-enabling-dependence condition); re-prove Lemma 1.1 or restrict
   it. Then recompute trace-weighted probabilities for A1 (C6/C7 split), B1/B2
   path/cycle, C1 finite-horizon control, D1 (if any probability is added), E1
   random play, F1 word/event/site tables, H1 W0/W1 stochastic runs. Report
   word-uniform, enabled-event, enabled-site, trace-uniform, and local-rate
   results side by side; flag conclusions that reverse.
3. **Necessity/self-necessitation test.** Define `Nec(T)` operationally: every
   declared legal/fair/typical continuation that preserves the target capability
   from the relevant state family must pass through/retain `T` (or ablation of
   `T` makes continuation fail/require external intervention). Test on:
   C1 ring/tree (partial and total loss; repeated decay); D1 goal cores (remove
   scaffold/role vs raw supply); H1 W0/W1 (remove/avoid `a,b,c`; is `{a,b,c}`
   regenerable from another path?); H2 `M0^+` (from 00, E regenerates C: report
   C not necessary in the self-necessitation sense); H2 C1+ (consensus sector).
   Update C2's `Guarded` with a counterfactual clause or report its weakness.
4. **Blinded three-role replication.** Pick four shared worlds: (i) A1 `XX-stay`
   on C6/C7; (ii) B1 path6/cycle6 disruption-free and disruption-enabled;
   (iii) C1 K4/C4 ring with decay/repair; (iv) D1 Q4/torus vs circulant16 and
   path16/star16. Pre-register goal, measure, baselines, horizons, and held-out
   rule/seed split; separate generator/measurement/evaluator; commit predictions
   before reveal; publish leakage checklist and negative outcomes. Label single-
   worker results provisional until this passes.
5. **Generated-connectivity prototype.** Remove supplied potential adjacency:
   represent pair capability as a local register created/decayed by the same
   events (no privileged index, S_n-equivariant rules). Compare C1's repair
   separation, D1's geometry profiles, and A1's ring order with/without generated
   connectivity; report supplied initial register bits and rule description.
6. **Fair/typical long-horizon repair.** For C1 ring/tree and D1 goal cores, add
   repeated decay, burst damage, and adversarial weak/strong/Gouda/trace-fair
   schedules; compute repair probability/KL cost and whether existential repair
   survives. This connects L5 to L4 and B's scheduler-information calculus.
7. **Rule-ensemble and matched-cost controls for C/D/E/F.** Run matched
   arity/alphabet/roughness random homogeneous rule ensembles (all seeds, coverage,
   negative outcomes) and matched rule-description budgets; for D match n, degree,
   diameter, edges, and rule budget; for E permute/randomize lift maps beyond the
   single `(K-2)!/K^(K-1)` family; for C randomize edge lifetime/repair rules.
   Report fraction reaching target and whether target shape is encoded.
8. **Geometry asymptotic/identifiability and D2 T3.** Construct explicit families
   where Q4/torus vs circulant separation persists or vanishes; prove scaling
   bounds for isoperimetry/ball growth; run D2's collapse test (same operational
   interface/distance, non-isomorphic `(K_O,H_O)`). If collapse occurs, record
   `Geo_O` as a failed instrument and redirect.
9. **Cumulative no-free-ladder theorem.** State/prove: in a fixed finite
   vocabulary/rule class with bounded description and no external growth, no
   unbounded cumulative chain exists (combine H1 Prop 5, E1 fixed-`K` saturation,
   Banzhaf/Holloway–Marks caveats). Quantify the schema bits in E1's growing
   `n=K=d+2` family; report which part is observer-supplied. Do not call a
   supplied growing family open-ended emergence.
10. **Statistical/asymptotic completion and artifact cleanup.** Write the missing
    F program note (or remove the README link); add F's and A/E/G's missing
    prereg/claims/evidence/dispositions/manifest; separate finite-n exact formulas
    from infinite-volume threshold/QSD claims; report exact denominators and
    finite-size scaling. Add a synthesis-level provenance table with calibration/
    rediscovery/new labels and per-lane scope. Keep a separate conditional
    physical-lift register; no graph-connectivity curvature or quantum-from-
    composition claims.

---

## 5. Assessment against the acceptance question

**What is genuinely stronger after Round 1?**

- The program now has a precise vocabulary for distinguishing existential,
  typical, fair, repair, self-enabling, and cumulative claims, plus exact finite
  counterexamples showing many non-implications.
- The scheduler-information/trace/fairness boundary is much sharper (modulo the
  B2 trace-soundness bug), and the historical noisy-probe error is correctly
  repaired.
- The representation/geometry cautions are real: supplied adjacency and static
  snapshots cannot be read as emergent geometry or organization; Q4/torus and
  parity/diagonal cases are useful nulls.
- The self-maintenance/closure package (guarded no-role-from-none, type-cycle vs
  token-spiral, repair quantifiers) is a useful conceptual boundary, not a
  solution to spontaneous self-maintenance.

**What is not yet established?**

- No rootless homogeneous world with genuinely generated connectivity and
  decay/repair closure; no operational necessity/self-necessitation; no justified
  endogenous probability law; no trace-weighted cross-lane probabilities; no
  independent blinded replication; no unbounded cumulative development without a
  supplied ladder; no emergent geometry or physical lift.
- Most positive numerical results are calibration or hand-designed prototype
  artifacts. They are valuable as instrument validation and counterexamples, but
  the synthesis must not present them as spontaneous-organization discoveries.

**Reviewer verdict.** Accept the Round 1 corpus as a productive calibration/
boundary/synthesis round with major revisions required before synthesis: fix
B2's trace lemma; resolve the level crosswalk (especially L7/L5); add a
necessity test; complete protocol artifacts and F's note; and downgrade all
unblinded/calibration claims to provisional. The program's central question —
what sustained, generative organization requires of a causal fabric — remains
open, and Round 1 mostly sharpens why the obvious finite proxies do not answer
it.

---

## 6. Review validation and limitations

- Read-only inspection; no code or data were modified except creating this file.
- I did not rerun lane tests or recompute numerical results; numerical claims in
  the lane notes are reported as authored, not independently verified here.
- The B2 Definition 1.2 counterexample is a direct logical check from the
  supplied definition; it does not depend on any numerical computation.
- The missing F program note and missing protocol artifacts were checked by
  directory listing; the A1 `spatial_order` definition was checked in source
  lines 590–617.
- All scope statements in the lane notes were taken at face value where they
  explicitly label calibration, suppression, or unblinded status; where they do
  not, this review flags the risk.

---

## 7. Sync addendum (reading inventory and corrections)

**Prior-review inventory (historical record only; original read compliance not
documented and not relied upon; §0 above).** The original reviewer stated
reading `AGENTS.md`; `DIRECTION.md`;
`SPONTANEOUS_ORGANIZATION_PROGRAM.md`; `orientation.md` and `protocol.md`;
`programs/*.md` (A–E, G, H; F note then absent); hierarchy `team1.md` and
`team2.md`; all three `literature/*.md` notes;
`HISTORICAL_CORRECTION_NOISY_PROBE.md`; and lane README/FINDINGS/REPORT/report
files, plus selected source lines. That inventory did **not** include
`AUTONOMOUS_ORGANIZATION_AGENDA.md` or `manuscript_necessary_fabric.md`, and
its “sole artifact written” statement describes that earlier review; I do not
retroactively add reads to it.

**Prior correction sync's full reads (historical, later worker, before
editing).** That worker read in full:
`AGENTS.md`, `DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, `SPONTANEOUS_ORGANIZATION_PROGRAM.md`, and
`notes/spontaneous_organization/orientation.md`. I also read in full
`programs/G_information_team1.md`;
`hierarchy/{SYNTHESIS_AND_COUNTEREXAMPLES.md,team1.md,team2.md}`;
the eight Round-1 notes files `SYNTHESIS_ROUND1.md`, this file, `STATUS.md`,
`claims.tsv`, `evidence_record.md`, `discoveries.md`, `dispositions.md`,
`VERIFICATION_ROUND1.md`; and both `next_cycle/*.md` plans. For G
re-verification I read `g_information/{verifier.py,test_g_info.py,run_all.py}`
in full and checked `data/results.json` by SHA-256 and a deterministic
redirection rerun. This satisfies the AGENTS.md / program-brief / orientation
requirement that `DIRECTION.md` and the mandatory orientation/reading inputs
be read before acting; the §0 orientation record remains the prior reviewer's,
while `SYNTHESIS_ROUND1.md` §0.1 records this sync's reading inventory.

**Superseding corrections made in this sync (without deleting the prior
review's record).**

1. **G3 representation theorem was asserted with a false equality.** The old
   claim equating `TC` with the log support-box ratio
   `log2(1+L_1/|E|)` (and the L-shape exponential-box instance) is refuted.
   Correct: for uniform-on-support `p` on nonempty `E`,
   `TC(E)=Σ_i H(p_i)−log2|E| = log2(|box(E)|/|E|) − Σ_i D_KL(p_i||Uniform(π_i(E)))
   ≤ log2(1+L_1(E)/|E|)`, equality iff every coordinate marginal is uniform
   on its projection; **for uniform-on-support laws** `TC=0` iff `E=box(E)`
   iff `L_1=0`. L-shape has `L_1=1`, `TC=log2 3−4/3=0.251629167388...`
   bits vs `log2(4/3)=2−log2 3=0.415037499279...` bits (gap
   `10/3−2log2 3>0`, certified by `3^6=729<1024=2^10`). For **arbitrary
   weights on a full box**, `TC=0` iff the distribution factorizes as its
   coordinate marginals: nonuniform product `[[1/3,1/3],[1/6,1/6]]` has exact
   `TC=0`; non-product `[[2/5,1/10],[1/10,2/5]]` has `TC=13/5−log2 5>0`; any
   non-full-box support forces `TC>0`. Parity/diagonal examples remain. Prior
   G verification (11 tests/16 tamper probes) is historical; seventh-auditor
   sync re-verified G:
   verifier PASS 29 tamper probes, pytest 15 passed, deterministic results
   SHA-256 `82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5`,
   SVG SHA-256
   `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`,
   identical to committed files.
2. **Path6 six-event counts.** The correct enumeration is `35/160`
   goal-reaching (125 fail; all 160 terminal without disruption; 5 all-scaffold
   dead ends); length 5 is `10/80`. Any all-fail reading is obsolete and
   appears in no permitted note as an asserted claim after this sync.
3. **Finite hierarchy fairness/bottom-SCC criterion.** The unqualified “every
   reachable bottom SCC meets `T`” is false in the unstopped chain: Model D
   (`x₀→c→q⇒q`, `T={c}`) hits `T` deterministically before entering the
   disjoint closed class `{q}`. Correct criterion: no bottom SCC/closed class
   disjoint from `T` is reachable from `x₀` by a positive-probability path
   staying in `X\T` (equivalently, after stopping/absorbing at `T`, every
   reachable bottom SCC meets `T`; every state in `Reach_avoid(T)` can reach
   `T`). Fairness direction corrected: `FR_WF ⇒ FR_SF ⇒ FR_GF` in finite full
   support, strict at both steps (W11 shows `FR_SF ⇏ FR_WF`; W12/T8 shows
   `FR_GF ⇏ FR_SF`); event/site SF gives only `FR_SF ⇒ T`, not the finite
   equivalence, and the run-level GF collapse is not transferred to the
   every-linearization trace convention (T7).
4. **Status discipline.** All statuses remain calibration/prototype/boundary,
   theorem/counterexample where scoped, or open; no physical/quantum/gravity
   lift is claimed. The prior 85 lane tests and Lean rc0 described in
   `VERIFICATION_ROUND1.md` remain prior verification results and were not
   rerun in this sync; only G was re-verified, so no new combined total is
   claimed.

---

## 8. Seventh-auditor addendum (later worker, 2026-12-31)

**Mandatory-orientation evidence.** Original reviewer read compliance was not
documented and is **NOT relied upon**; the prior inventories in §0 and §7 are
historical records only. The current review has been freshly revalidated by a
worker who read `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, and `manuscript_necessary_fabric.md` in
full before reading any prior notes (this sync did so), then read the
corrected `programs/G_information_team1.md`,
`programs/B_scheduling_team1.md`, `programs/B_scheduling_team2.md`,
`hierarchy/{team1.md,team2.md,SYNTHESIS_AND_COUNTEREXAMPLES.md}`, the nine
permitted Round-1 notes files, and the G lane verifier/tests/run_all
read-only; all retained claims were rechecked against the corrected
lane/hierarchy evidence.

**Corrections applied in this sync.**

1. **Scheduling probabilities.** Exact independent enumeration and lane data
   give: path6 L5 word/event/site `10/80=1/8`; path6 L6 word-uniform
   `35/160=7/32` and enabled-event `7/32` (coincide); cycle6 L5 word/event/site
   `26/256=13/128`; cycle6 L6 word-uniform `212/624=53/156`, enabled-event and
   enabled-site `11/32` (distinct from the word value); grid2x3 L5 word/event/
   site `43/260`, `2123/12960`, `107/648` (F data: goal/total 172/1040, L6
   1054/2456=527/1228). All reversed fractions and any identification of the
   cycle6 L6 word value 212/624 with the enabled-event value 11/32 (or
   obsolete all-fail readings) are removed from the permitted notes.
2. **Full-box total correlation.** The full-box characterization is
   corrected; the former universal claim is not asserted. For arbitrary
   distributions on a full box, `TC=0` iff the distribution factorizes as the
   product of its coordinate marginals; the product example
   `[[1/3,1/3],[1/6,1/6]]` (marginals `(2/3,1/3)` and `(1/2,1/2)`) has exact
   `TC=0`, while non-product `[[2/5,1/10],[1/10,2/5]]` has
   `TC=13/5−log2 5>0`. For uniform-on-support laws, `TC=0` iff the support is
   the full box; any non-full-box support forces `TC>0`. G verification now:
   `verifier.py` PASS `29` tamper probes (29 caught, `missed=[]`), pytest `15
   passed`, deterministic `run_all.py` results SHA-256
   `82f109b56b10ab9dcdb8176ca63505d5f778a2314c2770f475c298311e6ddba5` and SVG
   SHA-256
   `8994e3ec88915d88a7d7ed17390203fa2cc35b69233b9fe171af074627e26fc3`,
   identical to committed files (two redirection runs). Prior G runs (11
   tests/16 tamper) and prior 85-test total are historical and were not
   rerun; no new combined total is claimed.
3. **Fairness equivalence.** The finite collapse `T(hit) ⇔ FR^{run}_{GF} ⇔` no
   avoid-`T` reachable closed end component is asserted only for **run-level
   Gouda transition strong fairness** (every transition from a recurring state
   occurs infinitely often), under finite full-support branching, absorbing/
   capped target, and finite maximal deadlocks fair. Event/site/process strong
   fairness gives only `FR^{run}_{SF} ⇒ T`; the converse is false (W12/T8:
   event-label-SF avoiding run with `T=1`, `FR_GF` true, `FR_SF` false).
   `FR_WF ⇒ FR_SF ⇒ FR_GF` strict at both steps (W11; W12/T8). No event-SF
   closure claim; no transfer of the transition-level GF collapse to the
   every-linearization trace convention (T7).
4. **Scheduler information.** B Team 2 Lemma 3.3 now gives the general
   binary-event KL bound `D_KL(P_sigma||P) ≥ d_2(p||q)` for arbitrary success
   probability `p=P_sigma(G)`, with `I_sel=log2(1/q)` only the `p=1` forcing
   special case. The general KL lower bound/minimum is **not** a condition
   equivalent to almost-sure success (exact `p=q=1/2`, success `1/2`, 1-bit
   non-a.s. counterexample, Remark 3.4; T4). Theorem 7.1's equivalence list
   contains only `P_E(G)=1`/no avoid-`G` bottom SCC/weak stabilization/GF-fair
   robustness/zero selection information; the conditional KL bound is
   separate (Prop 7.2) and excluded from that list.
