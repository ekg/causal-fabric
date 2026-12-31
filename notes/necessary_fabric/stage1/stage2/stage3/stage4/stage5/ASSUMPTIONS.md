# Stage 5 Assumptions

- **A1 POMDP:** same finite noisy binary-probe POMDP as Stage 4; infinite
  horizon values established via majority-probe binomial success ->1 for
  p<1/2 (and p>1/2 by bit inversion), p=1/2 exact1/2 by uninformative sensor
  symmetry; pre-damage memory observes original class before damage. Continuous
  observation/general POMDP infinite-horizon synthesis scoped/open.
- **A2 Shortcut formula:** finite simple directed graphs, shortest-path
  distances with optional infinity; augmented graph adds single directed edge
  s->t; formula d_new=min(d_s,1+d_t), Delta=sum max(0,d_s-1-d_t); proved
  algebraically (path uses zero or one shortcut) and exhaustively checked all
  directed graphs n=2,3,4. Multi-shortcut/adaptive laws open.
- **A3 Infinite-site limit:** symbolic W_infinity sites Nat, initial site0
  active, local events prop_i write one site i+1; finite-support events; every
  target reachable in k events, no finite word affects all sites, no uniform
  finite budget; general infinite-network theory needs extra assumptions.
- **A4 Preservation/verification:** Stage-1/2/3/4 frozen stage files unchanged;
  Stage-1 manifest living-doc hashes refreshed only; Stage-2/3/4 manifests
  unchanged; living docs updated; verifier/pytest/visualizer/checkers gates.
- **A5 Physical lifts:** all physical/quantum/gravity/agency/selection claims
  remain unclaimed; no physical geometry claim.
