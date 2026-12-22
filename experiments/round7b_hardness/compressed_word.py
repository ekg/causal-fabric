"""Compressed-word problems and their reductions to SLP-compressed CA prediction.

Two layers are provided:

1. **Finite-state compressed word problem (exact local reduction).**  For a
   deterministic finite automaton ``M`` with ``s`` states and an SLP ``A`` of
   size ``g`` generating ``w``, bottom-up transition composition decides
   acceptance in ``O(g*s)`` operations.  The same word is encoded as the
   initial row of a radius-one CA with a moving-head alphabet; after ``N =
   |w|`` steps the head has consumed every symbol and returned to cell 0
   carrying the final DFA state.  The target SLP is obtained from the source
   SLP by changing only its leftmost terminal to the initial head symbol, so
   its size is ``<= g + depth(A)``; no expansion is needed.

2. **Hard compressed membership wrapper.**  For an arbitrary source SLP of
   size ``g`` we build an explicit binary description of its grammar and an
   SLP for ``description || blank^(width-|description|)`` of size
   ``O(g log g + log width)``.  This is the seed-plus-padding row used when a
   fixed universal CA simulates a polynomial-space decider on the grammar
   description in the binary-horizon reduction.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from . import ca_core as ca
from . import slp as slp_mod


@dataclass(frozen=True)
class DFA:
    n_states: int
    alphabet_size: int
    transition: Tuple[Tuple[int, ...], ...]  # transition[state][symbol]
    start_state: int
    accepting: Tuple[bool, ...]

    def validate(self) -> None:
        if self.n_states <= 0 or self.alphabet_size <= 0:
            raise ValueError("DFA dimensions must be positive")
        if len(self.transition) != self.n_states:
            raise ValueError("transition row count")
        if len(self.accepting) != self.n_states:
            raise ValueError("accepting length")
        if not 0 <= self.start_state < self.n_states:
            raise ValueError("bad start state")
        for row in self.transition:
            if len(row) != self.alphabet_size:
                raise ValueError("transition row width")
            for target in row:
                if not 0 <= target < self.n_states:
                    raise ValueError("transition target out of range")


def run_dfa(dfa: DFA, word: Sequence[int]) -> int:
    dfa.validate()
    state = dfa.start_state
    for symbol in word:
        if not 0 <= symbol < dfa.alphabet_size:
            raise ValueError("symbol out of alphabet")
        state = dfa.transition[state][symbol]
    return state


def dfa_accepts(dfa: DFA, word: Sequence[int]) -> bool:
    return dfa.accepting[run_dfa(dfa, word)]


def slp_eval_dfa(builder: slp_mod.SLPBuilder, dfa: DFA) -> int:
    """Bottom-up transition-map evaluation: exactly O(g*s) table lookups."""
    dfa.validate()
    if builder.root < 0:
        raise ValueError("empty grammar")
    maps: List[Tuple[int, ...]] = [tuple() for _ in builder.nodes]
    for node in builder.nodes:
        if node.op == "sym":
            if not 0 <= node.symbol < dfa.alphabet_size:
                raise ValueError("SLP terminal outside DFA alphabet")
            maps[node.id] = tuple(
                dfa.transition[q][node.symbol] for q in range(dfa.n_states)
            )
        else:
            left = maps[node.left]
            right = maps[node.right]
            maps[node.id] = tuple(right[left[q]] for q in range(dfa.n_states))
    return maps[builder.root][dfa.start_state]


def sweep_tm_for_dfa(dfa: DFA) -> ca.TM:
    """TM whose single step consumes one word symbol and moves right."""
    dfa.validate()
    delta: Dict[Tuple[int, int], Tuple[int, int, int]] = {}
    for state in range(dfa.n_states):
        for sym in range(dfa.alphabet_size):
            delta[(state, sym)] = (dfa.transition[state][sym], sym, 1)
    return ca.TM(
        n_symbols=dfa.alphabet_size,
        n_states=dfa.n_states,
        delta=delta,
        start_state=dfa.start_state,
        halt_states=frozenset(),
    )


def slp_replace_leftmost(
    source: slp_mod.SLPBuilder,
    head_symbol: int,
    plain_symbol_map: Sequence[int],
) -> slp_mod.SLPBuilder:
    """Copy an SLP, replacing its leftmost terminal by ``head_symbol``.

    All other terminals are mapped through ``plain_symbol_map``.  Hash-consed
    shared subtrees are reused.  The new grammar has at most
    ``g + depth(source)`` nodes and the same expansion length.
    """
    if source.root < 0:
        raise ValueError("empty grammar")
    target = slp_mod.SLPBuilder()
    memo: Dict[Tuple[int, bool], int] = {}

    def rec(node_id: int, replace_leftmost: bool) -> int:
        key = (node_id, replace_leftmost)
        if key in memo:
            return memo[key]
        node = source.nodes[node_id]
        if node.op == "sym":
            if replace_leftmost:
                out = target.symbol(head_symbol)
            else:
                out = target.symbol(int(plain_symbol_map[node.symbol]))
        else:
            new_left = rec(node.left, replace_leftmost)
            new_right = rec(node.right, False)
            out = target.cat(new_left, new_right)
        memo[key] = out
        return out

    target.root = rec(source.root, True)
    return target


@dataclass(frozen=True)
class SweepReduction:
    dfa: DFA
    tm: ca.TM
    q: int
    rule_table: Tuple[int, ...]

    def target_slp_from_source(
        self, source: slp_mod.SLPBuilder
    ) -> slp_mod.SLPBuilder:
        if source.root < 0:
            raise ValueError("empty source SLP")
        if slp_mod.slp_length(source) < 2:
            raise ValueError("sweep reduction requires word length >= 2")
        first_symbol, _visited = slp_mod.slp_point_query(source, 0)
        head_symbol = ca.encode_head_symbol(
            first_symbol, self.dfa.start_state, self.tm
        )
        plain_map = list(range(self.dfa.alphabet_size))
        return slp_replace_leftmost(source, head_symbol, plain_map)

    def predict_expanded(
        self, source: slp_mod.SLPBuilder, max_len: int = 200000
    ) -> Dict[str, object]:
        """Run the target CA on the expanded target SLP row (bounded check)."""
        if slp_mod.slp_length(source) < 2:
            raise ValueError("word length must be at least 2")
        target = self.target_slp_from_source(source)
        row = slp_mod.slp_expand(target, max_len=max_len)
        n = len(row)
        final_row = ca.simulate_qary_ring(row, self.q, self.rule_table, n)
        cell0 = final_row[0]
        tape_sym, state = ca.decode_ca_symbol(cell0, self.tm)
        if state is None:
            raise RuntimeError("head did not return to cell 0")
        return {
            "q": self.q,
            "T": n,
            "N": n,
            "value": state,
            "accept": bool(self.dfa.accepting[state]),
            "target_slp_node_count": target.node_count,
            "target_expansion_length": slp_mod.slp_length(target),
            "head_cell_tape_symbol": tape_sym,
        }


def sweep_reduction_for_dfa(dfa: DFA) -> SweepReduction:
    tm = sweep_tm_for_dfa(dfa)
    q = ca.tm_ca_alphabet_size(tm)
    table = tuple(ca.tm_ca_rule_table(tm, max_alphabet=200))
    return SweepReduction(dfa=dfa, tm=tm, q=q, rule_table=table)


# ---------------------------------------------------------------------------
# Encoding an SLP description as a seed string + padding
# ---------------------------------------------------------------------------


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def encode_slp_description(builder: slp_mod.SLPBuilder) -> List[int]:
    """Encode node records of a binary SLP as a little-endian bit list.

    Format: a 1-bit marker (used to make the seed nonempty and nonperiodic),
    then one record per node in topological order:
      * terminal: opcode bits ``10`` (two bits) + one symbol bit;
      * cat: opcode bits ``11`` (two bits) + left ref + right ref.
    References use ``max(1, ceil_log2(g))`` bits.  Alphabet symbols are encoded
    in one bit, so this routine targets binary source SLPs (symbols 0/1).
    """
    if builder.root < 0:
        raise ValueError("empty grammar")
    g = builder.node_count
    ref_bits = max(1, ceil_log2(g))
    bits: List[int] = [1]
    for node in builder.nodes:
        if node.op == "sym":
            if node.symbol not in (0, 1):
                raise ValueError("description encoder expects binary symbols")
            bits.extend([1, 0, node.symbol & 1])
        else:
            bits.extend([1, 1])
            for ref in (node.left, node.right):
                for i in range(ref_bits):
                    bits.append((ref >> i) & 1)
    return bits


def seed_padding_slp_for_description(
    source: slp_mod.SLPBuilder,
    width: int,
) -> Tuple[slp_mod.SLPBuilder, List[int]]:
    """Build SLP for ``description(source) || 0^(width - len(description))``."""
    desc = encode_slp_description(source)
    if width < len(desc):
        raise ValueError("width smaller than encoded description")
    target = slp_mod.slp_seed_padding(desc, 0, width)
    return target, desc


def slp_description_stats(builder: slp_mod.SLPBuilder) -> Dict[str, int]:
    desc = encode_slp_description(builder)
    return {
        "source_nodes": builder.node_count,
        "description_bits": len(desc),
    }
