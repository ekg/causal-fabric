# Round 27 Source and Novelty Audit

## Method

Primary bibliographic metadata were queried with the Pi `web_search` tool
(response `my3mwozlx9sk4g`). The Shalizi–Crutchfield arXiv abstract was
fetched with `fetch_content` (response `my3mxxit4ux710`) and the exact quoted
sentence plus SHA-256 recorded. Earlier repo source ledgers and independent
scouts were used only as a secondary index. No quote was invented. Most
records below were verified at bibliographic metadata level, not by full-text
re-reading this round; caveats are stated per record.

## Verified primary records (full details in source_validation.json)

1. **Nerode 1958**, *Linear automaton transformations*, Proc. Amer. Math.
   Soc. 9, 541–544, DOI 10.1090/S0002-9939-1958-0135681-9 — residual right
   congruences/minimal automaton states.
2. **Moore 1956**, *Gedanken-experiments on sequential machines*, Automata
   Studies, 129–153, DOI 10.1515/9781400882618-006 — reduced sequential
   machine uniqueness up to isomorphism under declared hypotheses.
3. **Ho–Kalman 1966**, *Effective construction of linear state-variable
   models from input/output functions*, Regelungstechnik 14, 545–548, DOI
   10.1524/auto.1966.14.112.545 — linear realization from Hankel data.
4. **Tether 1970**, *Construction of minimal linear state-variable models
   from finite input-output data*, IEEE TAC 15, 427–436, DOI
   10.1109/TAC.1970.1099514 — finite data may leave non-unique minimal
   extensions without rank stabilization.
5. **Paull–Unger 1959**, *Minimizing the number of states in incompletely
   specified sequential switching functions*, IRE Trans. Electron. Comput. 8,
   356–367, DOI 10.1109/TEC.1959.5222697 — partial specification
   non-uniqueness.
6. **Gold 1978**, *Complexity of automaton identification from given data*,
   Inform. and Control 37, 302–320, DOI 10.1016/S0019-9958(78)90562-4 —
   finite-data identification hardness.
7. **Oseledets 2011**, *Tensor-Train Decomposition*, SIAM J. Sci. Comput.
   33, 2295–2317, DOI 10.1137/090752286 — chained flattening/bond-dimension
   prior.
8. **Fannes–Nachtergaele–Werner 1992**, *Finitely correlated states on quantum
   spin chains*, Comm. Math. Phys. 144, 443–490, DOI 10.1007/BF02099178 —
   finite-dimensional generator/Hankel-type flattening prior.
9. **Rutten 2000**, *Universal coalgebra: a theory of systems*, Theoret.
   Comput. Sci. 249, 3–80, DOI 10.1016/S0304-3975(00)00056-6 — behavioral
   equivalence/quotient as coalgebra semantics.
10. **Shalizi–Crutchfield 2001**, *Computational Mechanics: Pattern and
    Prediction, Structure and Simplicity*, J. Stat. Phys. 104 (2001),
    arXiv:cond-mat/9907176v2, DOI 10.1023/A:1010388907793. Fetched abstract
    quote: "We show that the causal-state representation--an ε-machine--is the
    minimal one consistent with accurate prediction." Caveat: this concerns
    minimal sufficient-statistic/statistical complexity (entropy of causal
    states), not cardinality/resource accounting or endogenous causal cuts.
11. **Hopcroft 1971**, *An n log n algorithm for minimizing states in a finite
    automaton*, DOI 10.1016/B978-0-12-417750-5.50022-1 — classical efficient
    deterministic minimization.
12. **Angluin 1987**, *Learning regular sets from queries and
    counterexamples*, Inform. and Control 75, 87–106, DOI
    10.1016/0890-5401(87)90052-6 — constructive query/counterexample
    identification prior; our behavior-tree synthesis is a bounded exact
    variant, not L*.

## Conservative novelty matrix

| theme | prior status | Round-27 contribution | claim boundary |
|---|---|---|---|
| Residual quotient, exact prediction, minimal states | Classical (Nerode, Moore, Rutten, Hopcroft) | Lean finite-transducer formalization for Mealy/Moore, exact reachable minimality bound, non-vacuous witnesses | No novelty claim for abstract theorem |
| Linear Hankel/flattening rank = realization dimension | Classical (Ho–Kalman, Tether, Oseledets, FNW) | Exact finite-field integration with residual quotient; explicit GF(2)/rational rank-gap and nonlinear power-of-two obstruction | Scoped to linear class; no universal rank=states claim |
| Finite-horizon non-uniqueness/identification | Classical (Tether, Paull–Unger, Gold) | Bounded behavior-tree synthesis/prediction suite; explicit partial-observation counterexample | No universal finite-data generalization claim |
| Causal recoding/resource accounting | Transition-system recoding integration; classical minimization not cost equivalence | Explicit R1–R7 relation table for shift/cumulative D=1, charged recoder/table caveat, Lean fixed-conjugacy refutation | Level-relative; no claim of unlabeled trace equality or free recoding |
| Endogenous causal-network predictor vs physical state | Narrow finite calibration; no broad prior theorem located | Six-event two-chain poset: exact downsets/linear extensions, 12 predictor classes/4 bits vs 2-bit local state under declared observable protocol | No universal downset=memory law; protocol-relative and charged |
| Experiment-alphabet relativity | Standard observation-scope fact | Explicit 3-to-1 residual-class counterexample in this framework | No machine-alone contextual invariant claimed |

The Round-26 saturation laws ($S\ge q^{2D}$, $A^D=J$ at equality, boundary
product profiles) remain separately attributed and unchanged; Round-27 does
not claim priority for central-groupoid/mixing results or for any physical
spacetime interpretation.
