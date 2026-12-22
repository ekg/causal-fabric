# Research goals (living document)

Each goal states: objective, model, required certificate, baselines, stop/redirect condition.

## G1 — Clock-free interaction-based contextual realization

**Why:** Rounds 3–6 use a free layer/time index. Round 6 proves this is a resource: free clock saves up to \(\lceil\log_2 T\rceil\) bits versus a time-invariant machine. A cost comparison should not depend on an uncharged global clock. Time must be represented by interaction/interface (events, handshakes, explicit clock port) or by state.

**Objective:** Define contextual realization for a region as a time-invariant interactive transducer over a declared interface protocol/environment; eliminate any hidden global time step. Define composition/feedback, observation, initial/quiescent states, and cost. Relate this model to the previous layered/free-clock model: an explicit clock/interaction port must recover the layered behavior and account for its information/program cost.

**Success certificate:** exact definition + composition theorem + at least one minimal finite witness where clock-free/interface cost differs from free-clock cost; proof that explicit-clock interface recovers the previous cost up to stated overhead; adversarial check; Lean formalization of a core lemma where feasible.

**Stop/redirect:** if the model collapses to ordinary time-invariant transducers with a protocol environment, state the exact collapse and what remains; do not search for alternatives after two rounds without a new invariant.

## G2 — Compressed nonlinear spacetime prediction

**Problem:** Given a fixed radius-one CA rule \(R\), an initial row \(w_0\in\{0,1\}^N\) represented by a straight-line program/grammar of size \(g\), a cell index \(i\), and time \(T\) (binary), predict cell \(i\) at time \(T\). Target: time/space polynomial in \(g,\log N,\log T\) for interesting rule families; classify rules admitting this; prove hardness for others; find structural characterizations.

**Success certificate:** matched upper/lower bounds for at least one nontrivial nonlinear family, exact algorithms for additive/affine/trivial classes with query complexity, explicit hardness reduction or conditional lower bound for universal/nonlinear rules (with exact model and hypotheses), and finite exact validation on grammar-compressed rows against brute force.

**Stop/redirect:** do not claim impossibility from failed heuristic searches; hardness must be a reduction under a stated conjecture/model. Do not conflate randomness/universality scores with complexity.

## Goal-definition protocol

Every lane reports: objective, explicit model/assumptions, exact certificate, baselines, measured/ proved result, strongest objection, status label, next experiment. `mission_queue.json` records prioritized frontier tasks, dependencies, success criteria and stop rules so an orchestrator can launch the next wave without losing state.
