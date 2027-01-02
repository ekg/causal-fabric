# W7-G lab — coding bounds, r_2(n,4/6), repeated-fault hardening classification

Wave-7 lane W7-G (Computation as Spacetime). Stdlib-only deterministic lab.
No prior files are edited; no commit; no staged files.

## Files

- `w7g_coding_hardening.py` — deterministic producer; writes `results.json`.
- `independent_check.py` — independent checker (does **not** import the
  producer); re-derives tables/constructions/rule checks and compares to
  `results.json`.
- `tests/test_w7g_coding_hardening.py` — 12 unittest checks.
- `results.json` — generated evidence record (`207` producer checks,
  `all_passed=true`).
- `README.md` — this file.

## Commands (from `/home/erikg/causal-fabric`)

```bash
python3 experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/w7g_coding_hardening.py
python3 experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/independent_check.py
python3 -m unittest experiments/computation_as_spacetime/wave7/W7_G_coding_hardening/tests/test_w7g_coding_hardening.py -v
```

Observed in this pass:

- producer: `producer checks: 207/207 passed; all_passed=True`
- independent checker: `{"checks": 507, "failures": [], "ok": true}`
- unittest: `Ran 12 tests ... OK`
- `results.json` SHA-256:
  `0d811b28c1ea41e48b610eacbfc2b525d6fe4d7c95bef79aa183b1f0a6f6fee2`
  (70,597 bytes).

## What the lab checks

### Coding

1. **Transcribed Brouwer database `[R]` arithmetic.** `A_2(n,6)` (n=6..28)
   and `A_2(n,8)` (n=8..28) bounds are transcribed from
   <https://aeb.win.tue.nl/codes/binary-1.html> as read 2027-01-02. Using
   `A_2(m,5)=A_2(m+1,6)` and `A_2(m,7)=A_2(m+1,8)`, the lab derives exact
   values/interval brackets for `r_2(n,4)` (n=1..17) and `r_2(n,6)` (n=1..13).
   The database records are **not re-proved**; the exact table entries that do
   not depend on database records are separately proved by Hamming bounds +
   explicit codes below.
2. **Independent exactness (Hamming + explicit codes).** Exact
   `r_2(n,4)=7` for `n=5,6,7,8` is forced by the radius-2 Hamming bound at
   `r=6` and attained by the Nadler/shortened/punctured Nordstrom–Robinson
   codes; `r_2(9,4)=8` is forced by Hamming at `r=7` and attained by the
   explicit extended quadratic-residue code `[18,9,6]` punctured to
   `[17,9,5]`. The lab reconstructs the octacode from its Z_4 generator
   matrix (Error Correction Zoo eq. (1) `[P]`), verifies the Gray image is
   `(16,256,6)` nonlinear, and verifies the derived `(15,256,5)`,
   `(14,128,5)`, `(13,64,5)`, `(12,32,5)` (Nadler), `(15,128,6)`,
   `(14,64,6)`, `(13,32,6)` codes and their hashes. It also builds the QR
   cyclic `[17,9,5]` code from a GF(2^8) 17th root of unity and verifies the
   extended `[18,9,6]` and shortened `[16,8,5]`, `[15,7,5]` codes.
   Explicit linear `[10,3,5]` and `[11,4,5]` constructions verify the `n=3,4`
   upper bounds.
3. **`r_2(2,f)` exact formula.** For `f=0..200` the lab builds the balanced
   linear `[ceil(3(f+1)/2),2,f+1]` code (column counts over the three nonzero
   patterns of F_2^2) and verifies its min weight equals `f+1` and its
   redundancy equals the Plotkin lower bound `ceil((3f-1)/2)`.
4. **Simplex-repetition explicit upper.** For n=3..5 and d=2..20, verifies the
   linear construction repeating every nonzero F_2^n column
   `q=ceil(d/2^(n-1))` times has all nonzero weights equal to `q 2^(n-1) >= d`.
5. **GV entropy rational samples.** Checks
   `V_2(m,f) (4f)^f <= (11m)^f` (using `e < 11/4`) on declared small (m,f)
   samples; the asymptotic theorem is a hand proof, not a finite claim.
6. **Symmetric-clique coding theorem.** Brute force over all pairs of binary
   words for s=3..7, f=2..4 verifies the exact equivalence
   `|wt(x)-wt(y)| >= f+1` ⇔ no symmetric-radius-1 conflict. Also verifies
   `(t+1) <= 2^t` rate arithmetic, f=1 even-parity recovery on cliques
   K_2..K_8, repetition K_{f+1} recovery for f=2..5, and the conflict witness
   for the `[6,2,4]` code (which satisfies the local-support necessary
   condition but cannot be recovered by any symmetric clique rule at f=2).

### Repeated faults

1. **Threshold rules T_t.** Exhaustive one-step closure on isolated K_m for
   f=1..3, t=1..3, m=2..f+t+2 verifies `hardens ⇔ m >= f+t` (45 cases).
   Carrier test (K_m plus one single-adjacent inert connector) verifies
   carrier-safety ⇔ `t >= 2` at m=f+t (9 cases), plus explicit T_1 leak
   witness where deleting the connector turns it into a permanent bit.
2. **Count-blind necessity.** 20 `(f,m,x)` conflict instances (f=1..4,
   m=2..f+1, x∈{0,1}) verify the identical bit-count input at a deleted block
   port and deleted connector with different required outputs, so no
   count-blind deterministic rule can satisfy both.
3. **Rule C (arity/blank-aware), K_{f+1} blocks, Delta=f+1.** Truth-table
   hashes/symmetry/persistence verified for arities 3..6. Exhaustive one-step
   closure over all deletion sets of size <=f on two connected K_{f+1} blocks
   with length-2 connector path and pendants:
   f=2: 316 trials; f=3: 2,788 trials; f=4: 24,784 trials; zero failures.
4. **Rule L for f=1 isolated K2 + pendant leaves.** Exhaustive closure (10
   trials). The f=1 connected degree-2 connector boundary is recorded: the
   deleted block vertex and deleted connector see the identical symmetric
   multiset `{bit, I}`, so no symmetric rule can satisfy both pristine-return
   requirements with K2 at Delta=2.
5. **Finite blow-ups.** Deterministic base graphs (path16, cycle16, torus4x4,
   heap_tree16, prism16, random4_16 seed 20270107), block blow-up
   `B'_f(G_n)` with `N=(f+1)n+2|E|` (plus pendants for f=2 unported cells),
   max degree `f+1`, min block distance 3. Random 12-epoch campaigns with
   per-epoch budget `f=2,3,4` pass on 16 blow-ups (two record patterns for
   f=3,4); exact one-step closure is the theorem-level evidence, campaigns are
   finite corroboration.
6. **k-core structure.** For the f=3 and f=4 torus blow-ups the f-core is
   exactly the disjoint union of K_{f+1} blocks; for f=2 the 2-core crosses
   connectors (one component of 80 vertices vs 48 block cells), confirming
   why block-separated dimension bounds are stated for f>=3.

## What the lab does not show

- It does not re-prove Brouwer/codetables entries; those are `[R]` records.
- It does not prove all-parameter values of `r_2(n,4)` or growing-`f`
  constants beyond the proven `n=1,2` families and fixed-`n` leading term.
- Finite blow-up campaigns are not asymptotic geometry claims and are not an
  exhaustive rule classification; they corroborate the the analytic
  one-step-closure proof in the note.
- No 1D impossibility, physical, dimension, topology, quantum or agency claim.
  Gacs's asynchronous 1D self-organizing CA remains a boundary `[A]`.
