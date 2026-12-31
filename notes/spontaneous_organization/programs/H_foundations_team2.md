# H — Independent Foundations, Team 2

## Self-Restoring Operational Sectors (SROS)

**Status.** Additive program proposal (2026-12-31), for comparison, not an
empirical discovery. Hand-built models below are **calibration only**; no
physical, quantum or gravity lift is claimed. Aligned with
`notes/spontaneous_organization/orientation.md`,
`notes/spontaneous_organization/protocol.md`, and the shared seven-level
formulation in `notes/spontaneous_organization/hierarchy/team2.md`.

### Orientation record

- **Question (DIRECTION.md).** Under what conditions can a world of
  locally interacting, initially interchangeable components, with time
  endogenous to events, develop persistent, differentiated, cumulative
  organization that becomes necessary for its own continuation?
- **Competing approach.** Organization as an *operationally read-out,
  symmetry-differentiated, disturbance-restoring sector* of a local event law.
  The distinctive mechanism is **conditional enablement**: an organization is
  a pattern on which destructive local events are unavailable, while
  disturbance syndromes enable bounded repair using the same law. This is
  deliberately not a closure-of-constraints, dissipative/thermodynamic,
  algorithmic, autopoietic or distributed-protocol foundation (§1 table).
- **Assumptions declared.** Finite sites and local alphabet; a supplied
  finite potential interaction support $\mathcal I$ (a recorded finite-locality
  specialization, not generated connectivity); a nondeterministic legal-event
  relation $L$; a disturbance class $D$; a pre-registered readout $O$ disjoint
  from $L$. No primitive clock, geometry, root or scheduler.
- **Advance / boundary / failure.** Advance: an exact operational package tying
  differentiation to a component-symmetry group, restoration to a disturbance-
  blind repair radius, and level separation to explicit finite witnesses.
  Boundary: exact non-implications and a fairness-relative separation. Failure:
  treating the 2-site calibration as spontaneous discovery, hiding a repair
  scheduler, or using counts as progress.
- **Unresolved.** Bounded local readouts for $N>2$; site-level self-enabling
  witness; unbounded cumulative family; strong "self-necessitation"; Lean;
  exhaustive literature novelty check against H1.

### 1. Contrast with H1 and closest prior art

| H1 strand | Characteristic primitive | SROS difference |
|---|---|---|
| Constraint closure (Montévil–Mossio 2015) | Conserved constraints acting on processes at scales; mutual direct dependence (Defs. 1–4) | No constraint/process or time-scale ontology; sectors are operational history/config classes; "constraint" is replaced by conditional non-applicability of local events |
| Thermodynamic | Entropy/energy flow, dissipation, nonequilibrium drive | No entropy/energy scalar; finite equilibrium-state model; uniform stochasticity only supplies the typicality measure $\mu$ |
| Algorithmic | Kolmogorov/description length, compression | Recognition is by interventional readout and symmetry action, not description length |
| Autopoietic | Self-production of boundaries/constituents, closure | Sites and alphabet are fixed; only a relational sector is maintained; repair is syndrome-triggered, not component production |
| Distributed computation / self-stabilization | Protocol converging to a supplied legitimate predicate under a daemon (Dijkstra 1974) | No legitimate predicate or protocol is supplied; the sector is selected from the law by invariance + differentiation + restoration; fairness is an explicit parameter |

Closest formal neighbours are acknowledged, not claimed as new: chemical
organisation theory (closed + self-maintaining species sets; Dittrich & Speroni
di Fenizio 2007, Defs. 3, 10, 13), viability kernels (largest closed viable
subset of a supplied $K$; Frankowska & Quincampoix 1990, Def. 2.1), and
self-stabilization (Dijkstra 1974). SROS dualizes these: no target $K$ is
supplied, minimal nonempty sectors are sought, and generation, symmetry,
repair-radius and the seven levels are predicted of the same sector.
Wallace's (2018) finite-system symmetry breaking as approximate decoupling
into symmetry-related dynamically isolated sectors is an adjacent sector
picture, not an operational organization/repair theory.

### 2. Primitive frame and operational definitions

**Frame.** Sites $V$ finite, alphabet $Q$ finite, declared supports
$\mathcal I\subseteq\mathcal P(V)$. A legal event scheme
$\ell=(S,R_\ell)$ with $S\in\mathcal I$ and $R_\ell\subseteq Q^S\times Q^S$
is applicable at every translate of $S$ (uniformity: no index-directed rule).
$L$ induces configuration transitions $\to_L$; $G_L$ is the group of component
permutations preserving $\mathcal I$ under which $L$ is equivariant. $D$ is a
declared disturbance/intervention class not in $L$. $O$ is a pre-registered
readout partition disjoint from $L$. $x_0$ is **role-free** if fixed by every
component permutation and $O$-uniform.

- **D1 (O-sector).** Nonempty $C\subseteq Q^V$ is an $O$-sector if $O$
  separates $C$ from its complement in some finite experiment, and $O$
  distinguishes at least two configurations (nontriviality).
- **D2 (legal safety).** For all $x\in C$ and $x\to_L x'$, $x'\in C$.
- **D3 (component differentiation).** Some $g\in G_L$ satisfies $gC=C$ but
  $g|_C\neq\mathrm{id}$, and $O$ distinguishes some $x$ from $gx$. Relational
  roles are thus emergent; site labels and the primitive bit value are not
  counted as differentiation.
- **D4 (guaranteed $r$-restoration / self-maintenance).** For every $x\in C$
  and $d\in D$ there is a finite event word $w$, length $\le r$, using only
  $L$, such that **every** nondeterministic outcome of $w$ applied to $d(x)$
  lies in $C$. No event is indexed by $d$ (disturbance-blind). Quantifier
  caveat (shared warning in `hierarchy/team2.md`): $\exists w$ hides a repair
  scheduler. Report separately: $\exists w$ (may-repair), every fair repair
  schedule restores (robust), and almost-sure under a declared $\mu$.
- **D5 (SROS organization).** $C$ is an *organization* iff D1–D4 hold for some
  finite $r$ and $C$ is **active**: every $x\in C$ has a legal successor and
  an infinite legal run in $C$ with infinitely many events. D2+D4 without
  activity is a **crystal**; D2+D4+activity without D3 is an
  **undifferentiated sector**.
- **D6 (levels, using T2 letters).** With target $C$ in place of supplied $O$
  and $K:=D$: **P** planner-achievable; **R** $x_0\to_L^*C$; **T** typical
  under a declared $\mu$ (report uniform enabled event-types vs enabled
  transitions vs sites; use causal-equivalence classes, never linearizations);
  **F** every schedule in a declared fairness class (weak, strong, trace)
  enters and stays in $C$; **M** D4; **S** self-enabling: a pre-registered
  observable $q\notin C$ is reachable from $C$ but not from the role-free
  baseline without passing through $C$ (team2 conduit condition;
  equivalently the enabled-transformation language $\mathcal T(C)$ strictly
  expands); **U** nested M- and S-sets $C_1\subsetneq\cdots$ with structural
  repair-depth $\rho$ (fixed-$X$ and growing-family versions; per T2).

### 3. Exact minimal calibration model

**Frame.** $V=\{1,2\}$, $Q=\{0,1\}$, $\mathcal I=\{\{1,2\}\}$ supplied;
$G_L=S_2$; $x_0=(0,0)$ (site-symmetric, role-free); $O$ = joint pair readout
(a declared full-pair observer specialization); $D$ = arbitrary resets of the
support to any of $Q^V$ (includes single-site flips). Both rules below are
uniform on the pair and $S_2$-equivariant.

**Rules.** $E$: if sites are equal, nondeterministically flip exactly one;
disabled if unequal. $F$: complement both bits. $M_0$ uses $L=\{E\}$;
$M_0^+$ uses $L=\{E,F\}$.

| state | $E$ | $F$ |
|---|---|---|
| 00 | {01, 10} | 11 |
| 11 | {01, 10} | 00 |
| 01 | — | 10 |
| 10 | — | 01 |

**Verified claims** (exhaustive enumeration of all 16 subsets; ad hoc Python
check recorded in the acceptance manifest).

1. **Safety/kernel.** In $M_0^+$ the $L$-invariant sets are $\emptyset$,
   $C=\{01,10\}$, and $Q^V$; $C$ is the unique minimal nonempty invariant set
   and is active ($F$-cycle). In $M_0$, $\{01\}$ and $\{10\}$ are invariant
   terminal singleton crystals, $C$ is an invariant 2-state crystal, and no
   invariant set is active ($E$ disabled on $C$).
2. **Differentiation.** In $M_0^+$, $S_2$ maps $C$ to itself by swapping
   $01\leftrightarrow10$, so D3 holds and $O$ distinguishes the two
   orientations. Thus $M_0^+$ is a SROS organization (D1–D5) with $r=1$.
3. **Restoration.** From any post-disturbance state, if it lies in $C$ a
   zero-length repair suffices and $F$ remains in $C$; if it is 00 or 11,
   applying $E$ yields $\{01,10\}\subseteq C$ with certainty. Hence D4 holds
   with $r=1$ (guaranteed), from every $x\in C$ and every $d\in D$. Repair is
   disturbance-blind. Under a weakly or strongly fair repair schedule
   restoration is eventual; under an unfair repair scheduler that always
   chooses $F$ on equal states it never restores; under uniform $\mu$ it
   restores almost surely. No uniform finite $r$ survives adversarial fair
   delay.
4. **Orientation is a logical degree of freedom.** From 11, $E$ may return 01
   or 10; repair preserves the unlabeled relation "sites differ" but may swap
   orientation. The sector, not a singleton state, is the minimal maintained
   object: functional persistence under change of representation.
5. **Spontaneous onset.** $x_0=00\notin C$ and is $S_2$-fixed; $L$ is
   $S_2$-equivariant; nondeterminism is symmetric. Hence law, initial
   condition and realization distribution are symmetric, while an individual
   realization in $C$ breaks $S_2$ (both orientations). $M_0^+$ satisfies P,
   R, T, F (weak and strong fairness) and M: $\mu$ over enabled event types
   gives $\Pr(C\text{ by }t)=1-2^{-t}$; $\mu$ over enabled transitions gives
   $1-3^{-t}$; both positive and limit 1. Under unfair schedules the run
   $00\leftrightarrow11$ avoids $C$, so F is fairness-relative.
6. **No self-enabling.** From $C$ only $F$ is enabled and stays in $C$:
   $\mathcal T(C)=\{F^k:k\ge0\}\subsetneq\mathcal T(\{00,11\})$, which
   includes $E$. No $q\notin C$ becomes reachable. Thus S fails, and U fails
   (single minimal M-set, $\rho=1$). So **M $\not\Rightarrow$ S**.
7. **Elementary equivariance lemma.** If $L$ is deterministic and
   $G_L$-equivariant and $x_0$ is $G_L$-fixed, every legal trajectory is
   $G_L$-fixed. Differentiated onset from a symmetric state therefore requires
   nondeterminism, a symmetry-breaking initial condition, or an external
   intervention. This is an elementary fact (related to Curie's principle and
   finite-system symmetry-breaking debates; Earman 2004; Wallace 2018), not a
   new theorem.

$M_0^+$ is a dead-end *oscillator*: it preserves one relational bit by
conditional enablement, but enables nothing new. It is a calibration of
definitions and a boundary case, not evidence of generative organization.
Its repair is triggered by the **syndrome** (equal states), not by the
organization's own pattern; hence it is self-restoring but not strongly
"self-necessitating". A stronger, open condition would require a repair
event's enabling conditions to include an $O$-distinction whose loss defines
the disturbance (circular enabling without importing constraint closure).

### 4. Exact counterexamples

**C1+ — active, restoring, undifferentiated consensus sector.** Same frame,
$L=\{E',F\}$ where $E'$ maps unequal states to $\{00,11\}$ (copy a site) and
is disabled when equal. Invariant sets: $\emptyset$, $C_0=\{00,11\}$, $Q^V$;
$C_0$ is active ($F$ toggles 00/11) and 1-restoring for full resets
(guaranteed: $E'$ maps every unequal state into $C_0$). But every
configuration of $C_0$ is fixed pointwise by $S_2$: both sites always agree;
there is no component-role differentiation. Thus D2+D4+activity do not imply
D3. Undifferentiated consensus is an active self-restoring sector, showing
that the differentiation clause is independent and that "organization" cannot
be equated with restoration plus activity. This supplies the protocol's
endlessly-active non-generative negative, while $M_0$ supplies the
do-nothing crystal negative.

**C2 — supplied index asymmetry.** $L_{\mathrm{idx}}=\{E_{\mathrm{idx}},F\}$,
where $E_{\mathrm{idx}}$ sends equal states deterministically to 10 and is
disabled when unequal; same $x_0=00$, $O$, $D$ = single-site resets.
Invariant sets: $\emptyset$, $C=\{01,10\}$, $Q^V$; $C$ is active and
1-restoring (every single-site flip of either orientation reaches an equal
state, and $E_{\mathrm{idx}}$ returns 10 — verified). $C$ is $S_2$-invariant
and nonpointwise, so a test that ignores law equivariance would declare D3;
however $L_{\mathrm{idx}}$ is **not $S_2$-equivariant** (swapping the two
sites gives a different law), so the true law-symmetry group $G_L$ is
trivial and D3 as defined fails. The example shows why D3 must be computed
from law symmetries: a privileged index selects the repaired orientation.
Initial-condition and law symmetry are distinct; the symmetry audit of the
shared protocol must flag such a world as supplied asymmetry, not homogeneous
spontaneous organization.

**C4 — typical but not weakly-fair (abstract 4-state witness; site
realization open).** States $s_0,s_1,t,c$; events $a:s_0\to s_1$,
$b:s_0\to t$, $b':t\to s_0$, $e:s_1\to c$, $d:s_1\to s_0$, $\ell:c\to c$;
target $\{c\}$; uniform $\mu$ over enabled events. Solving
$p_{s_0}=p_{s_1}=(1+p_{s_0})/2$ gives $p=1$, so T holds (almost sure).
The cycle $s_0\xrightarrow{a}s_1\xrightarrow{d}s_0$ never hits $c$; $b$ and
$e$ are enabled infinitely often but never continuously, so the cycle is
weakly fair: $\neg F_{\text{weak}}$. Every strongly fair schedule must take
$e$ eventually (or cannot keep avoiding $s_1$), so $F_{\text{strong}}$ holds.
Hence $\mathrm{T}\not\Rightarrow \mathrm{F}_{\text{weak}}$, and level F must
state its fairness notion. Trace-fair classification is left to the shared
T2 definitions. (Match to team2's T$\not\Rightarrow$F and weak/strong
strictness; no new fairness theorem claimed.)

### 5. Relation to the seven levels

| Level | SROS predicate | $M_0^+$ | Other exact witnesses / reported data |
|---|---|---|---|
| P planner-achievable | external sequence $\to C$ | yes (flip one site) | team2 model A: P,M $\neg$R; in the 2-site law $L=\{F\}$ from 00, a single-site planner flip attains differentiated 10 while no legal history leaves {00,11} (pattern attainment only, not M) |
| R legally reachable | $x_0\to_L^* C$ | yes (one $E$) | team2 model A fails R; reported path6: 10/80 enabled five-event words reach the alternating goal |
| T typical endogenous | $\mu(\mathrm{hit}\; C)>0$ / a.s. | yes (both natural $\mu$) | C4: T with weak-fair failure; reported path6 rarity must use causal-equivalence classes |
| F fair-schedule robust | all fair runs enter/stay | yes under weak/strong; no under unfair | C4: T $\neg F_{\text{weak}}$, $F_{\text{strong}}$; team2 models B,D; fairness notion must be declared |
| M self-maintaining | D4 (+ activity for organization) | yes, $r=1$; fair/μ repair | C1+: active undifferentiated M; C2: index-directed M (D3 fails under true $G_L$); path6 reported 160/160 six-event words terminal (125 goal-failing; 5 all-scaffold), so reachable goal endpoints would be dormant crystals, not level-5 active organizations (pending replay) |
| S self-enabling | new $q$/transformation reachable only via $C$ | **no** ($\mathcal T$ shrinks) | M $\not\Rightarrow$ S; team2 model F is an S-witness (M,S; $\neg$T,U); site-level S construction remains open |
| U unbounded cumulative | nested M/S sets, structural $\rho$ | **no** | team2 model E; U's fixed-$X$ ceiling is definition-dependent; growing-family version required; site counts are not a proxy |

**Non-implications witnessed or inherited.** P$\not\Rightarrow$R (team2 A;
2-site pattern line above); T$\not\Rightarrow$F$_{\text{weak}}$ (C4);
M$\not\Rightarrow$S ($M_0^+$); D2+D4+activity $\not\Rightarrow$D3 (C1+);
symmetric law + symmetric IC $\not\Rightarrow$ realization symmetry ($M_0^+$);
M$\wedge$S$\not\Rightarrow$U and S$\not\Rightarrow$M/T per team2 notes. Whether
reported path6 reaches R without M cannot be decided without replay with a
declared $D$: its 160 terminal words are consistent with dormant goal
endpoints, not with active level-5 organization. Level U remains the
weakest-defined level and should be compared only via certified embeddings,
never site/event counts.

### 6. Shared operational comparisons (per `protocol.md`)

**Common instrumentation invariant across foundations.** Convert any world to
$(V,Q,\mathcal I,L,D,O,x_0)$ and its event-labelled transition graph, then
report:

1. **Sector inventory:** all L-invariant O-sectors, minimal/maximal, grouped
   by $G_L$-orbits; label trivial/crystal/differentiated.
2. **Local exit/syndrome geometry:** $\delta(C)=\min$ legal events to exit
   ($\infty$ if invariant); syndrome set $D(C)\setminus C$; repair radius
   under may/robust/$\mu$ quantifiers; whether repair preserves or randomizes
   $G_L$-related orientations.
3. **Generation:** planner intervention cost; legal reachability and
   shortest words; fraction of causal-equivalence classes reaching $C$ under
   uniform enabled-event/transition/site measures; F under weak/strong/trace
   fairness and under unfair schedules.
4. **Enablement gain:** explicit witness histories in
   $\mathcal T(C)\setminus\mathcal T(U)$ and O-response profiles gained, not
   counts.
5. **Cumulative depth:** certified refinement embeddings with structural
   repair-depth $\rho$ (team2 form), separate fixed-$X$ and growing-family
   claims.

**Controls.** Use the protocol's three-role separation, preregistration,
leakage checklist and negative examples. Minimum suite: (i) exhaustive small
homogeneous binary rule classes, $|V|=3$–6 with fixed $\mathcal I$ and matched
rule-table budgets, including random tables, rule shuffles, site/bit
relabelings, and symmetry audit (law, IC, realization, distribution); (ii)
observer ablation between joint-pair and bounded-local readouts (an
organization must survive both, or frame dependence is reported); (iii)
disturbance-class ablation (single-site vs support reset vs random reset);
(iv) fairness ablation (weak/strong/trace/unfair); (v) do-nothing crystal,
noisy non-generative oscillator, extinction, supplied-index C2 and
planner-only negatives; (vi) calibration replay only with existing code/data
(path6, cycle6, star6, grid2x3; reported Stage1 numbers are not re-derived
here); (vii) low-diameter non-geometric vs geometric worlds under matched
budgets, without equating diameter with dimension.

**Cross-foundation table on the same worlds.** Compute, for each world: SROS
sector inventory; Montévil–Mossio dependence graph and closure (Defs. 1–4);
Dittrich–Speroni chemical organisations (Defs. 10, 13);
viability kernel (Frankowska–Quincampoix Def. 2.1); Dijkstra legitimate set
(conditions (1)–(4)); Kolchinsky–Wolpert viability/semantic information.
Predicted (not yet tested) discriminations: C1+ has an active restoring
sector but no component differentiation; in closure-of-constraints terms it
has no mutually generative constraints; chemical-organisation status depends
on species encoding; a viability kernel would depend on the supplied $K$;
and the consensus sector is an undifferentiated fixed point. Optional causal
relevance filter: certify that an $O$-distinction is a modified-Halpern–Pearl
actual cause of a readout outcome difference (Def. 2.1, Prop. 2.2,
Thm. 2.3), rejecting epiphenomenal coarse-grainings.

**Path6 reported baseline (not re-run).** Program brief and AO Stage 1
discovery note (`discoveries/stage-1.md`) report: of 80 enabled
disruption-free five-event words, 10 reach the alternating goal; of 160
six-event words, all 160 are terminal with no enabled non-disruption action,
125 goal-failing, 5 ending entirely in scaffolds (the discovery note further
records 35 goal-reaching endpoints, 7 goal endpoints, 32 endpoints x 5
words). In SROS terms the terminal reaching endpoints are candidate crystals,
not active level-5 organizations; exact classification requires replay and
the sector extractor. No new empirical claim is made from these numbers.

### 7. Primary literature read and novelty status

- **Montévil & Mossio (2015)**, *Biological organisation as closure of
  constraints*, J. Theor. Biol. 372:179–191,
  doi:10.1016/j.jtbi.2015.02.029. Read preprint Definition 1 (constraint as
  local time symmetry w.r.t. a process, §3), Def. 2 (dependence, §4), Def. 3
  (direct dependence, §4), Def. 4 (overall/strict closure, §5; preprint
  pp. 12–13). Defines H1's closure lineage; no state-sector, readout,
  symmetry-differentiation or repair-radius notion.
- **Dittrich & Speroni di Fenizio (2007)**, *Chemical Organisation Theory*,
  Bull. Math. Biol. 69(4):1199–1231, doi:10.1007/s11538-006-9130-8. Read
  preprint Def. 3 (closed set), Def. 6 (semi-self-maintaining), Def. 10
  (self-maintaining via flux vector $Sv\ge0$), Def. 13 (organisation = closed
  + self-maintaining), Lemma 12, pp. 6–11. Closest formal prior art
  (closed+self-maintaining sets); species/flux based, with no intervention
  readout, component-symmetry differentiation, repair radius or level map.
- **Frankowska & Quincampoix (1990)**, *Viability Kernels of Differential
  Inclusions with Constraints: Algorithms and Applications*, IIASA WP-90-64.
  Read Def. 2.1 (§2.2; PDF p. 7 of 25): viability domain; viability kernel =
  largest closed viability domain in supplied $K$, characterized by existence
  of a viable trajectory. Mathematical ancestor of D2/D4; SROS removes
  supplied $K$, adds disturbances + endogenous syndrome repair, minimality,
  differentiation, generation and level structure.
- **Dijkstra (1974)**, *Self-stabilizing systems in spite of distributed
  control*, Commun. ACM 17(11):643–644 (EWD426). Read the four conditions on
  legitimate states, the definition of self-stabilizing ("regardless of the
  initial state and regardless of the privilege selected ... finite number of
  moves"), and the remark that in the cyclic construction "the discovery that
  not all machines could be identical was the crucial one" (bottom/top
  machines). Shows the supplied-predicate/supplied-asymmetry contrast with
  SROS.
- **Wallace (2018)**, *Spontaneous symmetry breaking in finite quantum
  systems: a decoherent-histories approach*, arXiv:1808.09547. Abstract read:
  finite SSB as approximate decoupling into dynamically isolated sectors
  related by a symmetry transformation. Adjacent sector picture; not an
  operational organization/repair theory and no H1-style claims adopted.
- **Kolchinsky & Wolpert (2018)**, *Semantic information, autonomous agency
  and non-equilibrium statistical physics*, Interface Focus 8(6):20180041,
  doi:10.1098/rsfs.2018.0041. PMC full text read: viability function as
  negative Shannon entropy (§4); counterfactual intervened distributions and
  viability value of information (§5); semantic information as syntactic
  information causally contributing to continued existence (§1.2). Shared
  counterfactual spirit; SROS avoids an entropy-based viability scalar and
  uses code-distance/repair-radius.
- **Halpern (2015)**, *A Modification of the Halpern-Pearl Definition of
  Causality*, Proc. IJCAI 2015, pp. 3022–3033. Read preprint Def. 2.1
  (AC1–AC3; AC2(a), AC2(b), AC2(b$^u$), AC2(a$^m$)), Prop. 2.2, Thm. 2.3.
  Used only as an optional actual-cause filter for operational readouts.
- **Earman (2004)**, *Curie's Principle and spontaneous symmetry breaking*,
  Int. Stud. Phil. Sci. 18(2–3):173–198: abstract-level lead only
  (bibliographic/context; not fully primary-read).
- **Local calibration record.** AO Stage 1 discovery note, run
  `d-20261231T092855-86b69918` (`discoveries/stage-1.md`), reported counts
  for path6 and other calibration worlds; no independent replay performed
  in this lane.

**Novelty status.** No exhaustive novelty claim is made. The checked
literature contains: closure-of-constraints and chemical-organisation
(closed/self-maintaining) theories, viability kernels, self-stabilization,
and finite-system symmetry-related sectors. The candidate contribution here
is the *package*: (a) operational sector definition combining G-differentiation
with disturbance-blind bounded syndrome restoration; (b) the exact 2-site
conditionally-enabled oscillator $M_0^+$ and counterexamples C1+/C2/C4
separating differentiation, symmetry, fairness and enablement; (c) the
explicit comparator table and protocol metrics for cross-foundation testing.
Whether (a)–(c) are genuinely new beyond Dittrich/Aubin/Dijkstra/Wallace must
be settled by H1 and the literature reviewer; the honest baseline is that the
ingredients are known and the assembly is unverified.

**Residual risks.** Exhaustive verification covers only the 4-state and
abstract 4-state calibration models; no Lean formalization, no site-level S
witness, no U family, no bounded-local readout for $N>2$, no discovery-world
or path6 replay, supplied potential support in every model, and possible
collision with H1's chemical-organisation/self-stabilization lineage.
