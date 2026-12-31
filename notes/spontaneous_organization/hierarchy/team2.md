# Team 2 — independent seven-level formulation

U=(X,→,x₀,K,δ); →* reach; K kernel; δ local decay; O⊆X; fair=trace-fair (Mazurkiewicz classes, not linearizations); terminal runs count.

1. **P:** ∃x∈I, x→*O (I preparation; I=X⇒P⇔O≠∅; I={x₀}⇒P=R).
2. **R:** finite x₀→*O.
3. **T:** P_K(limsup X_t∈O)>0.
4. **F:** all fair maximal runs from x₀ visit O.
5. **M:** ∃∅≠C⊆O, ∀c∈C,d∈δ, ∃d(c)→*C (∃repair; unreachable allowed).
6. **S:** ∃C⊆O, q∈O′: x₀→*C→*q, q∉Reach_{U\C}(x₀).
7. **U:** infinite x₀-run with nested M-sets C₁⊊C₂⊊…, unbounded repair-depth ρ, each S-conduit to next; ρ≠counts.

Models. A: x₀→z⇒z; c↔d; δ(c/d)=⊤→c; O={c,d}: P,M; ¬R,T,F,S,U. B: x₀→{g,z}, g⇒g,z⇒z; O={g}, K uniform, δ(g)=z: R,T; ¬F,M. D: x₀→c→q⇒q; O={c}, O′={q}, δ(c)=q: S,R,F; ¬M,T. F: x₀→c; c↔d; c→q⇒q; δ(c/d)=⊤→c; O={c,d}, O′={q}, K uniform: R,F,M,S; ¬T,U. E: s₀→f⇒f, s_n→s_{n+1}; δ(s_n)=s_{n−1}; s_{n−1}→s_n; O={s_n}, K(fail)=1: U; ¬F,T. P↛R, M↛R/S, R↛T/F, T↛F/M, F↛T/M, S↛M/T, M∧S↛T/U, U↛F/T.

Transitions. R→T iff reachable bottom class meets O (finite,K>0); R→F iff no fair maximal run from x₀ avoids O (a fair trap outside O reachable only after visiting O does not count; finite sufficient under transition-fair/Gouda fairness: O closed and all reachable states can reach O; Gouda 2001 Thm 8); M→R needs C∩Reach(x₀)≠∅; S→U needs unbounded ρ (finite X forbids nesting); U⇒M,S,R.

Warnings. P is preparation-dependent; M∃ hides a repair scheduler; F changes with weak/strong/trace fairness (weak/strong strict: Dubois–Tixeuil 2011 Prop.2), may be μσ-a.e. (Hart–Sharir–Pnueli 1983 p.360); T ignores rarity/cost; S conduit-trivial if O,O′ arbitrary; ρ must be structural, not counts; U's fixed-X ceiling is definition-dependent (compare growing families; Adams et al. 2017); organization≠structure (Maturana 1999 pp.151–154).

Compare: re-run A–E under team1 quantifiers, lumping, event-vs-site K, fairness; measure scheduler entropy for R→T; path-6 10/80 trace classes?
