# Erratum to Round-24 memory notes (D=1 second projective family)

Round-24 `experiments/round24_memory_rigidity/notes.md` line 13 incorrectly
stated that at `D=1` the second projective class has `b=0`, suggesting the
common memory bound could be smaller.  The Round-24 family is indexed by
`b : Fin D -> F_q`; for `D=1` this is one coefficient `b_0 in F_q`, giving
all `q` constant choices `b in F_q` and streams

`Z_b(s) = B_s + b A_{s-1}`.

Thus both `A_{s-1}` and `B_{s-1}` are needed by the full optimal family, the
common encoder state count remains `q^(2D)=q^2` at `D=1`, and there is no D=1
exception.  The historical Round-24 file is preserved byte-identically; this
erratum and the Round-25 corrected check supersede the erroneous sentence.
