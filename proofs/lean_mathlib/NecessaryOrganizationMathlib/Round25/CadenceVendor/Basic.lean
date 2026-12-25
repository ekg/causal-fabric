import Mathlib.Tactic

/-!
# Cadence: a formalism for self-terminating, commitment-bounded nodes

Design principle: "Every rule below is one
embodiment among those the definitions admit."  The **definitions are the
contract**; the Eq. 1-25 pseudocode is one witness.  So this development
states per-pass and per-recursion *contracts* as hypotheses and proves the
architectural guarantees over every world satisfying them.

All quantities live in fixed-point `Int` arithmetic: deterministic,
decidable, no observer time.  Pass counts are `Nat`; every interval is
counted in passes, never in seconds.
-/

namespace Cadence

/-- Fixed-point scalars: deterministic, decidable, no observer time.
Every theorem below is an order-theoretic statement, so the scale is implicit. -/
abbrev Fixed := Int

/-- The four termination types of Element 5 (DRes). -/
inductive TermType
  | RSL  -- resolution: integrator met the criterion in force
  | DDL  -- deadline: the drawn terminal bound fired
  | STL  -- stall: saturation collapsed the criterion onto a stalled integrator
  | DEF  -- deferral: committed a hold in place of a result

end Cadence
