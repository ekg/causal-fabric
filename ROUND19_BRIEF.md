# Round 19 — A Theory of Necessary Organization: shared model brief

This brief fixes shared conventions for all Round-19 lanes. It is a
coordination document, not a promoted theorem. Lanes may refine definitions in
their own declared models but must state precisely how they relate to this
base model.

## 1. Finite deterministic spacetime networks

- A **behavior** is a finite-set map `F: X -> Y` (or a tuple of output maps
  `F_j: X -> Y_j`), with finite nonempty sets and no probability, topology,
  quantum or physics structure assumed.
- A **finite spacetime network** is a finite directed acyclic graph
  `G=(V,E)` with declared boundary input legs `I_j: X -> X_j` (or a single
  boundary input `id_X`), internal edges, and declared boundary output
  legs/vertices. Each edge `e` carries a finite alphabet `A_e` and a
  deterministic message map `m_e: X -> A_e`. A message is identified with its
  induced partition `pi_e = ker(m_e)` of `X` (`x ~_e x'` iff
  `m_e(x)=m_e(x')`); the number of classes is `|image(m_e)|`, and the exact
  information/capacity cost of the edge is `log2 |image(m_e)|` bits when a
  scalar bit cost is needed (or the class count when integer capacities are
  used).
- **Boundary sources:** a source edge `e` out of a boundary-input vertex with
  available input partition(s) `I` must satisfy
  `⋂_{j in S(e)} ker(I_j) ⊆ ker(m_e)`; in the single-input model this means
  `m_e` is an arbitrary function of the global input `x` (equivalently a
  partition of `X`).
- **Internal vertex (unrestricted deterministic local operations):** at a
  vertex `v` with incoming edges `In(v)` and outgoing edges `Out(v)`, each
  outgoing message must be computable from the joint incoming messages:
  there exists a deterministic local function
  `g_{v,e}: ∏_{i in In(v)} A_i -> A_e` with
  `m_e(x)=g_{v,e}((m_i(x))_i)` for all `x in X`.
  Equivalently
  `⋂_{i in In(v)} ker(m_i) ⊆ ker(m_e)` for every `e in Out(v)`.
  Fanout is free copying of an outgoing message; a vertex may compute
  distinct outgoing messages from its joint incoming tuple. If no incoming
  edges exist, the vertex is a boundary source.
- **Output boundary:** at output boundary `j` with incoming edges `In(j)`,
  the behavior must be decodable:
  `F_j = d_j((m_i)_{i in In(j)})` for some deterministic `d_j`, equivalently
  `⋂_{i in In(j)} ker(m_i) ⊆ ker(F_j)`.
- **Capacities:** each edge may carry `|A_e| <= cap_e` (normalize `A_e` to
  the image of `m_e`, so `|image(m_e)| <= cap_e`). Source/output boundary
  functions and output decoding are not separately charged unless declared as
  boundary resources.
- **Fixed topology and resource signatures:** for fixed `G`, declared
  boundary inputs/outputs and capacities, a **realization** is an assignment
  of finite alphabets and maps `m_e` satisfying the source, vertex, output and
  capacity constraints. The resource signature records the declared
  coordinates: `depth(G)`/time along longest path, internal edge count/space,
  maximum edge class count/memory, sum edge bits/communication, number of
  interaction vertices/edges, interaction range or locality of incoming sets
  when a geometry is declared, and local computation constraints if imposed.
- For unrestricted deterministic local operations, the local kernel
  compatibility condition is exact (necessary and sufficient for each local
  map `g_{v,e}` to exist). Global realizability is the existence of a
  *single* edge-message assignment satisfying all local constraints
  simultaneously. Source/fanout/output/capacity/topology conditions are part
  of the exact global problem; they are not to be dropped silently.

## 2. Local relaxations and organization gap

For a declared finite behavior `(X,F)` and network universe `U`:

- A **local relaxation** is a precisely specified weakening of the global
  edge-consistency problem (for example, decoupling the tail and head
  incidence constraints of shared edges, replacing exact partition
  containment by scalar class-count/cut/entropy inequalities, or optimizing
  each vertex/interface separately). The relaxation must be a relaxation:
  every global realization induces a feasible relaxed object.
- For a declared scalar cost `C`:
  `C_realizable(F|U)` is the minimum over global realizations in `U`;
  `C_local_bounds(F|U)` is the minimum (or infimum) over the declared local
  relaxation or the maximum of specified dual/local lower bounds;
  the **organization gap** is `Δ_U(F)=C_realizable(F|U)-C_local_bounds(F|U)`
  (nonnegative for a valid lower-bound relaxation). Every definition must
  name the cost, topology, capacities, alphabets and relaxation.

## 3. Exactness and status discipline

- All central arithmetic is exact (`int`, `Fraction`, `GF(2)/GF(p)`,
  `Q(i)`/cyclotomic where used, symbolic proofs). Float/numpy/scipy work is
  exploratory only, never lane evidence.
- Bounded enumeration/solver caps certify finite statements only; no finite
  check is promoted to an asymptotic or all-`n` theorem. All-`n`/scalable
  families require analytic proofs.
- Claims declare fields, models, hypotheses, quantifiers, caps and exact
  certificates. Historical Rounds 1–18 results remain intact; this programme
  must recover them as exact special cases, not replace or overclaim them.
- Primary sources have exact URLs/versions/DOIs/theorem numbers/quote hashes
  and startup provenance; independent adversarial proof/source/novelty audits
  are mandatory before promotion.
- Open problems are explicit. No quantum/SR/physics, biological/agency,
  P-vs-NP/omega or completed-theory claim is made.

## 4. Lane ownership and integration

- Each worker owns only `experiments/round19_<lane>/**` and
  `tests/test_round19_<lane>.py`, works in its isolated worktree, reads
  sibling artifacts only as committed text/JSON/TSV, and never edits root
  docs/tools/claims or other lanes.
- Coordinator registers each lane in `tools/build_claims.py`,
  `tools/reproduce.sh` and `tools/verify_manifests.py`, refreshes manifests,
  integrates audits/remediations, and finalizes
  `manuscript_necessary_organization.md` and root documentation.

## Revision 2 — normative model clarifications after prior-art audit (`R19AUD`)

The independent prior-art audit (`round19_prior_art`) identified specification
ambiguities and classical prior art. The following clauses are normative for
all lanes and the final manuscript:

1. **Name and time semantics.** The base object is a **finite deterministic
   acyclic message network**; "spacetime network" is used only when a layered
   time/state semantics or time-unrolling is explicitly declared (feedback and
   sequential systems require time-unrolling into such a DAG). Acyclicity is a
   declared scope restriction, not a claim about all computation.
2. **Empty meet convention.** Any intersection over an empty family of
   equivalence relations is the universal relation `X x X` (`top`). Thus a
   source/vertex with no incoming/available inputs can emit only a constant
   message.
3. **Capacities and costs.** Integer class capacities `cap_e` with
   `|image(m_e)| <= cap_e` are the primary resource declaration. If a bit cost
   is reported, use the exact integer ceiling `ceil(log2 |image(m_e)|)` for
   fixed-length wires (or explicitly declare a symbolic `log2` entropy
   convention); never treat fractional `log2` class counts as exact integer
   evidence. Cap/cost accounting is per normalized edge message; free fanout
   shares one message/cap among consumers, and any optional `copy_of` copy is
   declared zero-charge (or separately charged in a declared variant). Boundary
   inputs/outputs and decoders are uncharged unless a variant charges them.
   Topology is fixed in the realizability problem unless an optimization over
   topologies is explicitly declared. Local gates are unrestricted deterministic
   functions of the joint incoming tuple unless a restricted gate class
   (linear/reversible/local-cap/etc.) is declared.
4. **Local relaxation validity.** A local relaxation must be defined by an
   explicit **cost-preserving restriction/map** from every global realization to
   a feasible relaxed object of the same declared cost (or prove directly that
   the relaxed optimum is a lower bound). Then
   `Δ = C_realizable - C_local >= 0`; decoupled tail/head accounting must state
   precisely how each shared edge's class count/capacity is charged to avoid
   sign-flipping gaps. Scalar/cut/entropy inequalities are lower bounds, never
   exact replacements for kernel containment.
5. **Prior-art classical anchors (not novelty claims).** The local
   quotient-factorization lemma and joint-kernel meet are classical
   functional-dependency/partition-lattice facts (Armstrong 1974; Birkhoff
   partition lattice; Witsenhausen 1976; Appuswamy et al. 2011 Definition I.4 /
   Remark I.6; Koulgi et al. 2003). Fixed-DAG capacity realization is the
   finite deterministic zero-error specialization of network coding for
   computing (Ahlswede et al. 2000; Li–Yeung–Cai 2003; Appuswamy et al. 2011),
   and min-cut/linear relaxations are known to be loose or insufficient in
   general (Appuswamy et al. Theorem IV.7; Yang 2017; Zhang–Yeung 1998; DFE
   2005). Automata/behavioral/coalgebraic systems (Moore 1956; Willems 2007;
   Rutten 2000), categorical compositional frameworks (Fong 2015; Spivak 2022),
   cybernetics (Ashby 1958; Conant–Ashby 1970), tensor restriction (CVZ 2023;
   Håstad 1990), CSP (Zhuk 2017; Bulatov 2017), graph entropy (Körner 1973;
   Gács–Körner 1973; Lovász 1979), database dependencies/data exchange
   (Armstrong 1974; Denning 1976; Fagin–Kolaitis–Popa 2005) and finite-state
   realization are respectively classical/analogous/specialized contexts; no
   completed unification or priority is claimed.
6. **Three scope tiers.** (Tier 1) classical/single-source or unrestricted
   capacity-free facts; (Tier 2) exact bounded finite enumerations with declared
   caps (e.g. `|X| <= 4/5`, declared DAG/network lists); (Tier 3) analytic
   all-`n`/asymptotic theorems with symbolic proofs. Finite scans never promote
   to Tier 3. First-theorem map: T1 classical quotient-factorization/footprint
   (cited/rediscovered); T2 equivalence to monotone `Pi(X)`-CSP with declared
   capacities; T3 validity conditions for scalar/cut/entropy relaxations; T4
   scalable organization-gap transfer under explicit hypotheses; T5 exact
   bounded certificates; T6 complexity/hardness questions (open/conjecture);
   T7 minimal witness classification (bounded where unresolved).
7. **No overclaim.** The programme's contribution is at most the declared exact
   finite-network specialization, bounded exact atlas/witness results and
   proved characterization/impossibility/transfer theorems—not a new algebra or
   completed theory. All historical Rounds 1–18 results and open problems are
   preserved.
