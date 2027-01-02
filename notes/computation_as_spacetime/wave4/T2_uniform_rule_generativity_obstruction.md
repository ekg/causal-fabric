# Wave-4 T2 — Uniform Finite-Rule Generativity Obstruction

*Research-worker note, Wave 4. Strict 18-minute timebox. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE4_BRIEF.md`, and Wave-3 `T1_generativity_obstruction.md`, `T2_conflict_generativity.md`, `R1_falsification_generativity.md`. Only this file created; no other edits; no commit.*

## 0. Orientation record (per `AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question.** `DIRECTION.md` asks what a causal fabric must possess for *sustained, generative* organization rather than one-shot computation, persistence, copying, universal computation or noise. Wave-4 priority 1 asks whether a **uniform finite local rule** can generate unbounded progressive construction of genuinely new operational types, or whether bounded local alphabet/arity/rule description/interface/volume plus no external stream forces an obstruction.
2. **Alternatives tested.**
   - (i) Simultaneously bounded resources with deterministic uniform rule ⇒ finite global state/type space; eventual periodicity and strict finite type bounds (Theorems U0/U1).
   - (ii) Finite uniform rule with unbounded volume/interface and finite seed ⇒ unbounded *structural* and constructional types are possible (Rule 254, Rule 110, von Neumann constructor), but the description is finite so algorithmic innovation `GA` is zero (Theorem U2).
   - (iii) Free nondeterminism ⇒ an exact counterexample to an unconditional deterministic obstruction under Wave-3 T1's existential `GA`: a uniform binary-branching event scheme encodes every binary sequence as a possible configuration. This is a **selector loophole**; it fails conflict-robust/actual-history generativity, and a selected noncomputable branch is an external stream.
   - (iv) Explicit external incompressible stream plus uniform finite local rule and growing interface ⇒ `GA` is attained by an exact uniform event realization of W8 and by a declared oracle-boundary CA compilation (Theorem U3).
3. **Advance / boundary / failure.** Advance: the resource-indexed theorem is **true in deterministic/actual-history form, false in the unqualified existential form**, and the exact escaping/unbounded resource is identified in each case. Boundary: no theorem excludes unbounded *structural* types from a fixed finite CA, because Rule 254 and Rule 110 do it; what is excluded without a stream is unbounded *algorithmic* operational novelty (`ι>0`) and, under bounded static interface, unbounded distinct operational types at all. Failure would be treating an interface-growth, timing-encoding or nondeterministic-branching trick as new operational structure.
4. **Avoiding proxy progress.** The load-bearing content is the exact resource-indexed separation (U0/U1/U2/U3 plus the nondeterministic counterexample and the coding-trick ledger), not a theorem count or a laboratory score. The note deliberately reports the counterexample that refutes a too-strong reading of the target statement.
5. **Unresolved.** Whether an encoding-free (`e`-free) generativity invariant exists; whether a conflict-robust `GA` / actual-history semantics is the right intrinsic strengthening; and whether a hand-drawn (table-explicit, not universality-compiled) small uniform CA realizes U3 with bounded local alphabet and growing interface. No claim is made for a bounded interface without either a bounded horizon/timing semantics or a finite type set.

---

## 1. Carrier, resource tuple, and exact hypotheses

We use the classical-definite event-structure carrier of Wave-3 T1 (D1–D4) and specialize one sub-class to local rules.

**D-U (uniform local-rule fabric, ULRF).**
- A set of local states/labels \(\Gamma\), finite, \(q=|\Gamma|<\infty\).
- A finite set of sites or events with a **uniform local rule** of bounded interface/arity:
  - *Cellular automaton specialization*: sites \(\mathbb Z^d\) (or a line), synchronous update
    \[
      x_i(t+1)=f\big(x_{i+a_1}(t),\dots,x_{i+a_a}(t)\big),
    \]
    with finite neighborhood size \(a\) and a single \(f:\Gamma^a\to\Gamma\); \(L\) is the description length of \(f\) and the neighborhood offsets. (Synchronous update is an explicitly declared global-clock specialization, per program standards.)
  - *Rewriting/event specialization*: finite alphabet \(\Gamma\); finite set \(R\) of rewrite rules (bounded left-hand/right-hand length) or finite event labels and a finite local enabling schema, applied uniformly at every site/event. For events, no global clock is assumed; enabling is by preceding events.
- A **stream boundary** is an interface not governed by the local rule, supplying a sequence \(\xi=\xi_1\xi_2\cdots\) (boundary symbols or oracle-labelled events). A **finite description/seed** is a finite program or finite initial word of length \(L\); a computable infinite initial configuration is given by a finite program plus a computable rule.

**Resource tuple.**
\[
(q,\ a,\ L,\ m,\ V,\ h,\ \text{stream}),
\]
where \(q\) is local alphabet size; \(a\) local rule arity/neighborhood; \(L\) finite description length of rule + seed; \(m\) module interface arity (number of ports); \(V\) module support volume (number of events/cells in a designated module, or global simultaneous volume when stated); \(h\) observation horizon (if types include time/causal depth); and `stream` is either absent, a finite/computable description, or a noncomputable/unbounded external sequence. **The resources are not interchangeable; no bound transfers between them.**

**D-T (operational type; two readings).**
- **Static-port reading (Wave-3 T1 D2).** A module \(M\) has at most \(m\) input and output ports over \(\Gamma\). Its behavior is a relation
  \[
    \mathrm{Beh}(M)\subseteq \Gamma^{\le m}\times \Gamma^{\le m},
  \]
  and \(\tau(M)=[\mathrm{Beh}(M)]\). This is the reading used in T1 Theorem 1.
- **Timing/structural reading.** \(\tau(M)\) also records causal depth, response time, full intervention transcript, or the isomorphism class of the internal support. Then bounded \(m\) and \(q\) do **not** bound the number of types; \(h\) or \(V\) must be bounded to recover a finite bound.

**D-G (genuinely new, three labels).** Following T1 D3–D6, for a chain \(A_0\sqsubset A_1\sqsubset\cdots\) with pairwise distinct types \(\tau(A_i)\):
- **Weak/structural generativity** `CG`/`UA`: existence of strictly extending operational/structural types (T1 D4/D6), with no algorithmic condition.
- **Algorithmic generativity** `GA`: \(\iota=\liminf_n K(T_n)/n>0\), \(T_n=e(\tau(A_0))\#\cdots\#e(\tau(A_n))\), for a declared computable encoding \(e\) (T1 D5–D6).
- **Conflict-robust/actual-history generativity** is the requirement that every maximal configurational branch (or a specified actual history) has the property, not merely that some possible configuration does (T1 D8; T2 §2–3). This distinction is load-bearing in §4.

---

## 2. Resource-indexed obstruction theorems

### Theorem U0 (bounded local state and finite volume: eventual periodicity / finite types)

**Hypotheses.** \(\Gamma\) finite (\(q<\infty\)); one uniform deterministic local rule \(f\) (finite \(a\)); a bounded module support volume \(V<\infty\) (or finite global simultaneous volume \(V\)); no external stream; type determined by the local configuration on at most \(V\) sites (or by a bounded spacetime window \(h\)).

**Claim.** The number of local configurations on a module of volume \(V\) is at most \(q^V\). If the whole simultaneous fabric has volume \(V\), its deterministic orbit is eventually periodic: there are \(\mu,\lambda\) with \(\mu+\lambda\le q^V\) and \(x_{t+\lambda}=x_t\) for all \(t\ge\mu\). Hence the set of realized time-slice states and bounded-window operational types is finite; any progressive chain of pairwise distinct such types has length \(<q^V\). If types are support-isomorphism classes on \(\le V\) labelled events with binary causal and conflict relations, the count is at most
\[
q^V\,2^{2V^2}
\]
(Wave-3 T1 Corollary 1.1), so chain length is bounded by that number.

*Proof.* A function on a finite set of size at most \(q^V\) has orbit entering a cycle after at most \(q^V\) distinct iterates; or encode each labelled support injectively by \(V\) labels and two binary relations. \(\square\)

**Qualification (volume vs. causal past).** If the *global spatial* volume is bounded but the causal past of a module is allowed to grow without bound, a history-sensitive type can still have unbounded depth (e.g. a repeating clock with a distinguished stage count in the event DAG). Under the static-port or bounded-window reading the type space is finite; under the unbounded-history reading the bound does not apply. This is exactly the timing/coding qualification in §5.

### Theorem U1 (bounded interface + finite alphabet: finite operational types, even with an infinite uniform CA)

**Hypotheses.** \(q<\infty\), interface arity at most \(m<\infty\), and operational type is the static-port behavior relation on those ports (D-T static reading; T1 D2). No bound is placed on local arity \(a\), rule description \(L\), module volume \(V\), spatial extent, or elapsed time. An external stream may be present.

**Claim.**
\[
|\mathcal T|\le 2^{N_m^2},\qquad N_m=\sum_{j=0}^{m}q^j,
\]
because \(\mathrm{Beh}(M)\subseteq \Gamma^{\le m}\times\Gamma^{\le m}\). Consequently every progressive chain of pairwise distinct static-port operational types has length at most \(2^{N_m^2}\), regardless of whether the fabric is a finite CA, an infinite Rule-110 universe, a universal constructor, or a nondeterministic event structure. An external oracle can select a type; it cannot increase the finite set of static-port behavior types.

*Proof.* A relation on a set of size \(N_m\) is a subset of a set of size \(N_m^2\), so there are at most \(2^{N_m^2}\) relations. This is T1 Theorem 1, restated as a resource-indexed statement; uniform local rule assumptions are unnecessary. \(\square\)

**Consequence for "unbounded progressive construction".** If a uniform finite-rule fabric has an unbounded progressive chain of types that are **distinct as operational types** while \(q,a,L\) are bounded, then at least one of the following must fail:
1. interface arity \(m\) is bounded (growing ports / arity);
2. type is the static-port behavior relation (timing/causal-depth/structural type has unbounded horizon \(h\) or volume \(V\));
3. \(V\)/spatial extent is bounded (the chain uses unbounded internal structure);
4. the chain is restricted to a single deterministic computable history (if §3 U2 applies);
5. no stream/selector is present (if the new types are encoded by noncomputable choices).

This is the precise sense in which the target theorem is true: **bounded \(q,a,L,m\) and static type semantics alone already force a finite type space, with no uniformity hypothesis needed.** The "local rule" part only becomes substantive when \(m\) or type semantics are unbounded, where U2/U3 govern algorithmic novelty.

### Theorem U2 (finite-description algorithmic obstruction for uniform local rules)

**Hypotheses.** (i) A single finite program \(\pi\) of length \(L<\infty\) specifies the uniform local rule (finite \(q\), finite \(a\), finite rule table) and a finite initial seed (or a computable infinite initial configuration via a finite program); (ii) no external noncomputable stream is supplied; (iii) \(T_n\) is the prefix of pairwise distinct operational types along a determined history, encoded by a computable encoding \(e\); (iv) \(T_n\) is effectively presented in \(n\) (the fabric's type trace is computable from \(\pi\)).

**Claim.**
\[
K_U(T_n)\le L+K_U(n)+O(1)\le L+2\log n+O(1)
\]
for all \(n\), hence \(\limsup_n K(T_n)/n=0\) and \(\liminf_n K(T_n)/n=0\); `GA` fails. In particular, no fixed finite-rule CA with a finite seed—including Rule 110, Life, and every computable universal constructor—has `GA`, no matter how large its spatial extent, interface or causal depth grows. For a radius-\(a\) CA with finite seed \(s\), the time-\(t\) light cone contains only finitely many sites; its state satisfies
\[
K(\text{state}_t)\le K(f)+K(s)+2\log t+O(1),
\]
and any type that is a computable function of the time-\(t\) accessible state obeys the same bound.

*Proof.* A universal machine with \(\pi\) and a self-delimiting code of \(n\) simulates the local rule from the seed to stage \(n\), applies the computable encoding \(e\), and prints \(T_n\). The program length is \(L+K(n)+O(1)\). Take the shortest description. For the light-cone statement, the state at time \(t\) is a computable function of \(f,s,t\) (each cell at distance \(\le at\) depends on at most \(2at+1\) seed cells), so the same description constructs it. \(\square\)

**Corollary U2.1 (finite description vs. unbounded structure).** Unbounded volume and interface do **not** by themselves defeat U2. A fixed finite rule from a finite seed can generate unbounded structural types (Rule 254) and even universal computation/construction (Rule 110; von Neumann's constructor with a finite tape description), but the resulting type trace is computable from a finite description and has \(\iota=0\). If the rule description \(L\) is allowed to grow with the stage, or the seed/tape contains a noncomputable infinite sequence, U2's hypothesis fails—those are external-description/external-stream resources, not a uniform finite rule.

**Qualification for nondeterminism.** U2 assumes a determined history or a selector computable from \(\pi\). A nondeterministic uniform rule with no selector does not define a unique \(T_n\); if one existentially chooses a configuration, §4 gives a counterexample. If a noncomputable branch is chosen, the choice sequence is an external stream in the sense of U3.

### Corollary U2.2 (von Neumann constructor is not an escape)

A uniform finite-rule universal constructor exists: von Neumann's 29-state 2D cellular automaton has a deterministic transition function the same at every cell, a universal computer, and a universal constructor that reads a finite description \(D(M)\) from its tape and builds the described initially quiescent automaton; self-reproduction is the special case where the description is \(D(M)\) itself (Burks 1969, §§3, 9–10, pp. 10, 35–42; von Neumann 1966). The target description and tape contents are finite external data; one fixed constructor plus one fixed finite description has finite total description length, so U2 applies to every fixed finite construction history. If the tape is replaced by an arbitrary infinite noncomputable sequence, the tape is an external stream, not a finite uniform rule. Universal construction therefore establishes unbounded *structural* generativity from a finite input, not `GA`.

---

## 3. Exact constructions: what a uniform finite rule can and cannot do without a stream

### C1. Rule 254 — exact finite uniform CA with unbounded structural type (weak, not algorithmic)

Take the one-dimensional binary CA on \(\mathbb Z\) with radius \(a=3\), \(q=2\), and boolean rule
\[
f(x_{i-1},x_i,x_{i+1})=x_{i-1}\lor x_i\lor x_{i+1},
\]
i.e. Wolfram Rule 254: \(000\mapsto0\), all other seven triples \(\mapsto1\). Rule description \(L\) is an 8-entry table. Start from the finite seed with a single \(1\) at site \(0\) and all other cells \(0\).

*Exact evolution.* By induction, at time \(t\) the configuration is the finite block \(\{ -t,\dots,t\}\) of \(1\)s and \(0\) elsewhere. The block length is \(2t+1\). The support isomorphism class (size, boundary, causal past of the rightmost event) differs for every \(t\); the module has unbounded interface/volume. Hence a fixed finite uniform rule with a finite seed has an unbounded progressive chain of **structural types** if structural support type is counted.

*Static operational type.* On any fixed set of \(\le m\) ports, the behavior relation is the constant all-1 function (or the trivial restricted behavior); it takes only finitely many values. Thus C1 does **not** contradict U1, and its type trace is computable from \((t)\), so \(\iota=0\) and it fails `GA`. It is the cleanest exact counterexample to "a finite uniform local rule cannot generate unbounded structure without an external stream"; it also shows why "new type" must be defined semantically, not as a new block size.

### C2. Rule 110 — exact uniform universal CA with unbounded construction, still zero `GA`

Cook (2004) proves that the one-dimensional binary CA Rule 110 (\(q=2\), radius \(a=3\), eight-entry rule table, same \(F\) as in §1) is computationally universal: it simulates cyclic tag systems, which simulate 2-tag systems, which simulate Turing machines (Cook 2004, §1 p. 1, §2 pp. 2–11, §4 p. 37). The program/data are encoded in a finite middle segment; the left and right tails are a fixed repeating pattern (Cook 2004, p. 11, p. 37; Neary–Woods 2006, pp. 1–2 and footnote 3 note the repeated-word convention). From a finite seed plus that fixed periodic background, a fixed finite Rule 110 fabric can simulate any Turing machine and therefore can execute a finite program that constructs modules of unbounded size/interface (e.g. stage \(n\) writes a module with \(n\) ports and a fresh readout); the type trace is computable from the fixed program and \(n\), so U2 gives \(\iota=0\) and `GA` fails.

Thus Rule 110 supplies a second exact counterexample to any claim that a uniform finite rule cannot sustain unbounded constructional/structural progress; it does **not** supply "genuinely new" algorithmic types. The background plus finite program is a finite description, not an external stream. (This is the distinction between *computational universality*—running any program supplied in the initial condition—and *intrinsic open-ended generativity*; Cook's p. 2 explicitly says the data/program must be encoded and decoded, and p. 11 says any program is encoded on the tape while the flanking pattern is fixed. Intrinsic universality is a different, stronger property and is not claimed here.)

### C3. Exact uniform event realization of the W8 oracle tower (escape with an external stream)

Let \(\Gamma=\{0,1\}\) be the label alphabet and let
\[
E=\{e_1,e_2,\dots\},\qquad \mathrm{Con}=\mathrm{Fin}(E)\ \text{(conflict-free)},
\]
with enabling: \(e_1\) has no predecessor (root-enabled); for every \(n\ge1\), \(e_{n+1}\) is enabled by \(\{e_n\}\) and by nothing else. This is a **uniform** finite local enabling scheme: at every stage the same one-predecessor/one-successor pattern applies, the label alphabet is finite, and the rule description is finite (one schema). Let an external source assign label \(\ell(e_n)=\xi_n\in\{0,1\}\), where \(\xi\) is a binary stream.

Define module \(A_n\) to be the causal past of \(e_{n+1}\) (events \(e_1,\dots,e_{n+1}\)) together with \(n+1\) output ports \(p_1,\dots,p_{n+1}\) attached to the respective events, and let \(\tau(A_n)\) be the constant output vector \((\xi_1,\dots,\xi_{n+1})\) (alternatively the singleton behavior relation on those growing ports). Then \(A_n\sqsubset A_{n+1}\): the new event \(e_{n+1}\) is causally downstream of \(A_n\), is enabled by it, and adds a fresh output coordinate; an intervention on \(A_n\) changes the old prefix coordinates of \(A_{n+1}\). The chain in the single configuration \(x=E\) gives `CG` and `UA`.

Choose \(\xi\) prefix-incompressible: \(K(\xi\!\upharpoonright\!m)\ge m-O(1)\) for all \(m\) (existence by the standard counting argument; T1 Theorem 3). Let \(e\) encode \(\tau(A_n)\) as the prefix with an arity marker. Since \(\tau(A_n)\) is recoverable from \(T_n\) and \(\xi\!\upharpoonright\!(n+1)\) from \(\tau(A_n)\),
\[
K(T_n)\ge K(\xi\!\upharpoonright\!(n+1))-O(1)\ge n-O(1),
\]
so \(\iota\ge1>0\) and `GA` holds. This is W8 (T1 Theorem 3) with all \(n\)-indexed hand-coding removed: the local enabling rule is finite and uniform, the local alphabet is two symbols, and the only non-finite resource is the externally supplied label stream (plus unbounded interface/volume). If the same scheme is run with a computable \(\xi\) (e.g. all 0s or parity), `CG`/`UA` remain but \(\iota=0\), recovering the preprogrammed tower boundary W5/W7.

*Uniform CA/rewriting version.* Fix any standard compilation of a finite-state head-and-tape machine to a uniform radius-1 CA, and compose it with Cook's Rule 110 universal simulation (Cook 2004, §§2–4). Let the simulated head read one boundary oracle symbol per stage from a boundary port not governed by the local rule, append it to a growing record, and signal the next stage. The resulting local rule has finite \(q,a,L\); the boundary stream is external; the same prefix chain is realized with growing interface/volume. This is an **explicit declared oracle-boundary architecture**, not a hand-drawn transition table; the event construction C3 is the exact table-free witness. (If a finite *closed* CA—no boundary port—is insisted on, the stream must be written into an infinite initial configuration; that is an unbounded external structure, not a finite uniform rule with no stream.)

### C4. The nondeterministic selector counterexample (refutes an unconditional existential obstruction)

Let \(\Gamma=\{0,1\}\). Define the uniform binary-tree event structure:
- events are finite words \(w\in\{0,1\}^{<\omega}\), with the empty word \(r\) the root;
- enabling: \(w b\) is enabled by \(\{w\}\) for \(b\in\{0,1\}\);
- conflict: events \(w0\) and \(w1\) conflict, and any event extending \(w0\) conflicts with any event extending \(w1\);
- label \(\ell(wb)=b\).

The local rule is finite and uniform: "every event has two possible extensions labelled 0 and 1; sibling extensions conflict; enabling is by the parent." No external oracle is supplied. Every maximal configuration is an infinite binary path \(p\in\{0,1\}^{\mathbb N}\). For an incompressible path \(p\), let \(A_n\) be the causal past of the prefix \(p\!\upharpoonright\!n\) plus \(n\) ports carrying the prefix. Then \(A_0\sqsubset A_1\sqsubset\cdots\) and \(K(T_n)\ge n-O(1)\). Under Wave-3 T1's **existential** D6 (`GA` iff there exists a configuration containing an infinite progressive chain with \(\iota>0\)), this finite-rule, no-explicit-oracle fabric has `GA`!

This is the exact escape that makes the unqualified resource statement false:
- It uses free nondeterminism as an implicit selector; the selected path is not generated by the local rule—an actual infinite path requires choosing one branch at every stage, and if the path is noncomputable, the choice sequence is an external stream in all but name.
- It has unbounded interface/volume; with \(m,V\) bounded the type space is finite by U1/U0 and the counterexample disappears.
- It does **not** satisfy an actual-history/conflict-robust reading: the all-zero branch is a maximal configuration with computable type trace \(\iota=0\); `GA` holds only on some configurations. T1 §6.1 already flags this: conflict-robust `GA` requires incompressibility on every cofinal branch or unbounded description across branches. The binary tree is a counterexample to plain existential `GA` but not to conflict-robust `GA`, and it shows that plain existential `GA` does not by itself exclude possibility inflation.

**Therefore the exact no-go statement must choose a semantics:** (a) deterministic/actual-history semantics, or conflict-robust quantification over maximal branches, yields the obstruction U2; (b) plain existential semantics admits the finite nondeterministic tree, so the no-go is false unless one declares free branching an external selector.

---

## 4. Resource ledger: what is proven, what is refuted, what is a coding trick

| Resource setting | Type semantics | Result | Exact witness / theorem |
|---|---|---|---|
| \(q,a,L,m,V<\infty\), deterministic, no stream | static or bounded-window | finite state/types; eventually periodic; chain length \(\le \min(q^V,2^{N_m^2})\) | U0, U1 |
| \(q,a,L,m<\infty\), \(V=\infty\), deterministic, no stream | static ports | finite types \(\le 2^{N_m^2}\); no unbounded chain | U1 (uniformity not needed) |
| \(q,a,L,m<\infty\), \(V=\infty\), deterministic, no stream | structural/timing | unbounded structural types possible; `CG`/`UA` yes, `GA` no (\(\iota=0\)) | C1 Rule 254; C2 Rule 110; U2 |
| \(q,a,L<\infty\), \(m,V=\infty\), deterministic, finite seed | full growing-interface operations | unbounded types and universal construction possible; `GA` no | C2 Rule 110; von Neumann constructor; U2 |
| \(q,a,L<\infty\), \(m,V=\infty\), **nondeterministic/free branching**, no oracle | full growing-interface operations | plain existential `GA` yes; conflict-robust `GA` no | C4 binary tree |
| \(q,a,L<\infty\), \(m,V=\infty\), explicit incompressible stream | full growing-interface operations | `GA` yes; `CG`/`UA`; escape | C3 uniform event W8; oracle-boundary CA via Rule 110 |
| \(q,a,L,m<\infty\), incompressible stream, finite \(V/h\) | static ports | finite types; oracle picks one, no unbounded chain | U1 (stream cannot beat finite relation count) |
| \(q\) unbounded, or \(L\) grows with \(n\) | any | finite-description bound fails by construction; this is external description, not a fixed uniform rule | U2 counter-positive |
| type encoding \(e\) noncomputable / undecidable equivalence | any | `GA` undefined or encoding-relative; no invariant claim | T1 A3 qualification |

**Coding-trick ledger (all are real mathematical effects; none is a counterexample to the correctly indexed theorem):**

1. **Growing interface/arity (\(m\to\infty\)).** Encode the \(n\)-bit prefix on \(n\) ports (C3), or a stage-\(n\) module as an \(n\)-port device (C2). This escapes U1's \(2^{N_m^2}\) bound by making \(m\) unbounded; it does not escape U2 without a stream.
2. **Timing/causal-depth encoding (\(h\to\infty\)).** Encode a counter or delay in the causal depth of one port while keeping port alphabet/arity fixed. The static-port type set of U1 remains finite; the full timing type set is infinite. U2 still gives \(\iota=0\) if the depth schedule is computable from a finite description; a noncomputable depth schedule is a stream.
3. **Structural/unary gadget growth (\(V\to\infty\)).** Rule 254 grows a block of length \(2t+1\); Rule 110 and systematic constructive programs build larger modules. This is genuine weak/structural generativity, but it is not `GA` (U2) and its static behavior may not change at all (C1).
4. **Preprogrammed tower / finite description.** A finite program or finite tape description can compute a distinct type at every stage (`W5`/`W7`; von Neumann's \(D(M)\)); \(K(T_n)\le L+2\log n+O(1)\), so \(\iota=0\). "Every stage has a new type" does not imply positive innovation rate.
5. **Nondeterministic selection.** The binary tree C4 shows free branching can supply an incompressible path existentially without an oracle; this is possibility inflation, excluded by actual-history/conflict-robust semantics or treated as an implicit stream. Conversely, a deterministic finite rule has no such branch.
6. **Noncomputable/arbitrary infinite initial configuration.** Putting an arbitrary sequence on the initial tape is an unbounded external structure; it is not a finite seed. The resulting oracle-boundary CA is an escape (C3/§3) but violates "no external stream."
7. **Re-encoding / noncomputable \(e\), or defining type as full causal history.** `GA` depends on a declared computable encoding and equivalence (T1 A3); if \(e\) or equivalence is uncomputable, no invariant claim is made. Counting full history as "operational type" without a bounded observation semantics makes the finite-interface bound inapplicable by definition, not by a local-rule mechanism.
8. **Universality confusion.** Rule 110 is computationally universal (given a program encoded in the initial tape); it is not intrinsically universal and does not generate new programs from nothing (Cook 2004, p. 2; Neary–Woods 2006, fn. 3). Universal construction (von Neumann) likewise consumes a finite description; neither yields `GA` from a fixed finite description.

---

## 5. Literature and primary-source ledger

*All items below are external; inherited Wave-3 reads are marked as inherited. No novelty is claimed for the ingredients. The note's contribution is the resource-indexed unification of U0–U3, the explicit Rule-254 and binary-tree counterexamples, and the exact statement of the nondeterministic loophole.*

- **[P, primary PDF fetched/read] M. Cook, "Universality in Elementary Cellular Automata," *Complex Systems* 15(1) (2004) 1–40. DOI 10.25088/ComplexSystems.15.1.1. URL: `https://content.wolfram.com/uploads/sites/13/2018/02/15-1-1.pdf`.** Read: p. 1 states Rule 110 is a 1D binary CA, cells \(C_i\in\{0,1\}\), synchronous update \(C_i'=F(C_i-1,C_i,C_{i+1})\) with the 8-entry table, and the purpose is to prove universality; p. 2 states a universal system can run any program but "the data for the program must be encoded in some form that the system can use" and requires a compiler/encoder/decoder; p. 11 states the program can be encoded "in just the tape data portion of the initial arrangement, while always using a fixed repeating pattern on the right and on the left"; p. 37 (§4.6) summarizes undecidable questions given a fixed repeating pattern and a finite initial condition. Relevance: exact finite uniform rule with unbounded structural/computational generativity; fixed program/background is a finite description, so U2 applies and `GA` fails. Neary–Woods note (p. 2, fn. 3) confirms Cook's universal machines use infinitely repeated words as blank tape, and our reading of Cook p. 11 matches.

- **[P, primary PDF fetched/read] A. W. Burks, "Von Neumann's Self-Reproducing Automata," University of Michigan Computer and Communication Sciences Department Technical Report 08226-11-T (June 1969), 113 pp. URL: `https://fab.cba.mit.edu/classes/MAS.865/topics/self_replication/Burks.pdf`.** Read: §2 pp. 7–8 defines a cellular automaton system by a finite list of states, a distinguished blank state, and a **uniform** transition function \(f\) same over the whole space (synchronous time); §3 pp. 10–11 specifies von Neumann's 2D square-cell 29-state system with a deterministic transition function "the same for every cell"; §7 pp. 23–24 defines finite cellular automata with boundary inputs/outputs; §9 p. 35 states that for any Turing machine (hence a universal one) there is an initially quiescent automaton in the 29-state system performing the same computation, and calls the space "logically universal"; §10 pp. 35–42 defines the universal constructor: a tape unit stores an external encoded description \(D(M)\) of a target initially quiescent automaton, the tape control "reads the description from the tape and transmits it to the construction control," and the construction arm builds \(M\); p. 41 states the construction-universality result (for each quiescent \(M\) with tape contents \(T(M)\) and coded description \(D(M)\), \(M\) constructs \(M\), attaches a tape with \(T(M)\), and activates it); pp. 41–42 obtain self-reproduction by putting `period D(M) square` on the tape. p. 54 remarks that without the "relatively small number of states" requirement the problem is easily solved by placing a general-purpose computer in each cell (so "finite local rule" alone is weak; the substantive resource is description/interface). Relevance: fixed finite uniform rule + finite target description gives universal construction, but the description is external finite data; U2 applies to every fixed finite construction history and U2.1 rules out `GA`.

- **[P, primary fetched/read; book 1966] J. von Neumann, *Theory of Self-Reproducing Automata*, ed. and completed by A. W. Burks, University of Illinois Press, Urbana/London, 1966.** The scanned copy at `https://fab.cba.mit.edu/classes/862.16/notes/computation/vonNeumann-1966.pdf` (204 pp.) was not text-extractable in this timebox; the exact 29-state/universal-constructor/self-reproduction statements above are taken from Burks's 1969 report, which the report states uses figures and text from the 1966 book. The book is cited as the original venue for the 29-state constructor; any page-specific claim to the 1966 book is **not** independently verified here beyond the Burks report.

- **[P, primary HTML fetched/read] S. Hernández-Orozco, F. Hernández-Quiroz, H. Zenil, "Undecidability and Irreducibility Conditions for Open-Ended Evolution and Emergence," *Artificial Life* 24(1) (2018) 56–70; arXiv:1606.01810v4 (2016), DOI 10.48550/arXiv.1606.01810; accepted ALife XV 2016. URL `https://arxiv.org/abs/1606.01810`, HTML `https://arxiv.org/html/1606.01810v4`.** Read: §1.3 defines a computable deterministic dynamical system \(M_{t+1}=S(M_0,t)\) with computable \(S\) and computable \(M_0\); §1.4 Def. 2 defines strong OEE; Eq. (4) (and §2.1) gives
  \[
  K(S(M_0,t))\le K(S)+K(M_0)+K(t)+O(1),
  \]
  so state complexity is bounded by description + time index; Theorem 5 (Time Complexity Stability) states \(|K(M_t)-K(t)|\le c\) for fixed computable systems (with the HTML's stated quantifiers); abstract states "decidability imposes absolute limits to the stable growth of complexity in computable dynamical systems" and "(strong) open-ended evolution must be undecidable." Relevance: independent primary corroboration of U2's finite-description bound and the finite-seed CA light-cone bound. Note the authors' Eq. (4) is exactly the "finite program + time" form; their framework is for computable dynamical systems, not uniform local rules specifically, and they explicitly note finite-state cases are studied by Adams et al.

- **[A, abstract/search only; not relied on for a theorem] A. M. Adams, H. Zenil, P. C. W. Davies et al., "Formal Definitions of Unbounded Evolution and Innovation Reveal Universal Mechanisms for Open-Ended Evolution in Dynamical Systems," *Scientific Reports* 7 (2017), PMC5430523, DOI 10.1038/s41598-017-00810-8.** PMC page was JavaScript-rendered and could not be fetched; search-result snippets describe a finite-deterministic Poincaré-recurrence bound and state that finite bounded deterministic systems cannot support unbounded innovation. Treated as a lead only; no theorem number/hypothesis is used. U0's finite-orbit argument is proved directly.

- **[P inherited from Wave-3 T1 primary read] B. Banzhaf et al. (2016), "Defining and simulating open-ended novelty: requirements, guidelines, and challenges," *Theory in Biosciences* 135:131–161, DOI 10.1007/s12064-016-0229-7.** T1 verified p. 141 ("Open-endedness is the continual generation of novelty"; "novelty/OE identified is relative to some model and meta-model"), pp. 142–143 (Type-1 innovation/Type-2 emergence; "A continual production of novelty would require physical systems that are unbounded in space, time, and combinatorial possibilities"), and p. 144 (conjecture that a finite discrete system cannot be theoretically open-ended). Inherited; not re-fetched here.

- **[P inherited from Wave-3 T1 primary read] B. Corominas-Murtra, L. F. Seoane, R. Solé (2018), "Zipf's law, unbounded complexity and open-ended evolution," *J. R. Soc. Interface* 15(149):20180395, DOI 10.1098/rsif.2018.0395.** T1 verified Axioms 3.1–3.3 and the summary that open-endedness implies the describing algorithm's size does not converge, "even if every evolutionary stage accepts a finite algorithm as a description, the evolutionary path is asymptotically uncomputable." Inherited; not re-fetched here.

- **[P, primary PDF fetched/read] T. Neary and D. Woods, "P-completeness of cellular automaton Rule 110," BCRI preprint 04/2006 (April 2006), 12 pp.; later *Automata, Languages and Programming* (ICALP 2006), LNCS 4051, pp. 132–143. URL: `https://dna.hamilton.ie/assets/dw/NearyWoodsBCRI-04-06.pdf`.** Read: p. 1 Definition 1 (Rule 110 prediction) and Theorem 1 ("Rule 110 prediction is logspace complete for P"); pp. 1–2 describe simulations Turing machine → clockwise TM → cyclic tag system → Rule 110 and note Cook's construction; p. 2 footnote 3 records that Cook's small universal Turing machines use an infinitely repeated word to the left and another to the right as blank tape, with program encoded in a repeated word. Relevance: confirms Rule 110 is an efficient finite-rule universal simulator and that its initial conditions include fixed repeating background; reinforces that universality is input/program-driven, not an oracle-free generator.

- **[Internal] Wave-3 `T1_generativity_obstruction.md` (D1–D9, Thms 1–4, Cor. 2.1, W5/W7/W8); `T2_conflict_generativity.md` (Regime B, directed-union closure, C4-like branching caveat; `CBG`/`CG_∃max`/`CG_∀max`); `R1_falsification_generativity.md` (finite-horizon proxy; scalar `S8` failure; finite-state `h≤N_types+1` control result).** Internal reports, not external primary evidence; used for definitions and for preserving the Wave-3 qualifications.

**Novelty assessment.** The ingredients are prior: finite type bounds (T1 Thm 1/Cor. 1.1), finite-description algorithmic bound (T1 Thm 2; Hernández-Orozco et al. Eq. (4); Banzhaf/Corominas-Murtra inherited), Rule 110 universality (Cook 2004), von Neumann universal construction (1966/Burks 1969), nondeterministic conflict/branching caveats (T2). The present note's additions are: (a) the exact resource-indexed statement U0/U1/U2/U3 with the uniform-rule specializations; (b) the explicit Rule-254 and Rule-110 no-stream counterexamples separating weak structural generativity from `GA`; (c) the exact uniform-event W8 realization with oracle boundary; (d) the binary-tree counterexample showing the unqualified existential no-go is false, and its resolution as a selector/coding trick. No broad literature-first claim is made.

---

## 6. Residual risks, open problems, and manifest

- **Main result.** For deterministic uniform finite-rule fabrics with a finite description and no external stream, `GA` is impossible (`K(T_n)≤L+2log n+O(1)`), and with bounded static interface/finite volume the type set is finite (U0/U1). Unbounded structural/constructional progress is nevertheless possible from a finite finite-rule seed (Rule 254; Rule 110; von Neumann constructor), so the theorem must be phrased in terms of operational/algorithmic type, not mere structural novelty. An explicit uniform event construction realizes `GA` only by paying with an external incompressible label stream plus unbounded interface/volume. A free-nondeterministic binary tree gives plain existential `GA` with no oracle, so the no-go is false without a determinism/actual-history/conflict-robust condition.
- **Risk 1 (equivalence/encoding dependence).** `GA` depends on a declared computable type encoding \(e\) and on operational equivalence; U1's finite bound depends on the static-port reading. Neither is encoding-free or intrinsic; T1 A3 remains open. A noncomputable encoding can shift \(K\).
- **Risk 2 (state vs. history).** U0's finite bound applies to bounded-window/static types and finite simultaneous volume; history-sensitive or timing-sensitive types can be unbounded even in a finite periodic state space. U1 assumes static-port behavior. The note states both readings; an unqualified "operational type" claim would equivocate.
- **Risk 3 (CA realization granularity).** C3's event construction is fully uniform and exact; the CA/rewriting version is an oracle-boundary compilation via Rule 110 universality, not a hand-enumerated local transition table. A table-explicit small CA with bounded q,a and oracle boundary is a constructive target (open implementation item), though its existence follows from the cited universal-simulation architecture.
- **Risk 4 (nondeterminism).** The binary-tree C4 is an exact counterexample to plain existential `GA`. Whether conflict-robust `GA` (every maximal branch) or actual-history semantics is the right intrinsic predicate is a semantic choice; T1 D8 only defines conflict-robust `CG`, and T2's `CBG`/`CG_∃max`/`CG_∀max` distinctions are relevant but do not settle `GA`.
- **Risk 5 (literature).** Cook, Burks, Neary–Woods, and Hernández-Orozco et al. were fetched and read at the stated locations. The 1966 von Neumann book PDF was not text-extractable; page-specific assertions are from Burks 1969 and flagged. Adams et al. was abstract/search-only and not used for a theorem. Banzhaf and Corominas-Murtra are inherited Wave-3 primary reads, not re-fetched in this timebox. No novelty claim is made for the component ideas.
- **Changed files.** Created `notes/computation_as_spacetime/wave4/T2_uniform_rule_generativity_obstruction.md`; no other file modified; no commit.
- **Validation.** Hand proofs only; no code or Lean run in this timebox. The finite cardinalities in U0/U1 and the Rule-254 growth induction are elementary. The binary-tree and uniform-event constructions are exact finite local schemata.
