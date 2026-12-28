# Stage-9 Rework After Adversarial Review

Reviewer `adversarial_review_stage9.md` returned BLOCK with P1 (claimed discoveries note not found in lane/checker manifest; actual .pi note exists at .pi/dialectic/runs/.../discoveries/stage-9.md) and P2s (partial crash witness validation; missing per_execution length check). Fixed: copied populated discoveries note to lane `notes/.../stage9/discoveries.md` and added it to checker required docs/manifest plus populated-section checks; populated .pi note retained; verifier now validates all three crash phases holders/certified, checks per_execution length 4, and adds crash_phase mutation extending suite to 23/23; claims/checker/test/docs counts updated. Reran tests/checker/Lean and committed.


Final re-review `adversarial_review_stage9_final.md` APPROVE; only P2 stale 22/22 discoveries text remained, fixed to 23/23 in lane and .pi copies; manifest refreshed.
