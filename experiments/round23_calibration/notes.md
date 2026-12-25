# Round-23 calibration and non-Shannon/matroid campaigns

Independent exact recalibrations (stdlib + Fraction only):

1. **C5 index coding.** Scalar t=1 code `(x0⊕x1, x2⊕x3, x4)` verified on all
   32 states (8 classes, 3 bits); t=2 vector-linear rank-5 broadcast verified on
   all 1024 states (32 classes, rate 5/2); MAIS cut is 2; exact Shannon
   certificate sums seven submodularity inequalities and five decoding
   equalities to `2H(Y)-5t>=0`, giving `C_t(C5)/t >=5/2` and `C_infinity=5/2`
   via block concatenation of the t=2 code, strictly above MAIS=2.
2. **Distributed XOR and triangle direction.** Two separate observers seeing
   disjoint t-bit sources require 2t for per-copy XOR (each local map injective)
   vs common-source t.  Undirected K3 sends one XOR (1 bit, all 8 states decode,
   rate1), while directed 3-cycle sends `(x0⊕x1,x1⊕x2)` (2 bits, all 8 states
   decode, rate2), with exact entropy identity giving H(Y)>=2t.
3. **Non-Shannon and matroid tiers.** The 4-variable Round-22 Zhang–Yeung
   polymatroid satisfies all Shannon monotonicity/submodularity inequalities and
   has ZY functional `-1`; the V8 matroid rank function satisfies rank axioms and
   has Ingleton defect `LHS15-RHS16=-1`.  These establish strict tier separation
   (`Shannon cone strictly wider than entropic cone`, and linear representability
   obstruction).  They are calibrated here; the explicit operational family where
   a Shannon-only bound is strictly beaten is in `round23_separation`.
4. **Locality/layout.** Endpoint swap across `L` path cuts needs `2t` bit
   crossings per cut, total `>=2tL` for L=2,3,4 and t=1,2,5. Four-site layout
   conflict exhaustive over 24 permutations: each path min layout cost3, one
   shared layout min8 versus separate6, gap2.
5. **Provenance.** Sun–Jafar arXiv:1303.7000 / IEEE TIT 2015 supplies the
   11-message operational family and Shannon/T-function/ZY claims (the ZY
   conditional algebra is independently rechecked in `round23_separation`);
   Zhang–Yeung 1998, Ingleton 1971 and Vámos 1968 are recorded with URLs/hashes/
   caveats in `round23_sources`.  No priority claim is made.
