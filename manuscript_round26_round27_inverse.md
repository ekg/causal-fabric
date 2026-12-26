# Necessary Organization II: Tensor Geometry, Experiment Alphabets, and Endogenous Causal-Network Prediction

*Round 27 working manuscript. Additive to Rounds 1–26; no historical file is rewritten.*

## Abstract

The companion manuscript establishes residual quotient realization and
resource bounds for finite causal transducers. This manuscript connects that
core to linear/tensor geometry, experiment-alphabet relativity, and
endogenous asynchronous networks. For declared observable/controllable linear
systems over $\mathbb F_2$ and $\mathbb F_3$, exact Hankel/tensor flattening
rank equals linear dimension and equals $\log_p$ of the minimal residual state
count; the equality is strictly scoped to linear realizations. A 3-state
unary residual DFA has $\mathbb F_2$ Hankel rank 2 but rational rank 3, and
its 3 residual classes are not a power of two, obstructing any
$\mathbb F_2$-linear state realization while a nonlinear 3-state realization
exists. Residual classes are also relative to the declared experiment
alphabet: a 3-state Boolean machine has three classes under full input
alphabet and one under a restricted input where behavior is constant.
Finally, a six-event two-node causal poset with local chains and cross-message
edges is analyzed without a global clock: its twelve downsets, twelve linear
extensions, and twelve predictive classes under an event-schedule-observable
protocol are computed exactly. The local physical state has only two bits;
the additional predictor states are charged historical execution position,
not free analyst coordinates. The results are finite, exact, and explicitly
conditioned; no representation-independent geometry, physical-spacetime, or
general nonlinear classification claim is made.

## 1. From behavior to tensor geometry

Let a causal linear realization over a finite field $\mathbb F_p$ have state
$v\in\mathbb F_p^r$, scalar input $x_t\in\mathbb F_p$ and output
$y_t\in\mathbb F_p$, with
$v_{t+1}=A v_t+B x_t$ and $y_t=C v_t$ (the declared lab convention; the
usual direct feedthrough can be added without changing the state-rank
statement under the declared minimal assumptions). Its Markov parameters are
$h_k=C A^k B$ for $k\ge 0$. For $i,j\ge 0$, the Hankel matrix
$H_{i,j}=h_{i+j}$ is a two-way tensor flattening of the causal input-output
behavior; finite-dimensional realization theory identifies rank $H$ with the
minimal linear state dimension.

Round-27 exact checks use observable/controllable linear realizations over
$\mathbb F_2$ and $\mathbb F_3$ of dimensions $r=1,2,3$ and compute
$H$ over the field with exact Gaussian elimination. For all six declared
systems, `hankel_rank = r = log_p(minimal residual quotient state count)` and
all tested Markov parameters are reproduced exactly (Hankel sizes
$2r+1$). This tensor-flattening/rank correspondence is a finite-field
instance of classical Ho–Kalman/Tether realization and Oseledets tensor-train
flattening ideas; the paper does not claim a new rank theorem.

**Why the equality cannot be promoted to all deterministic machines.**
Consider the unary residual language $L=\{a^n:n\equiv1,2\pmod 3\}$ with
minimal Moore/DFA quotient states $0,1,2$ (three residual classes). Rows
$f_w(u)=\mathbf 1[|w|+|u|\in L]$ for words $w=0,1,2$ and suffixes
$|u|\le 11$ satisfy $f_0\oplus f_1\oplus f_2=0$ over $\mathbb F_2$, so the
exact $\mathbb F_2$ Hankel rank is 2, while exact rational rank is 3 and the
number of residual classes is 3. The check `hankel_rank_gap` records
`gf2_hankel_rank=2`, `rational_hankel_rank=3`, `dfa_states=3`. The same
counterexample plus the nonlinear 3-state quotient shows a second obstruction:
the quotient class count 3 is not a power of two, whereas any observable
linear realization over $\mathbb F_2$ has a power-of-two number of observable
classes (cosets of the observability kernel in a reachable affine space).
Nonlinear finite-state realization with 3 states exists. Therefore finite-field
rank is at best a field-relative lower bound/invariant; rank=state-count is a
scoped linear-realization statement, not a universal law.

## 2. Representation and experiment alphabet

A residual class is defined by future **observable** traces; changing the
declared experiment alphabet or context changes the observable algebra and
therefore the class count. The exact Round-27 machine `alphabet_M3` has
states $0,1,2$ with outputs $(0,0,1)$; input $0$ advances
$0\to1\to2\to2$ and input $1$ loops every state. Under input alphabet
$\{0,1\}$,

* state 0 and state 1 are residual-distinct: the one-letter word `0`
  distinguishes their output traces;
* the minimal reachable quotient from state 0 has three classes.

Restrict the experiment alphabet to $\{1\}$: every state loops and the initial
behavior is constant output 0 forever, so the minimal quotient from init has
one class. Thus `full_alphabet_classes=3`, `restricted_input1_classes=1`,
`word0_separates_0_1=true`. Contextual class counts, and any derived
$\lceil\log_2\#\text{classes}\rceil$ bit prediction, are outputs of the pair
(machine, experiment alphabet/context), not machine-alone invariants.

Representation changes can also leave behavior invariant while changing
state-centric operational properties. The Round-26 cumulative recoding
$u_n=x_n\oplus u_{n-1}$ preserves behavior-relevant decoding of the original
source under the declared operational format while the cumulative transition
is a translation and never synchronizing; the shift register resets on a
zero input. This is a charged causal recoding relation (R3/R4 in the companion
manuscript), not fixed-input conjugacy and not equality of original labeled
traces. Any converter state, delay, or relabeling table must be listed in the
resource profile rather than omitted.

## 3. Endogenous asynchronous causal network calibration

We model a finite causal network by a finite partial order $(E,\prec)$ of
local commitment/message events. A **cut** is a predecessor-closed set
(downset) $C\subseteq E$: if $j\in C$ and $i\prec j$, then $i\in C$. There is
no global clock, universal present, simultaneous update, or free scheduler;
causal order is the partial order, and a linear extension of $E$ is one
admissible causal execution in which event order is the derived local
commitment order.

The Round-27 calibration uses six events: two three-event local chains
$A_0\prec A_1\prec A_2$ and $B_0\prec B_1\prec B_2$, with cross-message
dependencies $A_1\prec B_2$ and $B_1\prec A_2$, closed transitively. Exact
enumeration gives:

| quantity | exact value |
|---|---:|
| events | 6 |
| predecessor-closed downsets (causal cuts) | 12 |
| linear extensions (complete causal executions) | 12 |
| local physical-state bits | 2 |
| distinct local parity outputs | 4 |
| maximal distinguishing word length between cut states | 1 |
| minimal predictor states under declared observable next-event protocol | 12 |
| predictor bits ($\lceil\log_2 12\rceil$) | 4 |

At a cut, each event is either enabled (all predecessors present) or not.
The lab constructs a Moore transition machine whose states are the twelve
downsets, whose input symbols are the six event labels, and whose output is
the two local parity bits. Firing an enabled event adds it to the cut; firing
a disabled event is declared a self-loop. Exact residual minimization over
all finite firing words proves all twelve cut positions are pairwise
distinguishable and bisimulation-valid; `minimal_causal_cut_predictor_states=12`,
`distinguishing_word` certificates exist for all pairs, and non-downset sets
such as `{5}` or `{2}` are rejected because their predecessors are missing.

**Interpretation and charge.** The local physics has only four physical
states (two bits). Under the declared protocol in which the next event label
and its applicability are observable, predicting the observed future firing
traces requires distinguishing all twelve historical cut positions; the
additional eight classes are historical execution position, not free
analyst coordinates. Because event occurrence/order/scheduling is observed
and charged in this protocol, this is a legitimate predictor-memory count.
If the experiment does not observe event availability/order (a coarser
protocol), or uses a partial-transition legitimate-schedule-only semantics
without the declared disabled-event self-loop availability query, the
residual quotient is computed relative to that protocol and some of the
historical classes may collapse. The result is therefore a scoped
illustration of endogenous causal-cut prediction, not a universal claim that
number of downsets equals implementation memory.

The calibration is consistent with the Round-26 saturation facts: a
two-component product of binary $D=1$ saturated encoders has
$4\times4=16$ boundary residual classes and requires 4 boundary bits, while a
single-chain $q^{2D}$ profile has $4$ classes at $q=2,D=1$. The present
network has different causal topology and reports its own exact counts; no
claim is made that arbitrary distributed networks have a universal
product/profile law.

## 4. Predictions, falsifiability, and relation to prior art

The theory yields exact, falsifiable finite predictions within its declared
scope:

1. **Residual cardinality prediction.** Any deterministic realization with
   the same complete finite behavior needs at least the number of reachable
   residual classes; all pairwise distinguishing words in
   `resource_synthesis` provide explicit certificates. Anomalous empirical
   behavior claiming fewer states must either fail trace equivalence or use
   an uncharged hidden channel.
2. **Horizon prediction.** A finite behavior tree that omits a suffix deeper
   than the minimal distinguishing depth need not identify the infinite
   machine; the explicit two-machine pair first differing at word `(1,1)`
   demonstrates the failure at depth 2. Predictions on the declared withheld
   suite are exact only because the reconstruction horizon is sufficient and
   verified.
3. **Linear/tensor rank prediction.** For observable/controllable linear
   systems over a declared field, Hankel/flattening rank equals linear state
   dimension; a machine whose quotient state count is not a power of two
   cannot be observed by a linear $\mathbb F_2$ realization, while nonlinear
   realization may succeed.
4. **Experiment-alphabet prediction.** Changing the declared input alphabet
   can reduce contextual class count (3 to 1 in `M3`) without changing the
   machine's physical transition table; resource claims must state the
   protocol.
5. **Asynchronous network prediction.** Under the declared event-schedule
   observation protocol, the six-event causal poset has 12 predictor classes
   and 12 linear extensions; adding a cross-message edge or coarsening the
   observation changes the exact quotient by an algorithmic residual
   computation rather than by a hidden clock assumption.

Prior-art boundaries are important. Myhill–Nerode/Moore residual minimization,
Hopcroft minimization, Ho–Kalman/Tether linear realization, Rutten
coalgebra, Oseledets/Fannes–Nachtergaele–Werner flattening rank, Paull–Unger
and Gold partial-data identification, and Shalizi–Crutchfield causal-state
prediction are classical ingredients. The Round-27 contribution is the
explicit finite-clock-free synthesis/resource integration, Lean finite
transducer formalization, exact adversarial boundary certificates, and the
endogenous causal-network calibration. No priority claim is made for
classical theorems, and search-based absence of prior work is not a proof of
novelty.

## 5. Verification and open questions

The exact Python lab (`experiments/round26_round27/core.py`,
`data/results.json`, eleven passing check groups) covers residual
minimization with explicit certificates, synthesis and prediction on 18
declared machines, resource budgets and composition counterexamples, linear
Hankel/tensor rank and the nonlinear rank gap, recoding hierarchy, alphabet
relativity, and the asynchronous causal network. The Lean module
`CausalInverseRealization.lean` compiles under Mathlib and contains 56
proved theorem/lemma declarations with no forbidden axioms; the Round-27
checker records statement correspondences, forbidden-token scans, and
historical preservation. Source provenance is in
`sources/round26/round27/source_validation.json`.

Open questions are explicit research directions rather than completion
blockers: general distributed saturation beyond declared product profiles;
unbounded/asymptotic resource laws without declared finite bounds;
classification of arbitrary nonlinear encoders and state amalgamations;
representation-independent intrinsic geometry; and whether a general
categorical formulation can unify the residual, tensor, recoding, and
causal-network layers without reintroducing an external clock or uncharged
synchronization. No physical-spacetime, biological, or agency claims follow
from these finite constructions.

## References (selected)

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
5. I. V. Oseledets, *Tensor-Train Decomposition*, SIAM J. Sci. Comput. 33
   (2011), 2295–2317, DOI 10.1137/090752286.
6. M. Fannes, B. Nachtergaele, and R. F. Werner, *Finitely correlated states
   on quantum spin chains*, Comm. Math. Phys. 144 (1992), 443–490, DOI
   10.1007/BF02099178.
7. J. Rutten, *Universal coalgebra: a theory of systems*, Theoret. Comput.
   Sci. 249 (2000), 3–80, DOI 10.1016/S0304-3975(00)00056-6.
8. C. R. Shalizi and J. P. Crutchfield, *Computational Mechanics: Pattern and
   Prediction, Structure and Simplicity*, J. Stat. Phys. 104 (2001);
   arXiv:cond-mat/9907176v2, DOI 10.1023/A:1010388907793.
