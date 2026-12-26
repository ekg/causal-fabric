# Round 27 Status

- Baseline: clean Round 26 `190adb283122dc8f65b9e7c737542e999b4321b1`.
- Current stage: Round-27 constructive inverse realized; exact lab 11/11;
  independent static audit PASS with documentation/precision fixes
  incorporated; final quick verification runs on this committed revision.
- Lean: 1 new module, 56 theorems/lemmas, standard axioms only.
- Exact lab: 11/11 checks passing; 12 claims (`R27INV-01`..`R27INV-12`).
- Primary sources: 12 metadata records; novelty matrix conservative; no
  priority claim.
- Required final gate: `REPRO_JOBS=16 bash tools/reproduce.sh --quick`,
  `tools/check_round26_round27.py`, Round-26 checkers, independent reviewer
  approval, clean pushed `HEAD == origin/main`.
