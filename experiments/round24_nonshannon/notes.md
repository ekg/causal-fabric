# Round-24 non-Shannon frontier and binary 13/5 code

## Source and frontier

The AIRR working paper ARR-2026-2S971N6HCZ8ZRSK1 v1 (Lluis Eriksson,
2026-12-15, DOI 10.5281/zenodo.25233892) was retrieved as the canonical PDF
(789 KB, SHA-256
`fd981bc856c34e0f7bddfc13eb30854014b7b131180e84f9316f61374ed2fc06`, matching
the page's canonical PDF hash). It is a screened working paper, not peer
review.  It reports `298 H(X) >= 759 u` for SJ11 via a coupled non-Shannon
converse (Theorem 4.6), using (`*`) from a 9-variable copy program and
Csirmaz/DFZ C163 from an 8-variable copy program.

This lane independently reconstructs and verifies the **algebra of Table 6**:
taking the 64 core polymatroid masks `g(S)` plus `u`, the 30 explicitly weighted
constraints (21 polymatroid/outer-receiver, 6 receiver equalities and three
non-Shannon inequalities `(⋆)(0,3,1,2)` weight 56, `C163(0,3,2,1)` weight 1,
`C163(3,0,1,2)` weight 13) sum to exactly
`4172 g(Mcore) - 10626 u`; dividing by gcd 14 gives `298 H(X) >= 759 u`.
The joint-entropy form of (`*`) also exactly matches the paper's Eq. (5).
The copy-lemma derivations of (`*`) and C163 are cited from the paper's
Appendix C and are **not** re-proved from entropy primitives in this lane.
Accordingly the frontier records:
- verified Round-23 Zhang–Yeung lower cost `28/11`;
- source-certified dual certificate cost `759/298` (slightly above `28/11`,
  since `759*11=8349 > 8344=298*28`), conditional on the paper's copy-lemma
  inequalities;
- verified binary linear code upper cost `13/5` (`5/13` symmetric rate),
  improving the Round-23 explicit upper 3; exact unrestricted nonlinear capacity
  remains open.

## Independently verified binary 13/5 code

The supplied 11-message x 5-bit / 13-broadcast-position assignment was checked
exactly: every receiver's five desired positions are disjoint from all unknown
interference message positions; every broadcast position has contributors only
from the receiver itself or its known side-info; and the explicit `5x13`
decoder matrix selecting its desired positions satisfies `D_i V_i = I_5` and
`D_i V_j = 0` for all `j` in the interference set.  All 55 message bits occupy
broadcast positions and all 13 positions are used.  Exact broadcast cost is
`13/5` (one 13-bit broadcast per five message bits / per 5-copy block), or
symmetric rate `5/13`.  Combined with the Round-23 Lean linear Ingleton lower
bound `13 t <= 5 H` (`Round23Linear.linear_separation_lower`), the linear
broadcast cost is exactly `13/5` and linear symmetric capacity exactly `5/13`.
`CausalBinaryCode.lean` kernel-checks the assignment's disjointness and message
length properties by finite reduction.  No priority claim is made for the
assignment.


## Post-audit copy-lemma verification and nonlinear frontier

Appendix C Tables 11–16 were parsed from the fetched canonical AIRR PDF
(`sources/round24/arr_eriksson_2026.pdf`) and independently verified in exact
Fraction linear algebra: the 3 CI, 32 copy-marginal and 107 submodularity terms
for the 9-variable star certificate sum to `2*LHS(4)`, and the 3 CI, 25
marginal and 83 submodularity terms for the 8-variable C163 certificate sum to
`2*(8 Ing(A,B;D,C)+9 I(A;B|D)+9 I(A;D|B)+5 I(B;D|A))` across all nonempty
masks.  The classical Copy Lemma theorem is the source theorem justifying the
copy-marginal equalities; it is cited rather than re-proved from entropy
primitives.  Together with the earlier Table-6 dual algebra (`4172H-10626u`)
this makes the 759/298 bound a certificate-checked result conditional only on
the classical Copy Lemma.

A systematic bounded t=1..12 integer frontier compares the source-certified
lower `ceil(759t/298)` with the explicit block upper
`13 floor(t/5)+3(t mod 5)` (verified 5-copy 13/5 block plus scalar 3-bit clique
code).  Lower equals upper at t=1,2,4,5,8,10,12 (t=1 scalar optimum exactly 3);
possible gap blocks t=3,6,7,9,11 are recorded as open search targets rather than
improvements.  No heuristic bounded search is promoted to an asymptotic or
unrestricted nonlinear optimum claim.


## Post-audit systematic encoder search

The frontier routine now performs more than integer rounding: it executes a
symmetry-reduced exhaustive linear-column encoder search over GF(2)^H for
H=1,2,3 (H=1,2 exhausted with no feasible code; H=3 finds a feasible
certificate), a bounded DSATUR coloring search on the exact 2048-state SJ11
confusion graph for 4-color nonlinear scalar broadcasts (capped and reported as
bounded, not as impossibility), and an exhaustive 13-coordinate deletion
search showing every single-coordinate deletion from the verified 13-position
block code destroys some receiver's rank-5 decoder.  The open gap blocks
remain open; no capped search is converted into an asymptotic claim.
