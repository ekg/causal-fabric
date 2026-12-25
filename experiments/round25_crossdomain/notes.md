# Round-25 cross-domain characterizations and resource tradeoffs

This lane connects the causal compatibility/resource theory to four classical
mathematical settings with exact computations and explicit scope:

- **Linear matroid connection:** the q+1 projective functionals form the uniform
  rank-2 matroid U_{2,q+1} over F_q; pairwise matroid independence equals
  pairwise orthogonal partitions of F_q^2 (q=2,3 exact).
- **Tensor geometry:** the orthogonal-array compatibility tensor has exact mode
  flattening ranks computed over Q; every stream pair has injective joint map with image size q^2 (linear rank 2) on the
  source state set (q=2,3 exact).
- **Distributed computation:** a cut with H residual histories needs at least
  ceil(log_q H) q-ary communication symbols; for the common-source D-history
  cut this is 2D, and for k independent sources 2Dk (exact table).
- **Causal regulation:** in the declared finite-state delay-D tracking
  regulator model, the suffix-shift machine has q^(2D) states and reproduces
  every D-history as delayed tracking output; feedback actions are deterministic
  functions of state/current input and the table is recorded. No lower bound for
  arbitrary external-memory controllers is claimed.
- **Universal resource table:** at equality-attaining common-source points,
  streams `M=(q+1)q^D`, states `S=q^(2D)`, bits `ceil(2D log2 q)`, q-ary cut
  communication `2D`, and per-stream window alphabet `Q=q^(D+1)` satisfy
  `Q^2 >= H`. Away from a declared source/cut structure the general
  cut-residual profile law (networks lane) replaces the numeric flagship law.
- **Symmetry-reduced search:** balanced binary partitions modulo S4 source
  relabeling and output complementation give 3 orbits and max orthogonal family
  3, independently confirming the D=0 partition classification.

No priority or completed-theory claim is made; all results are scoped to the
declared finite models and exact grids.
