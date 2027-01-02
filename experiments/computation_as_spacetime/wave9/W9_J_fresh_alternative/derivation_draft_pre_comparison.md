# W9-J independent derivation draft
*timestamp 2027-01-02T07:37:30Z, written before reading Wave-6/7/8 synthesis or manuscript_causal_fabric.md Draft 0.8, and before any W9-A artifact existed in the tree.*

## Source basis (read before this draft)
- DIRECTION.md (in full)
- notes/computation_as_spacetime/orientation.md
- COMPUTATION_AS_SPACETIME_PROGRAM.md
- WAVE9_BRIEF.md (lane descriptions only; no wave synthesis)
- primary literature: Cardinal/Doignon/Merckx DMTCS 2017 (antimatroid; poset antimatroid = intersection-closed, citing Korte et al.); Yoshikawa/Hirai/Makino JMP 2017 (Horn-rule/rooted-set representation of antimatroids); Dittrich & Speroni di Fenizio Bull Math Biol 2007 (chemical organization; closed + self-maintaining; constructive = production of novelty).

## Fresh primitives
Construction fabric F=(T,R): T types (distinctions), R multiset-rewrite rules I→O.
State: finite multiset over T; step μ→μ' iff I≤μ, μ'=μ−I+O.
Initial state μ0. History finite sequence. Reachable support family H(F,μ0)={supp μ : μ0→*μ}.
Co-occurrence complex Δ(F,μ0)={S : ∃ μ reachable, S⊆supp μ} = downward closure of H.
Elementary monotone: rules I→I∪{x} (no consumption, one new type/step). Rooted at base B=supp(μ0).
Rooted antimatroid (H,B): B∈H; union-closed; accessible rel. B: each S⊋B has x with S−{x}∈H.
(Standard antimatroid on T\B when B=∅.)
Consumptive: some rule has some type of I not in O.
Deletion-robust feasible set S∈H: ∀x∈S, S−{x}∈H. Primitive at B: x with (B∪{x})∈H.

## Results derived (pre-comparison)
R1. Monotone normal form: H is the reachable support family of an elementary monotone fabric rooted at B iff H is a rooted antimatroid. Every F-history embeds in the monotone hull F^+ (retain inputs) with all ancestors/support retained; F^+ can strictly over-approximate (example: a→b and a→c both consume a, plus b+c→d: d reachable in F^+ not in F).
R2. Global-order criterion: finite rooted antimatroid is a poset antimatroid (downsets of a poset = conjunctive, recoverable fixed causal order) iff H is intersection-closed. Exhaustive n≤4: full antimatroids 1,3,22,485; downset families 1,3,19,219; intersection-closed exactly 1,3,19,219. Smallest non-poset: 3-element {∅,{0},{1},{0,1},{0,2},{1,2},{0,1,2}}: element 2 requires 0 OR 1. Disjunctive prerequisites exist in monotone fabrics; a fixed causal partial order is NOT forced.
R3. Repair vs conjunction: in a poset antimatroid every deletion-robust feasible set is contained in the set of primitive elements (no constructional dependency between elements of a robust set). Proof: downset containing comparable x<y fails deletion of x. Converse false: 4-element non-poset {∅,{0},{0,1},{0,2},{0,1,2},{0,1,3},{0,2,3},{0,1,2,3}} (3 needs 0 AND (1 OR 2)) has no robust non-primitive set. Smallest repair-with-dependency witness: the 3-element antimatroid above; {0,1,2} deletion-robust. Message: repair under single loss requires alternative (OR) routes; conjunction alone cannot carry dependency through arbitrary single deletion.
R4. Finite-resource bound: finite rule set + additive valuation v:T→N_{>0} non-increasing on every rule (Σv(I)≥Σv(O)) ⇒ reachable states bounded by v(μ0); at most binomial(|T'+V|,V) states for reachable types T'; no infinite sequence of distinct states. Hence unbounded qualitative novelty requires infinite/generative rule+type schema or a net-amplifying rule cycle. (Petri-net coverability/unboundedness prior art: Karp-Miller.)
R5. Support-level invisibility / boundary: a consumptive fabric with H a rooted antimatroid is support-level indistinguishable from a monotone fabric with same H. Example: base a; rules a→a+x, x→y (consumes x): from {a}, unbounded regeneration of x yields H = all subsets of {x,y} added to a, exactly monotone Boolean on {x,y}; consumption invisible at support level. Conversely a+b→c from {a,b}: H={{a,b},{c}}, not rooted-antimatroid, exposing consumption. So constructional dependence defined solely from H is not a robust invariant; it is erased by abundance/regeneration and requires a resource-accounting choice (valuation/intervention) to be non-vacuous.
