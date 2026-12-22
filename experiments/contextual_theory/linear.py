"""Exact GF(2) linear/affine helpers and observability rank baselines.

State and input words are tuples of bits.  An affine Mealy machine is

    x' = A x + B a + c        (over GF(2), column vectors)
    y  = C x + D a + d

with n state bits, m input bits and p output bits.  All ranks are exact
Gaussian-elimination ranks over GF(2).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from .model import MealyMachine


def _bits(value: int, width: int) -> tuple[int, ...]:
    return tuple((value >> k) & 1 for k in range(width))


def _int(bits: Sequence[int]) -> int:
    value = 0
    for k, bit in enumerate(bits):
        value |= (int(bit) & 1) << k
    return value


def gf2_rank(rows: Iterable[Sequence[int]], ncols: int | None = None) -> int:
    """Exact rank of a binary matrix given as integer lists (row-echelon)."""
    matrix = [list(int(x) & 1 for x in row) for row in rows]
    if not matrix:
        return 0
    if ncols is None:
        ncols = len(matrix[0])
    rank = 0
    for col in range(ncols):
        pivot = None
        for r in range(rank, len(matrix)):
            if matrix[r][col]:
                pivot = r
                break
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        for r in range(len(matrix)):
            if r != rank and matrix[r][col]:
                for c in range(col, ncols):
                    matrix[r][c] ^= matrix[rank][c]
        rank += 1
        if rank == len(matrix):
            break
    return rank


def gf2_mat_mul(X: Sequence[Sequence[int]], Y: Sequence[Sequence[int]]) -> list[list[int]]:
    if not X or not Y:
        return []
    n = len(X)
    inner = len(X[0])
    if len(Y) != inner:
        raise ValueError("shape mismatch")
    p = len(Y[0])
    out = [[0] * p for _ in range(n)]
    for i in range(n):
        for k in range(inner):
            if X[i][k]:
                for j in range(p):
                    out[i][j] ^= Y[k][j]
    return out


def gf2_mat_vec(X: Sequence[Sequence[int]], v: Sequence[int]) -> tuple[int, ...]:
    return tuple(sum(X[i][j] & int(v[j]) for j in range(len(v))) & 1 for i in range(len(X)))


def gf2_span_basis(vectors: Iterable[Sequence[int]], dim: int) -> list[tuple[int, ...]]:
    """Reduced row basis of a set of bit vectors."""
    basis: list[list[int]] = []
    for vec in vectors:
        row = [int(x) & 1 for x in vec]
        for b in basis:
            pivot = next((k for k, x in enumerate(b) if x), None)
            if pivot is not None and row[pivot]:
                for k in range(dim):
                    row[k] ^= b[k]
        pivot = next((k for k, x in enumerate(row) if x), None)
        if pivot is not None:
            # insert maintaining pivot order
            basis.append(row)
            basis.sort(key=lambda r: next(k for k, x in enumerate(r) if x))
            # eliminate new pivot from existing rows
            for other in basis:
                if other is row:
                    continue
                if other[pivot]:
                    for k in range(dim):
                        other[k] ^= row[k]
    return [tuple(b) for b in basis]


@dataclass(frozen=True)
class AffineMachine:
    name: str
    n: int
    m: int
    p: int
    A: tuple[tuple[int, ...], ...]  # n x n
    B: tuple[tuple[int, ...], ...]  # n x m
    c: tuple[int, ...]              # n
    C: tuple[tuple[int, ...], ...]  # p x n
    D: tuple[tuple[int, ...], ...]  # p x m
    d: tuple[int, ...]              # p
    initial: tuple[int, ...] = (0,)  # tuple of state ints (each < 2**n)

    def to_mealy(self) -> MealyMachine:
        states = tuple(range(1 << self.n))
        inputs = tuple(range(1 << self.m))
        outputs = tuple(range(1 << self.p))
        transition: dict[tuple[int, int], int] = {}
        output: dict[tuple[int, int], int] = {}
        for s in states:
            x = _bits(s, self.n)
            for a in inputs:
                u = _bits(a, self.m)
                xs = gf2_mat_vec(self.A, x) if self.n else ()
                xu = gf2_mat_vec(self.B, u) if self.m and self.n else (0,) * self.n
                x_next = tuple(xs[k] ^ xu[k] ^ self.c[k] for k in range(self.n))
                ys = gf2_mat_vec(self.C, x) if self.p and self.n else ()
                yu = gf2_mat_vec(self.D, u) if self.p and self.m else (0,) * self.p
                y = tuple(ys[k] ^ yu[k] ^ self.d[k] for k in range(self.p))
                transition[(s, a)] = _int(x_next)
                output[(s, a)] = _int(y)
        return MealyMachine(
            name=self.name,
            states=states,
            inputs=inputs,
            outputs=outputs,
            transition=transition,
            output=output,
            initial=tuple(self.initial),
        )

    def observability_matrix(self, output_map: Sequence[Sequence[int]] | None = None) -> list[list[int]]:
        """Stacked rows P C, P C A, ..., P C A^{n-1} (k*p x n).

        output_map P is a k x p binary matrix (default identity, k=p).
        """
        if output_map is None:
            P = [[1 if i == j else 0 for j in range(self.p)] for i in range(self.p)]
        else:
            P = [list(int(x) & 1 for x in row) for row in output_map]
            if any(len(row) != self.p for row in P):
                raise ValueError("output_map rows must have length p")
        PC = gf2_mat_mul(P, self.C) if P and self.p and self.n else []
        k = len(P)
        rows: list[list[int]] = []
        power = [[1 if i == j else 0 for j in range(self.n)] for i in range(self.n)]
        for _ in range(self.n):
            if k and self.n:
                block = gf2_mat_mul(PC, power)
                rows.extend(block)
            else:
                rows.extend([[0] * self.n for _ in range(k)])
            power = gf2_mat_mul(self.A, power)
        return rows

    def ordinary_observability_rank(self) -> int:
        return gf2_rank(self.observability_matrix(), self.n)

    def reachable_difference_basis(self, allowed_inputs: Iterable[int] | None = None) -> list[tuple[int, ...]]:
        """Difference subspace of reachable states from the first initial state.

        If allowed_inputs is None, all 2**m input symbols are allowed.  The
        difference subspace is the GF(2) span of differences x - x0 for all
        states reachable from initial[0] using allowed inputs.
        """
        mealy = self.to_mealy()
        init0 = self.initial[0]
        allowed = tuple(range(1 << self.m)) if allowed_inputs is None else tuple(allowed_inputs)
        seen = {init0}
        frontier = {init0}
        while frontier:
            nxt = set()
            for s in frontier:
                for a in allowed:
                    t = mealy.transition[(s, a)]
                    if t not in seen:
                        seen.add(t)
                        nxt.add(t)
            frontier = nxt
        x0 = _bits(init0, self.n)
        vectors = []
        for s in seen:
            x = _bits(s, self.n)
            vectors.append(tuple(x[k] ^ x0[k] for k in range(self.n)))
        return gf2_span_basis(vectors, self.n)

    def observability_rank_on_basis(
        self,
        basis: Sequence[Sequence[int]],
        output_map: Sequence[Sequence[int]] | None = None,
    ) -> int:
        """Rank of the observable output map restricted to span(basis)."""
        if not basis:
            return 0
        obs = self.observability_matrix(output_map=output_map)
        # Form O * basis_matrix (len(obs) x len(basis)).
        d = len(basis)
        Bmat = [[basis[j][i] for j in range(d)] for i in range(self.n)]
        product = gf2_mat_mul(obs, Bmat)
        return gf2_rank(product, d)

    def contextual_linear_rank(
        self,
        allowed_inputs: Iterable[int] | None = None,
        output_map: Sequence[Sequence[int]] | None = None,
    ) -> int:
        """Linear observability rank restricted to reachable differences."""
        basis = self.reachable_difference_basis(allowed_inputs)
        return self.observability_rank_on_basis(basis, output_map=output_map)

    def ordinary_min_states_from_rank(self) -> tuple[int, int]:
        r = self.observability_rank_on_basis(self.reachable_difference_basis(None))
        return r, 1 << r


def linear_context_states_equivalence(
    affine: AffineMachine,
    allowed_inputs: Sequence[int] | None = None,
    output_map: Sequence[Sequence[int]] | None = None,
) -> dict[str, object]:
    """Exact contextual classes for an open-loop linear observation context.

    The context allows exactly the input subset allowed_inputs at every step
    (all inputs if None) and observes P y where P is the k x p binary matrix
    output_map (identity if None).  For affine dynamics the contextual
    partition of reachable states is by equality of output traces under allowed
    input words; its class count is compared with the linear observability
    rank formula.
    """
    mealy = affine.to_mealy()
    if output_map is None:
        P = [[1 if i == j else 0 for j in range(affine.p)] for i in range(affine.p)]
    else:
        P = [list(int(x) & 1 for x in row) for row in output_map]
        if any(len(row) != affine.p for row in P):
            raise ValueError("output_map rows must have length p")
    k = len(P)
    def observed(y_int: int) -> tuple[int, ...]:
        y = _bits(y_int, affine.p)
        return tuple(sum(P[r][c] & y[c] for c in range(affine.p)) & 1 for r in range(k))
    observed_outputs = tuple(sorted({observed(y) for y in range(1 << affine.p)}))
    output_transform = {(s, a): observed(mealy.output[(s, a)]) for s in mealy.states for a in mealy.inputs}
    if allowed_inputs is not None:
        allowed = tuple(allowed_inputs)
        view = MealyMachine(
            name=affine.name + "/view",
            states=mealy.states,
            inputs=allowed,
            outputs=observed_outputs,
            transition={(s, a): mealy.transition[(s, a)] for s in mealy.states for a in allowed},
            output={(s, a): output_transform[(s, a)] for s in mealy.states for a in allowed},
            initial=mealy.initial,
        )
    else:
        view = MealyMachine(
            name=affine.name + "/view",
            states=mealy.states,
            inputs=mealy.inputs,
            outputs=observed_outputs,
            transition=mealy.transition,
            output=output_transform,
            initial=mealy.initial,
        )
    from .model import minimize_mealy

    minim = minimize_mealy(view)
    rank = affine.contextual_linear_rank(allowed_inputs, output_map=output_map)
    return {
        "allowed_inputs": tuple(range(1 << affine.m)) if allowed_inputs is None else tuple(allowed_inputs),
        "exact_class_count": minim.state_count,
        "exact_bits": minim.bits,
        "linear_rank": rank,
        "linear_predicted_states": 1 << rank,
        "linear_predicted_bits": rank,
        "classes": minim.classes,
        "class_of": minim.class_of,
    }
