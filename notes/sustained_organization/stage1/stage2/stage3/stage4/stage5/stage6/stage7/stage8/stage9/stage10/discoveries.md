# Stage 10 Discoveries

## Findings
- Cap error: exact odd-t closed form E_m=(sum_{k=0}^m C(2m+1,k)3^k)/4^(2m+1) proved in Lean all m; direct identity verified m0..30; t1..13 values 1/4..407521/16777216 strictly decreasing to unattained0.
- Pareto growth: explicit m+2 strict tradeoff family for all m>=1 (K=m(m+1), L=K+2, D=1+mL+K, error numerator (m-k)L+1, abstention numerator 2Lk+k(k+1), last (0,2D)); Lean monotonic proof; Python all-subset nondominance m1..6; frontier size unbounded, no finite uniform closed form.
- Controlled: exact Fraction policy-enumeration solver; baseline1/3 closed trap, repair1 threshold2/3, 7 policies; minimal 2-state trap det0 h=(0,1), 0 smaller objects under explicit mu-minimality definition.
- Nondeterministic: n2 324/52326/max2/16; n3 DFA 5832/996/496506 pair cases max4 word1111; all64 subset pair cases; exhaustive n3 NFA quotient of all 941,192 machines -> 32,850 behavior classes; depth6 32,838 groups / 12 split class pairs all distance7; depth7 32,850 groups / 0 split -> exact maximum7; explicit witness word0000010 masks A[1,1,3,3,3,3,1,1] B[1,1,3,3,3,3,1,3], all shorter equal; chain growth family lower n-1 upper2^(2n)-1.
- Ring k2: 78 relations all ring-table invariant; exhaustive 192 combos Lean check; boundary actual[1,3,5,10] vs degenerate[1,3,5,6] rules[6,0] schedule[1,1].
- Audit: 30 rows 10 true/4 complementary/16 boundary/0 untyped; 30 concrete per-row witness payloads; computed minimality checks verified (trap2 0 smaller, ring_k4 k2 78=78/k3 680=680 equal and k4 complete invariant false, n3 n2 max2/DFA max4, greedy256 0 found + 3-state cost1 vs0 witness, repeating_t1 0 smaller exact1/4).
- Gates: Stage10Closure.lean rc0 standard axioms 9 checks; verifier 266/266 tamper rejected coverage open114/conditions32/summary66/visual49/header5 categories44/24/23/111/97; raw tamper; 10 conditions(7/2/1),12 claims,4 SVGs.

## Surprises
- Binomial symmetry reduces odd-t BSC error min-sum to half sum with exact closed form and immediate strict positivity/unattained infimum0.
- Infinite Pareto frontier growth family uses simple rational weights with all prefixes scalarization-optimal; m+2 frontier points for every m despite single query.
- Minimal 2-state closed trap makes naive full (I-Q) matrix singular with determinant0 yet restricted B solution unique/harmonic; state-count minimality simple under explicit class definition.
- Under exact 2-bit output-mask semantics, exhaustive minimization of all 941,192 n3 NFAs yields 32,850 behavior classes and exact maximum witness length7: depth6 signatures already split only 12 class pairs, all at distance7, and depth7 signatures split zero groups. Earlier 63 upper bound was far loose but exact upper still closed via quotient rather than 4.4e11 pair enumeration.
- Ring k2 single-neighbor parity differs from naive modular xor; rule6 actual row [1,3,5,10] vs degenerate [1,3,5,6].
- Per-row audit witnesses from prior preserved conditions and genuinely computed minimality exclusions replace generic booleans; k4 ring witness violates complete parity invariant while k2/k3 relation sets are literally equal.

## Open questions
- General arbitrary-horizon/all-policy full-trace Pareto characterization beyond explicit family obstruction and finite verified instances.
- General arbitrary-word non-candidate query optimizer beyond sharp length-cap formulation.
- General Lean-formalized rational restricted linear-system theorem beyond bounded controlled harmonic certificate.
- Formal Lean verification of the 941,192-machine n3 behavior-class quotient upper bound (currently Python-exact verified; Lean proves only concrete length7 witness/all shorter words).
