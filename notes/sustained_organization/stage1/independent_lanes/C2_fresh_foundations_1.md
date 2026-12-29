# Sustained generative computation: a fresh foundations note

## Scope

This is an independent conceptual and mathematical note. It makes no empirical claim about any particular system and relies on no repository artifact. The question is what the existence of sustained, generative computation demands of a world, how to discover persistence and generation, and which structures survive a change of realization.

The central proposal is that three properties are routinely conflated: persistence of an organization, endogenous generation of new structure, and computation in the sense of counterfactually effective mediation. Once they are separated, most proposed necessities either become conditional on an architecture or reduce to the behavioral quotient of a chosen interface.

## 1. Minimal mathematical setting

Let a world be a transition system with ports:

    W = (X, U, Y, K, h)

where X is the set of internal states, U is a set of boundary interventions or inputs, Y is a set of boundary observations, K(x,u) is a nonempty set of possible next states or a probability kernel on X, and h: X -> Y.

A deterministic world is the special case K(x,u) = {f(x,u)}. An open world has an environment E coupled through U and Y; a closed world has U and Y trivial or fixed. A region R is a subset of degrees of freedom together with its boundary ports. What counts as the state of R is already a modeling choice, not a discovery.

A computation specification is a port-labeled transition system

    C = (S, U, Y, delta, lambda)

with delta: S x U -> S (or a relation/kernel) and lambda: S -> Y. A realization of C in W is a simulation relation M subset S x X such that:

1. for every (s,x) in M, lambda(s) = h(x);
2. for every u and every (s,x) in M, the counterpart of delta(s,u) is contained in K(x,u);
3. internal states outside M may be arbitrary hidden scaffolding.

A computation is not a trajectory. It is a whole family of counterfactual transitions indexed by the actions or inputs at the ports. A single successful run proves almost nothing about computation.

Define two states x, x' to be behaviorally equivalent when every finite experiment with the same input policy produces the same observation law. The quotient by this relation is the causal-state quotient Q(W), the canonical interface-relative behavioral structure. If the world is deterministic and noiseless, Q(W) is the Myhill-Nerode residual quotient of the input-output behavior.

Organization, for present purposes, is an equivalence class of port-preserving causal structures, not a list of named parts. It is the conditional dependence pattern of outputs on inputs and on internal history that is invariant under state relabeling, replication of redundant states, and other declared gauge changes. A realization map from C to W is what connects an abstract organization to physics.

For stochastic worlds, equivalence should compare laws of finite experiments, not single outcomes. For noisy worlds, any claimed computation must be defined relative to an accepted error criterion; otherwise metastable or accidental behavior is indistinguishable from noise.

## 2. Three notions that must be defined separately

**Persistence.** Let K_viable be a nonempty set of states representing an organization. Weak persistence is existence of an infinite trajectory staying in K_viable. Robust persistence requires a policy or feedback law such that for every x in K_viable, under the specified perturbation or noise model, a continuation stays in K_viable with acceptable probability or for all allowed perturbations. An orbit that survives only on a measure-zero set is not robust persistence. An attractor can persist without computing anything.

**Endogenous generativity.** Fix the exogenous input policy, or condition on the environmental stream. Generativity is not the production of unpredictable output, because noise also does that. It is the unbounded creation or accumulation of distinguishable, nonredundant internal records or structures whose later counterfactual influence is nonzero and whose content is not copied from the current input or already encoded in the initial state. Operationally, one can track the number of pairwise distinguishable residual behaviors reachable over time under a fixed input policy; if it remains bounded, every future distinction is ultimately recycled or imported. If it grows without bound, the world is generating new causal structure, not merely replaying a finite cycle.

This definition makes universality neither necessary nor sufficient. A simple unbounded counter generates new records but is not universal. A universal machine whose accessible workspace is bounded and whose program is fixed will eventually become periodic; its universality is a capacity statement about programs that fit, not a licence for endless generation.

**Computation as mediation.** A computational organization must contain at least one memory-bearing mediator: two circumstances with the same present boundary input and same present output, but different admissible internal records, must yield different future input-output responses under some intervention. This is a counterfactual and intervention requirement. It separates a memory-mediated rule from a direct input-output lookup, a passive medium, and an observer's after-the-fact interpretation.

The rule need not be stored in a localized symbol table. It may reside in fixed constraints, in an initial condition, in a dynamical law, or in the environment. What is required is that the rule is stable enough to support counterfactual transitions and is not merely an arbitrary label attached to whatever the system happens to do.

## 3. Impossibility and underdetermination candidates

**Finite-closed no-novelty theorem (conditional on discrete finite state).** If X is finite and the dynamics is closed and deterministic, then the trajectory from any x_0 satisfies x_{t+p} = x_t for some transient T and period p, with T + p <= |X|. Hence every state function h(x_t) is eventually periodic, the reachable-state set saturates, and the number of distinguishable causal states is bounded. No finite closed deterministic world can sustain endless endogenous generation.

The same conclusion holds for a finite nondeterministic world if "generation" is measured by reachable-state or accessible-record growth: the class of reachable subsets is finite and stabilizes. Endless unpredictable output in a stochastic finite world comes from ongoing randomness, not from an expanding organization. The randomness is an external or stochastic source unless the world supplies a nonstationary generator whose own structure must be explained.

**Resource accounting lemma.** For a closed deterministic world, the entire future is determined by x_0 and the transition law, so the description length of any produced record is bounded by the description of initial state plus law plus time to find it. For an open world, the future is determined by x_0, the law, and the environmental input stream. There is no free creation of Shannon information. Generative computation must therefore mean the production of new *organization* from existing information and constraints, plus either unbounded storage or continued throughput. If one requires genuinely new information, one must posit an open world, an infinite-precision state, or an exogenous stochastic source.

**Continuous-state caveat.** If X is uncountable or has unbounded precision, the pigeonhole argument disappears. A finite-looking region can then encode infinitely many distinctions and appear generatively infinite. But exact readout of a continuum requires infinite signal-to-noise ratio and an interface that distinguishes uncountably many values. Whether such states count as physical degrees of freedom is a separate assumption; for finite-precision observers, effective state-space cardinality returns.

**Exact-realization underdetermination.** For any finite input-output behavior, a lookup table indexed by experiment history is a realization, provided its size is unconstrained. A recurrent circuit, a delayed table, and an interpreter can all realize the same behavior. Therefore no internal topology, locality pattern, or named mechanism is necessary across all realizations of a behavior. The only immediate invariant is the behavioral quotient Q(W), and even that is relative to the chosen ports and the chosen exactness/noise criterion.

**Finite-evidence underdetermination.** Every finite experiment is consistent both with a finite lookup system and with a larger system that will become generative beyond the observed horizon. Claiming the existence of unbounded generativity or universality from finite observations alone is therefore unjustified. One needs a model class, a growth proof, an embedded simulation certificate, or an assumption of unbounded capacity. For arbitrary programs, deciding universality or unboundedness is in general undecidable, so no universal effective black-box test can exist.

**Interface relativity.** The causal-state quotient depends on what is treated as input, output, and boundary. Moving a distinction across the boundary can turn a memory into an external input, or turn an environment-supplied correlation into an apparent internal computation. Bundling ports can identify distinct behaviors; splitting them can manufacture distinctions. Claims of necessary structure must state the interface and the allowed gauge operations.

**Necessity is relative to a resource class.** Under unrestricted realizations, only the minimal behavioral quotient is necessary. If one restricts to bounded-degree local interactions, bounded per-node memory, bounded latency, or no external oracle, then communication, routing, workspace volume, and spatial distribution become necessary lower bounds. Those necessities are theorems about the restricted architecture, not about computation bare.

### Candidate necessities and their status

- **Persistent constraints or rule.** Necessary if there is to be a specified computation at all, but the constraint may live in the law, initial condition, or environment rather than in a localized program. Merely having *some* law is not sufficient; the law must support the declared counterfactual transitions.
- **Memory-bearing mediator.** Necessary for nontrivial history-dependent mediation relative to the chosen boundary. It may be distributed across the region and its coupling to the environment; extended computation moves the mediator rather than eliminating it.
- **Viable carrier or recurrent support.** Necessary for sustained reliable operation under a perturbation model. It need not be a point attractor; a controlled cycle, a resetting protocol, or an error-correcting limit set can qualify. A long-lived transient supports only finite-duration computation.
- **Ports and throughput.** Necessary for a computation to be usable, observable, or persistently supplied with fresh constraints. A closed infinite universe might compute internally without ports, but then nothing external can exploit or verify the result.
- **Unbounded capacity or openness.** Necessary for unbounded endogenous generation in any finite-state world, by the finite-closed no-novelty theorem and the resource accounting lemma.
- **Error control or drive.** Necessary only under a specified physical noise and reliability model. It is not a logical requirement of abstract computation.
- **Behavioral quotient.** The minimal distinct causal states required by the declared input-output behavior are necessary for any exact realization with those ports: every exact realization admits a surjective simulation onto the quotient. This is the strongest representation-independent necessity available.
- **Spatial topology, locality, modularity.** Not necessary across unrestricted realizations. They become necessary only relative to restricted communication, locality, memory, or latency resources.

A useful test of any proposed necessity is therefore to ask: which clause of the definition would fail if this structure were removed, and does the failure survive every allowed change of realization? If the answer depends on an unstated restriction or an observer's preferred decomposition, the structure is architectural or epistemic, not a requirement of generative computation as such.

## 4. Thought experiments

**Clockwork universe.** A finite reversible permutation evolves forever and may display rich-looking motion. It has weak persistence but no endogenous generativity: every state recurs, and any interpretation of its motion as a computation is a finite loop. This separates motion and persistence from generation.

**Infinite tape, finite program.** A universal machine with a fixed finite program and an inexhaustible tape carries out an endless sequence of genuinely new constructions. The new structure is not new Shannon information; it is organization produced by applying fixed rules to an expanding record. This separates information creation from structural generation and identifies unbounded workspace or fresh input as the key capacity requirement.

**Lookup twin.** Two systems produce the same finite input-output transcript. One contains a recurrent mediator; the other looks up the transcript in a table. Passive observation cannot distinguish them. Interventions that hold the boundary fixed while altering internal state can separate them, and a proof of capacity must still rule out the table twin. This is the basic underdetermination of mechanism from behavior.

**Novelty reservoir.** A finite automaton attached to a random noise source outputs an endless nonperiodic stream. Its output is unpredictable, yet the automaton's organization is finite and cyclic; the novelty is imported. Holding the environmental stream fixed or conditioning on it reveals the lack of endogenous generation. This refutes any definition of generativity based only on unpredictability.

**Time-rescaled processor.** Coarse-graining microsteps into one macrostep, or choosing a slower clock, can make a finite cycle look like a persistent computational organization or hide a transient. Rescue by retiming shows that claims of sustained organization need an explicit clock and observation scale. Time rescaling is a gauge operation only when the declared task and cost model make it legitimate.

## 5. How to discover persistence and generation

1. **Reconstruct the behavioral quotient, not the mechanism.** Use active experiments across ports and diverse input policies. Test whether predicted output law depends only on current observation or on hidden residual history. If residuals exist, count their growth under a fixed input policy. A finite residual set that saturates indicates bounded memory; unbounded growth is a candidate for endogenous generation.
2. **Separate noise from structure.** Repeat the same initial condition and input policy, vary the noise source independently, and compare output laws. Persistent law-like dependence on internal history supports organization; distributional variation across trials with fixed history points to stochastic input or noise. Condition on or fix the environment when testing endogenous generativity.
3. **Test persistence as viability, not just occurrence.** Identify the proposed viable set K_viable, then apply allowed perturbations, clamp boundary values, and vary initial conditions in the basin. Measure return time, recovery probability, and the set of perturbations from which the organization returns. Distinguish a robust attractor, a fragile periodic orbit, and a metastable transient.
4. **Test mediation interventionally.** Hold present boundary inputs fixed and compare two admissible internal records that produce the same present output. If future counterfactual responses differ, the record is causally effective. Verify that the contrast persists under shuffling or clamping, and that it is not explained by a hidden common cause at the boundary.
5. **Test necessity by realization comparison.** To refute a proposed necessary structure, construct two realizations of the same organization that differ in that structure while respecting the declared resource class. To support necessity, exhibit an invariant under all allowed realization maps (relabeling, redundant state addition, time rescaling, gauge transformations) and prove that every exact realization maps onto it.
6. **Demand a capacity certificate for strong claims.** For unbounded generativity, look for a proof that distinguishable residuals are infinite, or an embedding of an unbounded-record process, or an explicitly expanding degree of freedom. For universality, exhibit an effective simulation embedding of a universal model. Finite tests and fits cannot establish either.

## 6. Hidden assumptions and critiques

- **Finite discrete state.** The no-novelty theorem assumes finite distinguishable states. If the world has continuous or unbounded internal precision, the theorem does not apply, but the burden shifts to explaining how infinite distinctions remain readable against noise.
- **Closed-world assumption.** Arguments that a world must be driven often quietly assume a finite closed system. An infinite closed system can compute forever internally; an open finite system can sustain activity by throughput. Both require some unbounded or replenished degree of freedom, but they are different ontologies.
- **Randomness mistaken for generativity.** Unpredictability is an epistemic notion relative to a predictor. It does not imply persistent organization. Conversely, deterministic structure can be highly organized while perfectly predictable to someone who knows the program.
- **Tracked state vs causal state.** State labels are model artifacts. Only equivalence classes under input-output experiments and allowed gauges are candidate invariants. Treating every hidden variable as a real component inflates apparent structure without explanatory content.
- **Unrestricted-oracle necessity.** If a proof allows a lookup table, oracle, or unbounded hidden memory, almost no dynamical form is necessary. Necessity claims must state the resource class and failure model up front.
- **Persistence as recurrence.** A trajectory may recur or dwell in a region without being robust to perturbation, and a robust fixed point may encode no ongoing computation. Persistence and organization need independent tests.
- **Semantic inflation.** Any process can be interpreted as computing some function if the interpreter is chosen after the fact. To avoid vacuity, computation must be tied to counterfactual interventions at declared ports and to usable records or outputs. The interpreter itself is part of the model and belongs in the assumptions.
- **Energy and dissipation.** No thermodynamic requirement follows from the bare logic. In a physical world with thermal noise and finite reliability, maintaining memory and computation requires free energy, dissipation or error correction; that is a conditional physical cost, not a consequence of computation alone.

## 7. Findings, surprises, and open questions

**Findings.**

1. Sustained generative computation in a finite closed world is impossible under the finite-state model. The minimal requirement is an unbounded/growing record capacity or a continued exchange with an environment, together with persistent rule-like constraints.
2. Persistence, endogenous generation, and computational mediation are logically distinct. No single scalar such as activity, entropy production, or unpredictability captures all three.
3. The canonical interface-relative behavioral quotient is the strongest general invariant across realizations. Internal topology, local modularity, and localized programs are not necessary unless the realization class imposes resource constraints.
4. Generativity is structural rather than informational: a finite program can originate endless new organization without creating new Shannon information, while a finite closed system must eventually recycle its state.

**Surprises.**

- Universality and sustained generativity come apart. A finite universal machine can run forever without producing new causal states if its workspace is bounded; a non-universal unbounded counter does generate new structure.
- Noise and external novelty can imitate generation perfectly from the outside, while a highly structured computation can look boringly predictable from a privileged model.
- Under unrestricted realizations, the minimal necessity may be only a stable rule and a memory-bearing mediator; the familiar picture of spatially separated computing parts is an architectural luxury, not a logical requirement.

**Open questions.**

1. What is the cleanest definition of endogenous generativity for an open system whose environment is not fixed but stationary? Can structure be attributed to the system when the environment is not conditionable, and if so by what causal quotient?
2. In stochastic worlds, what replaces exact behavioral equivalence: an error-tolerant bisimulation, a rate-distortion quotient, or a statistical causal-state equivalence? Which of these yields lower bounds that are invariant across realizations?
3. Which resource constraints on realizations force spatial, communication, or modular structure as a theorem, and where does the borderline lie between behavioral necessity and architectural necessity?
4. Can continuous or unbounded-precision worlds support sustainable generativity without violating physical readout and noise limits? Does effective finite precision restore the impossibility argument?
5. How should an intrinsic, observer-free notion of computation be formulated so that it avoids both panpsychist inflation (everything computes something) and interface relativity (all structure vanishes once ports move)?
