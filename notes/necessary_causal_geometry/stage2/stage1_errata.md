# Stage-1 Documentation Errata in Force

Frozen Stage-1 artifact bytes and manifest remain unchanged under baseline `771167a4`. This errata records the audit-identified corrections now in force in Stage-2 docs and living synthesis:

1. **15-world account (not 12):** Stage-1 lab has 15 worlds = 9 hypothesis n=4 worlds + 3 controls (C5 XOR ring, C5 OR-star, C4 broadcast) + 3 unseen n=4 worlds/families (u01 XNOR ring, u02 dense OR, u03 directed chain). Statements in frozen Stage-1 notes/results saying "12 worlds" or "12-world catalog" are superseded by this 15-world account.
2. **150 tamper probes (not 140):** Stage-1 verifier actually runs 150 targeted tamper probes; any frozen line saying 140 targeted mutations is corrected to 150.
3. **Unseen u02 label:** unseen case u02 (dense OR) matched a **singleton** public version space (candidate star_full) and made a confident wrong held-out prediction (84 wrong cells); it was not an in-class compatible-set ambiguity. The geometry-recording metric name `geometry_compatible_ambiguity_cases=1` in frozen Stage-1 results referred to this confident wrong unseen case and should read "geometry confident-wrong/unmatched-calibration case"; in-class geometry ambiguity count is 0 for u02 and class compatible-set ambiguity in-class remains h03/h05/h10. Unseen-generalization failure (u02+u03 =123 wrong cells) is disclosed in Stage-1 and Stage-2 results.

Corrections are applied in `manuscript_necessary_causal_geometry.md`, `NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md`, Stage-2 report/STATUS/claims, without modifying byte-frozen Stage-1 files.
