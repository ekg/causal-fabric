# Round-24 memory, finite-state minimality, rigidity and stability

## Explicit memory bounds for the projective construction

For the `(q+1)q^D` construction over `F_q`:

- **Per-stream encoder:** a first-class stream `Y_a(s)=A_s+sum_{j=0}^D a_j
  B_{s-j}` needs at most the last `D` symbols of `B`; a second-class stream
  `Z_b(s)=B_s+sum_{j=0}^{D-1} b_j A_{s-1-j}` needs at most the last `D`
  symbols of `A`.  Thus `q^D` states (`D ceil(log2 q)` bits) suffice per stream.
- **Common encoder:** storing the last `D` symbols of both source coordinates
  gives `q^{2D}` states (`2D ceil(log2 q)` bits); this is an upper bound (for
  `D=1` the second class has `b=0`, so the actual common state can be smaller).
- **General decoder:** for a pair with 2x2 polynomial transfer matrix `M(z)`,
  determinant `z^k u(z)`, `0<=k<=D`, `u(0)!=0`, and adjugate `adj(M(z))`, the
  polynomial identity `u(z) z^k X(z)=adj(M(z)) Y(z)` gives a finite-window
  decoder storing the last `D` decoded source pairs and the last `D+1` output
  pairs: `q^{4D+2}` states (`(4D+2) ceil(log2 q)` bits).  The decoder recovers
  `X_s` at time `s+k<=s+D`.  This is an explicit implementation bound, not
  claimed tight; the mixed pair admits a smaller recurrence.

The lane's `decoder_window_exact_simulation` executes this state recurrence on
all sequences in the small declared grids (or a deterministic sequence set when
the exhaustive state cap would be exceeded) for first-first, mixed and
second-second pairs; every recovered symbol matches.

## Residual/Hankel lower bounds for the declared family

- **Encoder lower bound `q^D`:** for the first-class stream `a(z)=z^D`, at time
  `s` with future `A=B=0`, the next `D` outputs reveal `B_{s-D},...,B_{s-1}`.
  All `q^D` past `B` blocks have distinct future output residuals, so any
  deterministic state realization producing this stream needs at least `q^D`
  states (`D ceil(log2 q)` bits).  This is a residual/Myhill–Nerode
  distinguishability argument, checked exactly for `q=2,D=0..3`.
- **Decoder lower bound `q^D`:** for the pair `(Y_0=A, Y_{z^D}=A+z^D B)`, at
  time `s` the pending `A_{s-D+1},...,A_s` must be delivered at the next `D`
  deadlines; fixed future inputs make these `q^D` pending blocks distinct
  residual requirements, so any decoder needs at least `q^D` states.  Checked
  exactly for `q=2,D=0..3`.

Thus the explicit construction has linear-in-`D` bit memory (`D log q` bits per
essential symbol) and exponential-in-`D` state count (`q^D`), with matching
`q^D` lower bounds *for the declared construction streams*.  Whether every
optimal code attaining `(q+1)q^D` must have state at least `q^D` or can be
memory-compressed remains open; no global minimality claim is made.

## Delay cannot be exploited memorylessly

At `q=2,D=1`, a memoryless stream emits `Y_s=f_s(X_s)`; because future source
symbols are independent, a pair decoder at deadline `s+1` still needs the
time-`s` pair of outputs to determine `X_s`.  Hence each fixed time gives a
balanced binary partition, and edges require pairwise orthogonal partitions.
Exact enumeration of the six balanced functions on 4 states shows the maximum
pairwise orthogonal family has size `3`, not `6`; therefore reaching `M_2(1)=6`
requires memory/history dependence.  This is an exact collapse theorem for the
memoryless subclass (`M^{memless}_{2}(D)=3` at `D=0,1` for complete graphs).

## Rigidity at `q=2,D=0`

There are exactly three balanced binary partitions of four states, all pairwise
orthogonal.  Equality `m=3` on `K3` requires assigning all three partitions
bijectively (6 ordered assignments), and all valid assignments are equivalent
under vertex and partition relabeling; `K2` may use any distinct ordered pair
(6 choices).  General `D>0` equality/rigidity and quantitative stability
(near-optimal `m >= (1-epsilon)(q+1)q^D` forcing approximate partition
structure) are recorded as open; no universal extremizer classification is
claimed.
