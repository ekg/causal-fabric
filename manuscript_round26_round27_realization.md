# Necessary Organization I: Residual Realization, Exact Prediction, and Resource Bounds for Finite Causal Transducers

*Round 27 working manuscript. Additive to the preserved Round 1–26 record; baseline commit `190adb283122dc8f65b9e7c737542e999b4321b1`.*

## Abstract

Given an observable causal behavior and a declared class of finite physical
realizations, what internal organization is forced, what is interchangeable,
and what memory is required? We develop a clock-free finite-transducer core
in which local input words are the only ordering primitive and outputs are
traces over those words. Residual equivalence—identical future trace maps—
is proved to be a right congruence; its quotient realizes exactly the
observed traces, turns future prediction into equality of quotient states, and
gives a reachable-cardinality lower bound against every deterministic
realization. The Lean development proves these statements for both Mealy and
Moore presentations and supplies a non-vacuous 3-state/2-class example.
Executable exact labs extend the core in three directions: behavior-tree
synthesis with held-out prediction on declared tiny machines, state-budget
synthesis with explicit distinguishing-word lower-bound certificates, and a
level-relative causal-recoding comparison of shift and cumulative binary
machines. Adversarial certificates delimit the claims sharply: minimal
realizations are unique only up to initial-state-preserving isomorphism, not
fixed-state identity; finite-horizon behavior alone does not guarantee
generalization; resource requirements are non-monotone under composition; and
state-splitting budgets are upward-closed only for a fixed behavior. All
claims are exact finite-rational/integer/field statements or Lean theorems;
no physical spacetime, agency, or universal optimality claim is made.

## 1. Model and endogenous order

A **finite deterministic causal transducer** is one of two presentations:

* Mealy: finite nonempty state set $S$, initial state $s_0\in S$, finite
  input alphabet $A$, finite output alphabet $B$, step
  $\delta:S\times A\to S$, and edge output $\lambda:S\times A\to B$.
* Moore: the same data with state output $\lambda:S\to B$.

For an input word $w=a_0\cdots a_{\ell-1}$ (a finite sequence of local
commitments in causal order), the run state is defined recursively by
$r_{w\epsilon}=r_w$ and $r_{w a}=\delta(r_w,a)$ (Mealy), with the Moore
transition identical. The observed trace is $T_w=s_0$'s output followed by the
outputs after each prefix: formally, Mealy trace of length $\ell$ emits
$\lambda(r_{w_{\le i}},a_i)$ for $i<\ell$; Moore trace has length $\ell+1$
and emits $\lambda(r_{w_{\le i}})$ for $0\le i\le\ell$.

This is an endogenous-order model: there is no primitive global clock,
universal present, simultaneous global update, or free synchronization
primitive. The length of a word is a derived local commitment count, not an
external time coordinate. A synchronous layered model would be a declared
specialization; it is not used in the foundational definitions. The model
also separates physical state $s\in S$ from historical execution position
(the word class or reachable set at a cut), analyst coordinates, and
observation indices. Only declared observable data are charged to an
experiment; the exact network calibration in the companion manuscript treats
an observable event schedule as part of the charged protocol.

All state sets in the Lean module are finite and decidable, and traces are
functions of finite input lists. The Lean declarations live in
`proofs/lean_mathlib/round26_metadata/Round27/CausalInverseRealization.lean`.

## 2. Residual quotient and exact prediction

For a transducer $M$ and states $s,t\in S$, define the **residual relation**

$$ s \sim_M t \quad\Longleftrightarrow\quad \forall w\in A^*,\; \mathrm{trace}_M(s,w)=\mathrm{trace}_M(t,w). $$

**Proposition 2.1 (quotient realization).** For both Mealy and Moore finite
transducers:

1. $\sim_M$ is an equivalence relation and is preserved by every input:
   $s\sim_M t$ implies $\delta(s,a)\sim_M\delta(t,a)$.
2. The quotient transducer $M/\!\sim_M$ with initial class $[s_0]$ is
   finite, well-defined, and trace-preserving:
   $\mathrm{trace}_{M/\sim}([s],w)=\mathrm{trace}_M(s,w)$ for every $s,w$.
3. For every $s,t$, $s\sim_M t$ if and only if $[s]=[t]$ in the quotient.
4. Every two distinct quotient states have distinct future trace maps
   (observability); equivalently, exact future prediction from a residual
   state is equivalent to equality of quotient states.

These are formalized as `residualEquiv_refl`, `residualEquiv_symm`,
`residualEquiv_trans`, `residual_step`, `residual_out`, `quotStep_mk`,
`quotOut_mk`, `quotient_trace_mk`, `residualEquiv_iff_quotient_eq`,
`exact_prediction`, and `quotient_observable` in the Lean module. The Moore
version proves output equality from the empty word rather than from a
one-letter word, and its quotient trace base case retains the initial output.

**Proposition 2.2 (reachable minimality).** Let $M$ be a finite transducer
and restrict its states to those reachable from the initial state by finite
input words. If a deterministic transducer $N$ has
$\mathrm{trace}_N(n_0,w)=\mathrm{trace}_M(s_0,w)$ for every finite word $w$,
then the number of reachable residual classes of $M$ is at most $|N|$.
Moreover, for a fixed total behavior the reachable residual quotient is the
canonical minimal presentation; any trace-preserving map $f:M\to N$ induces
an injective quotient map, and if $f$ is surjective the induced quotient map
is bijective. Lean declares this as `factorMap_injective`,
`card_quotient_le_of_tracePreserving`, `card_quotient_eq_of_surjective`, and
`reachable_quotient_minimal`.

**Non-vacuous example.** The Lean `MooreExample` uses states `Fin 3`, a
previous-bit Moore output `(false,true,true)`, and a transition that reaches
duplicate state `2` for the true-memory class. It proves that states `1` and
`2` are residual-equivalent, states `0` and `1` are not (empty-word output
difference), every state lies in one of the two classes, and the quotient has
exactly two states (`card_quotient_eq_two`). The original machine has three
states, so minimization strictly reduces cardinality. A Mealy bisimulation
example proves a nontrivial residual collapse and the upper bound
`card_quotient_le`.

**Uniqueness is not fixed-state labeled identity.** Minimal realizations are
unique up to initial-state-preserving isomorphism, not necessarily under a
fixed state naming with the initial state fixed. Exact counterexample:
Moore echo machine $E$ has states $\{0,1\}$, init $0$, step $\delta(s,a)=a$,
output $\lambda(s)=s$; precharged machine $E'$ has init $1$, step
$\delta'(t,a)=1-a$, output $\lambda'(t)=1-t$. Both emit the same total
behavior from their initial state (initial output $0$, then previous input),
both have two minimal states, and the unique isomorphism $E\to E'$ is the
swap $0\leftrightarrow1$, which moves the initial state. $E$ has only the
identity automorphism. The lab check `fixed_state_uniqueness` exhaustively
verifies all permutations and records `isomorphisms=[[1,0]]`,
`fixed_state_isomorphisms=[]`, `automorphisms=[[0,1]]`.

## 3. Synthesis from behavior, resource bounds, and composition

### 3.1 Finite behavior-tree synthesis and prediction

Given a complete observation tree consisting of the traces of every input
word up to a declared horizon, one can group base words by their truncated
future output signatures. The Round-27 lab implements this as
`build_tree_machine` and searches only small declared base/suffix depths.
For six explicit withheld transducers (toggle, cumulative $D=1$ binary
recoding, nonlinear 3-state Boolean, 4-state machine with an unreachable fourth state (reachable 4→3 quotient),
2-bit linear $\mathbb F_2$ system, and ternary 3-state machine), exact
synthesis recovers the minimal quotient (sizes 2, 4, 3, 3, 4, 3) and agrees
with direct behavior on held-out trees of up to 5,461 words. A reproducible
benchmark of twelve random 3-state Boolean transducers (seed 2701) also
recovers every minimal quotient and every held-out prediction; all twelve
rows pass.

**Finite-horizon limitation (refuted overclaim).** Two 2-state machines
`MA` and `MB` agree on every behavior trace through input length 1, but first
differ at word `(1,1)` of length 2. The exact traces are `[0,1,0]` versus
`[0,1,1]`. Therefore no theorem may infer a unique infinite-horizon machine
or universal generalization from finite behavior alone without a state bound,
a declared horizon larger than the distinguishing depth, or an equivalence
oracle. The classical identification/hardness literature (Tether; Paull and
Unger; Gold) is the relevant prior art; our synthesis lab is a bounded exact
certificate, not an unrestricted learning theorem.

### 3.2 State budgets and residual lower bounds

For each of the six quotients above, the lab computes an explicit
distinguishing word for every pair of residual classes. These words are exact
lower-bound certificates: any deterministic realization must separate those
classes and therefore needs at least $N$ states. For example, the 4-state
quotient has six pairwise distinguishing-word certificates; each 3-state
quotient has three. Budget $N$ is realized by the quotient. For every test
machine, the lab constructs an accessible $N+1$-state expansion by duplicating
a state that is the target of some enabled transition, redirects the incoming
edge to the copy, and re-minimizes; the expanded realization is behaviorally
equivalent and re-minimizes to exactly $N$ states in all six cases.

Budgets are upward-closed for a **fixed** total behavior (state splitting is
constructive), but there is no universal monotonicity under composition or
embedding. Exact certificate: the parity machine $P$ has 2 minimal states and
the constant machine $C$ has 1; their serial composition $C\circ P$ has
minimal state count 1, strictly below $\max(2,1)$, while the independent-input
parallel product $P\parallel P$ has 4 minimal states, strictly above the
component maxima. Accordingly, resource predictions must declare the
composition operation, the input-coupling structure, and the target
observation protocol.

## 4. Recoding equivalence and charged realization changes

Round 26 proved that equality of state count and transition incidence at
projective saturation does not force fixed-input conjugacy between the
ordinary binary shift register and cumulative recoding. Round 27 extends this
to an explicit small hierarchy of relations on finite deterministic transition
machines with the same declared input/output alphabets:

* **R1 fixed-state input-preserving conjugacy.** Fails for shift vs
  cumulative: `step_C(s,x)=s⊕x` cannot be conjugated to
  `step_S(s,x)=x` by any state bijection preserving original inputs.
* **R2 global input/output relabeling.** Also fails, because a global input
  permutation cannot absorb the state-dependent translation.
* **R3 state-dependent input-edge relabeling.** Holds: map input $x$ at state
  $s$ to $x\oplus s$, which is a per-state input permutation, with identity
  state bijection.
* **R4 causal invertible recoding.** Holds: $u_n=x_n\oplus u_{n-1}$ is causal
  and invertible by $x_n=u_n\oplus u_{n-1}$, with a 2-bit recoder state. Its
  table/recoder cost is declared and charged.
* **R5/R6 resource-profile relations.** The two machines have equal state
  count, input alphabet size, delay class, and transition incidence profile,
  but profile equality alone is syntactic and does not imply behavioral
  identity.
* **R7 labeled input-output behavior and contextual experiments.** Original
  labeled state-output behavior is not equal; the cumulative transition is a
  group translation and is never synchronizing, while the shift register
  resets all states to zero after one zero input. Contextual class counts are
  experiment-relative.

The lab check `recoding_equivalence` computes all seven rows: permutation
checks for R1–R3, explicit $\pi_s(x)=s\oplus x$ bijections, a finite 4-state
zero-delay causal recoder and its causal inverse verified on all initial
states and words of length at most 4 for R4, zero extra machine states/zero
delay plus the charged 16-entry input-label table for R5, exact transition
adjacency `J_4`, row sum 4, equal state/alphabet counts and zero clock bits
for R6, and labeled/zero-input contextual behavior checks for R7 (shift
resynchronizes after one zero input; cumulative zero input is identity). The
Lean Round-26 theorem `cumulative_not_fixed_input_conjugate` supplies the
fixed-conjugacy refutation.
A causal recoding is not a free relabeling: if a recoder is used, its own
state, delay, and tables must appear in the resource profile. No claim is
made that the transition-system relation equals unlabeled trace equivalence.

## 5. Prior art, scope, and verification

Residual minimization, unique reduced sequential machines, and Hankel-rank
linear realization are classical: Nerode's right congruences, Moore's reduced
form, Hopcroft's minimization, Ho–Kalman and Tether's finite-data linear
realization, Rutten's coalgebraic behavioral equivalence, Paull–Unger/Gold
partial-data identification, Oseledets/Fannes–Nachtergaele–Werner tensor
flattenings, and Shalizi–Crutchfield causal-state prediction. Round-27 does
not claim novelty for those ingredients; its contributions are the scoped
finite-transducer formalization, exact integration of residual synthesis with
resource and recoding checks, endogenous causal-network calibration, and
explicitly recorded refutations of overstrong hypotheses. Source metadata and
caveats are recorded in `sources/round26/round27/source_validation.json` and
`notes/round26_round27_sources.md`; absence of a located prior source is not a
proof of novelty.

The Lean module contains 56 theorem/lemma declarations, no `sorry`, `admit`,
`native_decide`, `unsafe`, or custom mathematical axioms, and uses only the
standard axioms `propext`, `Classical.choice`, and `Quot.sound`. The exact
Python lab has eleven check groups, all passing; outputs are deterministic in
`experiments/round26_round27/data/results.json`. Every bounded enumeration is
explicitly finite; no all-parameter asymptotic or physical-spacetime claim is
made.

## References (selected verified primary metadata)

1. A. Nerode, *Linear automaton transformations*, Proc. Amer. Math. Soc. 9
   (1958), 541–544, DOI 10.1090/S0002-9939-1958-0135681-9.
2. E. F. Moore, *Gedanken-experiments on sequential machines*, Automata
   Studies (1956), 129–153, DOI 10.1515/9781400882618-006.
3. B. L. Ho and R. E. Kalman, *Effective construction of linear
   state-variable models from input/output functions*, Regelungstechnik 14
   (1966), 545–548, DOI 10.1524/auto.1966.14.112.545.
4. A. J. Tether, *Construction of minimal linear state-variable models from
   finite input-output data*, IEEE Trans. Automat. Control 15 (1970),
   427–436, DOI 10.1109/TAC.1970.1099514.
5. M. C. Paull and S. H. Unger, *Minimizing the number of states in
   incompletely specified sequential switching functions*, IRE Trans.
   Electron. Comput. 8 (1959), 356–367, DOI 10.1109/TEC.1959.5222697.
6. E. M. Gold, *Complexity of automaton identification from given data*,
   Inform. and Control 37 (1978), 302–320, DOI 10.1016/S0019-9958(78)90562-4.
7. I. V. Oseledets, *Tensor-Train Decomposition*, SIAM J. Sci. Comput. 33
   (2011), 2295–2317, DOI 10.1137/090752286.
8. J. Rutten, *Universal coalgebra: a theory of systems*, Theoret. Comput.
   Sci. 249 (2000), 3–80, DOI 10.1016/S0304-3975(00)00056-6.
9. C. R. Shalizi and J. P. Crutchfield, *Computational Mechanics: Pattern and
   Prediction, Structure and Simplicity*, J. Stat. Phys. 104 (2001);
   arXiv:cond-mat/9907176v2, DOI 10.1023/A:1010388907793.
10. M. Fannes, B. Nachtergaele, and R. F. Werner, *Finitely correlated states
    on quantum spin chains*, Comm. Math. Phys. 144 (1992), 443–490, DOI
    10.1007/BF02099178.
