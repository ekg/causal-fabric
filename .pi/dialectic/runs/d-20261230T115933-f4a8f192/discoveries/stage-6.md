# Stage 6 Discoveries — Necessary Causal Geometry

## Findings
- Decidable structural criterion on declared broad single-input local fragment (constant or one external essential predecessor != self, no self dep, local events, no filter): d_op=0 diag; d_op=d_dep when finite and access/read; None otherwise; exact on all 16 fragment worlds; Lean criterion_exact_fragment proves sound+complete for arbitrary finite S, fragment_edge_count_bound (edges<=|S|), pair_state_search_space_bound (2^(2n)).
- Extended sweep 60 worlds incl Stage5 32 + centralized16 + small_n13; broadcast10, mask/filter outside41, nonbroadcast cone holds all50, minimal failure witnesses92; certified boundary examples: broadcast shortcut dep2 op1 witness B; gate-conflict delay dep=sup3 op4 witness [1,2,3,3]; outside-fragment tight star dep=op=sup2 witness [0,2]; Lean multi_input_not_fragment.
- Adversarial calibration over C_scale/C_reset_prior: signed authenticated regime yields in-class6/30 cells 13 correct,17 abstain,0 wrong (3 continuum+2 singleton+1 rejected withheld); heldout9/45 all9 detected (4 honest valid-support mismatches+3 forged/altered signature-invalid+2 withheld),45 abstain,0 confident wrong,0 undetected; Lean authenticated soundness/rejection. Naive untrusted forged/altered attacks: 5 heldouts/25 cells 15 predicted,11 correct,4 wrong,10 abstain,3 undetected out-of-class confident; Lean untrusted_certificate_impossibility/requires_abstention; 2 impossible pairs same obs+cert differing leave_state2/reset hit2. Abstain-all no-trust: 25 abstain,0 wrong,0 undetected confident but0/5 detected (scoped).
- Verifier stdlib-only recomputes structural/adversarial/forged certs from raw, rejects 560/560 distinct tamper probes; Lean rc0 standard axioms; pytest5/5; check_stage6 root/tmp; Stage1-5 preserved; physical/quantum/gravity lifts unclaimed.

## Surprises
- The single-input local fragment excludes all masks/filters/broadcast and multi-input rules yet admits a polynomial structural criterion exact for arbitrary finite graphs (copy/invert/branch/cycles); boundary worlds show the fragment is sufficient not necessary (star tight outside), and that cone bound/access conditions alone fail for multi-input gate conflict.
- For non-observation-sound classes, forged and selectively altered certificates that match public observation induce genuinely confident wrong predictions (4 wrong naive) while being indistinguishable from in-class cases; authenticity, not content validation alone, is the necessary trust boundary. Signed regime recovers 9/9 detection with zero confident wrong/undetected; no-trust abstain-all guarantees zero wrong/undetected confident only by losing detection completeness.
- Exact paired-state search space bound 2^(2n) gives a concrete complexity limit for the Stage5 operator while fragment criterion runs on n^2 dependency/access matrices.

## Open questions
- Closed-form structural characterization for arbitrary multi-input/nonlocal Boolean networks beyond exact pair-state operator and declared fragment remains open.
- Calibration with untrusted/forged certificates cannot be confident-sound in general (Lean impossibility); trust anchors or external verification assumptions are required; certificate-free general calibration open.
- Physical/quantum/gravity lifts remain unresolved/unclaimed; explicit extra axioms required.
