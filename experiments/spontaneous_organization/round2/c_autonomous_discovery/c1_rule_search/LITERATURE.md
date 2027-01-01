# Literature and prior-art record — Round 2 Program C1

*Prepared by `research-worker`, 2027-01-01. Scope: external primary-source
checks for the blinded homogeneous pair-rule search. No novelty claim is made;
the program's contribution is the exact exhaustive H360 prevalence + the
mechanically role-separated held-out prediction pipeline, not the underlying
pair-dynamics phenomena.*

## 1. Population protocols (complete-graph pair dynamics)

**Source (primary read):** D. Angluin, J. Aspnes, Z. Diamadi, M. J. Fischer,
R. Peralta, *Computation in Networks of Passively Mobile Finite-State Sensors*,
Yale University Technical Report YALEU/DCS/TR-1281 (February 23, 2004);
journal version *Distributed Computing* 18(4):235–253 (2006),
DOI 10.1007/s00446-005-0138-3. Fetched:
https://people.cs.georgetown.edu/~cnewport/teaching/cosc844-spring17/pubs/pp-original.pdf
(retrieved 2027-01-01).

**Exact definitions (TR printed p. 3 / PDF p. 5, §3.1):**
> "A population protocol A consists of finite input and output alphabets X and Y,
> a finite set of states Q, a function I : X → Q mapping inputs to states, a
> function O : Q → Y mapping states to outputs, and a transition function
> δ : Q × Q → Q × Q, such that δ(q1, q2) = δ(q2, q1) for all q1, q2 ∈ Q."

A population configuration is a multiset of states; `C1 → C2` applies δ to a
pair. Pairwise fairness: if `C → C'` and `C` occurs infinitely often, then the
consecutive pair `C, C'` occurs infinitely often. TR pp. 3–4 define eventual
computation and require every pairwise-fair computation to stabilize. TR Lemma 1
(p. 4), Theorem 2 (p. 6), Theorem 3 (p. 6) state closure, Presburger
expressibility, and NL upper bound for eventually computable predicates.

**Relation to this study.** On the complete interaction set `K_n`, the quotient
of our H360 pair kernels by `S_n` is exactly a finite **probabilistic**
population protocol on `Q={0,1}` with symmetric pair kernels and H360 weights
transitions; the deterministic 16-rule subset maps to deterministic symmetric
multiset transitions. Thus the complete-graph worlds are an exhaustive
two-state pair-kernel subclass of established population-protocol dynamics.
Our measurements use exact finite Markov recurrent classes/stationary
distributions, not pairwise-fair adversarial computation; no new
population-protocol theorem is claimed.

## 2. Anonymous networks, views and symmetricity

**Source (primary read):** M. Yamashita, T. Kameda, *Computing on Anonymous
Networks, Part I: Characterizing the Solvable Cases*, IEEE Transactions on
Parallel and Distributed Systems 7(1):69–89 (January 1996),
DOI 10.1109/71.481599. Author PDF fetched:
https://www2.cs.sfu.ca/~tiko/publications/anonyPt1.pdf (retrieved 2027-01-01;
43 pp.).

**Exact locators from the PDF:**
- §2 (p. 5): anonymous processors run the same deterministic algorithm; names
  `v_1,...,v_n` are for description only and are not known to processors.
- §3.1 Definition 1 (p. 6): the view `T_f(v)` is the infinite rooted
  edge-labelled tree of all walks from `v` under local port labeling `f`.
- Corollary 1 (p. 9): all distinct view classes have equal cardinality
  `s_f = n/|T_f|`, which is an integer.
- Definition 2 (p. 9): symmetricity `σ(G) = max_f s_f`.
- Proposition 3 (p. 9): `s_f` divides `n` and every degree count `#_d(G)`.
- Lemma 3 (p. 10): views are equal iff truncated depth `n-1` views are equal;
  Theorem 1/2 (pp. 12–13, per text) characterize leader/edge election by
  symmetricity.

**Relation.** The program's ban on roots/privileged sites and its symmetry
accounting are the same discipline as anonymous-network view equivalence:
site relabeling orbits, not identities, are the observable objects. Our orbit
quotient is a Markov-chain lumping by the law symmetry group, not a distributed
leader-election result; deterministic leader election on symmetric rings is
impossible (Yamashita–Kameda; Angluin cited therein), while our split-coin
kernel is stochastic.

## 3. Markov-chain lumpability (orbit quotient)

**Source (primary read):** J. G. Kemeny, J. L. Snell, *Finite Markov Chains*,
Ch. 6 §6.3 "Combining states" (Springer reprint 1976; original 1960), PDF
https://math.pku.edu.cn/teachers/yaoy/Fall2011/Kemeny-Snell_Chapter6.3-4.pdf
(retrieved 2027-01-01).

- Definition 6.3.1 (p. 124): a chain is lumpable with respect to a partition
  `A={A1,...,Ar}` if for every starting vector the lumped process is a Markov
  chain whose transition probabilities do not depend on `π`.
- **Theorem 6.3.2 (p. 124):** necessary and sufficient condition is that
  `p_{kA_j} = Σ_{l∈A_j} p_{kl}` has the same value for every state `s_k` in
  each `A_i`; these common values form the transition matrix of the lumped
  chain.
- Theorem 6.3.4/6.3.5 (pp. 126): `VUPV = PV` equivalent to lumpability.

**Relation.** Our quotient by `G_law = Aut(E) × G_Q` is exactly this strong
lumpability; both observer and evaluator check it exactly for every orbit
(and for complement pairs on `K_n`). Kemeny–Snell is the established source,
not our contribution.

## 4. Anti-voter / pair anti-alignment

**Source (primary read):** D. Aldous, J. Fill, *Reversible Markov Chains and
Random Walks on Graphs*, Chapter 14 §14.4 "The antivoter model" (online
version dated March 10, 1994), URL
https://www.stat.berkeley.edu/~aldous/RWG/Book_Ralph/Ch14.S4.html
(retrieved 2027-01-01).

- §14.4: each site chooses a neighbour and adopts the **opposite** opinion
  (continuous-time pair update); this is the negative-feedback/anti-voter
  process.
- **Proposition 14.19 (p. text §14.4):** the antivoter process has a unique
  stationary distribution with `E η_v = 0` and covariance
  `E η_v η_w = P(N_{v,w} even) − P(N_{v,w} odd)`; if `G` is neither bipartite
  nor the `n`-cycle the non-unanimous configurations are irreducible; on a
  bipartite graph the stationary distribution puts probability `1/2` on each
  of the two alternating bipartition configurations.
- §14.4.2: on the complete graph the number of `+1` opinions is a birth-and-death
  chain on `{1,...,n-1}` with rates `(n-i)(n-1-i)/(n(n-1))` upward and
  `i(i-1)/(n(n-1))` downward (for the stated continuous-time convention).

**Relation.** Our G36 `XX-stay` split rule and our cycle alternating states are
a discrete asynchronous two-site variant of established anti-voter /
antiferromagnetic pair dynamics. The even-cycle alternating frozen states,
odd-cycle wandering defect, and complete-graph active coexistence (with no
spatial order) are therefore prior-art-consistent boundary cases, not new
emergent-organization claims.

## 5. Cellular-automaton rule-space search and order/chaos regimes

**Source (primary read):** C. G. Langton, *Computation at the Edge of Chaos:
Phase Transitions and Emergent Computation*, Physica D 42:12–37 (1990),
DOI 10.1016/0167-2789(90)90064-V. PDF fetched:
https://shinyverse.org/al4ai/papers/Langton.EdgeOfChaos.pdf (retrieved
2027-01-01; 26 pp.).

- §1 defines cellular automata and asks under what conditions a substrate
  supports information transmission, storage and modification.
- §2 defines the `λ` parameterization of rule tables (fraction of transitions
  to a designated quiescent state) and the random-table and table-walk-through
  sampling schemes; §2.4 notes `λ` is a coarse parameter and discriminates
  poorly for small alphabets/neighbourhoods.
- §3–4 report ordered, periodic, chaotic and long-transient regimes across a
  parameter sweep; the central hypothesis is a connection between computation
  and phase transitions, not a single universal scalar.

**Relation.** Prior art for systematic rule-space search and for reporting
multiple dynamical regimes rather than a single success scalar. Our H360 is a
small exhaustive synchronous/asynchronous? (no: asynchronous pair-event) rule
class with exact finite-chain analysis; it is not a cellular automaton and no
universal phase-transition law is claimed. Langton's warning that coarse rule
parameters mix regimes directly motivates our multi-entry exact profile.

## 6. Randomized anonymous self-stabilization (context)

**Source (primary read):** J. Beauquier, M. Gradinariu, C. Johnen,
*Randomized Self-stabilizing and Space Optimal Leader Election under Arbitrary
Scheduler on Rings*, Distributed Computing 20(1):75–93 (2007). Author PDF
fetched: https://www.labri.fr/perso/johnen/pdf/dc07.pdf (retrieved 2027-01-01).
No DOI was verified in the search results; cite URL/journal pages only.

- Abstract and §1: randomized self-stabilizing leader election and token
  circulation under an arbitrary scheduler on anonymous unidirectional rings;
  space `O(m_N)` states per processor where `m_N` is the smallest integer not
  dividing `N`; distinguishes scheduler nondeterminism from protocol
  randomness; no fairness assumption required.
- §1 notes the symmetric configuration impossibility for deterministic
  protocols and uses randomization to break ring symmetry.

**Relation.** Context for local randomness as a symmetry-breaking resource in
anonymous rings. Our H360 worlds have no decay/self-stabilization protocol and
do not implement leader election; we make no self-maintenance claim.

## 7. Random Boolean networks (metadata-level contextual prior art)

**Source (metadata/abstract only, not full text read):** S. A. Kauffman,
*Metabolic stability and epigenesis in randomly constructed genetic nets*,
Journal of Theoretical Biology 22(3):437–467 (1969),
DOI 10.1016/0022-5193(69)90015-0. Publisher page / PubMed record located via
search; full text not fetched. Context only: early systematic study of
randomly constructed Boolean rule ensembles and ordered/cyclic regimes. Label
this `[A]`; do not rely on it for any exact claim.

## 8. Prior-art conclusion and novelty boundary

- Established prior art: symmetric pair update/population protocols (Angluin et
  al.), anti-voter/antiferromagnetic pair dynamics and alternating phases
  (Aldous–Fill Proposition 14.19), anonymous-network symmetry/view obstruction
  (Yamashita–Kameda), strong lumpability (Kemeny–Snell Theorem 6.3.2),
  rule-space surveys and order/chaos regimes (Langton).
- Not located in the reviewed literature: this exact 360-rule exhaustive
  binary pair-kernel prevalence table with exact rational orbit
  profiles, matched reset/identity/consensus controls, and mechanically
  role-separated held-out prediction scoring. Absence of a located source is
  not a proof of novelty; no global novelty claim is made.
- No physical, quantum, gravitational, agency, self-maintenance, or
  cumulative-organization claim is supported by this rule class.
