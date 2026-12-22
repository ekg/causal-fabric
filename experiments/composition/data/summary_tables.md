# Lane 8 generated summary tables

All tensor ranks, Gram characteristic polynomials, tangle values, and
finite-domain coarse-graining checks are exact integer/rational results.

## Calibration graph tensors

| rule | party cut ranks | Gram charpoly (all parties) | g | s_i (bits) |
|---|---|---|---|---|
| 90 | [4, 4, 4] | [1,-8,24,-32,16] | 2 | [2, 2, 2] |
| 102 | [4, 4, 4] | [1,-8,24,-32,16] | 0 | [2, 2, 2] |
| 170 | [4, 4, 4] | [1,-8,24,-32,16] | 0 | [2, 2, 2] |

## Minimal non-LU gluing witness (amplitudes in {0,1,2}^8)

- T1 amplitudes: `[0, 0, 1, 1, 1, 1, 0, 2]` (W class, W)
- T2 amplitudes: `[0, 1, 1, 0, 1, 0, 2, 1]` (GHZ class, GHZ)
- T1 tangle normalized: 0
- T2 tangle normalized: 1/2
- Summary equal: True

Party-cut summary (both T1 and T2):

| party | rank | norm2 | Gram charpoly |
|---|---|---|---|
| 0 | 2 | 8 | ['1', '-8', '8'] |
| 1 | 2 | 8 | ['1', '-8', '8'] |
| 2 | 2 | 8 | ['1', '-8', '8'] |

Gluing to parity neighbor N(C,D,E) = delta_{C,D xor E}:

| cut | T1 rank | T1 charpoly | T2 rank | T2 charpoly | same |
|---|---|---|---|---|---|
| A | 2 | ['1', '-16', '32'] | 2 | ['1', '-16', '32'] | True |
| B | 2 | ['1', '-16', '32'] | 2 | ['1', '-16', '32'] | True |
| D | 2 | ['1', '-16', '48'] | 2 | ['1', '-16', '48'] | True |
| E | 2 | ['1', '-16', '48'] | 2 | ['1', '-16', '48'] | True |
| AB | 2 | ['1', '-16', '32', '0', '0'] | 2 | ['1', '-16', '32', '0', '0'] | True |
| AD | 3 | ['1', '-16', '64', '-64', '0'] | 4 | ['1', '-16', '56', '-64', '16'] | False |
| AE | 3 | ['1', '-16', '64', '-64', '0'] | 4 | ['1', '-16', '56', '-64', '16'] | False |

Gluing to copy neighbor N(C,D,E) = delta_{E,C} (control):

| cut | T1 rank | T2 rank | same |
|---|---|---|---|
| A | 2 | 2 | True |
| B | 2 | 2 | True |
| D | 1 | 1 | True |
| E | 2 | 2 | True |
| AB | 2 | 2 | True |
| AD | 2 | 2 | True |
| AE | 2 | 2 | True |

## Support-4 local-frame witness

- T1 amplitudes: `[0, 1, 1, 1, 1, 0, 0, 0]`
- T2 amplitudes: `[0, 1, 1, 0, 1, 0, 1, 0]`
- local map scaled equality: True
- interface map correction equality: True

| composite cut | T1 rank | T1 charpoly | T2 rank | T2 charpoly | same |
|---|---|---|---|---|---|
| A | 2 | ['1', '-8', '12'] | 2 | ['1', '-8', '12'] | True |
| B | 2 | ['1', '-8', '12'] | 2 | ['1', '-8', '12'] | True |
| D | 2 | ['1', '-8', '12'] | 2 | ['1', '-8', '16'] | False |
| E | 2 | ['1', '-8', '12'] | 2 | ['1', '-8', '16'] | False |
| AB | 2 | ['1', '-8', '12', '0', '0'] | 2 | ['1', '-8', '12', '0', '0'] | True |
| AD | 3 | ['1', '-8', '16', '-8', '0'] | 3 | ['1', '-8', '20', '-16', '0'] | False |
| AE | 3 | ['1', '-8', '16', '-8', '0'] | 3 | ['1', '-8', '20', '-16', '0'] | False |

## Ring exact coarse-graining (N=3, all partitions)

| rule:k | observable | proper exact count | min image c | counts by c | cheaper total | cheaper state bits |
|---|---|---|---|---|---|---|
| 90:1 | parity | 59 | 2 | {'2': 1, '3': 7, '4': 13, '5': 19, '6': 13, '7': 6} | 21 | 21 |
| 90:1 | site0 | 8 | 4 | {'4': 1, '5': 2, '6': 3, '7': 2} | 1 | 1 |
| 90:2 | parity | 59 | 2 | {'2': 1, '3': 7, '4': 13, '5': 19, '6': 13, '7': 6} | 21 | 21 |
| 90:2 | site0 | 8 | 4 | {'4': 1, '5': 2, '6': 3, '7': 2} | 1 | 1 |
| 45:1 | parity | 9 | 4 | {'4': 1, '5': 3, '6': 2, '7': 3} | 1 | 1 |
| 45:1 | site0 | 1 | 7 | {'7': 1} | 0 | 0 |
| 30:1 | parity | 11 | 4 | {'4': 1, '5': 3, '6': 4, '7': 3} | 1 | 1 |
| 30:1 | site0 | 1 | 7 | {'7': 1} | 0 | 0 |
| 110:1 | parity | 11 | 4 | {'4': 1, '5': 3, '6': 4, '7': 3} | 1 | 1 |
| 110:1 | site0 | 1 | 7 | {'7': 1} | 0 | 0 |
| 204:1 | parity | 224 | 2 | {'2': 1, '3': 14, '4': 61, '5': 86, '6': 50, '7': 12} | 76 | 76 |
| 204:1 | site0 | 224 | 2 | {'2': 1, '3': 14, '4': 61, '5': 86, '6': 50, '7': 12} | 76 | 76 |

### Rule 90 cost examples

- parity_quotient_c2: classes=2, state bits 1 vs 3, total table bits 12 vs 32 (G=2, P=8, h=2), cheaper total=True
- sample_c5: classes=5, state bits 3 vs 3, total table bits 44 vs 32 (G=15, P=24, h=5), cheaper total=False

## Open block input-aware quotients (w=3, h=1)

| rule | variant | proper exact count | min image c |
|---|---|---|---|
| 0 | traces+final | 15 | 4 |
| 0 | traces | 15 | 4 |
| 0 | final | 4138 | 2 |
| 18 | traces+final | 1 | 7 |
| 18 | traces | 1 | 7 |
| 18 | final | 1 | 7 |
| 90 | traces+final | 0 | None |
| 90 | traces | 0 | None |
| 90 | final | 15 | 4 |
| 204 | traces+final | 0 | None |
| 204 | traces | 15 | 4 |
| 204 | final | 0 | None |
| 255 | traces+final | 15 | 4 |
| 255 | traces | 15 | 4 |
| 255 | final | 4138 | 2 |
| 30 | traces+final | 0 | None |
| 30 | traces | 0 | None |
| 30 | final | 0 | None |
| 45 | traces+final | 0 | None |
| 45 | traces | 0 | None |
| 45 | final | 0 | None |
| 110 | traces+final | 0 | None |
| 110 | traces | 0 | None |
| 110 | final | 0 | None |

## Approximate parity quotient (uniform law over 8 states)

| rule | one-step errors | L=1 | L=2 | L=3 | L=4 | L=5 | L=6 | L=7 | L=8 |
|---|---|---|---|---|---|---|---|---|---|
| 45 | 2 | 2 | 0 | 2 | 0 | 2 | 0 | 2 | 0 |
| 30 | 2 | 2 | 5 | 8 | 8 | 8 | 8 | 8 | 8 |
| 110 | 1 | 1 | 1 | 4 | 4 | 4 | 4 | 4 | 4 |
| 54 | 2 | 2 | 5 | 8 | 8 | 8 | 8 | 8 | 8 |
| 90 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| rule | TV L=1 | TV L=2 | TV L=3 | TV L=4 | TV L=5 | TV L=6 | TV L=7 | TV L=8 |
|---|---|---|---|---|---|---|---|---|
| 45 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 30 | 1/4 | 5/8 | 1 | 1 | 1 | 1 | 1 | 1 |
| 110 | 1/8 | 1/8 | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 |
| 54 | 1/4 | 5/8 | 1 | 1 | 1 | 1 | 1 | 1 |
| 90 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
