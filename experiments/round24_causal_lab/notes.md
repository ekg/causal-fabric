# Round-24 exact causal-code laboratory

Bounded exact tools and witnesses (no floats, randomness or timeouts):

- **Finite-window residuals / transducer minimization.** For the two-state
  parity Mealy machine, bounded residual classes stabilize at 2 by cap 1.  For
  the two-tick delay machine `(a,b) |-> (b,x)`, output `a`, residual classes are
  `1,2,4,4,4` for caps `0..4`, stabilizing at the exact 4-state realization by
  cap 2.  This demonstrates exact bounded minimization and the distinction
  between finite-window approximants and an exact finite-state residual theory;
  it is calibration only and no asymptotic impossibility is inferred from a
  bounded cap.
- **Memoryless partition enumeration.** Among the 6 balanced binary output
  functions on 4 states there are 12 orthogonal unordered pairs (out of 15
  total unordered function pairs), 8 orthogonal unordered function triples
  (48 ordered triples, from 2^3 orientation choices), and exactly 3 unordered
  partition classes (1 unordered partition triple); this is the finite
  partition graph K3 behind the q=2,D=0 characterization.
- **Collision profile.** The scalar C5 code has 32 states, 8 broadcast classes
  and uniform fiber size 4, checked exactly.
- **Transfer-matrix decoder.** Over GF(2), `M=[[1,z],[z,1+z^2]]` has
  determinant `1` and `M*adj=I mod z^4` with `adj=[[1+z^2,z],[z,1]]`; the causal
  adjugate identity is checked by exact truncated convolution. (The earlier
  `M=[[1,z],[z,1]]` text was incorrect and is corrected here.)

The lab records open frontiers: exhaustive nonlinear causal encoder search
beyond memoryless D=0/D=1 and small grids; finite-window-to-infinite existence
requires a compactness argument (Kőnig's lemma for finitely branching trees)
under finite alphabets; symbolic SAT/SMT scaling and global minimality remain
open.  These are research frontiers, not blockers for the bounded certificates.


## Post-audit expansion

The lab now has eight checks: original transducer residuals, memoryless partitions,
C5 collision profile and transfer-matrix decoder, plus an exact finite-field
projective decoder grid (q=2,3; D=0,1,2; rows q=2 (streams,pairs)=(3,3),(6,15),(12,66), q=3=(4,6),(12,66),(36,630)), graph/higher-order
checks (C5 chromatic/fractional values and binary k=3 all-source/all-omission
parity recovery), SAT-style negative-certificate/plain-backtracking checks, and an
explicit realizability-hierarchy check distinguishing finite-window signatures,
arbitrarily extendible prefixes, infinite causal existence and finite-state
realizability.  The delay-L residual-state count grows as 2^(L+1) for L=0..3,
while each finite truncation is realizable; no bounded-cap result is promoted to
an unbounded impossibility claim.
