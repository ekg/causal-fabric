# Stage-4 mixed-model theory challenge: deadline semantics and metadata encodings (glm lane)

Scope/method: adversarial analysis of Stage-3 (NSTC3-01..10) against `core.py`, `Stage3DistributedObservers.lean`, ASSUMPTIONS.md, claims/report/audits. Ran fresh partial-delivery and late-routing simulations importing Stage-3 `core.py` (record-subset tests on intact slice executions plus custom witnesses; exact integer arithmetic; no Stage-3 file modified). Time-boxed spot-check, not an exhaustive survey.

## (a) Observed deadline at b with late record delivery

Two readings of "late", with opposite outcomes (both ran):

1. **Rerouting a record to a post-b receive slot is harmless: it breaks precedence, not correctness.** In the declared semantics causality *is* process-order + message edges, so a message landing after b makes its sender not-causally-before b at all; the reference cover set adapts in lockstep and the repair stays correct (ran: fork2-late-cover, diamond3-late-one, converge1-late-z all give correct count *and* identity).
2. **Partial delivery at a fixed causal graph is the live deadline question.** Let C = covers of b, D = records delivered by b, F = delivered origins in no delivered past (false maximals; F requires a missing cover). With causal delivery and *sound* pasts, a delivered cover is never removed (a visible event strictly between cover and b would contradict maximality). If every delivered cover's past is **exact and transitively closed**, every delivered dominated origin lies below some delivered cover and is removed by that cover's past alone. Hence the exact correctness condition:
   - **Identity exactness: maximal-set output = C iff C ⊆ D** (all cover records delivered by the deadline; pasts exact on delivered covers).
   - **Dominated missing records are tolerated under transitivity**: they add nothing and are subsumed by any delivered upper cover's transitive past (ran: chain_m3 minus both dominated records gives maximal ['1:2'], exactly correct).
   - **A missing cover always corrupts the maximal-identity set**; the *capped count* is corrupted exactly when min(2,|D∩C|+|F|) ≠ min(2,|C|): undercount when surviving maxima < 2 with |C| ≥ 2; overcount via F when |C| ≤ 1; otherwise cap-2 masks the count while identity stays wrong.
3. **Structural bonus:** under the declared full-replay piggyback (every message carries the sender's complete known record set), x < b implies record(x) at b, by induction along any causal path (its final hop lands at a pre-b receive event). Ran: delivered-at-b = all visible-a events below b, **0 mismatches over all 19 slice executions**. Metadata-complete delivery is thus a *theorem of the protocol semantics*, not merely a routing assumption; deadline corruption requires weakening the protocol (own-record-only/bounded payloads, or Stage-2-style mailbox loss).

Test counterexamples (all replayed exactly against `core.py`):

| witness | delivery at b | ref | repaired | maximal | verdict |
|---|---|---|---|---|---|
| fork_m2 minus one cover record | D = {one cover} | 2 | 1 | 1 element | undercount |
| chain_m2 minus cover (a2 late) | D = {a0 dominated} | 1 | 1 | ['1:0'] ≠ ['1:1'] | count masked, identity wrong |
| chain_m3 minus both dominated | D = {cover a2} | 1 | 1 | ['1:2'] = cover | correct (transitivity tolerance) |
| fork_m3 minus one of 3 covers | D = 2 covers | 2 | 2 | 2 of 3 covers | count masked, identity wrong |
| converge1 minus sole cover z | D = {x1,x2} | 1 | 2 | ['1:0','2:0'] | overcount via false maximals |
| chain3, immediate-past records, a1 late | D = {a0,a2} | 1 | 2 | ['1:0','1:2'] | immediate pasts fragile; transitive pasts give 1 |

Replay: converge1 = `make_execution('c',0, [[None,None,None,'b'],['a'],['a'],[None,None,'a']], [(1,0,0,0),(2,0,0,1),(1,0,3,0),(2,0,3,1),(3,2,0,2)])` (records at b: `{'1:0':[], '2:0':[], '3:2':['1:0','2:0']}`); subset tests filter `check_all_schedules(...)['monitor_records']` then call `repair_decide`. The last row uses hand-built past maps: transitive `{1:0:∅, 1:1:{1:0}, 1:2:{1:0,1:1}}` vs immediate `{1:0:∅, 1:1:{1:0}, 1:2:{1:1}}` — transitive closure is precisely the property that makes dominated-missing records tolerated.

## (b) Vector-clock metadata vs explicit past-set bitset

Per record: origin ID = (ceil log2 P if P>1) + ceil log2(e_max+1) bits (unchanged); past = **bitset n bits** vs **dense VC P·ceil log2(e_max+1) bits**. Both encode the same visible-ancestry relation (VC entry (p,k) = all events of p up to k; the bitset yields the visible-only VC by the process-order prefix property), so both are exact repairs falling under `maximal_eq_covers`; only the dominance test differs (bitset membership vs pointwise ≤). Totals multiply the same occurrence factors: past-comm = payload_occ × past-per-record; past-memory = (mon+relay record counts) × past-per-record. Exact slice numbers (ran):

| exec | P | e_max | n | past bitset/VC | comm bitset/VC | mem-past bitset/VC |
|---|---|---|---|---|---|---|
| chain_m2 (payload_occ 3, 4 recs) | 2 | 3 | 5 | 5 / 4 | 30 / 27 | 20 / 16 |
| chain_m5 (payload_occ 15, 10 recs) | 2 | 6 | 11 | 11 / 6 | 245 / 170 | 110 / 60 |
| fork_m2 (payload_occ 2, 4 recs) | 3 | 3 | 5 | 5 / 6 | 24 / 26 | 20 / 24 |
| fork_m5 (payload_occ 5, 10 recs) | 6 | 6 | 11 | 11 / 18 | 105 / 140 | 110 / 180 |

**VC wins on chains** (P fixed, e_max grows: Θ(log m) vs Θ(m) past bits per record); **bitset wins on forks** (VC dimension = process count; fork pasts are empty, so dense VC entries are pure zero overhead: Θ(m log m) vs Θ(m)). Crossover per record: P·ceil log2(e_max+1) vs n; the verdict flips with topology (sequential depth vs concurrency width), so **neither encoding dominates** — this is an exact cost comparison between two encodings, not a lower bound. Caveats: the ledger's n-bit namespace is conservative (V = visible-a count tightens the bitset, moves the crossover, preserves the flip); sparse/visible-only VC variants shrink fork cost but keep the Θ(log) factor; full-replay payload_occ (Θ(m²) records on chains) dominates both and is a shipping-policy cost, not an encoding cost.

## (c) General finite-set Lean coverage vs scoped residue

Should be covered by general theorems (extending `maximal_eq_covers`/`repairMaxRel_eq_cap_covers`, which is the D = S ancestor-complete case), on the same Finset/DecidableRel interface: (i) the **partial-delivery deadline theorem** — hypotheses "pasts sound; exact on delivered covers", conclusion maximal-output = C ⟺ C ⊆ D, plus the count characterization min(2,|D∩C|+|F|) = min(2,|C|); (ii) **encoding independence** — repair output invariant under any exact ancestry representation, making the (b) cost table instances of one theorem; (iii) **piggyback-completeness derivation** in an inductive message semantics (full-replay payloads ⇒ delivered-at-b = all visible-a below b), upgrading NSTC3-04's routing assumption to a theorem; (iv) trivial min-k cap generalization.

Remains scoped (do not claim): **termination detection** — certifying *at b* that no further covers will arrive (C ⊆ D as conclusion, not hypothesis) is a distributed termination/snapshot problem (classical: Chandy–Lamport 1985 marker waves; Halpern–Moses 1990 knowledge limits; both source-verified in stage-3 `prior_art/distributed_causality.md`); no embedded monitor can locally certify completeness without extra rounds/credits, and the observed local deadline b ≠ global quiescence. **Universal minimal encoding** — no theorem that any exact metadata scheme (bitset, VC, immediate-cover, purpose-built 3-valued schemes for the capped statistic) is minimal; the anonymous chain/fork trace collision remains the only lower bound, and count-masking shows a correct capped count can hide a corrupted identity set. Process-network delivery dynamics also stay Python-modeled; Lean `Execution` remains a fixed five-event instance plus poset-level theorems.

## Confirmations, possible counterexamples, caveats

- **Confirmed (ran):** delivered-cover-never-removed; transitivity tolerance of dominated-missing records; the count formula predicts every subset test above; piggyback completeness 0/19 mismatches; late-rerouting noninterference (reference adapts); VC/bitset arithmetic and the chain↔fork cost flip at m=2..5.
- **Counterexamples (exactly replayable, all new beyond Stage-3's slice):** undercount (fork_m2 − cover, 1 vs 2); masked-count identity corruption (chain_m2 − cover; fork_m3 − cover); overcount (converge1 − z, 2 vs 1); immediate-past fragility (2 vs 1) where transitive pasts survive.
- **Caveats:** record-subset tests model partial delivery by filtering the record set at b (not a new protocol implementation); custom witnesses sit outside the declared 19-execution slice; count-masking means the 2-bit readout can be right while `maximal_origins` is wrong (downstream consumers differ in robustness); VC figures use dense all-event counters per the stated convention; a concurrent stage-4 experiments lane is being written by another worker and is not assessed here; no Stage-3 artifact was edited.
