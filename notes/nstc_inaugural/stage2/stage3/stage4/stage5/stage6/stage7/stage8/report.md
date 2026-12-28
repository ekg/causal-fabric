# Stage 8 Report: Static Observer Graphs, Weak Fairness, and Source-SCC Certification

From approved Stage-7 commit `c54fd39`; additive nested Stage-8 lane; root claims and Stage-1–7 artifacts preserved.

- **Executable graph model:** state = finite `(observer,message)` set; transitions stutter or single-message edge transfer with deduplicating union; forwarding continues after certification; weak fairness local for persistently enabled edge-message transfers; S0 operational requires all roster reports and reported finals in D∪P, returns D\P capped2; true maxima only proof/reference.
- **Lean graph/fairness:** `fair_run_exists` proves fair runs exist via greedy run bounded by |Obs|*|Universe|; `eventually_stabilizes_to_reachable_union` proves every weak-fair run stabilizes at v exactly to initial evidence held by observers reaching v; `exists_source_scc_reaching` and `everywhere_essential_iff_source_scc` prove every observer has a source SCC ancestor and universal essential reachability iff every source SCC collectively holds all essential evidence initially. All compile rc0 standard axioms only, no placeholders.
- **Lean Stage-7 composition:** concrete `SigMsg`/Evidence mapping; `fair_run_eventual_certification_characterization` proves stable-prefix S0Evidence iff all roster reports and all true maximal records are delivered in reachable evidence; copied `certifiedSet_eq_maximal` and `different_prefix_evidence_agree` prove exact/capped agreement across arbitrary certified observers/prefixes without fairness; true maxima never operational.
- **Exhaustive campaign:** ten specs independently regenerated/pinned; all 64 loop-free 3-observer digraphs × 10 executions × 4^m absent/single-holder assignments = **4,949,248** cases; local worklist forwarding vs independent Floyd-Warshall/reference S0 tables; zero stabilization, safety, agreement, characterization, source-condition mismatches. Counts: all certified 291,768; some 800,490; certified observers [515,472 each]; source-condition assignments 291,768; per-graph (64) and per-execution (10) tables stored.
- **Stage-7 reproduction/witnesses:** separate bidirectional two-observer 77,332 assignments with replicated delivery reproduce Stage-7 exactly (1,814/1,814/121/3,507/15,141/62,191; complementary 15,020; merged-only 11,634; diagonal 518/27/491). Replayable witnesses: globally complete inaccessible cut, necessary post-certification relay phases [certified True/False/False→True/True/False→True/True/True], unfair starvation violating weak fairness, replicated delivery across disconnected components.
- **Verification/scope:** independent verifier reconstructs pinned specs/messages/reference, enumerates all 4.9M cases, validates per-graph/per-execution/summary/stage7 reproduction/witnesses, rejects 25/25 corruptions including internally consistent input substitution; Stage-8 tests/checker plus Stage-1–7 regressions pass. Static connectivity only; dynamic membership/churn, stale evidence, crashes/loss/topology changes, universal optimality, multi-observer partial failure unmodelled/open; Stage-7 epoch-tag erratum retained (1 bit/report, 2 bits K=2; sentinel adds bit). No physical clock/geometry/priority claim.


## Findings

- Lean `fair_run_exists` and `eventually_stabilizes_to_reachable_union` establish fair-run existence and exact weak-fair reachable-union stabilization; `exists_source_scc_reaching` and `everywhere_essential_iff_source_scc` establish source-SCC equivalence.
- Lean composition `fair_run_eventual_certification_characterization` and direct `fair_run_reachable_union_certification_characterization` identify eventual certification at v with all roster reports and true maximal records in v's reachable evidence union; `certifiedSet_eq_maximal`/`different_prefix_evidence_agree` give exact/capped agreement without fairness.
- Exhaustive campaign checked 4,949,248 graph-assignment cases with zero mismatches; all-certified/source-condition 291,768, some-certified 800,490, observer counts 515,472 each; Stage-7 reproduction 77,332 matches exactly including diagonal 518/27/491; all four required witnesses stored/replayed.

## Surprises

- Source-SCC initial collective holding is exact for universal eventual certification; multiple source SCCs make universal certification impossible in the single-holder exhaustive slice.
- Finite cardinality forces greedy enabled-transfer runs to stabilize to no-enabled states, yielding fair runs without scheduling/timeout assumptions; local weak fairness suffices for full reachability stabilization.
- Disconnected replicated certification requires general subset initial placement outside the absent/single-holder 4^m slice and is separately witnessed.

## Open questions

- Dynamic membership/churn, stale evidence beyond epoch tagging, crashes/loss/reordering/duplication and multi-observer partial failure remain unmodelled/open.
- Universal encoding optimality/minimal metadata bits/digests under forwarding overhead remain open.
- End-to-end Lean concrete message decoding for arbitrary finite message sets beyond the SigMsg/Evidence mapping, stronger fairness notions, asynchronous topology changes, and geometric/metric interpretation remain future work.
