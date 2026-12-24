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
