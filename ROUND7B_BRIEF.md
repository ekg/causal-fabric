# Round 7B brief — Second 10-agent wave (clock-free interfaces + compressed nonlinear prediction)

Round 7 is already running with 10 agents. This wave brings concurrency to 20 and covers distinct seams without duplicating Round-7 lanes. Bounded searches only; explicit certificates; commit in worktree.

## Lanes

1. **Asynchronous interaction protocols (clock-free composition).** Formalize event-driven/handshake/backpressure protocols with no global tick: partial-order/event structures, blocking, quiescence, fairness, composition and feedback well-definedness. Prove composition/equivalence theorems and minimal protocol witnesses; compare synchronous explicit-clock semantics.
2. **Clock-free observation/control interfaces.** Recast sensors/actuators/observation restriction as interface events; compute minimal sensors/actuators/queries without a free time index; exact small witnesses and baselines against timed/free-clock models.
3. **Clock/phase information-cost theory.** Quantify phase/clock-port bits, program size and protocol overhead; prove lower/upper bounds for encoding phase in state vs explicit clock event; compare binary/nonbinary clock periods and multi-region shared clock.
4. **Nonlinear CA algebraic structure for compressed queries.** Classify nonlinear ECA/block rules that are affine-equivalent under local bijections, monotone/antitone, permutive, finite-order, or represented by small Boolean/algebraic formulas; prove query algorithms or obstruction theorems.
5. **SLP data-structure/query lower bounds.** Study exact query/evaluation complexity for grammar-compressed rows and CA cones: random access, substring/window extraction, memoization, tradeoffs in g/N/T; prove lower bounds in explicit online query models.
6. **Nonlinear compressed-prediction candidate families.** Explore natural nonlinear families (one-sided rules, block CA, finite-memory/nilpotent/conjugate rules, monotone rules) for poly(g,logN,logT) queries; implement exact algorithms and counterexamples.
7. **Hardness of SLP-compressed CA prediction.** Build explicit reductions (circuit value/succinct circuits/tiling/compressed word problems) with unary vs binary T and fixed-rule vs rule-in-input distinctions; verify small reductions and state conditional theorems precisely.
8. **Lean formalization of compressed query/SPL bounds.** Formalize a narrow result: SLP expansion/query bound, additive Rule-90 cell formula, or explicit-clock recovery identity; core Lean, no sorryAx.
9. **Nonlinear rule benchmark.** Exact brute-force vs compressed-query experiments on selected nonlinear/trivial/affine rules with SLP-compressed initial rows; measure node visits, bit operations, time/memory; identify candidate fast rules and false positives; no asymptotics from small fits.
10. **Automated goal generation/protocol test.** Extract open questions/contradictions from `claims.tsv`, reports, `GOALS.md`; generate prioritized next-goal candidates with acceptance/stop criteria and dependencies; test whether a deterministic evaluator can validate goal progress and propose the next wave. Include `mission_queue_round7b.json`; clarify what still requires a scheduler/wake source.

## Guardrails

- Every lane edits only `experiments/round7b_*` and `tests/test_round7b_*.py` (lane 10 may write `mission_queue_round7b.json`); package-qualified imports.
- No unbounded loops; cap enumerations and search spaces; use exact arithmetic where claimed.
- Distinguish fixed rule vs rule as input; unary vs binary T; finite vs asymptotic; SLP size vs expanded N; proof vs conjecture.
- Commit in worktree, write notes.md/claims.tsv, report branch/commit/tests/open risks.
