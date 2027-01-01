# E6 — Resource-constrained endogenous scheduling and selection attribution

*Round 3 E6; exact finite models only; no physical lift, no novelty claim. Code:
`experiments/spontaneous_organization/round3/e_scheduler/`.*

**Question.** How do UE/US/UH baselines compare with state-feedback schedulers
reading accumulated internal structure, and when is organization attributable
to external selection versus internal control?

**Exact results.** (i) `W_tri` separates UE/US/UH: q_UE=2/3, q_US=5/8,
q_UH=3/5 (exact order q_UH < q_US < q_UE) with pairwise TV 1/6, 2/15, 3/20;
forcing costs log2(3/2) (UE) < log2(8/5) (US) < log2(5/3) (UH); `W_site`
reverses US/UE (q_US=1/2 > q_UE=q_UH=1/3). (ii) `W_raw`/`W_flag` share a uniform 4-word
P_UE law and q=3/4: external history selection forces at log2(4/3); consistent
state feedback on `W_raw` needs 2 bits, while `W_flag` has five executable
states (initial decision 0, first-event memory 1/2, goal 3, fail 4; three
decision states) and its Doob state-feedback policy reaches log2(4/3). The
1-bit first-event memory distinguishes states 1 and 2 only; the separate
initial decision phase (kernel 2/3,1/3) contributes (1/3) log2(32/27) bits,
state 1 contributes 0, and state 2 contributes 1/3 bit, summing to log2(4/3).
(iii) `W_depth` proves P_UH is not consistent state feedback (state 0
conditional 2/3 vs 1/2 across depths). (iv) With M=max enabled
events, forcing q needs expected controlled steps >= log2(1/q)/log2 M, tight on
`W_ladder`; `W_charge` shows build-event counts are rule-relative (4 inc vs 1
set events, same KL log2 16). (v) `W_reuse(r)` gives credit r bits from one
1-bit build event, net r-1, unbounded in r.

**Boundary.** Baseline, selection KL, build-event count and structural credit
are declared-model relative; no scalar attribution exists. Open: renewable
organization-maintained budgets, infinite horizons.
