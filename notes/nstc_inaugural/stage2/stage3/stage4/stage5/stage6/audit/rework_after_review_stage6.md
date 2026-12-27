# Stage-6 Rework After Adversarial Review

Reviewer `adversarial_review_stage6.md` found one P2: epoch tag cost for two epochs was conservatively charged as ceil log2(3)=2 bits/report (4 bits K=2); exact two numbered epochs require ceil log2(2)=1 bit/report (2 bits K=2), with extra bit only if a legacy/unknown sentinel is encoded. Fixed in core/verifier/docs/claims/manuscript/discoveries: epoch_bits=1, total K=2 =2 bits, epochs_covered=2; costed repair wording notes sentinel alternative. Historical review preserved; all other reviewer items were correct/no blockers.
