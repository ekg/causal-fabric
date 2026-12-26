# Round 35 Audit Summary

- 4/4 lane checks; independent verifier reconstructs all 1182 layouts, 1350 spec-budget rows, separation counts 321/245/76/36, minimal examples and absence certificates; 17/17 tamper mutations rejected.
- Round-34 witness-binding layer validates preserved optimal-witness keys/profiles and replays networks; 10/10 profile-swap/inconsistent-metadata mutations rejected without modifying preserved files.
- Lean `CausalTransitionFilter.lean` compiles rc=0 with three theorems and only `propext`/`Classical.choice`/`Quot.sound` axioms.
- Audited regression reproduced: first-completion lossy 5-config loss 1; complete lossless 6-config 28 branches.
- Independent adversarial audit report path and resolution are recorded in `notes/round26_round32_round33_round34_round35_adversarial_worker.md` and this audit note after final review.

- Final independent adversarial audit `notes/round26_round32_round33_round34_round35_adversarial_worker_final.md` (target c0407ff) found no P0 implementation defect; P1 exact-profile count fixed (263 -> 299 at (3,3): 831 static minus 532 lossless = 299; 263 no-unrestricted + 36 unrestricted-only); P2 STATUS/manifest updates applied. Final report hashed in manifest docs_sha256; Round-35 checker rerun PASS after manifest update; preserved Round-26–34 gates PASS; quick-gate log at code commit b64e843 (4814 passed/433 files, 218.8s; theorem_count=180 overall=PASS; manifests verified).
