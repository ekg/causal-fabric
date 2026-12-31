# Lane C literature engagement (primary-source record)

Scope: prior art on self-maintaining organization, autopoiesis, organizational
closure, autocatalytic/chemical organizations, closure of constraints, and
distributed self-stabilization. Snippets were leads; entries below record what
was actually retrieved/read and its exact citation. Full text was read unless
explicitly labelled otherwise.

## 1. Varela, Maturana & Uribe (1974) — autopoietic organization and boundary

Francisco G. Varela, Humberto R. Maturana, and R. Uribe, "Autopoiesis: The
Organization of Living Systems, Its Characterization and a Model," *BioSystems*
5(4), 187–196 (1974). DOI: 10.1016/0303-2647(74)90031-8.
Full PDF read: https://users.sussex.ac.uk/~inmanh/adsys10/Readings/Varela_etal_-_1974_-_Autopoiesis_the_organization_of_the_living_characterization_n_model_-_Biosystems.pdf

- PDF p.2: "The autopoietic organization is defined as a unity by a network of
  productions of components which (i) participate recursively in the same
  network of productions of components which produced these components, and
  (ii) realize the network of productions as a unity in the space in which the
  components exist."
- PDF p.6: "The necessary feature is the presence of a boundary which is
  produced by a dynamics such that the boundary creates the conditions
  required for this dynamics."
- PDF p.8 (Appendix): links disintegrate with a uniform per-step probability;
  "The sharply limited rate of 'repair' ... makes the disintegration a very
  powerful controller of the maximum size for a viable boundary structure."

Relation: direct conceptual ancestor of a boundary/pathway that must be
produced and maintained through the dynamics it enables; also explicit decay
plus limited repair as the viability boundary. Our finite XOR-boundary / renew
/ conduct mechanism is a minimal local-event operationalization of this, not a
new principle.

## 2. McMullin & Varela (1997) — computational autopoiesis and repair failure

Barry McMullin and Francisco J. Varela, "Rediscovering Computational
Autopoiesis," SFI Working Paper 97-02-012 / DCU Technical Report bmcm9703
(February 1997; submitted ECAL-97).
Full PDF read: https://sfi-edu.s3.amazonaws.com/sfi-edu/production/uploads/sfi-com/dev/uploads/filer/96/ed/96edeaea-bdb5-44c4-a36c-40d8e6b29c9d/97-02-012.pdf

- Abstract p.1: the model exhibits "spontaneous emergence and persistence of
  autopoietic organisation"; an undocumented chain-based bond inhibition
  interaction was found to be "critical to the realisation of the autopoietic
  phenomena."
- PDF pp.5–6: in experiment 1 (5 runs), produced link particles spontaneously
  bond and become immobile, so no mobile link is available at a rupture site;
  all runs "irreversibly degenerated" without a single self-repair episode.
- PDF pp.7–8: with chain-based bond inhibition, repeated rupture-and-repair
  episodes occur (e.g. run 2-1 repairs ruptures between t=0 and t=1741 before
  eventually fragmenting at t=1746).

Relation: prior art that a repair/closure property is non-robust when the
repair-enabling material is itself made unavailable by the dynamics; matches
our failed-closure/edge-unavailability boundary.

## 3. Fontana & Buss (1994) — self-maintaining organization

Walter Fontana and Leo W. Buss, "The Arrival of the Fittest: Toward a Theory
of Biological Organization," *Bulletin of Mathematical Biology* 56(1), 1–64
(1994). DOI: 10.1007/BF02458289. Full PDF read:
https://static1.squarespace.com/static/60230b4f13f2b910c21b0b95/t/60416267c44b206a62286c20/1614897777777/Fontana-Buss-1994-5941.pdf

- Abstract p.1: an organization is self-maintaining and characterized by
  "(i) boundaries established by the invariances, (ii) strong self-repair
  capabilities responsible for a robustness to perturbation, and (iii) a
  center, defined as the smallest kinetically persistent and self-maintaining
  generator set of the algebra."
- PDF p.3: "A self-maintaining chemical system is one which continuously
  regenerates itself by transformations internal to the system."

Relation: established definition of self-maintenance as continuous internal
regeneration plus self-repair; our closure notion is a finite-state analogue
with exact single-damage restoration and explicit failure boundary.

## 4. Dittrich & Speroni di Fenizio (2007) — decay distinguishes semi-self-maintenance from self-maintenance

Peter Dittrich and Pietro Speroni di Fenizio, "Chemical Organisation Theory,"
*Bulletin of Mathematical Biology* 69(4), 1199–1231 (2007).
DOI: 10.1007/s11538-006-9130-8. Preprint full PDF read:
https://users.fmi.uni-jena.de/~dittrich/p/DS2007.pdf

- Definition 10 (pdf p.8): a set C is self-maintaining iff there exists a
  positive flux vector v on reactions internal to C with stoichiometric net
  production (S v)_i >= 0 for all i in C, and zero flux outside C.
- Definition 13 (pdf p.11): "A set of molecules O ⊆ M that is both closed and
  self-maintaining is called an organisation."
- Example 2 / Example 10 (pdf pp.5, 8–9): with decay rules b→∅, c→∅, d→∅ and
  reversible a→b, b→a, {a,b} is semi-self-maintaining but not self-maintaining
  because no positive flux gives S v >= 0; "both molecules decay and cannot be
  sufficiently reproduced, and thus they will finally vanish."

Relation: directly establishes that decay-aware closure/self-maintenance is a
strictly stronger requirement than mere closure or mutual production. Our
exact no-decay static-persistence negative and no_renew ablation realize this
distinction in finite local-event form.

## 5. Hordijk, Hein & Steel (2010) — RAF closure and its limits

Wim Hordijk, Jotun Hein, and Mike Steel, "Autocatalytic Sets and the Origin of
Life," *Entropy* 12(7), 1733–1742 (2010). DOI: 10.3390/e12071733. Full PDF
read: https://www.mdpi.com/1099-4300/12/7/1733pdf

- Section 2 (pdf pp.3–4): RAF definition: a reaction set R is Reflexively
  autocatalytic (RA) if every reaction in R is catalyzed by at least one
  molecule involved in any reaction in R; F-generated (F) if every reactant
  in R can be constructed from food set F by successive applications of R;
  RAF if both. It "formally captures the notion of 'catalytic closure', i.e.,
  a self-sustaining set supported by a steady supply of ... molecules."
- Section 3 (pdf p.6): "the existence of an RAF, while necessary for the
  emergence of self-sustaining life, is far from sufficient"; the approach
  ignores concentration/stoichiometry, degrading side reactions, containment
  and heredity.

Relation: formal closure/self-sustenance prior art; motivates demanding an
explicit decay/unavailability process and exact repair boundary rather than
static set closure alone.

## 6. Ruiz-Mirazo & Moreno (2004) — basic autonomy, endogenous boundary constraints

Kepa Ruiz-Mirazo and Alvaro Moreno, "Basic Autonomy as a Fundamental Step in
the Synthesis of Life," *Artificial Life* 10(3), 235–259 (2004).
DOI: 10.1162/1064546041255584. Full PDF read:
https://users.sussex.ac.uk/~inmanh/adsys10/Readings/Ruiz-Mirazo_and_Moreno_-_Basic_Autonomy_as_a_Fundamental_Step_-_AL_2004.pdf

- PDF p.2: boundary and production network are "at the same time condition for
  and result of each other."
- PDF p.6: basic autonomy is "the capacity of a system to manage the flow of
  matter and energy through it so that it can, at the same time, regulate,
  modify, and control (i) internal self-constructive processes and (ii)
  processes of exchange with the environment"; the system must "generate and
  regenerate all the constraints—including part of its boundary conditions—
  that define it as such."
- PDF p.5: a candle flame is self-maintaining but not recursively
  self-maintaining; recursive self-maintenance requires its own mechanisms to
  sustain/channel the conditions.

Relation: motivates separating supplied boundary/connectivity/environment
from endogenously generated and regenerated constraints. Our supplied
potential P vs generated active connectivity E(s) is a finite formalization
of this separation; the no-decay static world is the candle-like negative.

## 7. Montévil & Mossio (2015) — closure of constraints

Maël Montévil and Matteo Mossio, "Biological organisation as closure of
constraints," *Journal of Theoretical Biology* 372, 179–191 (2015).
DOI: 10.1016/j.jtbi.2015.02.029; PMID 25752259.
Engagement: abstract retrieved from NCBI E-utilities
(https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=25752259&retmode=text&rettype=abstract);
the publisher/author PDF endpoints returned 404/403/503, so this is
abstract-level only (qualified).
- Abstract: "constraints realise closure, i.e. mutual dependence such that
  they both depend on and contribute to maintaining each other"; constraints
  act upon processes while exhibiting conservation at relevant timescales;
  closure provides an operational tool for marking boundaries between
  interacting systems.

Relation: conceptual target "structures maintained by operations they enable"
across a loop of constraints. Our renew (enabled by active endpoints)
maintains pathways; pathways enable conduct reactivating nodes: a minimal
finite loop of mutual dependence, with no instantaneous cycle (each event
reads/writes one site).

## 8. Dijkstra (1974) — self-stabilization contrast and asymmetry

Edsger W. Dijkstra, "Self-stabilizing Systems in Spite of Distributed
Control," *Communications of the ACM* 17(11), 643–644 (November 1974).
DOI: 10.1145/361179.361202. Full transcription read:
https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD426.html

- Definition in EWD426: legitimate states satisfy (1) at least one privilege
  present, (2) every possible move stays legitimate, (3) every privilege
  present in some legitimate state, (4) any legitimate state reachable from
  any other. Self-stabilizing iff from any initial state under any privilege
  selection it eventually reaches a legitimate state and never lacks a
  privilege.
- EWD426 notes: "For the cyclic arrangement discussed below the discovery
  that not all machines could be identical was the crucial one."

Relation: neighbouring formal field (distributed self-stabilization) with a
strictly stronger convergence-under-any-schedule demand and with site
asymmetry (bottom/top machines) in the classical ring constructions. Our
model removes privileged indices/roles (fully S4-symmetric K4 world) but
claims only exact repair closure from reachable closed collectives under
constructive events, not self-stabilization from arbitrary states or fair
schedules. This contrast is recorded rather than conflated.

## Established vs rediscovery vs new (scoped)

- Established: autopoietic/organizational closure, boundary produced by the
  dynamics it enables (Varela et al. 1974; Ruiz-Mirazo & Moreno 2004);
  self-maintenance with decay-aware closure (Dittrich & Speroni di Fenizio
  2007; Fontana & Buss 1994); RAF closure necessary-not-sufficient (Hordijk
  et al. 2010); mutual-dependence closure of constraints (Montévil & Mossio
  2015); repair failure under unavailable repair material (McMullin & Varela
  1997); distributed self-stabilization requiring asymmetric machines and
  convergence under any daemon (Dijkstra 1974).
- Rediscovery/operationalization: XOR boundary growth + two-direction conduct
  + endpoint-enabled renew + local decay is a finite local-event realization
  of the autopoietic/constraint-closure schema; the exact one-step
  restoration at full lifetime and burst/extinction boundary are our
  particular finite construction, not claimed as a new general principle.
- New/scoped contribution: exact rootless S4-symmetric finite model with
  explicit supplied-potential vs generated-connectivity separation; exact
  matched controls; exact constructive-repair separation K4 (3 events) vs C4
  (5) vs P4/2K2 (unrecoverable) for the same damaged state and rules; exact
  demonstration that the saved adaptive model's node-0/index orientation and
  absent local decay are what the symmetric construction removes.
