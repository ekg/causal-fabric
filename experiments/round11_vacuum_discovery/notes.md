# Round-11 lane A1 — automatic vacuum/background discovery from the local rule

Owner: `round11-vacuum-discovery`.  Deliverables: deterministic core
(`core.py`), runner (`run_all.py`) -> `data/results.json`, manifest, this file,
`claims.tsv`, and `tests/test_round11_vacuum_discovery.py`.

Nothing in the discovery pipeline is rule-specific or word-specific: the scan
takes only the ECA rule number `R`, a declared rule panel and explicit finite
caps.  Expected background words appear only in the post-hoc `WITNESSES` table
in `run_all.py`, which verifies the already-computed discovery output.

## 1. Conventions (Round-11 brief / project `context.md`)

- **ECA rule:** `f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`, `R in 0..255`.
- **Ring convention:** a length-`p` spatial word stores cell `i` in bit `i` of
  an integer, cell `0` leftmost; synchronous radius-one update
  `F_R(x)[i] = f_R(x[i-1], x[i], x[i+1])` with indices mod `p`.
- **Shift:** `shift_s(w)[i] = w[(i - s) mod p]` (pattern moves right by `s > 0`).
  `rotate_int(x, s, p)` is this map on integers.  Signed representative of `s`
  is the unique integer in `(-p/2, p/2]` congruent to `s mod p`.
- **Periodic background class:** the shift equivalence class of a temporal
  cycle of `F_R` on *primitive* words (minimal spatial period `p`).  The class
  representative is the lexicographically smallest rotation over all rotations
  of all states in the cycle.
- **Shift return:** for a class representative `w`, the least `q >= 1` such
  that `F_R^q(w) = shift_d(w)` for some `d` (`0 <= d < p`).  Then the temporal
  period is `L = q * p / gcd(p, d)`.
  - `q = 1, d = 0`: `fixed_point`;
  - `q = 1, d != 0`: `shift_ether` (single-step traveling background);
  - `q > 1`: `general_temporal_cycle` (`d != 0`: generalized `q`-step shift
    wave, e.g. the Rule-54 ether; `d = 0`: plain temporal cycle).
- **Dedup:** shift orbits only (no reflection, no time reversal).
- **Exact arithmetic:** all ranks/periods/hashes are exact integer/boolean
  arithmetic and SHA-256; no floating point anywhere in this lane.

## 2. Discovery algorithm

For a rule `R` and declared cap `p_max`:

1. For each `p = 1..p_max`, build the exact functional graph of `F_R` on the
   `2^p` states of the `p`-ring and extract all temporal cycles
   (`ring_functional_cycles`).
2. Keep only cycles whose states have minimal spatial period exactly `p`
   (checked on the cycle states; see Lemma 1).
3. Deduplicate cycles into shift classes: the class key is the minimum (word
   lexicographic order, encoded numerically by bit reversal) over all rotations
   of all states in the cycle (Lemma 2).
4. For each new class compute the shift return `(q, d)` by scanning
   `F_R^t(w)` for the first rotation of `w`; classify the class and record
   an independent traversal count of cycles/states.
5. Build an exact certificate per class (capped for the high-multiplicity
   control rules; see caps): minimal spatial period check, exact `F_R(w)`,
   the phase formula over the whole period, minimality of `L` and `q`, orbit
   closure/membership, and SHA-256 hashes of the orbit and the cycle.
6. Separately (bounded evidence, not part of the periodicity proof) run an
   exhaustive attractor/basin census on declared small rings and a
   deterministic LCG sample on one larger ring.

No candidate word is seeded, filtered or ranked by any expected answer.

## 3. Lemmas and bounded-scope proofs

**Lemma 1 (minimal spatial period is constant on a temporal cycle).**  For a
word `y`, the set of words with spatial period dividing `d` is closed under
`F_R` because `F_R` commutes with `shift_d`.  If `x` is on a cycle of length
`L` and `F_R(x)` has minimal period `d`, then `x = F_R^{L-1}(F_R(x))` is also
`d`-periodic, so `period_min(x) <= period_min(F_R(x))`; the reverse inequality
is immediate.  Hence checking `period_min` on one cycle state is exact.

**Lemma 2 (canonical key detects shift equivalence).**  Define
`key(C) = min { reverse_bits(shift_s(y)) : y in C, 0 <= s < p }` where numeric
order of `reverse_bits` equals lexicographic order of the cell-order word.  If
`key(C1) = key(C2)`, then some `y1 in C1`, `y2 in C2` and `s1, s2` satisfy
`shift_{s1}(y1) = shift_{s2}(y2)`, so `y2 = shift_{s1-s2}(y1)`.  Since `F_R`
commutes with shifts, `shift_{s1-s2}(C1)` is an `F_R`-cycle containing `y2`,
hence equals `C2`.  Conversely shift-equivalent cycles have the same key.
Same key implies same cycle length and same `(q, d)`.

**Lemma 3 (temporal period identity).**  If `F_R^q(w) = shift_d(w)` with `w`
primitive, then by induction `F_R^{q k + r}(w) = shift_{k d}(F_R^r(w))` for all
`k, r >= 0`, so `F_R^L(w) = w` exactly when `p | L d / q`, giving the least
temporal period `L = q * p / gcd(p, d)`.  This holds for fixed points
(`q=1, d=0 -> L=1`), shift ethers (`q=1 -> L=p/gcd(p,s)`) and generalized
shift waves.  Verified exactly for every reported class.

**Lemma 4 (completeness for `p <= p_max`).**  Every temporal cycle of `F_R`
whose minimal spatial period is `p <= p_max` appears in the functional graph
of the `p`-ring (the CA restricted to `p`-periodic words is exactly `F_R` on
the `p`-ring), and steps 2-3 assign it to exactly one shift class.  Hence the
panel counts are exact within the declared cap `p <= 16`.  This says nothing
about periods exceeding the cap (see Section 7).

**Lemma 5 (finite-ring attractor completeness).**  On a ring of size `n`, every
cycle state has minimal spatial period `d` dividing `n` (Lemma 1); when
`n <= p_max` the class is one of the classes discovered at `p = d`.  In the
reported census rings `n in {4, 6, 8, 10, 12, 14}` (all `<= 16`) every one of
the `262080` classified ring states matched a discovered class with zero
unmatched states and zero period-consistency failures.

## 4. Caps (declared finite bounds)

- `p_max = 16` for every rule in the panel.
- Certificate cap: `1024` per required-panel rule (all required classes are
  actually certified: the largest required count is 803 for Rule 184);
  `32` per high-multiplicity control rule (170, 204), which are reported as
  `truncated: true` with total counts and a SHA-256 digest over all class keys.
- Basin census rings: `n in {4, 6, 8, 10, 12, 14}`; top `8` basin classes are
  listed per ring, with `all_basin_sha256` committing to the full mapping.
- Deterministic LCG probe: ring size `56`, `32` trials, `160` steps, seed
  `20261101`, trial stride `7919`, periodic-return cap `256`.
- All finite caps are explicit in `results.json` under `caps` and in
  `manifest.json`.

## 5. Exact panel results (`p <= 16`)

All counts are exact; every reported class certificate passed with zero
failures.  Total across the 12-rule panel: `143693` functional-graph cycles
scanned, `142602` primitive cycles, `18775` shift classes, `1239` certificates,
`1193994` certificate checks, `0` failures.

| rule | role | classes | fixed | shift ethers | general cycles | certified | truncated |
|---|---|---:|---:|---:|---:|---:|---|
| 110 | required primary ether | 26 | 1 | 4 | 21 | 26 | no |
| 54 | required ether temporal cycle | 53 | 1 | 7 | 45 | 53 | no |
| 184 | required shift-ether rich | 803 | 2 | 801 | 0 | 803 | no |
| 30 | required chaotic | 31 | 2 | 4 | 25 | 31 | no |
| 45 | required chaotic | 72 | 1 | 4 | 67 | 72 | no |
| 22 | required chaotic | 24 | 2 | 5 | 17 | 24 | no |
| 90 | required additive | 163 | 2 | 14 | 147 | 163 | no |
| 0 | negative trivial | 1 | 1 | 0 | 0 | 1 | no |
| 255 | negative trivial | 1 | 1 | 0 | 0 | 1 | no |
| 8 | negative trivial | 1 | 1 | 0 | 0 | 1 | no |
| 170 | control (all primitive shift) | 8800 | 2 | 8798 | 0 | 32 | yes |
| 204 | control (all primitive fixed) | 8800 | 8800 | 0 | 0 | 32 | yes |

Shift-return histograms (all exact, from `results.json`):
- Rule 110: 1 fixed, 4 shift ethers, 18 generalized shift waves (`q>1, d!=0`),
  3 plain temporal cycles.
- Rule 54: 1 fixed, 7 shift ethers, 23 generalized shift waves, 22 plain
  temporal cycles (the ether `0001` class is a generalized shift wave).
- Rule 184: 2 fixed, 801 shift ethers, no general cycles within the cap.
- Rules 30 / 45 / 22 / 90: (2,4,22,3) / (1,4,61,6) / (2,5,8,9) /
  (2,14,60,87) for (fixed, shift, generalized wave, plain cycle).
- Rule 170: 2 fixed, 8798 shift ethers; Rule 204: 8800 fixed.
- Rules 0, 255, 8: one fixed point each.

### 5.1 Rule-110 ether (recovered without hardcoding)

The scan finds exactly four pure-shift classes for `p <= 16`:
`00010011011111` (`p=14, s_raw=10, s_signed=-4, L=7`), `00101111`
(`p=8, s_raw=5, s_signed=-3, L=8`), `001111011` (`p=9, s_raw=3, s_signed=3,
L=3`), `0111` (`p=4, s_raw=2, s_signed=2, L=2`).  This matches the Round-9
pure-shift census exactly.  The ether certificate records
`F_R(w) = 00110111110001`, `F_R^t(w)[i] = w[(i - 10 t) mod 14]` verified on
`98` cells (`7` phases x `14` cells), `L=7` minimal, `q=1, d=10` minimal,
`14` orbit states in `2` F-cycles, orbit SHA-256
`832b69ad40c9a979de9ffeebcaeac8dfdc793bb3708bc8a44955e6f6eebb935f`.

### 5.2 Rule-54 ether (recovered as a general temporal cycle)

The scan finds the ether class `0001` at `p=4` as a `general_temporal_cycle`:
`F_R` cycle `0001 -> 1011 -> 0100 -> 1110 -> 0001` (`L=4`), shift return
`q=2, d=2` (`F_R^2(0001) = 0100 = shift_2(0001)`), `8` orbit states in `2`
F-cycles.  The orbit is the union of the two Round-9 Rule-54 cycles
(`0001` orbit and `0010` orbit): `{0001, 0010, 0100, 0111, 1000, 1011, 1101,
1110}`.  Orbit SHA-256 `18bc5c38...`, cycle SHA-256 `f1e8c94c...`.  The
phase formula is verified in its generalized form
`F_R^(2k+r)(w) = shift_(2k)(F_R^r(w))` on `16` cells.

### 5.3 Rule 184 and negative controls

- Rule 184 discovers fixed points `0` and `1` (`p=1, s=0, L=1`) plus `801`
  shift-ether classes within `p <= 16`; the smallest are `01` (`p=2, s=1,
  L=2`, particle ether), `001`/`011` at `p=3`, `0001`/`0111` at `p=4`.
- Rules `0`, `255`, `8` have exactly one class each: the trivial constant fixed
  word `0`, `1`, `0` respectively (explicit negative controls).
- Alignment check: the `8800` classes each of Rules `170` and `204` equal the
  independently computed number of primitive binary necklaces with period
  `<= 16` (`8800`); for Rule 170 every primitive word is a shift ether or the
  two constant fixed points; for Rule 204 every primitive word is fixed.

## 6. Bounded basin/dominance evidence (separate from exact periodicity)

Label: **exact on the declared finite rings, bounded to them; not an asymptotic
or probability claim.**

- Every ring state in `n in {4, 6, 8, 10, 12, 14}` for all 12 rules is assigned
  to an eventual cycle and matched to a discovered background class:
  `262080` state classifications, `0` unmatched, `0` spatial-period failures.
- Rule 110, ring 14 (`16384` states): `15` cycles grouped into `6` classes.
  Largest basin: the ether class `00010011011111` with `8442/16384 = 4221/8192`
  (`51.5%`), exactly reproducing the Round-9 own-ring basin `4221/8192`;
  second `00000001011111` `6692/16384`; fixed `0` `67/16384`.
- Rule 54, ring 4 (`16` states): ether `0001` basin `8/16 = 1/2`, fixed `0`
  `4/16`, shift `0011` `4/16`.
- Rule 184, ring 4: `01` `6/16`, `0001` `4/16`, `0111` `4/16`, fixed `0` and
  `1` `1/16` each.
- Dominance is ring-dependent, not a theorem: Rule 90 on rings 4 and 8 sends
  every state to the zero fixed point (`1/1`), while on ring 14 the largest
  basin is only `49/2048` over `52` visited classes; Rule 110 on ring 10 has
  largest basin `0000011111` `135/256` (not the `p=14` ether, which does not
  fit on ring 10).

Deterministic LCG ring probe (ring `56`, `32` trials, horizon `160`, seed
`20261101`), label **numerically supported, bounded horizon**:
- Rule 110: `1/32` final rows lay on a discovered background orbit (the `p=14`
  ether), `31/32` had minimal spatial period `56 > p_max`.
- Rule 184: `5/32` landed on the `p=2` `01` particle shift ether, `27/32`
  period `56`.
- Rules 0/255: `32/32` on the trivial fixed point; Rules 54, 30, 45, 22, 90,
  170, 204: `0/32` hits, all final periods `56` at this horizon.
This probe is a fixed sample, not a basin estimate; it does not establish
ergodicity, convergence rates, or asymptotic dominance.

## 7. Limitations and open scope

- All exact enumeration claims are bounded by `p_max = 16` and by the declared
  panel.  They do not classify periodic orbits with larger spatial period, nor
  prove anything about the infinite-line global attractor.
- The `q, d` classification is computable from exact temporal cycles within
  the cap; no claim is made that every large-period orbit has small `q` or
  small shift-return.
- LCG ring probe uses a declared deterministic seed and fixed horizon; it is
  bounded numerical evidence only.
- No claim is made about collisions, gliders, velocities of localized defects,
  boundary transducers, or physical/emergent-field interpretation; those are
  separate Round-11 lanes that can consume the discovered background classes
  and hashes from `data/results.json`.

## 8. Reproduction

From repo root:

```
python3 -m experiments.round11_vacuum_discovery.run_all
python3 -m pytest -q tests/test_round11_vacuum_discovery.py
```

`run_all` writes `data/results.json` and `manifest.json` (hashes computed after
final edits).  `data/results.json` contains the exact class certificates,
per-class hashes, traversal/certificate check counters, finite-ring basin
tables, and the bounded LCG probe; all exact failure counters are `0`.

## 9. Next step

Hand the discovered background classes, phase formulas, shift representatives
and orbit hashes to the object-discovery lane: relative to each declared
background trajectory `B_t = shift_{s t}(B_0)` (or generalized
`F^{qk+r}(w) = shift_{kd}(F^r(w))`), define the defect support
`D_t = {i : X_t[i] != B_t[i]}` and run bounded moving-window / transducer
discovery.  For Rule 110 use the recovered ether class `00010011011111`
(`p=14, s=10, L=7`); for Rule 54 use the `0001` generalized cycle
(`p=4, q=2, d=2, L=4`); for Rule 184 use the zero fixed background and the
shift ethers.  The finite-ring basin tables give bounded dominance priors but
must not be reported as asymptotic probabilities.
