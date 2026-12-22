# Coordinator Round-1 audit notes

These are working derivations for integration, not claims to publish without cross-check.

## Calibration normal forms

- Rule 170 on 3 sites has support `(x0,x1)_A (x1,x2)_B (x2,x0)_C`: a triangle of three equality pairs, i.e. the 2×2 matrix-multiplication tensor up to local relabeling. Tensor rank is 7 over C.
- Rule 102=(I+S) is obtained from Rule 170=S by the local party permutation `y_i -> y_i + x_i`. Hence it is locally equivalent to the same triangle.
- Rule 90=(S^{-1}+S). The same local permutation makes `y'_i = x0+x1+x2 = p` for all i. Applying unnormalized Hadamard `H` to each `x_i` gives amplitude
  `sum_x (-1)^{b·x} [p=p(x)] = 4(delta_{b,000} + (-1)^p delta_{b,111})`.
  A diagonal sign gate on `(b_i,p)` at one party cancels `(-1)^p`. The result is
  `4 * sum_{q in {0,1}^2} |q>_A|q>_B|q>_C`, i.e. 4 times the diagonal tensor of local dimension 4, equivalently two GHZ triples.
- All three party cuts of all three states have four nonzero squared Schmidt coefficients `1/4` (unnormalized state norm squared 8 before local transform; transformed sum has four amplitudes 4, norm squared 64). The supplied `seed.py` checks this exactly.
- The six ungrouped-leg cuts are different objects and must be computed separately; party equality does not imply leg equality.

## Scaling

For `t=2^k`, `N=3t`, over GF(2):
`F_170^t = S^t`, `F_102^t = I+S^t`, `F_90^t = S^{-t}+S^t` by Frobenius. `S^{3t}=I` and `S^t F_102^t = S^t+S^{2t}=S^t+S^{-t}=F_90^t`. Residues mod t decouple into t copies. After grouping each block of t cells into one party, the party cuts have rank `4^t=2^{2t}` with flat squared spectrum and entropy `2t`. Rule 90 is `2t` GHZ triples; Rule 102 is t copies of the triangle/MM tensor, hence `3t` EPR pairs in normal form.

## Cost distinctions that must remain explicit

- Under static local invertible party maps, tensor rank is monotone in the relevant restriction sense. Diagonal cost is `log2 d`; Rule 90 has `d=2^{2t}`, cost `2t`; Rule 102 needs `d=rank(M_2^{⊗t})`, which is 7 at t=1 (`log2 7 > 2`) and asymptotically `2^{omega t}` by the standard asymptotic-rank relation. Exact, border, and asymptotic rank must not be interchanged.
- Output translation `S^t` maps Rule 102's full map to Rule 90's full map, but moves output bits between the predeclared parties. Therefore it is not a product of local party maps. If output relabeling across parties is declared free, the pair collapses; if wiring is charged in a causal model, the translation has a cost and the frame must be stated.
- Euclidean price on EPR/GHZ normal forms reduces to a function of existing counts: for equal unit distances it gives `3t` for both the GHZ and EPR normal forms here. It cannot distinguish the calibration pair. The tripod expression gives `6t` for the EPR-rich Rule-102 form and `16t/3` for the GHZ-rich Rule-90 form; any lower-bound use must specify the restriction direction, normalization, and extra geometry selecting the functional.

## Baselines/guardrails

- Flattening ranks equal minimal MPO bond dimensions for a stated open-chain ordering; a new invariant cannot claim to beat that exact optimum for the same ordering/task.
- Causal quotient costs use backward residual-function classes and a free clock/layer transition model; report transition storage and runtime separately.
- No claim of novelty or generic CA complexity without the source audit.
