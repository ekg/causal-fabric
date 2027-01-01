# I2 — Computation Constructing Computation: Universal and Intrinsically Universal Substructure in Causal Fabrics

*Independent wave-1 note. Read `DIRECTION.md` and `COMPUTATION_AS_SPACETIME_PROGRAM.md`; no prior dialectic/round notes consulted. All literature claims below are tied to primary sources fetched during this task; claims marked `[derived]` are my own proof sketches and are not attributed to the literature.*

## 1. Orientation

**Conceptual question.** What must a causal fabric contain for computation not merely to occur, but to construct further computation, and for that capacity to become open-ended generative organization?

**Competing formulations / assumptions.** (i) Universality as behavioral Turing completeness; (ii) intrinsic universality as uniform local simulation of entire dynamics up to causal rescaling; (iii) construction universality (a universal constructor reading a description and producing a machine/pattern); (iv) self-reproduction / heredity; (v) open-ended development as unbounded novelty. These are *not* equivalent. The central assumption I make is a whole-fabric (event-poset + admissible-history) view, with no primitive global time; synchronous CA and causal graph dynamics are treated as explicitly declared specializations.

**What would count as advance / boundary / failure.** An advance: a single formal ladder separating (i)–(v) with exact constructions at the upper levels and exact obstructions at the lower boundaries, plus identification of the additional organization (code/data separation, copier, resource openness, protection) that separates isolated computation from open-ended development. A boundary result: resource/causal-depth bounds showing no finite fabric (or finite seed with bounded causal depth) can be unboundedly generative. Failure: defining universality so broadly that every sufficiently rich fabric trivially has it, or conflating intrinsic simulation with construction.

**Avoiding metric traps.** This note does not treat theorem counts, CA state counts, or simulation factors as progress. The load-bearing distinctions are structural: *what is explained/preserved*, *what resources are required*, and *whether the object can act on descriptions of computation*.

**Unresolved.** No fully asynchronous, coordinate-free intrinsic-universality construction is known to me; CGD comes closest but assumes synchronous global rewriting on bounded-degree port graphs. The precise necessary-and-sufficient conditions for open-ended generativity remain open.

---

## 2. Formal setting: causal fabrics and embedded computation

### 2.1 Causal fabric

`[derived]` A **causal fabric** is a tuple
\[
\mathcal F=(E,\prec,Q,\mathcal A)
\]
where \(E\) is a set of events, \(\prec\) a strict partial order (causal precedence), \(Q\) a (usually finite) set of local states, and \(\mathcal A\subseteq Q^{D}\) a set of **admissible histories** on past-closed regions (down-sets) \(D\subseteq E\), closed under restriction to smaller down-sets and under compatible unions.

A **local causal fabric** adds a finite **past neighborhood** \(N(e)\subseteq \{e'\in E:e'\prec e\}\) for each event and requires that the admissible extensions on \(D\cup\{e\}\) depend only on the labels on \(N(e)\). This covers cellular automata, asynchronous event structures, Petri-net unfoldings, and causal graph dynamics.

**Window and behavior.** A **window** is a triple \(W=(R,I,O)\) with \(R\subseteq E\) and \(I,O\subseteq R\) (input and output interfaces; one usually requires no \(o\in O\) to precede an \(i\in I\)). Its **behavior** is
\[
B(W)=\{(\alpha|_I,\alpha|_O):\alpha\in\mathcal A|_R\}\subseteq Q^I\times Q^O .
\]
This gives computation as a relation on boundary data without a global clock or preferred slice.

**Two specializations (non-vacuity).**

- **CA.** For a synchronous \(d\)-dimensional CA with neighborhood \(N\) and local rule \(f\), take \(E=\mathbb Z^d\times\mathbb N\), let \(\prec\) be the transitive closure of \((x,t)\prec(y,t+1)\) for \(y-x\in N\), and let \(\mathcal A\) be all global trajectories satisfying \(f\). Windows with inputs on a \(t=0\) region and outputs on a later region recover standard CA behavior. Rescaling block encodings correspond exactly to packing maps \(b_m\) and time dilation \(t\).
- **Causal graph dynamics (CGD).** Martiel–Martin define localizable bounded-degree graph rewriting with a local rule on radius-\(r\) disks, and global function \(F(X)\sim\bigcup_u u.f(X^r_u)\) ([Martiel & Martin 2016, Defs. 1–2, §2]). Its event fabric is the synchronous descendant graph; their intrinsic simulation is the special case where the encoding \(E:X_{\pi_2,\Sigma_2}\to X_{\pi_1,\Sigma_1}\) is continuous, shift-invariant, bounded, injective and locally computable with \(E\circ F_2=F_1^\delta\circ E\) ([ibid., Def. 3, §3.2]).

### 2.2 Causal simulation and intrinsic universality

`[derived]` A **uniform causal simulation** of \(\mathcal G\) by \(\mathcal F\) is a tuple \((\varphi,\varepsilon,b,t)\) where:

1. \(\varphi:E_{\mathcal G}\to\mathcal P(E_{\mathcal F})\) maps events to pairwise disjoint nonempty finite **blocks** \(B_e=\varphi(e)\).
2. **Order faithfulness.** If \(e\prec_{\mathcal G}e'\), then every event of \(B_e\) precedes every event of \(B_{e'}\) in \(\mathcal F\); if \(e\not\preceq_{\mathcal G}e'\), no event of \(B_{e'}\) precedes any event of \(B_e\). (Extra scaffolding events outside \(\bigcup_e B_e\) are allowed — this is the “mixed junk” side.)
3. **State encoding.** \(\varepsilon\) assigns to every admissible \(\mathcal G\)-history a set of admissible \(\mathcal F\)-histories whose block patterns decode to it, with soundness and (for strong simulation) reflection. *Injective bulking*: every target state has a unique block representation. *Mixed bulking*: many block patterns decode to one target state.
4. **Bounded overhead.** \(\sup_e |B_e|\le b\) and causal-depth dilation \(\le t\); crucially \(b,t\) may depend on \(\mathcal G\) (its local rule/state set) but **not on the size or duration of the simulated history**.

\(\mathcal F\) is **intrinsically universal for a class \(\mathcal C\)** if every \(\mathcal G\in\mathcal C\) is simulated by the same fabric/local rule, uniformly in \(\mathcal G\), with overhead depending only on \(\mathcal G\) as above. This generalizes Ollinger–Richard’s definition (a CA \(A\) is intrinsically universal wrt injective bulking if every \(B\) satisfies \(B\unlhd A\langle m,n,k\rangle\); [Ollinger & Richard 2011, Def. 1]) and the bulking preorder \(A\preceq_i B\) iff \(A\langle\alpha\rangle\unlhd B\langle\beta\rangle\) ([Delorme et al. 2010, Defs. 2.1–2.3]).

### 2.3 Constructive reachability, constructors, generativity

`[derived]` **Constructive reachability.** Given a seed assignment \(\sigma\) on a past-closed \(S\subseteq E\), a target \(T\subseteq E\) is **constructively reachable** from \(S\) if there are an admissible \(\alpha\) and a schedule \(e_1,\dots,e_m\) of \(T\setminus S\) such that each \(e_j\)'s label is locally admissible given \(\alpha\) on \(N(e_j)\cap(S\cup\{e_1,\dots,e_{j-1}\})\). Global admissibility on \(T\) does **not** imply constructive reachability (see §4.3).

**Constructor.** A **constructor** in \(\mathcal F\) is a window \(C=(R,I_{\rm desc}\cup I_{\rm res},O_{\rm target})\) with a construction semantics: for every finite description \(d\) in an effective description language \(\mathcal L\) of fabrics in a class \(\mathcal C\), and every admissible initial resource configuration, some admissible history of \(R\) realizes a block-encoding of \(d\)'s target fabric on \(O_{\rm target}\). A **universal constructor** is one constructor for all \(\mathcal C\). This is a causal-fabric version of Martiel–Martin’s **universal construction machine** \((X_M,f_M,\mathrm{enc}_{\rm graph},\mathrm{enc}_{\rm rule},(f^\pi))\) ([Martiel & Martin 2016, Def. 5, §3.3]) and of von Neumann’s construction \(A+\Phi(X)\to A+X\).

**Copier and heredity.** A **copier** for \(\mathcal L\) is a window \(B=(R_B,I_{\rm desc},O_{\rm desc})\) that, for every \(d\in\mathcal L\), produces a disjoint copy \(d'\) retaining exact descriptive content (and not relying on semantic interpretation of \(d\)). A **self-reproducing aggregate** is a tuple \((A,B,C)\) where \(A\) is a universal constructor, \(B\) a copier, \(C\) a controller, and \(D=A+B+C\) with its own description \(L_D\) satisfies
\[
D+L_D \longrightarrow D' + L_D'
\]
(von Neumann’s types \(E\) and \(EF\); [von Neumann 1966, §1.6, pp. 118–121]).

**Generative sequence / open-endedness.** A **generative sequence** is a chain \(S_0,S_1,\dots\) of constructible fabrics where \(S_{i+1}\) is causally constructed from \(S_i\) together with accessible resources, and where the sequence is unbounded in a stated complexity/capability measure (e.g. simulation power or Kolmogorov complexity of the constructed structure). A fabric is **logically open-ended** if it contains such a sequence; it is **dynamically open-ended** only if a further mechanism generates and retains the successive descriptions (variation/retention/selection). Following `DIRECTION.md`, these must not be conflated.

---

## 3. The ladder: six notions and what each adds

`[derived, with literature anchors]`

| Level | Notion | Core property | What it still lacks |
|---|---|---|---|
| **O1** | Behavioral / Turing universality | a window realizes a universal relation / all partial computable functions under a coding | no structural preservation; no action on other computational structures |
| **O2** | Intrinsic universality | one fabric/local rule uniformly simulates any target fabric preserving causal block structure | no guarantee of writing/creating fresh structures; no heredity |
| **O3** | Constructive universality | a fixed constructor reads a finite description and builds a simulation/copy of the described fabric in fresh causal space | does not duplicate its own description; no self-reproduction |
| **O4** | Hereditary construction / self-reproduction | constructor + description copier + controller; \(D+L_D\to D'+L_D'\) | copies a fixed design; no novelty |
| **O5** | Generative closure | outcomes can themselves be constructors/descriptions; staged build-up from accessible resources (genRAF analogue) | may be unbounded in size but bounded in description/design; external drive may be absent |
| **O6** | Open-ended development | unbounded generative sequence of non-equivalent, increasingly capable structures, with variation and retention | requires empirical/selection mechanism; no finite certificate |

**Key implications.** `[derived]` O2 \(\Rightarrow\) O1 for any class containing a universal machine. O3 \(\Rightarrow\) O1. O4 \(\Rightarrow\) O3. O5 \(\Rightarrow\) arbitrarily many constructors (hence O3). O6 \(\Rightarrow\) O5. The converses fail; exact witnesses:

- **O1 \(\nRightarrow\) O2.** There exists a CA that embeds any Turing machine (is Turing-universal and P-complete) but is not \(4_m\)-universal; Bulking II Thm 5.5 and Cor. 5.1 ([Delorme et al. 2010, p. 26]). Also Ollinger–Richard state “intrinsic universality implies Turing universality, [but] the converse is false” ([2011, p. 2]).
- **O2 \(\nRightarrow\) O3 without causal openness.** `[derived]` Take a fabric that is a disjoint union of a behaviorally/intrinsically universal component and a blank component with no causal edges between them. The universal component simulates all targets inside itself, but no event outside is in its causal future, so it cannot construct a new computational structure. Construction requires **causal access** to raw/fresh events, not merely simulation power.
- **O3 \(\nRightarrow\) O4.** A universal constructor alone does not copy its own description; von Neumann explicitly adds a fixed copier \(B\): “the essential step was that \(D\) contained a sub-assembly \(B\) which is able to copy ... any linear array \(L\) ... fixed, finite size, and it is yet able to copy an \(L\) of any size” ([von Neumann 1966, §1.6.2.3, p. 121]). Without \(B\) and controller \(C\), self-reproduction is not obtained.
- **O4 \(\nRightarrow\) O5.** A self-reproducing system can replicate a fixed design indefinitely without generating novel designs. Von Neumann distinguishes self-reproduction (Question D) from evolution (Question E), noting that evolution requires modification of hereditary material and selection among conflicting organisms ([von Neumann 1966, §1.7.4.2, p. 130; §1.8, p. 131]). Non-generative self-sustaining RAFs (§4.3) give a formal analogue.
- **O5 \(\nRightarrow\) O6.** A generative sequence can be unbounded in *size* while bounded in *design complexity* (e.g. repeating one cell type), and/or driven by an external supply of descriptions rather than by internal variation and retention.

---

## 4. Exact constructions and obstructions

### 4.1 Constructions

**(C1) Intrinsically universal causal fabrics exist.** `[literature]`
- 1D CA with 4 states and first-neighbor neighborhood is intrinsically universal for **mixed** bulking ([Ollinger & Richard 2011, Thm 7, §4]); existence of strongly \(4_i\)-universal (injective) CA is asserted in [Delorme et al. 2010, Thm 5.1, p. 23]. Banks’ 2-state 2D CA with von Neumann neighborhood is intrinsically universal ([Ollinger & Richard 2011, Thm 3, p. 3]). Viewed as causal fabrics over \(E=\mathbb Z^d\times\mathbb N\), these are exact witnesses for O2.
- CGD has an intrinsically universal **family** of local rules acting on the same bounded-degree graph class, with polynomial-time uniform description ([Martiel & Martin 2016, §4 and Thm 3, p. 19]). This is the closest published construction to intrinsic universality on a dynamically rewired causal topology.

**(C2) Universal constructors exist.** `[literature]`
- Von Neumann’s 29-state 2D CA contains a universal constructor \(CU+(MC+L)\): a finite constructing unit \(CU\), memory control \(MC\), and an indefinitely extendible linear description array \(L\); the universal plan encodes arbitrary finite automata by rectangle coordinates and cell states ([von Neumann 1966, §1.5.2, pp. 116–118; §5.2, pp. 271–286]). This is an exact O3 construction.
- CGD has an explicit **universal construction machine** in the model itself: a degree-7 machine vertex connected to encodings \(\langle X\rangle\) and \(\langle f\rangle\) of a target graph and local rule, which grows the encoded graph, copies the rule encoding to each vertex, and produces \(X_f\) such that \((f_d,X_f)\) intrinsically simulates \((f,X)\) ([Martiel & Martin 2016, Def. 5 and §5]). Theorem 4 there proves CGD are a universal programming system in Rogers’ sense ([ibid., p. 20]). This is the strongest published formalization of “computation constructing computation.”

**(C3) Self-reproduction / heredity.** `[literature]` Von Neumann’s \(D=A+B+C\), with description \(L_D\), gives \(E=D+L_D\) self-reproducing; \(EF\) reproduces \(D\) and additionally constructs a prescribed \(F\) ([von Neumann 1966, §1.6.1.2, pp. 118–119]). `[derived]` In our framework this is a finite causal aggregate whose description lies in a **quasi-quiescent** region; the copier reads it by localized probes that do not trigger the surrounding active machinery. Von Neumann stresses why a description \(L_G\) is preferable to copying an active \(G\) itself: “observing and copying presuppose an unchanging original”; diagnostic stimuli applied to active machinery may disturb it ([ibid., §1.6.2.3, pp. 121–122]). This is a genuine organizational requirement, not a technicality.

**(C4) Behavioral self-reference is cheap; structural self-construction is not.** `[literature + derived]` Kleene’s Recursion Theorem (Theorem 3.5) and its corollary state that for every total computable \(f\) there is \(n\) with \(\varphi_n\simeq\varphi_{f(n)}\), and for every partial computable \(f(x,y)\) there is \(n\) with \(\varphi_n(y)\simeq f(n,y)\) ([SEP “Recursive Functions,” §3.4, Thm 3.5, Cor. 3.2]). Applying this to “run constructor \(A\) on my own description” yields a **behavioral fixed point** with no structural copy. It supplies self-reference at the level of descriptions, not a physical copy of the machine. The copier \(B\) and material workspace are extra causal structure (O4).

**(C5) Physical universality: arbitrary pattern transformation.** `[literature]`
- Janzing defines a CA as **physically universal** if every bijection \(\pi:A^R\to A^R\) on every finite region \(R\) is implemented by autonomous evolution after initializing the complement ([Janzing 2010, Def. 4, p. 6]).
- Salo & Törmä strengthen/adapt this to all functions \(h:A^D\to A^E\): for every finite \(D,E\) and \(h\) there is a partial configuration \(x\in A^{\mathbb Z^d\setminus D}\) and time \(t\) with \(f^t(x\cup P)|_E=h(P)\) for all \(P\in A^D\) ([Salo & Törmä 2015, §2]). They construct a reversible 1D 16-state radius-2 CA that is **effectively physically universal** ([ibid., Thm 1, §7]); Schaeffer gave a 2D construction ([Schaeffer 2014, ECCC TR14-084]). This is a powerful notion of computation that can take apart and reassemble arbitrary patterns — including its own controller — with no fixed machine/data separation.

**(C6) Tile assembly as a further exact model.** `[literature]` Intrinsic universality is precisely defined for tile assembly systems via a representation function \(r:([c]^2\leadsto S)\leadsto T\) and preservation of every assembly transition; a finite tile set is intrinsically universal for all locally consistent systems ([Doty et al. 2012, §2 and Thm 3.1]). This shows intrinsic universality is not CA-specific, and that locality-preserving simulation must preserve intermediate growth, not only terminal outputs.

### 4.2 Resource and complexity obstructions

**(O-1) Finite-fabric bound.** `[derived]` If \(E\) is finite and \(Q\) finite, then for each \(R\subseteq E\) the set \(\mathcal A|_R\) has at most \(|Q|^{|R|}\) elements, so there are only finitely many behaviors of windows. Hence a finite causal fabric cannot contain an infinite sequence of pairwise behaviorally distinguishable constructed structures, nor realize intrinsic universality for an unbounded class of target fabrics. It can contain a *bounded* universal constructor only if the constructor has unbounded description/workspace supplied from outside its finite region.

**(O-2) Causal-volume / Kolmogorov construction bound.** `[derived]` Let \(\mathcal F\) be a local causal fabric with finite alphabet \(Q\) and each label determined by a past neighborhood of size \(\le b\). Suppose a target region \(T\) is generated from a seed \(S\) of \(k\) events in at most \(h\) causal rounds, with at most \(c\) admissible local choices per event. Then
\[
K(T\mid \text{fixed local rule}) \le k\log_2|Q| + h\log_2 c + O(\log h) + O(1).
\]
Proof sketch: a fixed universal machine encodes the seed, \(h\), and (if nondeterministic) the choice sequence; it simulates the local rule round by round and outputs \(T\), which itself may have up to \(O(b^h)\) events. In particular:
- for a deterministic CA with fixed rule and fixed finite seed, \(K(\text{spacetime patch of depth }h)\le k\log|Q|+O(\log h)\), *independent of the volume*;
- for a fixed seed and bounded \(h\), no unboundedly complex structure is constructible;
- unbounded generativity requires unbounded causal depth \(h\), unbounded seed/description complexity, unbounded local choice, or an external information source. Universality alone does not evade this: the 4-state universal CA still needs an unboundedly long description/time to produce unboundedly complex structures.

**(O-3) Global compatibility \(\ne\) constructive reachability.** `[derived]` Consider a local fabric with two events \(e,f\) and local constraint “\(e\) has label 1 iff \(f\) has label 1”, no seed, and no other causes. The empty labeling and the both-1 labeling are globally admissible on \(\{e,f\}\), but the both-1 labeling is not constructively reachable from the empty seed: assigning either 1 first violates the local constraint restricted to its past. This is a minimal “deadlock / circular dependence” counterexample. It formalizes a gap that appears in real reaction networks:

**(O-4) Non-generative self-sustaining closure.** `[literature]` Steel & Hordijk define **generative RAFs** by a sequence \(R_1,\dots,R_k=R'\) where \(R_1\) is the closure of an elementary RAF on the food set \(F\), and each later stage uses the products of the previous stage as an enlarged food set ([Steel & Hordijk 2018, §3, p. 11]). They show that a CRS can have a RAF that is not a genRAF (Fig. 6(b)), and that the maximal generative RAF \(R(Q)\) can be strictly smaller than \(\max\mathrm{RAF}(Q)\) ([ibid., Thm 2, p. 13]). This is an exact precedent for the claim that *global self-sustenance / compatibility* does not imply *staged constructibility from available resources*.

**(O-5) Physical universality is incompatible with permanent finite persistence.** `[literature]` Janzing proves: if a CA is physically universal (Def. 4), then there cannot exist finite regions \(R,R_p\) with initial configurations \(c_i,c_p\) and a time \(t_0\) such that \(\alpha_t(c_i,c_p)|_R=c_f\) for all \(t\ge t_0\) ([Janzing 2010, Thm 3, p. 9]). The proof swaps the prepared region with a distant copy; physical universality would implement the swap faster than the light cone allows. Thus **maximal external controllability forbids any finite configuration from being permanently stable**. `[derived interpretation]` Sustained computation in such a fabric requires either an unbounded protecting environment, a protected boundary/conservation law, or a restriction of controllability. Building is not enough; protection/stability is an additional organizational condition.

**(O-6) Order-universality is not computational universality.** `[literature]` Droste constructs a unique countable past-finite **universal homogeneous causal set** into which every countable past-finite causet stem-embeds, and proves uniqueness up to isomorphism ([Droste 2005, Thm 2.1, p. 3]). Yet the class of all countable causets has **no** universal object ([ibid., Prop. 2.9, p. 9]). This distinguishes a *universal container* of causal orders from a *universal computational structure*. It also warns that “contains a copy of every fabric” is a different, sometimes impossible, notion; our intrinsic universality is behavioral/structural simulation, not literal containment of all causets.

### 4.3 Necessary conditions / undecidability (limits on identifying universality)

`[literature]`
- Intrinsic universality of a CA is **undecidable** (Ollinger 2003, as stated in [Ollinger & Richard 2011, Thm 2, p. 3]); the set of \(4_i\)- or \(4_m\)-universal CAs is not co-r.e., and non-universal CAs are “infinitely far” from universal ones under simulation ([Delorme et al. 2010, Thm 5.3 and 5.4, p. 24]).
- Communication-complexity lower bounds rule out entire classes: an intrinsically universal CA cannot be expansive, linear, or reversible; a reversible-universal CA cannot be expansive or linear ([Goles et al. 2010, Cor. 3, p. 16], based on Cor. 2, p. 16). This is an exact example of an intrinsic-universality obstruction from causal communication structure.
- Physical universality of a CA is established by constructions but the binary-alphabet/minimal-radius question remains open ([Salo & Törmä 2015, §8]); general necessary and sufficient conditions are not known.

---

## 5. What additional organization distinguishes isolated computation from open-ended development?

Synthesizing §3–§4, I propose the following necessary-ish checklist. The first four are structural; the last four are resource/dynamical and are where most claims of “open-ended computation” fail.

1. **Behavioral universality (O1):** a universal interpreter. Necessary for any general computation, but by itself an isolated input-output transducer.
2. **Intrinsic universality (O2):** a single substrate that uniformly simulates the *dynamics* of arbitrary targets by local block encoding; this makes computational structure transportable and compositionally comparable. It is an extended causal object: a block for one simulated event is itself a causally organized region, not a point.
3. **Description/code layer and separation from active process (von Neumann’s \(L\)):** a finite, readable, writable description language; descriptions must be **quasi-quiescent/passive** relative to the constructor, or reading/copying disturbs the object ([von Neumann 1966, pp. 121–122]). This is the necessary condition for both construction and heredity.
4. **Universal constructor (O3) plus description copier (O4):** a fixed finite control that reads descriptions and writes target fabrics into fresh causal space; plus a fixed copier \(B\) that reproduces descriptions of unbounded length without understanding them, and a controller that attaches the copy to the product. This is the minimal machinery for computation that constructs computation and for self-reproduction.
5. **Causal openness / resource access:** the constructor must have an unbounded or sufficiently large causal future of writable, initially quiescent events (von Neumann’s crystal; the “food set” in RAF theory). By O-1/O-2, a finite causally closed region cannot be unboundedly generative; universality is a property of a finite control *plus* an open environment, not of a finite isolated object.
6. **Generative closure (O5):** outputs must be able to serve as constructors/components/descriptions for further construction, and the accessible resource set must grow through staged construction (genRAF-style). Global self-consistency/self-sustenance is insufficient (O-3/O-4); a staged causal construction order must exist.
7. **Variation + retention + differential persistence (O6):** a source of new descriptions (mutation, recombination, interaction, environmental input) and a mechanism that retains them (copy fidelity plus persistence/selection). This is not supplied by universality or by a constructor. Von Neumann explicitly notes that evolution (Question E) needs modification of hereditary material plus selection among conflicting organisms ([von Neumann 1966, §1.7.4.2, p. 130; §1.8, p. 131]). `DIRECTION.md`’s warning applies: logical viability/generativity is distinct from an actual evolutionary mechanism.
8. **Protection/stability:** by O-5, maximal external controllability destroys permanent finite persistence; sustained organization needs a boundary, conservation law, error correction, or restricted write access. A constructed computation that can be arbitrarily rewritten from its environment is not sustained.

**The central distinction.** An *isolated computation* is a window whose behavior realizes a function (O1): it may be universally programmable, but it produces outputs, not new computational structures. *Open-ended computational development* requires an **extended causal organization** containing (i) a passive description layer, (ii) a constructor + copier + controller, (iii) open causal access to unbounded fresh events, (iv) staged generative closure, (v) a variation/retention mechanism, and (vi) protection from arbitrary erasure. Intrinsic universality is the key inner layer — it makes the computational structure itself an object that can be encoded, transported, and composed — but it is only one of several necessary layers.

---

## 6. Limits, counterexamples, and open problems

- **No finite fabric can be open-ended** (O-1). All claims of unbounded generativity require an infinite fabric, unbounded local alphabets/descriptions, or an external information source.
- **Causal depth vs volume:** O-2 bounds complexity by seed + depth + choices, not by event count. A finite-depth infinite-width fabric could in principle hold unboundedly complex *static* structures, but a single causal constructor cannot assemble them into one coherent output without unbounded depth or unbounded seed complexity.
- **Physical universality is a double-edged property:** it gives maximal constructibility but forbids permanent finite persistence (O-5). Thus “maximally controllable” is not the same as “good fabric for sustained computation.”
- **Order universality is not computation:** Droste’s universal causet (O-6) shows universal embeddability of causal orders can exist without any computational interpretation; conversely computational universality need not contain all causal orders.
- **Open:** (a) a genuinely asynchronous, coordinate-free intrinsic-universality construction (CGD assumes synchronous global rewriting on port graphs); (b) whether construction universality for causal fabrics implies intrinsic universality or vice versa; (c) exact necessary-and-sufficient conditions for genRAF-like generativity in causal fabrics; (d) a formal measure of “capability increase” that avoids trivial size growth and static/noisy rewards; (e) how protection/stability (O-5) can coexist with open causal access and constructibility.

---

## 7. Primary-source evidence (exact locations)

- **J. von Neumann**, *Theory of Self-Reproducing Automata*, ed. A. W. Burks, University of Illinois Press, 1966. Full text consulted via Internet Archive (`https://archive.org/details/theoryofselfrepr00vonn_0`). Key passages: §1.4–1.5 (general construction, linear array \(L\), universal construction schemes), pp. 111–118; §1.6 (self-reproduction, types \(E,EF\), copier \(B\), description vs active object), pp. 118–123, esp. §1.6.2.3 p. 121; §1.7.4.2 p. 130; §1.8 p. 131; Ch. 5 §5.2 universal constructor \(CU+(MC+L)\) p. 271; §5.3 pp. 286, 294.
- **N. Ollinger & G. Richard**, “Four states are enough!”, *Theoretical Computer Science* / preprint 2011. `https://richardg.users.greyc.fr/publis/Ollinger-Richard_2011.pdf`. Def. 1 (intrinsic universality, injective bulking) p. 3; Thm 2 (undecidability) p. 3; Thm 3 (2-state 2D universal CA) p. 3; Open Problem 2 (Rule 110) p. 4; Thm 7 (4-state 1D intrinsically universal CA, mixed bulking) p. 5.
- **M. Delorme, J. Mazoyer, N. Ollinger, G. Theyssier**, “Bulking II: Classifications of Cellular Automata,” arXiv:1001.5471v2 (2010). `https://arxiv.org/abs/1001.5471`. Defs. 2.1–2.3 §2.1; Def. 5.1 and Thm 5.1 (existence of strongly \(4_i\)-universal CA; intrinsic universality) p. 23; Thm 5.3 (not co-r.e.) p. 24; Thm 5.4 p. 24; Thm 5.5 and Cor. 5.1 (Turing-universal/P-complete but not \(4_m\)-universal) p. 26.
- **E. Goles, P.-E. Meunier, I. Rapaport, G. Theyssier**, “Communication Complexity and Intrinsic Universality in Cellular Automata,” arXiv:0912.1777v4 (2010). `https://arxiv.org/abs/0912.1777`. Simulation relation and Def. 6 §4.1 p. 10; Cor. 2 (necessary conditions) p. 16; Cor. 3 (no intrinsically universal expansive/linear/reversible CA) p. 16.
- **D. Janzing**, “Is there a physically universal cellular automaton or Hamiltonian?”, arXiv:1009.1720 (2010). `https://arxiv.org/abs/1009.1720`. Def. 4 (universal implementation of bijections) p. 6; Question 1 p. 7; Thm 2 (unstable configurations) p. 9; Thm 3 (no finite configuration lasts forever) p. 9.
- **V. Salo & I. Törmä**, “A One-Dimensional Physically Universal Cellular Automaton,” arXiv:1501.03988v2 (2015). `https://arxiv.org/abs/1501.03988`. Physical-universality definition §2 p. 2; Theorem 1 (effective physical universality, 16-state radius-2 reversible CA) §7; §8 open questions.
- **S. Martiel & B. Martin**, “Universality of Causal Graph Dynamics,” arXiv:1602.01352 (2016). `https://arxiv.org/abs/1602.01352`. Local rules/Defs. 1–2 §2; Thm 1 (hereditary universality) §3.1; Defs. 3–4 (intrinsic simulation/universality) §3.2 p. 8; Def. 5 (universal construction machine) §3.3 p. 9; §4 universal family; Thm 3 (uniformity) p. 19; Thm 4 (Rogers universal programming system) p. 20.
- **D. Doty, J. H. Lutz, M. J. Patitz, S. M. Summers, D. Woods**, “Intrinsic Universality in Self-Assembly,” STACS 2010 / preprint. `https://www.cs.ucdavis.edu/~doty/papers/iusa.pdf`. Representation function and simulation definition §2 pp. 3–4; Thm 3.1 (intrinsically universal tile set for locally consistent systems) p. 5.
- **M. Droste**, “Universal homogeneous causal sets,” arXiv:gr-qc/0510118 (2005). `https://arxiv.org/abs/gr-qc/0510118`. Thm 2.1 (existence/uniqueness of stem-universal homogeneous past-finite causet) p. 3; Prop. 2.9 (no universal countable causet) p. 9.
- **M. Steel & W. Hordijk**, “Tractable Models of Self-Sustaining Autocatalytic Networks,” arXiv:1801.03953v2 (2018). `https://arxiv.org/abs/1801.03953`. RAF definitions pp. 2–3; genRAF definition §3 p. 11; Thm 2 (maximal generative RAF; non-generative RAF examples) p. 13.
- **W. Banzhaf et al.**, “Defining and simulating open-ended novelty: requirements, guidelines, and challenges,” *Theory in Biosciences* 135:131–161 (2016). `https://www.cs.mun.ca/~banzhaf/papers/OEE_2016.pdf`. Taxonomy: variation / innovation / emergence; open-ended event/system — conclusions p. 153; examples and limits pp. 134–157.
- **E. Holloway & R. Marks**, “Observation of Unbounded Novelty in Evolutionary Algorithms is Unknowable,” ICAISC 2018, LNAI 10841, pp. 395–404. `https://robertmarks.org/REPRINTS/2018_Observation-of-Unbounded-Novelty.pdf`. Chaitin-incompleteness argument §3.4 pp. 401–402. (Cited only as an argument under stated consistency/axiom assumptions, not as a proof of a universal no-go.)
- **Stanford Encyclopedia of Philosophy**, “Recursive Functions,” §3.4. `https://plato.stanford.edu/entries/recursive-functions/`. Thm 3.5 (Kleene Recursion Theorem) and Cor. 3.2; \(s\)-\(m\)-\(n\) Theorem 3.1.
- **L. Schaeffer**, “A Physically Universal Cellular Automaton,” ECCC TR14-084 (2014). `https://eccc.weizmann.ac.il/report/2014/084/`. Existence of a 2D physically universal CA (reported and used by Salo & Törmä 2015, §1).

---

## 8. Residual risks / qualifications

- `[derived]` definitions and propositions above are proof sketches, not machine-checked or independently refereed; O-2 in particular depends on a fixed notion of “causal round” and on bounded neighborhood size/choice, which must be checked for non-local or unbounded-alphabet fabrics.
- The claim that intrinsic universality does not imply construction universality without causal openness is a counterexample to a *general implication* in the abstract model; it is not a claim about any specific CA. In concrete CAs, intrinsic universality plus an unbounded writable background plausibly yields constructive universality, but I did not verify an exact theorem.
- The interpretation of Janzing’s Thm 3 as an obstacle to “sustained organization” is mine; the theorem itself is about finite-region stability under a specific physical-universality definition.
- The genRAF analogy is from chemical reaction network theory and does not by itself assert anything about causal fabrics; it is used as a formal precedent for the global-compatibility/constructive-generativity gap.
- No claim of novelty is made for the core notions: intrinsic universality, construction universality, universal construction, self-reproduction, physical universality, cumulative RAFs, and genRAFs all have prior literature as cited. The synthesis into a causal-fabric ladder and the derived causal-volume bound are offered as this note’s contribution.
