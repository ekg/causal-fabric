# Necessary Fabric Stage 3 Report — adaptive policies, stochastic local events, infinite boundary, multi-family response

Governing vision `DIRECTION.md` and `AGENTS.md` read; orientation `orientation.md`.
Nested under `experiments/necessary_fabric/stage1/stage2/stage3/` and
`notes/necessary_fabric/stage1/stage2/stage3/`; Stage-1/Stage-2 frozen files
preserved; living docs updated; Stage-1 manifest living-doc hashes refreshed.

## Results

1. **Adaptive observation-history policy synthesis (`adaptive_policy_synthesis.py`)**:
   finite belief-state AND-OR reachability over `(original,current)` pairs.
   Exact summary: common_repair all adaptive classes true; noncollapsing
   common false, one-step full true, one-step coarse false, adaptive post
   full true, adaptive post coarse false; collapsing common/one-step/post all
   false, pre+post full true, pre+post coarse false; active_probe common word
   false, one-step sensor policy false, one-step full state feedback true,
   adaptive post sensor-history policy true, adaptive post full-history true,
   pre+post sensor history true. Lean theorem
   `history_policy_collapsed_prefix_cannot_restore_distinguishable` (no axioms).
2. **Exact stochastic local-event semantics (`stochastic_local.py`)**:
   deterministic repair eventual1; retry repair step probs 1/2,3/4,15/16 and
   eventual1 (almost-sure); risky repair step probs 1/2 and eventual1/2
   (positive but not almost-sure); noisy decay failure probs 1/2,3/4,15/16,
   survival 1/2,1/4,1/16, eventual failure1/active persistence0; stochastic
   growth prob target within1=0, optimal 2-step word prob1/4, pathwise lower
   bound2. Exact Fractions rational linear-system calculations.
3. **Infinite/bounded counter boundary (`infinite_boundary.py`)**: for B=1..8,
   W_{B+1} vs W_{B+2} have identical at_bound traces up to length B and
   minimal separating length B+1 (witness inc repeated B+1), so no uniform
   finite observation depth identifies arbitrary unbounded bound. Stage-1 all-n
   resource bound applies to unbounded site values when site count finite;
   infinite-site theory open/scoped.
4. **Multi-family response + interface scaling (`fabric_families.py`)**:
   n=6 circulation: ring6 response delta6 (15->9), path6 delta4 (15->11),
   grid2x3 bidir delta2 (9->7), star6 hub delta0/leaf delta1 (9->8),
   complete6 delta0 (5->5). Interface scaling n=4..10: restricted relation
   size =3n (12..30) equivalent; full relation4 witness `["short_forward"]`;
   flag relation1 witness `[]`; min actions None/1/0.
5. **Dispositions (`dispositions.md`)**: every Stage-2 carried tension/open
   question explicitly addressed or scoped open.
6. **Verification**: verifier PASS 32 tamper probes/6 categories; pytest 5
   passed; Lean Stage-3 rc0/no axioms; 3 accessible SVGs matching raw; Stage-1
   and Stage-2 checkers PASS; check_stage3 PASS root/tmp.

No physical/quantum/gravity/agency/selection claim is made.
