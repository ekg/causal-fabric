# W8-G coding/hardening lab

Deterministic stdlib-only lab for `notes/computation_as_spacetime/wave8/W8-G_coding_hardening_exact.md`.

Files:
- `w8g_coding_hardening.py` — producer; writes `results.json`; reports producer check count.
- `independent_check.py` — does not import producer; re-derives Hadamard/Paley bases, bracket arithmetic, repeated-fault P1 scans, parity 1-SLR and hypercube checks.
- `tests/test_w8g_coding_hardening.py` — unittest suite.

Run from `/home/erikg/causal-fabric`:
```bash
python3 experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/w8g_coding_hardening.py
python3 experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/independent_check.py
python3 -m unittest experiments/computation_as_spacetime/wave8/W8_G_coding_hardening/tests/test_w8g_coding_hardening.py -v
```

Observed on the Wave-8 pass (2027-01-02):
- Producer: `{"all_passed": true, "producer_checks": 1021}`.
- Independent checker: `{"checks": 377, "failures": [], "ok": true}`.
- Unittest: 11 tests OK.
- `results.json`: 147,188 bytes; SHA-256 `343f35f936f358fa962ce6c9d0a807da850b4f425a77b429fd3468d66f85aa11`.

What is checked:
- Explicit binary linear/nonlinear base codes: Paley Hadamard H20/H24/H28 and their binary codes, simplex codes, [7,4,3], [11,4,5], [14,4,7], [15,5,7], [30,5,15], [10,3,5], [9,5,3], Nordstrom–Robinson (16,256,6), Nadler (12,32,5), and all base parameters used in the exact growing-`f` families.
- Exact `r_2(n,f)` construction samples for `n=3,4` (`f=0..20`) and `n=5` (exact residue bases and samples) match the lower-bound formulas; `n=1,2` arithmetic checked `f=0..200`.
- Finite database brackets for `r_2(n,4)` `n=1..29` and `r_2(n,6)` `n=1..17`, by exact integer arithmetic on transcribed Brouwer entries plus Hamming and shortening upper bounds; linear witnesses are recorded as codetables.de database records.
- Repeated-fault P1 exhaustive scans: f=1 bridge R1 (208), f=2 bridge C2 (2,752), f=3 bridge C2 (1,196), count-blind high-arity f=2 (116) and f=3 (520), count-blind single-connector m=f+2 f=2 (224) and f=3 (1,196); W7 Rule C failure on the bridge interface (first failure at 14 checks); count-blind interval predicate scan.
- Parity f=1 1-SLR on K3..K6, hypercube maximum-code uniqueness for m=2..4, linear dual identity spot checks, and rate-bound arithmetic.

What is **not** shown by the lab:
- Database `[R]` values (Brouwer/codetables) are not re-proved; only integer bracket arithmetic and the explicitly constructed codes are machine-checked.
- Finite exhaustive P1 scans do not prove all-epoch claims by themselves; the all-epoch P1 theorems are the analytic one-step induction proofs in the note.
- No all-parameter `r_2(n,4)`/`r_2(n,6)` claim; no asymptotic exact constant for `f=o(n)` or `f=Θ(n)`; no general nonlinear bounded-degree 1-SLR impossibility; no 1D universal impossibility (Gács boundary retained).
