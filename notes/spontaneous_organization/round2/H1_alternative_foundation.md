# H1 — Operational Context Sheaf (OCS): local-to-global maintenance as section extension

*Round 2 Program H, independent speculative foundation. Working note, 1 January 2027.*
*Mandatory orientation read in full before this note: `AGENTS.md`, `DIRECTION.md`,
`AUTONOMOUS_ORGANIZATION_AGENDA.md`, `manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/orientation.md`,
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`.*
*Governing vision: `DIRECTION.md`. Additive note only; no prior note edited.
Exact toy artifacts are under
`experiments/spontaneous_organization/round2/h_foundations/` with H1-specific
names (`ocs_core.py`, `run_toy.py`, `verify_toy.py`,
`data/ocs_exact_results.json`, `tests/test_ocs.py`, `H1_OCS_README.md`); the
parallel H2/CSM files in the same directory are separate and are left as
authored by the H2 program. No physical, quantum, gravitational, agency, selection or
empirical claim is made. No priority or novelty claim is made; see §7.*

## 0. Orientation record

1. **Conceptual question (`DIRECTION.md`).** Under what conditions can an
   organization maintain and develop the causal fabric necessary for its own
   continued existence? Round 2 asks for the relation between spontaneous
   formation, persistence, extinction, accumulated organization and endogenous
   causal geometry, with temporal quantities derived from causal events rather
   than a primitive global clock. This note isolates one structural half: when
   the local maintenance conditions of an organization can be jointly realized
   at all, and when a disturbance leaves a locally consistent remnant that no
   global maintenance mode can extend. I call the resulting formulation the
   Operational Context Sheaf (OCS).
2. **Alternatives, competing formulations, assumptions.** Alternative
   foundations include Round-1 DEW recurrent supports, SROS event-invariant
   sectors, chemical organization theory, closure of constraints,
   process-enablement graphs, category/monoid closure, and sheaf models of
   repair closure. OCS's primitives are a finite set of operational probes, a
   declared compatibility cover of jointly applicable probe contexts, a
   Set-valued behavior presheaf, and a declared disturbance/repair structure.
   Explicit assumptions are listed in Definitions 1–6 and §6: the compatibility
   cover is **supplied**, not generated; the toy is possibilistic/support-level;
   a latent full-context behavior space `F(X)` is formally declared; only
   existential "there exists a repair word" is computed; the disturbance class
   and edit alphabet are declared. No clock, lattice, metric, dimension, graph
   topology or geometry is assumed as primitive.
3. **Advance, boundary result, failure.** An advance would be a precise
   separation of *local maintainability* from *global maintainability* with a
   structural obstruction invariant, plus a boundary map identifying when the
   obstruction can and cannot exist. OCS yields: the limit/obstruction
   characterization (P1), tree triviality (P2), cyclic holonomy and `H^1`
   (P3), obstruction monotonicity under frame extension (P4), cover-relativity
   and one-probe indistinguishability (P5), and a connected-sector counterexample
   (P6). Boundary results and counterexamples count as progress. Failure would be
   treating any nonempty global section as organization, treating the drawn
   triangle as physical geometry, importing a supplied clock or metric, claiming
   genericity from one toy, or replacing organization by a single robustness
   scalar.
4. **Avoiding count/checklist progress.** No scalar "organization" score is
   defined. Enumeration counts and `H^1` dimensions are structural witnesses,
   not progress measures. The central conceptual outputs are the definitions
   tying persistence to section extension under disturbance and the exact
   separations between compatibility, global realizability, activity, and
   nontrivial extension. Verification and tests are scaffolding only.
5. **Unresolved and possible redirection.** Open: deriving the compatibility
   cover and the behavior presheaf from local-event laws rather than supplying
   them; event-level repair semantics and scheduler quantifiers; probabilistic
   and infinite-cover versions; whether the `H^1` obstruction survives cover
   refinement or is an artifact of the observer's declared contexts; full-text
   comparison with the 2026 sheaf repair-closure literature (inaccessible in
   this session); Lean formalization; any relation to physical lifts. If the
   obstruction proves only cover-relative, the next objective should be a
   theory of how operational contexts/covers are generated or observed, not
   more enumeration of fixed covers.

## 1. Formulation: Operational Context Sheaves

The motivating observation is simple. Many accounts of self-maintenance ask
whether each part of an organization has some local mode that sustains it.
Even when every proper local context is separately maintainable and their
pairwise records agree, there may be no single joint mode that realizes all of
them. A sheaf formulation makes this gap the central object: persistence is the
extension of local maintenance sections across disturbances; extinction is an
obstruction to that extension.

### 1.1 Definitions

**Definition 1 (Operational frame).** An *operational frame* is a tuple
\(\mathfrak F=(X,(O_x)_{x\in X},\mathcal M)\):
- \(X\) is a finite set of **operational probes** (distinguishable
  interventions/measurements; not sites of a supplied lattice);
- each \(O_x\) is a finite nonempty outcome set;
- \(\mathcal M\) is a finite antichain of nonempty subsets of \(X\) with
  \(\bigcup\mathcal M=X\). Its members are **maximal operational contexts**:
  sets of probes that can be jointly applied. All jointly applicable subcontexts
  are \(\mathcal C(\mathcal M)=\{U\subseteq X:\ U\subseteq C\text{ for some }C\in\mathcal M\}\).
- The **base category** is the finite poset \((\mathcal C(\mathcal M),\subseteq)\);
  a behavior presheaf is contravariant on it. The cover is a declared
  operational compatibility structure, not a supplied spacetime or geometry.
  Whether it can itself be generated by local events is an open condition.

**Definition 2 (Behavior presheaf).** A *behavior presheaf* is a functor
\(F:\mathcal C(\mathcal M)^{\mathrm{op}}\to\mathbf{Set}\): for each context
\(U\), \(F(U)\) is a set of *local behavior types* realizable on \(U\); for
\(V\subseteq U\), \(\rho^U_V:F(U)\to F(V)\) is restriction (forgetting or
marginalizing the probes in \(U\setminus V\)), with
\(\rho^V_W\circ\rho^U_V=\rho^U_W\) and \(\rho^U_U=\mathrm{id}\). We do not
assume \(F\) is a sheaf; gluing is what will be at issue.

The principal toy instance is the *support presheaf*:
\(F(U)=\mathcal P^+(O_U)\), the nonempty subsets of
\(O_U=\prod_{x\in U}O_x\), with \(\rho^U_V(S)=\pi_V(S)\) the projection of
supports. A probabilistic version uses the distribution presheaf
\(\mathcal D_R\mathcal E\) of Abramsky–Brandenburger, with marginalization on
overlaps. A linearized version over a field is defined in Definition 4 below. Deriving a
behavior presheaf from a concrete local-event world (e.g. observation classes
of partial event histories on \(U\)) is deliberately left as future work; OCS
parametrizes over the presheaf so as not to smuggle in an ontology.

For the support presheaf we also define \(F(X)=\mathcal P^+(O_X)\) as a
**latent full-context behavior space**, even when no member of \(\mathcal M\)
equals \(X\). This is an explicit modeling assumption analogous to the
joint-distribution/hidden-variable space in sheaf contextuality: \(F(X)\)
need not be directly observable, but it is the space in which a joint
realization would live. Refusing this latent space requires replacing
"global section" by a sheafification/covering condition (not pursued here).

**Definition 3 (Compatible population and global realization).** A *compatible
population* (or *local maintenance section*) on \(\mathfrak F\) is a family
\(b=(b_C)_{C\in\mathcal M}\) with \(b_C\in F(C)\) such that for all
\(C,C'\in\mathcal M\) and all \(U\subseteq C\cap C'\),
\[
\rho^C_U(b_C)=\rho^{C'}_U(b_{C'}).
\]
A *global realization* of \(b\) is an element \(g\in F(X)\) with
\(\rho^X_C(g)=b_C\) for every \(C\in\mathcal M\); write \(G(b)\) for the set
of global realizations. A compatible population with \(G(b)\neq\emptyset\) is a
*realized maintenance pattern*. A compatible population with
\(G(b)=\emptyset\) is *locally compatible but globally obstructed*. A
*maintained mode* is a realized pattern whose global realization set is
reported together with its distinction structure; OCS does not identify
"organization" with cardinality of \(G(b)\).

**Definition 4 (Local-to-global obstruction and linearization).** For a
presheaf \(F\) on a cover \(\mathcal M\), compatible populations are the
compatible families of Definition 3, i.e. the limit data
\(\varprojlim_{\mathcal M}F\) of the cover diagram; global realizations are
the image of the canonical restriction map
\[
\rho^X:\ F(X)\longrightarrow \varprojlim_{\mathcal M}F.
\tag{1}
\]
If \(F\) is a sheaf on the full context poset, (1) is a bijection (gluing). For
a general presheaf it need not be surjective; failure of surjectivity is the
local-to-global obstruction.

In the linearized setting, let \(\mathcal M\) consist of two-probe contexts on
a graph with vertex set \(X\), and replace each local behavior by an affine
constraint over \(\mathbb F_2\). The cellular cochain complex is
\[
C^0=\bigoplus_{v\in X}\mathbb F_2,\qquad
C^1=\bigoplus_{e\in E}\mathbb F_2,
\qquad
(\delta^0 x)_e=x_u+x_v\quad(e=\{u,v\}).
\tag{2}
\]
Then \(H^0=\ker\delta^0\) is the space of global modes and
\(H^1=C^1/\operatorname{im}\delta^0\) is the obstruction space: a local
constraint-labelling \(y\in C^1\) is globally realizable iff
\(y\in\operatorname{im}\delta^0\), i.e. iff its class \([y]\in H^1\) vanishes.
This is an exact, scheduler-free invariant of a linearized behavior presheaf;
it is not a scalar organization score and is not complete for the full
support presheaf (§2, P3).

**Definition 5 (Disturbance, retention, self-maintenance, extinction).** A
*disturbance datum* for \(\mathfrak F\) is a triple
\(d=(S_d,\mathfrak F^d,\iota_d)\) where \(S_d\subseteq X\) is the damaged probe
set, \(\mathfrak F^d\) is a frame/presheaf over \(X\) whose behavior presheaf
\(F^d\) is identified via \(\iota_d\) with \(F\) on every context
\(U\subseteq X\setminus S_d\). Given a compatible population \(b\) of
\(F\), its surviving data is the restriction of \(b\) to contexts of
\(\mathcal M^d\) disjoint from \(S_d\). A globally realizable compatible
population \(b'\) of \(F^d\) *retains* \(b\) if it equals the surviving data on
those contexts.

Fix a declared class \(\mathcal D\) of disturbance data and a declared family
\(\mathcal E_{\mathrm{move}}\) of allowed local repair moves (finite words in
events; word length is event count, not clock time). A compatible population
\(b\) is *self-maintaining under \((\mathcal D,\mathcal E_{\mathrm{move}})\)*
if for every \(d\in\mathcal D\) there is a finite word \(w\) of allowed moves
and a globally realizable population \(b'\) of \(F^d\) retaining \(b\). The
quantifier on \(w\) and on intermediate nondeterministic outcomes is an
explicit parameter:
- **existential may-repair**: \(\exists w\);
- **robust**: every admissible repair schedule/outcome word restores a global
  realization within the bound;
- **typical**: under a declared event kernel, restoration has probability 1
  (or a stated probability).
This note computes only the existential grade and exact damage-endpoint
classes; robust/typical grades are not asserted. A population is *structurally
extinct* if \(G(b)=\emptyset\). It is *terminally extinct under
\((\mathcal D,\mathcal E_{\mathrm{move}},s)\)* if some \(d\in\mathcal D\)
admits no repair word of length \(\le s\) leading to a retaining globally
realizable population. Structural extinction is not the same as irreversible
extinction: a globally obstructed population may be one allowed local edit from
a viable one (§4, C1).

**Definition 6 (Operational sector, activity, nondegenerate extension).**
Fix a compatible population \(b\) and a declared family of allowed internal
local edits of local behaviors (contexts unchanged). The *reconfiguration
graph* has vertices all compatible populations of the frame and an edge when
one allowed edit changes one into the other while remaining compatible.
Connected components are **operational sectors**. A sector is *globally
viable* if it contains a realized population; it is *mixed* if it contains both
realized and globally obstructed populations. A population is *active* if its
sector contains a distinct realized population. This is a sheaf-cover analogue
of the Round-1 SROS sector picture, and it coincides with a set of global
behaviors when the cover has a single maximal context.

A *nontrivial frame extension* \(\mathfrak F\rightsquigarrow\mathfrak F^+\)
adds at least one new probe and at least one new context while restricting to
\(F\) on all old contexts. A realized population \(b\) has a *nondegenerate
generative extension* if it has a realized extension \(b^+\) whose behavior on
some new context is not a Cartesian product of its one-probe marginals and
whose new probe takes at least two outcomes (a coupling/distinction not
already fixed by the old one-probe record). This is a syntactic necessary
condition only; §4 shows it does not by itself screen degenerate noise.

**No single scalar.** The OCS verdict for a frame is a vector: compatibility
of local data; nonemptiness of \(G(b)\); linearized obstruction class
\([y]\in H^1\) where defined; damage-endpoint classes; existential/robust
repair profiles; sector decomposition and mixedness; nontrivial extension
profile. This is deliberate: §4 C2–C3 exhibit a static crystal and an
all-permissive noise population that would each be rewarded by a naive
persistence/robustness scalar.

## 2. Propositions and boundary results

**Proposition 1 (Limit/obstruction characterization).** Compatible
populations are the elements of the limit in (1), and \(b\) has a global
realization iff it lies in the image of \(\rho^X\). In particular, for a
Set-valued sheaf on the full context poset, every compatible population has a
unique global realization; non-existence of a global section is possible only
because the declared behavior presheaf fails the sheaf condition.
*Proof.* Direct from Definitions 2–4: a cone from \(F(X)\) to the cover
diagram is exactly a compatible population together with a global element
restricting to it; uniqueness is injectivity of \(\rho^X\), surjectivity is the
gluing condition. ∎

This proposition is essentially the Abramsky–Brandenburger global-section
criterion transposed to maintenance contexts (§7); it is not new. Its value
here is to make the *failure* of maintenance a map-surjectivity/cohomology
question rather than an extra dynamical postulate.

**Proposition 2 (Tree triviality).** Let \(T=(V,E)\) be a finite tree whose
vertices are probes and whose maximal contexts are its edges. Assign to each
edge \(e=\{u,v\}\) a nonempty relation \(R_e\subseteq O_u\times O_v\). Suppose
the family is compatible: at each vertex \(v\), all incident-edge projections
onto \(O_v\) equal a common nonempty set \(D_v\). Then there exists a nonempty
\(S\subseteq\prod_{v\in V}O_v\) with \(\pi_e(S)=R_e\) for every edge \(e\).
Hence the support presheaf on a tree cover has no global obstruction.
*Proof.* Root \(T\). Claim by induction on \(|V|\): every \(x\in D_v\) extends
to an assignment realizing all edge relations, and every pair in \(R_e\)
extends. For a leaf \(\ell\) with neighbor \(p\): for any \(x\in D_p\), the
projection condition gives \(y\in D_\ell\) with \((x,y)\in R_\ell\); apply
induction on \(T-\ell\) and attach \(y\). For a pair \((x,y)\in R_\ell\), apply
induction on \(T-\ell\) to \(x\) and attach \(y\); for an edge not incident to
\(\ell\), apply induction on \(T-\ell\) and attach any supported leaf value at
the new neighbor. Thus every edge pair extends, so the set \(S\) of all
satisfying assignments projects onto every \(R_e\); it cannot project outside
\(R_e\) by definition. ∎

The general statement that arc consistency suffices on tree-structured binary
CSPs is standard (see §7); the exact toy verifies the two-context path: 225
candidate relation pairs, 99 compatible, **99 globally realizable** (0
obstructions). Trees have \(H^1=0\) for the linearization (exact values below).
The proposition is a *boundary*: in this framework genuine local-to-global
obstruction requires a cycle in the operational compatibility complex.

**Proposition 3 (Cycle holonomy and \(H^1\)).** Restrict to the affine E/N
subfamily: each edge relation is either *equality* \(E=\{00,11\}\)
(\(y_e=0\)) or *inequality* \(N=\{01,10\}\) (\(y_e=1\)) over \(\mathbb F_2\).
On a graph \(\Gamma=(X,E)\):
1. a global realization exists iff the coboundary equation
   \(\delta^0 x=y\) is solvable;
2. for a cycle \(C_n\), \(\operatorname{rank}\delta^0=n-1\),
   \(\dim H^0=1\), \(\dim H^1=1\), and solvability holds iff
   \(\sum_e y_e=0\pmod 2\); when solvable there are exactly 2 global modes;
3. for a path, \(\operatorname{rank}\delta^0=n-1\) (with \(n\) vertices),
   \(H^1=0\), and every \(y\) is solvable with 2 global modes.

*Proof.* Rows of \(\delta^0\) are \(e_u+e_v\). Over \(\mathbb F_2\), the sum of
all cycle rows is 0; for a connected graph the rank is \(|X|-c\) where \(c\) is
the number of connected components, so \(\dim H^1=|E|-|X|+c\) is the cycle
space dimension. On a cycle, \(y\in\operatorname{im}\delta^0\) iff
\(y\perp\ker(\delta^0)^{\mathsf T}\), whose generator is \((1,\ldots,1)\);
this is the even-parity condition. When solvable, the affine solution space is
a coset of \(\ker\delta^0\) of size \(2^{1}=2\). For a tree
\(|E|=|X|-1\), hence \(H^1=0\) and every \(y\) is a coboundary by dimension
count. ∎

Exact table (`data/ocs_exact_results.json`): for cycles \(C_3,C_4,C_5,C_6\),
rank \(\delta^0=2,3,4,5\), \(H^0\) dimension 1, \(H^1\) dimension 1, exactly
half of the \(2^n\) edge labelings consistent, 2 global modes when consistent;
for paths on 2, 3, 4 vertices, \(H^1=0\) and all labelings consistent. The
holonomy condition is the parity of the number of \(N\) edges; in the toy's
\(\{E,N,F\}^3\) subfamily, globalizability is exactly even \(N\)-parity on the
8 E/N populations. **Caution:** this linear invariant is complete only on the
affine E/N subfamily. The full 15-relation support presheaf has 240 obstructed
families, far more than the 4 odd-parity E/N families; `H^1` is not a complete
invariant for general support behaviors and is not proposed as a scalar
organization measure.

**Proposition 4 (Obstruction monotone under frame extension).** Let
\(\mathfrak F^+\) be an extension of \(\mathfrak F\) retaining all old contexts
and behaviors, and let \(b\) be a compatible population on \(\mathfrak F\). If
\(G(b)=\emptyset\), then no compatible extension of \(b\) to
\(\mathfrak F^+\) has a global realization. Equivalently, if a frame extension
asserts a local population that extends \(b\) and has a global realization,
then \(b\) was already globally realizable.
*Proof.* Any global realization \(g^+\in F^+(X^+)\) restricts along
\(X\subseteq X^+\) to \(g\in F(X)\) (the presheaf restriction map is total),
and restricting further to every old context \(C\in\mathcal M\) gives \(b_C\)
by compatibility of the extension. Thus \(G(b)\neq\emptyset\). ∎

Exact toy check: adding a fourth probe \(d\) and context \(cd\) to the
anticorrelated triangle, all 9 compatible choices of relation on \(cd\) yield
0 globally realizable extensions, although every local context remains
nonempty and compatible. Adding probes/contexts alone cannot repair an existing
global obstruction; only changing local behaviors or the declared cover can.
This is a clean boundary for "generativity": generation cannot rescue a
pre-existing failure of gluing.

**Proposition 5 (Cover-relativity and one-probe indistinguishability).**
1. The same pair behaviors \(N\) on \(ab\) and \(N\) on \(bc\) have a global
   realization on the path cover \(\{ab,bc\}\) (\(S=\{010,101\}\)) and none on
   the cycle cover \(\{ab,bc,ca\}\) (with \(ca=N\)).
2. The three compatible triangle populations \(EEE\), \(NNN\), and \(NEE\)
   have identical single-probe marginals \(\{0,1\}\) at \(a,b,c\), yet \(EEE\)
   has 2 global modes while \(NNN\) and \(NEE\) have none.
*Proof.* Part 1 by direct projection: \(\pi_{ab}\{010,101\}=N\),
\(\pi_{bc}\{010,101\}=N\); for the cycle, a global section would project to a
nonempty \(S\subseteq\{0,1\}^3\) whose three pairwise projections are all
\(N\), so any \((a,b,c)\in S\) would satisfy \(a\neq b\), \(b\neq c\),
\(c\neq a\), impossible over a binary alphabet. Part 2 by computation of the
three marginals and of the solution sets: \(EEE\) has \(S=\{000,111\}\);
\(NNN\) is impossible as above; \(NEE\) forces \(b=c=a\) from the two equality
edges, contradicting \(a\neq b\). ∎

Consequences: (i) an obstruction is not a property of the local behavior data
alone, but of the declared compatibility cover; a tree-cover observer sees no
obstruction at all in the 99/99 path enumeration; (ii) no repair policy or
observer restricted to one-probe marginal statistics can distinguish the
realized \(EEE\) from the obstructed \(NNN\) or damaged \(NEE\). The distinction
is a contextual/global invariant. Caveat: reading any one *pair* context does
distinguish them; the claim is not an absolute no-go for all local readouts.

**Proposition 6 (Mixed operational sectors).** In the toy's
\(\{E,N,F\}^3\) subfamily all 27 populations are compatible; 11 are globally
realizable and 16 obstructed. Under the undirected single-context edit graph
(changing one context relation among \(E,N,F\)), the graph has one connected
component of 27 vertices. Thus one operational sector contains both realized
and globally obstructed populations.
*Proof.* Exact enumeration (`sector_summary` in `ocs_core.py`, independently
rechecked in `verify_toy.py`): compatibility of all 27 follows because
\(E,N,F\) each have both one-probe marginals equal to \(\{0,1\}\); global
realizability is checked by exhaustive projection enumeration; connectivity by
BFS on the 27-node graph; the \(E/N\) subfamily obeys even \(N\)-parity
(Proposition 3). ∎

This is a counterexample to reading undirected sector membership as a
persistence/organization verdict: local edits connect viable and
structurally extinct populations. Persistence in OCS is a property of which
oriented repair moves and global readouts are available, not of the undirected
sector alone.

## 3. Exact toy: setup, enumeration, damage, cohomology

**Frame.** \(X=\{a,b,c\}\), \(O_a=O_b=O_c=\{0,1\}\), cover
\(\mathcal M=\{ab,bc,ca\}\); \(F(U)=\mathcal P^+(O_U)\) with projection
restriction. Local behaviors are nonempty binary relations on pairs
\(O_i\times O_j\); \(E=\{00,11\}\), \(N=\{01,10\}\), \(F=\{00,01,10,11\}\),
\(C=\{00\}\). A global section is a nonempty \(S\subseteq\{0,1\}^3\) with all
three pairwise projections equal to the specified relations. This is the
Boolean-semiring support instance of the global-section criterion; it is a
hand-built calibration frame, not evidence of generic spontaneous
organization. All numbers below are reported exactly in
`data/ocs_exact_results.json`.

**Enumeration 1 (all 15³ relation triples).** 3375 candidates; **405**
compatible; **165** globally realizable; **240** compatible-but-obstructed.
Obstructed counts by total support size (\(\sum_C |R_C|\)):
\(6\mapsto4,\ 7\mapsto48,\ 8\mapsto84,\ 9\mapsto80,\ 10\mapsto24\). Minimum
obstruction support is 6; the four minimal families are
\((N,N,N)\), \((N,E,E)\), \((E,N,E)\), \((E,E,N)\). All compatible families
with total support \(\le 5\) are globally realizable. No obstruction occurs on
the two-context path cover: 225 candidate pairs, **99 compatible, 99
globally realizable**.

**Instances.**

| instance | relations \((ab,bc,ca)\) | compatible | global modes | global section |
|---|---|---:|---:|---|
| equality \(EEE\) | \((E,E,E)\) | yes | 2 | \(\{000,111\}\) |
| anticorrelated \(NNN\) | \((N,N,N)\) | yes | 0 | — (obstructed) |
| full \(FFF\) | \((F,F,F)\) | yes | 8 | \(\{0,1\}^3\) |
| crystal \(C_{00}\) | \((C,C,C)\) | yes | 1 | \(\{000\}\) |
| damaged \(NEE\) | \((N,E,E)\) | yes | 0 | — (obstructed) |

**Damage endpoints.** Fix the other two contexts at \(E\) and replace \(ab\)
by each of the 15 nonempty relations:
- 8 are incompatible (their one-probe marginals fail to match \(E\));
- 1 is globally realizable (only \(E\) itself);
- 6 are compatible yet obstructed: \(N\), \(F\), and the four 3-element
  relations. The analogous table with the other two contexts fixed at \(N\)
  gives the same counts (1 global: \(E\); 6 obstructed). With other two
  contexts fixed at \(F\): 8 incompatible, **7 globally realizable**, 0
  obstructed. With crystal \(C_{00}\): 14 incompatible, 1 global (itself), 0
  obstructed. These tables are in `damage` of the JSON; all are rechecked by
  brute-force subset enumeration in `verify_toy.py`.

Thus after a single-context damage to \(EEE\), 6 of the 7 compatible damage
endpoints are structurally extinct despite matching every one-probe marginal;
only 1 is realized. In the edit alphabet \(\{E,N,F\}\), an existential repair
exists (set the damaged context back to \(E\)), but the correct repair is not
identifiable from single-probe marginals because \(E,N,F\) have identical
one-probe marginals. This is the toy's precise sense in which global
organization is a nonlocal resource.

**Cohomology table (exact \(\mathbb F_2\) elimination).** For
cycles \(C_3\)–\(C_6\): rank \(\delta^0=2,3,4,5\); \(H^0\) dimension 1;
\(H^1\) dimension 1; consistent labelings are exactly even edge parity
(4,8,16,32 of \(2^n\)); global modes = 2 when consistent. For paths on 2,3,4
vertices: rank \(=1,2,3\); \(H^0\) dimension 1; \(H^1=0\); all \(2^{n-1}\)
labelings consistent; 2 global modes. `H^1` is a structural obstruction
invariant on the affine subsector, not a probability and not a scalar score.

**Sector graph.** In the \(\{E,N,F\}^3\) subfamily: 27 compatible, 11 realized,
16 obstructed, one connected component of size 27; \(E/N\) subfamily global
iff even \(N\)-parity. Exact.

**Relabeling and extension checks.** Across all 405 compatible triangle
families and all 6 permutations of probes, classification (realized/obstructed
and number of global modes) has 0 violations. Extending to a fourth probe
\(d\) with context \(cd\):
- \(EEE\): 9 compatible extensions, all 9 globally realizable, 6 of them
  nontrivially coupled. Explicit nontrivial extension: \(cd=N\) gives global
  section \(\{0001,1110\}\), old projection \(\{000,111\}\), all old
  projections \(E\), new projection \(N\).
- \(NNN\): 9 compatible extensions, **0** globally realizable.
- \(C_{00}\): 3 compatible extensions (relations with \(c=0\)), all products
  with the fixed \(c\) marginal; **0** nontrivially coupled.
- \(FFF\): 9 compatible extensions, 9 globally realizable, 6 nontrivially
  coupled.

**Verification record.** Commands run in
`experiments/spontaneous_organization/round2/h_foundations/`:
`PYTHONDONTWRITEBYTECODE=1 python3 run_toy.py` (writes JSON; SHA-256
`ef7199fa1b940d03dffa88558bddc8a6fe7dd4d11029a88de5f36dbddafedf4e`,
unchanged on rerun); `python3 verify_toy.py` → `ALL CHECKS PASSED` (independent
brute-force subset enumeration and GF(2) assignment enumeration);
`python3 -m pytest -q tests/test_ocs.py` → 8 passed. The verifier shares the
definitions with the generator but not the global-section or rank algorithms;
it catches implementation errors, not modeling-choice errors.

## 4. Counterexamples and boundary map

- **C1 — locally maintainable everywhere, globally obstructed.** \((N,N,N)\):
  each of the three pair contexts is nonempty and all pairwise marginals agree
  (compatible), yet no nonempty \(S\subseteq\{0,1\}^3\) projects to all three
  \(N\) relations. Every proper subcover is realizable (the path restriction
  has \(S=\{010,101\}\)) and every single context is realized. This refutes
  "each proper local subsystem has a maintenance mode \(\Rightarrow\) the
  whole has one" in the support-presheaf setting. It is compatible-but-
  structurally-extinct, not yet irreversible extinction: in the \(\{E,N,F\}\)
  edit graph it is one edit from a realized population.
- **C2 — static crystal with unique global mode.** \((C_{00},C_{00},C_{00})\)
  has unique global section \(\{000\}\). It is realized and compatible under
  all subcontexts, but its compatible 4-probe extensions are only product
  relations with no coupling to the fixed old data; no nontrivial generative
  extension exists. Counterexample to "unique global section/extension
  property \(\Rightarrow\) sustained generative organization."
- **C3 — robustness by vacuity (noise).** \((F,F,F)\) has all 8 global modes
  and absorbs every locally compatible single-context damage (7/7 globalizable,
  0 obstructed; 9/9 compatible extensions globalize, 6 nontrivial couplings).
  It maximizes persistence/robustness counts while maintaining no constraint
  or distinction at all. Counterexample to using nonemptiness/robustness or
  extension availability as a scalar organization measure; this is the OCS
  version of the DIRECTION warning that single scalars reward static or
  endlessly noisy behavior.
- **C4 — one-probe indistinguishability of persistence and extinction.**
  \(EEE\) (2 global modes) and \(NEE\) or \(NNN\) (0 global modes) have
  identical one-probe marginals \(\{0,1\}\) at every probe. A repair/observer
  policy restricted to one-probe marginals cannot decide whether the state is
  globally viable. The relevant distinction is the global/cyclic compatibility
  class. (A pair-context readout does distinguish them.)
- **C5 — cover-relative obstruction.** Removing context \(ca\) from the
  triangle turns the same pair behaviors \((N,N)\) into a realizable path
  family; all 99 compatible path pairs are realizable. Therefore the
  obstruction is not intrinsic to the pair behavior data alone; it is relative
  to the declared compatibility cover. A claim that such an obstruction is a
  necessary feature of a world must first establish that the cover is
  intrinsic/generated, not supplied by the observer.
- **C6 — mixed sector.** On the 27-node \(\{E,N,F\}^3\) edit graph, one
  connected sector contains 11 realized and 16 obstructed populations; an
  undirected operational-sector predicate does not separate persistence from
  structural extinction. Oriented allowed moves and readout/repair policies are
  needed.
- **C7 — extension cannot repair obstruction, but can extend a realized
  pattern.** Every compatible 4-probe extension of \(NNN\) remains obstructed
  (0/9), while \(EEE\) extends nontrivially by adding \(cd=N\) with global
  section \(\{0001,1110\}\) (9/9 globalizable, 6 nontrivial couplings). A
  crystal's compatible extensions are 3 products (0/3 nontrivial). Hence
  generativity and persistence are distinct axes: obstruction is monotone
  upward; persistence does not supply a nontrivial coupling; nontrivial
  extension is possible for realized patterns (and also for maximally noisy
  \(FFF\), so needs a nondegeneracy clause as well).

## 5. Comparison to the persistence/extinction question

- **Structural vs dynamical extinction.** Round-2 Program A studies finite
  extinction obstructions, survival probabilities and scaling under declared
  stochastic dynamics. OCS isolates a *structural* obstruction prior to rates:
  a compatible population may have no global realization even though every
  local context is satisfiable and no noise has been introduced. The two
  layers compose: in the toy's edit graph, stochastic local edits move between
  the 11 realized and 16 obstructed populations of the \(\{E,N,F\}^3\) sector;
  a Markov-chain treatment of such a sector would have to track both classes;
  whether the obstructed set is absorbing depends on the allowed directed
  moves. I have not carried out that stochastic analysis and make no
  survival-scaling claim.
- **Persistence in OCS.** A population persists under a declared disturbance
  class iff surviving local data can be extended to a global realization by
  allowed repair words, within the chosen existential/robust/typical quantifier.
  In the exact toy: \(EEE\) survives the identity damage and has repair to
  \(E\) after any single-context relation damage if the edit is available, but
  6 of its 7 compatible damage endpoints are structurally obstructed and
  one-probe-blind; \(NNN\) is structurally obstructed and cannot be repaired
  by any extension of the frame; \(FFF\) absorbs all locally compatible damage
  by degeneracy; \(C_{00}\) is inert. This shows why the persistence question
  must be stated with a disturbance class, a repair alphabet, and a readout,
  not only as "there exists an invariant set".
- **Ablation and necessity.** Removing one context from the triangle
  (C5) changes structural verdict from obstructed to realized; removing a
  local relation constraint can create or destroy obstruction. Any operational
  ablation claim must specify whether the ablation removes a physical process
  or only an observer's context in the compatibility cover; OCS makes this
  choice explicit.
- **Geometry/tensor comparisons.** The triangle is a drawing of a finite
  compatibility cover, not a spatial cycle. \(H^1\), holonomy parity and
  global-mode counts are algebraic invariants of the linearized behavior
  presheaf, not a dimension, metric or curvature. They are cover-/readout-relative
  (C4–C5); any claim that they reflect endogenous causal geometry requires
  deriving the cover and presheaf from the world's own event structure, which
  is open. This matches the Round-2 requirement to separate supplied potential
  geometry, realized active geometry, effective causal geometry and
  observer-recoverable geometry.
- **Round-1 DEW/SROS relation.** When \(\mathcal M=\{X\}\) (one maximal
  context), there is no overlap compatibility or gluing obstruction; OCS
  reduces to a set of global behaviors, in the same boundary regime as a SROS
  sector or a set of DEW recurrent states. OCS becomes distinct precisely when
  there are overlapping proper contexts; it is an *additional* local-to-global
  layer, not a replacement for DEW/SROS. The connected-sector counterexample
  C6 also warns that SROS-style undirected sector membership can mix
  maintained and obstructed populations once overlapping contexts are present.
- **Closure of constraints and process-enablement graphs.** Montévil–Mossio
  closure (Def. 4: every constraint directly depends on another and is
  generative for another) and Brown–Vittadello strict closure (Thm 3.4:
  strictly closed pe-graphs are cycles) are structural dependency/cycle
  conditions. They do not test whether the constrained processes are jointly
  satisfiable or whether local sections glue. In the OCS toy a cycle is exactly
  where holonomy can obstruct (Prop. 3): \(NNN\) can be drawn as a directed
  cycle of dependencies, yet has no global realization; \(EEE\) is also a
  cycle but realizable. Thus "closure" (in the cycle/dependency sense) is
  neither sufficient nor necessary for the sheaf obstruction; the relevant
  extra condition is compatibility/vanishing obstruction class. This is a
  boundary result for using closure alone as a persistence criterion.
- **Persistence vs generativity.** Definitions 5–6 separate them: survival
  under disturbance is section extension; generativity is nontrivial extension
  of the frame. Every realized \(EEE\) has a nontrivial extension; \(NNN\)
  has none (P4); crystal has none; noise has extensions but no sharp
  distinction. The toy therefore supports the DIRECTION requirement to keep
  persistence, recovery, generativity and noise as distinct axes.
- **No physical lift.** No claim about relativity, quantum theory, gravity,
  curvature, dimension or agency is made. The sheaf-of-contexts machinery has
  an obvious analogy to Abramsky–Brandenburger contextuality, but importing
  that analogy as physics would require additional axioms; here it is only a
  mathematical transposition.

## 6. Scope, assumptions, and what is not established

1. **Supplied cover.** The biggest boundary: \(\mathcal M\) and the probes
   \(X\) are supplied. The triangle is chosen for exactness. C5 shows that
   structural verdicts depend on the cover; no claim is made that this cover
   is generated by local events, observers, or geometry. Deriving the cover
   from local-event rules and requiring invariance under cover refinement is
   the first open task.
2. **Latent full context.** A global section is an element of a formally
   declared \(F(X)\). If one does not accept \(F(X)\) when no context contains
   all probes, the obstruction should be reformulated via sheafification or a
   covering family, which may alter the exact obstruction class. This is
   explicit, not hidden.
3. **Support-level toy.** The toy uses possibilistic supports, not
   probabilities or rates. It establishes exact existence/no-existence facts
   only. A probabilistic version (distributions with marginals; AB's
   \(\mathcal D_R\mathcal E\)) could have different obstructions (e.g.
   probabilistic vs possibilistic contextuality), and no translation of the
   counts to stochastic extinction is claimed.
4. **Existential repair only.** The toy's repair claim is existential
   may-repair; robust and typical grades are defined but not computed.
   Structural extinction (empty \(G(b)\)) is not terminal extinction; in the
   \(\{E,N,F\}\) edit graph every damage endpoint can be reset to a realized
   population. No fairness/typicality/scheduler theorem is established.
5. **Small finite scope.** Only 3 binary probes; linearization tables up to
   \(C_6\) and paths on 4 vertices; exact enumeration of all 3375 relation
   triples and 27-node sector; 4-probe extension checks. The tree proposition
   is proved generally for binary tree covers, but the exact toy only verifies
   the two-context path. No infinite-cover or growing-frame result.
6. **No Lean, no independent audit loop.** No Lean formalization was produced
   (the round directive says no audit loop); the exact toy is verified by an
   independent brute-force script and pytest, not formally proved. The
   independent script shares the operational definitions, so it checks
   implementation rather than modeling assumptions.
7. **Parallel H2.** The shared `h_foundations/` directory contains a separate
   H2/CSM foundation (thermodynamic current/steady-current). H1 files are
   disjoint and documented in `H1_OCS_README.md`; the H2 files are left as
   authored by that program. No comparison between the two foundations is
   attempted here.

## 7. Related work and what was actually read

Status labels: **[full]** = primary text read in this session (sections/defs
listed); **[abstract]** = abstract/metadata only, not used for technical
claims; **[snippet]** = search-result snippet only, treated as a lead.

- **Abramsky & Brandenburger (2011)**, *The sheaf-theoretic structure of
  non-locality and contextuality*, New J. Phys. 13:113036,
  DOI 10.1088/1367-2630/13/11/113036, arXiv:1102.0264v7. **[full]** Read
  arXiv HTML v7 §2.2 (event presheaf \(\mathcal E:U\mapsto O^U\)),
  §2.4 (measurement cover/contexts), §2.5 (empirical models as compatible
  families for \(\mathcal D_R\mathcal E\), marginal agreement on overlaps),
  §3 (global sections = distributions on \(O^X\) restricting to the local
  model), and abstract (contextuality/nonlocality are exactly obstructions to
  global sections; linear-algebraic computation). §4 cohomological details were
  not read in full; our `H^1` toy computation is self-contained elementary
  linear algebra. OCS's compatible-population/global-section definitions are a
  direct transposition of this machinery.
- **Segura (2026)**, *Aging as cross-hallmark obstruction amplification: A
  sheaf-theoretic model of repair closure, senescence, inflammation, and
  regenerative failure*, BioSystems 268:105924,
  DOI 10.1016/j.biosystems.2026.105924, PMID 42624351. **[abstract]**
  Metadata confirmed via Europe PMC; search snippets indicate local-to-global
  repair constraints, global sections for compatible repair patterns and an
  "obstruction rank". Full text was inaccessible (DOI HTTP 406; other mirrors
  403/snippet-only), so no definitions, theorem numbers or claims are attributed
  to it; priority relative to OCS is unresolved and this is a principal
  residual risk. Closest current work by topic.
- **Segura (2026)**, *Autopoiesis as viability-localized self-production in a
  topos*, BioSystems, DOI 10.1016/j.biosystems.2026.105808, PMID 42107485.
  **[abstract]** Search snippet mentions a topos-theoretic definition with
  viability as an internal modality (Lawvere–Tierney topology); not read, not
  relied on; an adjacent future direction for modal/closure semantics.
- **Gunji, Haruna & Sawa (2006)**, *Principles of biological organization:
  Local–global negotiation based on "material cause"*, Physica D 219(2):152–167,
  DOI 10.1016/j.physd.2006.06.001. **[abstract/snippet]** Search results
  describe a two-layer Extent/Intent and sheaf framing of biological
  local-global organization; full text not read. Earlier sheaf local-global
  lineage; not used technically.
- **Vandervorst (2021/2022)**, *Continuation sheaves in dynamics: Sheaf
  cohomology and bifurcation*, arXiv:2102.02198v2. **[abstract]** Abstract:
  functors from families of dynamical systems to lattices/posets/rings,
  sheaves encoding continuation of attractors/invariants, cohomology giving
  invariants of bifurcations. Different base (parameterized dynamical systems)
  and goal (continuation of attractors), not organizational compatibility;
  full text not read. Analogous obstruction-cohomology methodology.
- **Hirota, Saigo & Taguchi (2023)**, *Reformalizing the notion of autonomy as
  closure through category theory as an arrow-first mathematics*, ALIFE 2023,
  arXiv:2305.15279v1. **[full]** Read HTML main text: Definition 1 (category),
  Definition 2 (monoid), discussion of operational closure after Di Paolo &
  Thompson (2014), self-mediation as arrows in a monoid, coslice category and
  initial-object/universal-property reading of self-distinction. Conceptual,
  arrow-first; no state sets, covers, sections, obstruction or repair. OCS
  shares the category/sheaf ambition but is a different formal object.
- **Brown & Vittadello (2024; published 2025)**, *Studying self-organisation
  across the biosphere with process-enablement graphs*, arXiv:2411.17012
  (fetched HTML author manuscript dated 2026-08-24), BioSystems (2025),
  DOI 10.1016/j.biosystems.2025.105567. **[full]** Read §2 Definitions
  2.5–2.6 (enablement, direct enablement); §3.1 Def. 3.1 (pe-graph);
  §3.2 Def. 3.2 (organisational closure), Thm 3.3 (closed pe-graph contains a
  cycle), Thm 3.4 (strictly closed iff cycle); §3.3 closure-preserving
  homomorphisms. Static structural graph notion; no compatibility, probability,
  satisfaction or section obstruction. OCS's cycle is a locus where holonomy
  can obstruct, not a guarantee of maintenance (C1/Prop. 3).
- **Montévil & Mossio (2015)**, *Biological organisation as closure of
  constraints*, J. Theor. Biol. 372:179–191, DOI 10.1016/j.jtbi.2015.02.029.
  **[full]** Read preprint PDF pp. 5–6 Def. 1 (constraint: causal asymmetry
  plus temporal symmetry at a time scale \(\tau\)); Def. 3 (direct dependence
  between constraints, via search excerpt); pp. 12–13 Def. 4 (overall/strict
  closure: each constraint directly depends on another and is generative for
  another). Conceptual/structural, no state-set satisfaction or gluing;
  compared in §5.
- **Tree CSP arc consistency.** **[snippet]** Standard fact that arc
  consistency suffices for binary tree-structured CSPs; search results pointed
  to Tsang, *Foundations of Constraint Satisfaction*, Ch. 3
  (`https://cse.unl.edu/~choueiry/Documents/TsangTextbook/ch03.pdf`) and
  Dechter's work. Only snippet-level; the induction proof in Prop. 2 is
  self-contained, so no technical claim relies on the source.
- **Repository prior work.** Round-1 H notes
  `notes/spontaneous_organization/programs/H_foundations_team1.md` (DEW:
  event histories, recurrent support, productive vs product closure) and
  `H_foundations_team2.md` (SROS: operational sectors, conditional enablement,
  restoration radius); Round-1 synthesis; compiled orientation. Read for
  comparison; no claims adopted without rechecking. COT (Dittrich & Speroni di
  Fenizio 2007) and self-stabilization comparisons are inherited from those
  notes; primary COT/Dijkstra texts were not re-read in this session.

**Novelty status.** The sheaf contextuality/global-section machinery is
Abramsky–Brandenburger's. Search snippets and metadata for Segura (2026)
mention local-to-global repair constraints, global sections and an
"obstruction rank"; the primary abstract/full text was not accessible, so this
is a lead only. Cycle-based organizational closure is
Montévil–Mossio/Brown–Vittadello; category/monoid closure is Hirota et al.;
tree arc consistency is standard. The candidate synthesis here — an operational
context presheaf for Round-2 persistence, damage as presheaf diagram change
with retention, exact support-level 3-probe toy with complete enumeration,
tree/cycle separator, `H^1` holonomy, one-probe indistinguishability,
cover-relativity, mixed-sector and extension-monotonicity counterexamples — is
offered as a package for comparison, not as a novelty claim. Priority remains
unverified pending full-text review of Segura (2026) and a broader search.

## 8. Open questions and next objectives

1. **Endogenous covers and presheaves.** Construct the compatibility cover
   and behavior presheaf from a local-event world with one-site writes and no
   supplied contexts; compare observer-relative covers, cover refinement and
   quotienting. Determine whether the obstruction class is functorial under
   refinement and whether it survives when the cover is not declared.
2. **Dynamics and scheduler grades.** Define disturbance/repair as functors
   between presheaf categories, then compute robust/typical extinction grades
   on the \(\{E,N,F\}^3\) sector (e.g. absorbing probabilities under uniform
   local edits), and compare with Round-2 Program A's extinction classes.
3. **Probabilistic and infinite versions.** Replace Boolean supports by
   probability distributions with marginals; compare possibilistic obstruction
   with probabilistic/contextual obstruction and with quasi-stationary
   behavior on unbounded covers. Extend the tree/cycle theorem to infinite
   trees/cycles and measure-theoretic covers.
4. **Observer and readout theory.** Formalize one-probe vs pair-context
   readouts as a lattice of accessible measurements; identify minimal readouts
   that detect obstruction, and connect to the repo's residual/observer
   equivalence machinery without identifying operational contexts with spatial
   regions.
5. **Cross-formalism comparison.** On shared instances, compare OCS verdicts
   with DEW recurrent supports, SROS sectors, COT closed self-maintaining
   sets, Montévil–Mossio closure, Brown–Vittadello pe-graphs, and (if full text
   can be obtained) Segura's sheaf repair closure. Preserve discrepancies as
   counterexamples rather than averaging into one score.
6. **Formalization.** Lean definitions for finite operational frames,
   compatible populations, global realization and the tree/composition lemmas;
   exact toy enumeration can serve as an external check. No Lean is claimed
   here.

---

### Appendix: artifact map and exact commands

H1 artifacts (all under
`experiments/spontaneous_organization/round2/h_foundations/`):
- `ocs_core.py` — frame/relation definitions, compatibility, global
  realization, damage classification, GF(2) rank/cohomology, sector summary,
  extension checks.
- `run_toy.py` — deterministic generation of `data/ocs_exact_results.json`.
- `verify_toy.py` — independent brute-force verifier (all nonempty subsets of
  8 triples / 16 quadruples; GF(2) by assignment enumeration).
- `tests/test_ocs.py` — 8 pytest checks.
- `H1_OCS_README.md` — independent H1 README (the shared `README.md` is left
  as authored by the parallel H2/CSM artifacts; see `H1_OCS_README.md`).

Commands and results:
- `PYTHONDONTWRITEBYTECODE=1 python3 run_toy.py` → wrote JSON; SHA-256
  `ef7199fa1b940d03dffa88558bddc8a6fe7dd4d11029a88de5f36dbddafedf4e`
  (identical on rerun).
- `PYTHONDONTWRITEBYTECODE=1 python3 verify_toy.py` → 8 PASS groups,
  `ALL CHECKS PASSED`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q tests/test_ocs.py` →
  `8 passed`.
