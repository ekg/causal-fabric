# Round-18 lane `round18_heterodox9` — final adversarial/heterodox completion audit

Independent final completion audit of the integrated Round-18 state at base
commit `c47b42a` (clean pushed main). Owns only
`experiments/round18_heterodox9/**` and `tests/test_round18_heterodox9.py`;
all sibling lanes and root documents are opened only as committed
text/JSON/TSV data, never imported or edited.

## 1. Snapshot and documentation audit

Expected integrated snapshot verified at base `c47b42a` (before this new
audit lane): **5,106 total claims / 1,096 Round-18** with **791 proved / 198
independently reproduced / 75 conjectural / 32 refuted**; **82 Round-18 lane
manifests**; **529 Round-18 manifest hashes** (tools/verify_manifests.py
accounting: 441 source + 82 results + 6 manifest-specific extra-key hashes;
own direct recount matches); **4,260 collected tests across 337 files** and
**Lake 65 jobs** in `/tmp/repro_final_r18_3.log`. `GOAL_SPEC.md`,
`STATUS.md` and `README.md` each carry the complete snapshot; `report_round18.md`
defers explicitly to `STATUS.md`/commit message; `manuscript_round18.md`
carries 82/529 but omits the explicit 5,106/1,096/4,260 tokens (discrepancy
D03, documentation only).

Stale snapshot strings (`5,030`, `1,020 Round-18`, `4,175`, `480 Round-18`
hashes, `75 lanes/manifests`) do not occur in any current-summary context.
Remaining old numbers are in explicitly historical/pre-wave/Round-17 contexts
(e.g. STATUS.md Round-17 Wave-3 "Final quick ... 75 manifests"; manuscript
pre-wave-4 174-hash parenthetical).

## 2. Manifests, hashes, schema, owner, prefix, root integration

All 82 target manifests verify results SHA-256/bytes and all 529 hash entries
check clean with 0 mismatches. Every lane claims file has the 9-column header
and `claim_count`; all 1,096 lane claims appear in root `claims.tsv` with
identical text and `round=18`; all root Round-18 ids are `R18*` and all owners
are non-empty. Two tooling notes: root `claims.tsv` CSV-quotes at least one
field (`R18OA3-08`), so a CSV-aware TSV reader is required (D02); 13 older
lanes keep lane-local bare ids or blank manifest prefix/owner, reconciled in
root (D04).

## 3. `round18_heterodox8` D01–D08 remediation and historical preservation

Verified in current target files: D01 `R18SNG3-04` = 3120 undecided on
`F_2^3` (not 2580; notes table holds both); D02 caps 1296 = 6^4 and 16 = 2^4;
D03 orthogonality cap per `(m,r)` with totals 1,6,28,77,174,250; D04
`R18MW6-01..11`; D05 65,812 / 65,808 labels; D06 root `proved` status retained
for scoped claims R18CB5-07/08 with "scoped" text; D08 product-expansion
wording. The historical discrepancy register D01–D10 and verdict ledger
V01–V18 and `remediation_verification` keys are preserved unchanged. Minor
note D01: heterodox8 prose says `R18SNG3-11` states both counts, but that claim
does not mention them (the lane notes table does); editorial only.

## 4. Refutation consistency

No promoted theorem, counterexample, sharp bound, equivalence or impossibility
claim is refuted by existing audit ledgers. The 32 refuted Round-18 root rows
are historical rejected subclaims/inferences/novelty claims. The single
refuted verdict in `round18_heterodox8` (V13) concerns only the `F_2^3`
undecided reporting count (2580 -> 3120), no theorem.

## 5. Independent exact headline spot checks (self-contained code)

- `Q(T_pauli)=2` obstruction arithmetic: F_2 729-assignment Lemma-2 check
  (3 good / 0 cross exceptions); T_pauli support 16; box
  `[[0,1],[0,2],[0,3],[0,3]]` gives coefficients `[1,1]` -> `<2>_4`;
  det P = -4 and P^{-1} M_a P = I_2 (x) rho_a over Q for all 4 slices.
- `Q(M_2)=2`: slice-block rank formula rank S = 2 rank N in {0,2,4} for all 16
  coefficient masks, zero only at zero; Strassen 7-term expansion equals M_2 on
  all 64 index triples over Z.
- `Q(M_{3,4,4})=8`: committed integer maps contract by tr(Z_l X_i Y_j) to
  diag(8,1,2,2,4,20,35,56) on 8 diagonal slots, max entry 42, all constants
  nonzero -> `<8>_3 <= M_{3,4,4}` over Q.
- `Q~(T)` critical values: c^3 = 729/16 in (27,64); c^2 in (12,13);
  c > sqrt(6); targets n=1..12 exact and minimal; 2^{2n-1} < c^n holds n<=6
  and fails at n=7.
- Group restriction: own exact determinant inclusion-exclusion (256 subsets,
  8x8 determinants) gives c_top -128 (D4), 384 (Q8), inversion signs -1,
  I_8(D4)=5160960, I_8(Q8)=-15482880, ratio -1/3, R_8 ratio (-3)^8=6561,
  MOD prime = 1 mod 24, 2*16! < MOD.
- CA: Myhill-Nerode q_min ECA150=4, ECA45=4, ECA0=1, ECA1/127/128/254=3;
  Rule-150 n=5,7,8 order 3,7,4, group size 15,49,32, D1 = j+min(s,n-s),
  tau reachability verified; B_1 Q_{1,1}=1 in R_5.
- ca_higherdim code duality: Rule-150 symmetric circulant P, GF(2) check
  C_P^perp = C_{(P^T)^{-1}} as vector sets and lambda equality on all 256 cuts
  at N=4 and 137 cuts |A|<=2 at N=8 (0 mismatches).

## 6. Manuscript structure and prose scan

22 proof blocks all terminate with QED (23 QED markers including one inline
summary); 30 numbered bibliography entries; wave-17/audit remediation prose
present; no unqualified overclaim pattern in scanned prose (`unconditional`
uses are scoped to single-copy/Delta separations or explicitly conditional).
Discrepancy D03 remains documentation-only.

## 7. Verdicts, discrepancies, opens

16 verdicts: 13 confirmed, 2 qualified, 0 refuted, 1 open (full 5-minute suite
not re-run inside this audit; committed log + own lane pytest relied on).
6 discrepancies: 0 medium, 2 low (D02 CSV quoting, D03 manuscript snapshot
token omission), 4 informational (D01 note wording, D04 legacy lane-local
schema, D05 labelled historical snapshots, D06 manuscript structure).
No blocker or required mathematical fix.

## 8. Reproduce

```
python3 -m experiments.round18_heterodox9.run_all
python3 -m pytest -q tests/test_round18_heterodox9.py
```

Bounded exact caps are declared in `manifest.json`/`caps`; no wall-clock or
random value is recorded.


## Post-integration reconciliation (coordinator)

This audit was performed at base `c47b42a` on the 82 pre-existing lane
manifests (target-scope: 5,106 claims / 1,096 Round-18 = 791/198/75/32,
4,260 tests/337 files, 529 hashes, Lake 65). After merging this 12-claim
audit lane, the final self-inclusive root snapshot is 5,118 claims / 1,108
Round-18 (799/201/76/32), 83 manifests, 537 verify_manifests hashes and
4,271 collected tests across 338 files (final full quick run, Lake 65 jobs).
The historical audit-target readings, verdict ledger (13 confirmed/2
qualified/0 refuted/1 open) and discrepancy register (0 medium/2 low/4
informational) are preserved; D03 manuscript snapshot tokens and D01
editorial note were repaired, and the ephemeral `/tmp` reproduction-log check
was replaced by deterministic root-doc/commit evidence.
