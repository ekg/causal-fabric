# Independent mixed-model challenge: Stage-3 embedded monitor claims (glm lane)

Scope: adversarial spot-check of Stage-3 claims (NSTC3-01..08) against core.py, verifier.py,
data/results.json, claims.tsv, ASSUMPTIONS.md, and the manuscript Stage-3 addendum.
Method (ran, not just inspected): (i) a from-scratch mini-implementation - transitive
closure, cover computation, full linear-extension language enumeration, anonymous-trace
reconstruction, provenance re-simulation, resource recompute - that does NOT import
core.py; (ii) execution of the committed verifier.py against stored results.json.

## Confirmed findings (independently reproduced)

1. chain_m/fork_m trace collision and same-language claim (m=2..5, recomputed from specs):
   traces a^m b identical in each pair; languages identical {a^m b}; reference stats 1 vs 2;
   my independently enumerated schedule counts 2/3, 5/15, 14/105, 42/945 match stored values.
   The collision is robust even against arrival-order observation (both families deliver m
   single tokens to m ordered monitor receive events), so the impossibility is not an
   artifact of discarding local order. Slice totals: 19 executions, 1,653 schedules
   (summed), up to 6 visible events (chain_m5) - all match NSTC3-02.
2. Redundant/silent controls recomputed: redundant_silent_path_2 trace aab, language {aab},
   stat 1 vs fork_m2 stat 2 (same trace AND same language, different stat);
   single_source_two_silent_relays trace aab, language {ab}, stat 1 (same trace, different
   language); silent_chain_m2 trace aab, language {aab}, stat 1. The 'aab' trace group mixes
   one-vs-two visible a's and stats {1,2}: the single-execution trace conflates visible-event
   counts exactly as NSTC3-06 states, while full language distinguishes m but not chain/fork.
3. Provenance repair dedup/past-dominance (my own re-simulation): chain_m2->1, fork_m2->2,
   converging_branches_m4->2 (maximal {2:0, 3:1}), silent_chain_m3->1,
   redundant_silent_path_2->1; all equal reference stats. Dominance soundness: if visible
   a1 < a2 causally, message edges plus sender-firing payload capture guarantee a2's process
   holds a1's record before a2 fires, so a1 in past(a2); hence maximal origins = visible
   covers and dedup by origin key is exact. No counterexample found on the slice.
4. Resource formula correctness: chain_m2 recomputed from first principles = 86 total
   charged bits; all component fields match stored (oid=3, past=5, record=8, comm=30,
   mon_mem=21, relay_mem=21, init=12, sync=0, readout=2). ceil_log2 conventions correct
   (P process IDs, local counters 0..e_max, payload length prefix over 0..n). past_metadata
   = n bits is a conservative overcharge (pasts contain only visible-a origin IDs), safe
   for a cost ledger; sync=0 justified by causal delivery; readout=2 for values {0,1,2}.
   The anonymous ledger is a declared comparison convention and the impossibility theorem
   does not lean on it. No arithmetic or logic error.
5. Single-execution vs full-language separation: both group families carry mixed possible
   stats {1,2} on the slice; interpretation in results.json is accurate.
6. Committed verifier on current data: verify_package returns 0 errors; every tamper
   mutation rejected (count discrepancy noted below).

## Gaps and caveats (no refutation)

- Repair correctness relies on metadata-complete delivery to b: if a cover's record never
  reaches b the output undercounts (fork_2 minus one record -> 1 vs 2). On-slice this is
  verified (record_completeness check); off-slice it is a declared assumption. ASSUMPTIONS.md
  and the manuscript state this dependency honestly.
- The impossibility is class-relative: a monitor class with channel IDs, payload sizes,
  timing, or distinct visible labels could break the collision (chain/fork share the
  homogeneous label 'a'). Claims scope this correctly; no overclaim found.
- check_all_schedules' trace-invariance check is vacuous (the trace is computed from the
  graph, not from the schedule); the non-vacuous per-schedule invariance checks (repair
  output, records at b, payload counts) are sound and independently recomputed.
- Anonymous resource fields are conventions, not bounds; disclosed as such.

## Discrepancy found (report-only, conservative direction)

claims.tsv NSTC3-08, manuscript addendum sec. 5, and the audit note say the verifier
"rejects 25/25 adversarial mutations" and that stored group summaries are checked "by
inspection, not recomputed". The committed verifier.py as executed here contains 27
mutations (extra: single_trace_group_stat, stored_schedule_records), rejects 27/27, AND
recomputes both stored group summaries (_exp_group with error keys single_trace_groups /
full_language_groups). The artifact is stronger than the recorded evidence text, so no
claim is weakened, but the 25/25 wording and the inspection-only caveat are stale relative
to the committed verifier and should be refreshed. Additional observation: my first read
of verifier.py returned a 25-mutation version without the group recompute; the on-disk
file executed minutes later differs - either concurrent hardening or a stale read. The
supervisor should confirm which verifier revision the claims and audit text reference.

## Verdict

CONFIRMED - no refutation. Trace collision, same-language obstruction, silent/redundant
controls, repair dedup/past-dominance, resource arithmetic, and single-execution vs
full-language separation all reproduce independently. Residual items: refresh the
mutation count (25 -> 27) and group-summary-verification wording in NSTC3-08, the
manuscript addendum, and the audit note; keep the metadata-complete-delivery caveat
visible for any extension beyond the declared slice.
