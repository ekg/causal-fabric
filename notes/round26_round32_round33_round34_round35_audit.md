# Round 35 Audit Summary

- 4/4 lane checks; independent verifier reconstructs all 1182 layouts, 1350 spec-budget rows, separation counts 321/245/76/36, minimal examples and absence certificates; 17/17 tamper mutations rejected.
- Round-34 witness-binding layer validates preserved optimal-witness keys/profiles and replays networks; 10/10 profile-swap/inconsistent-metadata mutations rejected without modifying preserved files.
- Lean `CausalTransitionFilter.lean` compiles rc=0 with three theorems and only `propext`/`Classical.choice`/`Quot.sound` axioms.
- Audited regression reproduced: first-completion lossy 5-config loss 1; complete lossless 6-config 28 branches.
- Independent adversarial audit report path and resolution are recorded in `notes/round26_round32_round33_round34_round35_adversarial_worker.md` and this audit note after final review.
