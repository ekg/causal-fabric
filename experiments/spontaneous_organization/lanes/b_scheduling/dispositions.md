# Dispositions — Lane B Team 1

All dispositions are scoped to the calibration prototype under
`experiments/spontaneous_organization/lanes/b_scheduling/`; nothing here
rewrites frozen Stage 1 records.

| carried question / tension | disposition | evidence |
|---|---|---|
| Stage-1 scheduling question: "what fractions/conditions of legal schedules reach organized goals; what makes organization robust to scheduling?" | **resolved-scoped (calibration quantification)**; general answer open | Exact rarities under four baselines (`P_UH`, `P_UE`, `P_US`, `P_UC`), terminal length-6 counts, trace-class decomposition and fairness SCC classification in `data/results.json`; see REPORT tables. |
| Are uniform histories, uniform enabled events, uniform enabled sites and uniform trace classes equivalent? | **refuted** | Path6 n=5/n=6 goal rarities coincide (`1/8`, `7/32`) while word TV(`P_UE`,`P_UH`)=`7/20` and class TV(`P_UE`,`P_UC`)=`7/16` (n=5); cycle6 n=6 rarities differ `11/32`, `53/156`, `63/184`; `P_UE=P_US` per word only in disruption-free worlds. |
| Is fairness (weak, event-strong, Gouda transition) sufficient for organization? | **refuted** for this world; conditional sufficiency under closure recorded | All-VAC lasso after `disrupt_0,disrupt_2` is fair under all three and avoids goal; 706/690-state event-strong-fair non-goal SCCs with explicit closed walks; 125/412 non-goal disruption-free terminals. Gouda Theorem 8 requires closed target predicate `P`, which `G` is not under `disrupt`. |
| Does scalar goal probability identify scheduler information? | **refuted** | Path6 n=5/n=6 same goal rarity across baselines with different history/class weighting; see Proposition 2 in REPORT. |
| Is there a general relation between scheduling information and organization? | **theorem established (elementary, finite)**; asymptotic conjecture open | Theorem 1: `D_KL(P||P_UE) >= log2(1/p)`, `E_P[I] >= log2(1/p)+H(P)`, sandwich `log2(1/p) <= c <= log2(1/p)+log2 N_G`; exact rational certificates in `theorem_sandwich` fields. |
| Does asymptotic rarity dominate goal-history multiplicity? | **open** | Conjecture in REPORT; n=6 gaps to upper bound 1.322 bits (path) and 0.268 bits (cycle); no scaling study performed. |
| Are local event clocks and site clocks equivalent? | **resolved-scoped (disruption-free calibration)**: yes; **refuted in general**: no | Per-word equality verified disruption-free; full-action n=5 word TV `P_UE` vs `P_US` positive (`203558102093/980184240000` path; `205204899973/980184240000` cycle). |
| Level 4 (fair-schedule robustness) ⇒ level 3 (typical endogenous) or level 5 (self-maintaining)? | **open / boundary**: false without closure and productive fairness | Fairness lasso and non-monotone goal under `disrupt`; Lane C owns self-maintenance/repair closure. |
| Rootless homogeneous worlds; unbounded scaling; continuous/infinite horizons; representation-dependent trace independence; physical lifts | **open / out of scope** | Explicit scope and residual risks in REPORT.md; no discovery-world or physical claims. |
