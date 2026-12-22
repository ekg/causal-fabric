"""Explicit reductions from q-ary CA and finite/nonlinear problems to block CA.

Every reduction here is an exact finite construction.  The main transfer is:

    q-ary radius-one CA --(b-bit block encoding)--> BlockCA(b),  b=ceil_log2(q)

which rewrites each q-ary local table entry (q^3 entries) into the block-rule
table on triples of b-bit blocks (2^(3b) entries, b bits each).  Hardness
results for q-ary rule-in-input/fixed universal rules therefore transfer to
binary block CA with block width b (fixed b when the q-ary alphabet is fixed).

The module also provides explicit small-instance reductions:

* Circuit Value -> TM -> q-ary CA -> BlockCA(b) -> Wang tiling over blocks;
* SLP-DFA sweep -> q-ary CA -> BlockCA(b);
* block-symbol SLP recoding into a literal binary-block SLP;
* exact size/count comparisons separating rule-in-input q-ary/block CA from
  the finite 256-rule binary radius-one model.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from experiments.round7b_hardness import ca_core as ca
from experiments.round7b_hardness import circuits as cc
from experiments.round7b_hardness import compressed_word as cw
from experiments.round7b_hardness import slp as slp_mod
from experiments.round7b_hardness import tiling as tl

from . import block_ca as bc


# ---------------------------------------------------------------------------
# Size and model-separation table
# ---------------------------------------------------------------------------


def size_transfer_rows() -> List[Dict[str, object]]:
    """Exact table sizes for q-ary -> block encoding across small alphabets."""
    rows: List[Dict[str, object]] = []
    for q in (2, 3, 4, 5, 6, 7, 8, 14, 30, 64, 66):
        b = bc.required_block_width(q)
        qblock = 1 << b
        qary_bits = bc.qary_table_bits(q)
        block_bits = bc.block_table_bits(b)
        row: Dict[str, object] = {
            "q": q,
            "block_width": b,
            "block_alphabet": qblock,
            "qary_table_entries": q ** 3,
            "qary_table_bits": qary_bits,
            "block_table_entries": qblock ** 3,
            "block_table_bits": block_bits,
            "block_bits_le_8_b_q3": bool(block_bits <= 8 * b * (q ** 3)),
            "qary_bits_le_block_bits": bool(qary_bits <= block_bits),
            "encoding_identity_valid": bool(q <= qblock),
        }
        if q <= 8:
            row["qary_rule_count"] = bc.qary_rule_count(q)
            row["block_rule_count"] = bc.block_rule_count(b)
            row["block_rules_exceed_eca_256"] = bool(
                bc.block_rule_count(b) > 256
            )
        rows.append(row)
    return rows


def binary_radius_one_rule_count() -> int:
    return 2 ** (2 ** 3)


def block_rule_count_rows() -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for b in (1, 2, 3):
        qblock = 1 << b
        count = bc.block_rule_count(b)
        rows.append(
            {
                "block_width": b,
                "block_alphabet": qblock,
                "rule_count": count,
                "exceeds_256": bool(count > 256),
                "exceeds_qary_q_ge_3_count": bool(count > bc.qary_rule_count(3)),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# CVP -> TM -> q-ary CA -> BlockCA(b) and Wang tiling over blocks
# ---------------------------------------------------------------------------


def block_cvp_trajectory(
    circuit: cc.Circuit,
    inputs: Sequence[int],
    compiled: Optional[cc.CompiledCircuitTM] = None,
) -> Dict[str, object]:
    """Compute both q-ary and block-CA trajectories for a compiled circuit."""
    if compiled is None:
        compiled = cc.circuit_to_tm(circuit)
    q = compiled.q_ca
    tm = compiled.tm
    b = bc.required_block_width(q)
    qblock = 1 << b

    def qrule(l: int, c: int, r: int) -> int:
        return ca.tm_ca_step_symbol(tm, l, c, r)

    block_rule = bc.qary_to_block_rule_fn(q, b, qrule)
    initial_row = compiled.initial_ca_row(inputs)
    qary_rows: List[Tuple[int, ...]] = [initial_row]
    block_rows: List[Tuple[int, ...]] = [initial_row]
    for _ in range(compiled.steps_to_halt):
        qary_rows.append(
            ca.simulate_qary_ring(qary_rows[-1], q, qrule, 1)
        )
        block_rows.append(
            bc.simulate_block_ring(block_rows[-1], b, block_rule, 1)
        )
    return {
        "compiled": compiled,
        "q": q,
        "b": b,
        "qblock": qblock,
        "qrule": qrule,
        "block_rule": block_rule,
        "initial_row": initial_row,
        "qary_rows": qary_rows,
        "block_rows": block_rows,
    }


def cvp_to_block_ca(
    circuit: cc.Circuit,
    inputs: Sequence[int],
    compiled: Optional[cc.CompiledCircuitTM] = None,
    materialize_cap_entries: int = 50000,
) -> Dict[str, object]:
    """Explicit CVP -> TM -> q-ary CA -> binary block CA instance check."""
    traj = block_cvp_trajectory(circuit, inputs, compiled=compiled)
    compiled = traj["compiled"]
    q = traj["q"]
    b = traj["b"]
    qblock = traj["qblock"]
    qary_rows = traj["qary_rows"]
    block_rows = traj["block_rows"]
    tm = compiled.tm

    rows_match = bool(qary_rows == block_rows)
    out_block = block_rows[-1][compiled.output_pos]
    out_symbol = out_block if 0 <= out_block < q else -1
    output_bit = (
        ca.tape_symbol_of_ca_symbol(out_symbol, tm) if out_symbol >= 0 else -1
    )
    expected = cc.eval_circuit(circuit, inputs)

    table_materialized = False
    block_table_entries = 0
    table_matches_rule = False
    if qblock ** 3 <= materialize_cap_entries:
        block_table = bc.qary_to_block_table(q, b, traj["qrule"])
        table_materialized = True
        block_table_entries = len(block_table)
        table_fn = bc.block_table_rule_fn(qblock, block_table)
        table_matches_rule = all(
            table_fn(l, c, r) == traj["block_rule"](l, c, r)
            for l in range(qblock)
            for c in range(qblock)
            for r in range(qblock)
        )

    return {
        "source": "CVP",
        "inputs": tuple(int(v) & 1 for v in inputs),
        "q_ca": q,
        "block_width": b,
        "block_alphabet": qblock,
        "block_rule_table_entries": qblock ** 3,
        "block_rule_table_bits": bc.block_table_bits(b),
        "initial_blocks": len(traj["initial_row"]),
        "flattened_bits": len(traj["initial_row"]) * b,
        "tm_steps": compiled.steps_to_halt,
        "tape_length": compiled.tape_length,
        "target_block_cell": compiled.output_pos,
        "output_symbol_block": out_block,
        "output_bit": output_bit,
        "expected_bit": expected,
        "qary_rows_equal_block_rows": rows_match,
        "block_table_materialized": table_materialized,
        "block_table_entries_materialized": block_table_entries,
        "materialized_table_matches_rule": bool(table_matches_rule),
        "all_match": bool(rows_match and output_bit == expected),
    }


def block_wang_tiling_for_cvp(
    circuit: cc.Circuit,
    inputs: Sequence[int],
    compiled: Optional[cc.CompiledCircuitTM] = None,
) -> Dict[str, object]:
    """CVP -> TM -> q-ary CA -> BlockCA(b) -> Wang tiling over block alphabet."""
    traj = block_cvp_trajectory(circuit, inputs, compiled=compiled)
    compiled = traj["compiled"]
    q = traj["q"]
    qblock = traj["qblock"]
    block_rows = traj["block_rows"]
    block_rule = traj["block_rule"]
    grid = tl.tiling_from_ca_trajectory(block_rows, qblock, block_rule)
    valid = tl.check_wang_grid(grid)
    bottom = tl.bottom_south_colors(grid)
    top = tl.top_north_colors(grid)
    top_block = top[compiled.output_pos]
    output_bit = (
        ca.tape_symbol_of_ca_symbol(top_block, compiled.tm)
        if 0 <= top_block < q
        else -1
    )
    expected = cc.eval_circuit(circuit, inputs)
    return {
        "grid_height": len(grid),
        "grid_width": len(grid[0]),
        "valid": bool(valid),
        "bottom_matches_initial_row": bool(bottom == tuple(block_rows[0])),
        "top_matches_final_row": bool(top == tuple(block_rows[-1])),
        "output_bit": output_bit,
        "expected": expected,
        "all_match": bool(
            valid
            and bottom == tuple(block_rows[0])
            and top == tuple(block_rows[-1])
            and output_bit == expected
        ),
    }


# ---------------------------------------------------------------------------
# Compressed word (DFA sweep) -> block CA and binary-block SLP recoding
# ---------------------------------------------------------------------------


def recode_block_slp_to_bits(
    source: slp_mod.SLPBuilder, b: int
) -> slp_mod.SLPBuilder:
    """Replace each block-symbol terminal by its ``b`` little-endian bits.

    The source SLP's terminal symbols must be block codes ``< 2^b``.  The
    resulting binary SLP expands to exactly ``b * len(source)`` bits.
    """
    bc.validate_block_width(b)
    if source.root < 0:
        raise ValueError("empty source SLP")
    qblock = 1 << b
    target = slp_mod.SLPBuilder()
    memo: Dict[int, int] = {}

    def bits_node(code: int) -> int:
        if not 0 <= code < qblock:
            raise ValueError("block symbol out of range")
        bits = [(code >> j) & 1 for j in range(b)]

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return target.symbol(bits[lo])
            mid = (lo + hi) // 2
            return target.cat(build(lo, mid), build(mid, hi))

        return build(0, b)

    def rec(node_id: int) -> int:
        if node_id in memo:
            return memo[node_id]
        node = source.nodes[node_id]
        if node.op == "sym":
            out = bits_node(int(node.symbol))
        else:
            out = target.cat(rec(node.left), rec(node.right))
        memo[node_id] = out
        return out

    target.root = rec(source.root)
    return target


def compressed_word_to_block_ca(
    dfa: cw.DFA,
    source: slp_mod.SLPBuilder,
    max_len: int = 200000,
    materialize_cap_entries: int = 50000,
) -> Dict[str, object]:
    """SLP-DFA sweep reduction carried through q-ary CA to block CA."""
    reduction = cw.sweep_reduction_for_dfa(dfa)
    q = reduction.q
    b = bc.required_block_width(q)
    qblock = 1 << b
    qtable = reduction.rule_table
    block_rule = bc.qary_to_block_rule_fn(q, b, qtable)
    source_state = cw.slp_eval_dfa(source, dfa)
    source_accept = bool(dfa.accepting[source_state])

    target = reduction.target_slp_from_source(source)
    row_symbols = slp_mod.slp_expand(target, max_len=max_len)
    n = len(row_symbols)
    qary_final = ca.simulate_qary_ring(row_symbols, q, qtable, n)
    block_final = bc.simulate_block_ring(row_symbols, b, block_rule, n)
    rows_match = bool(qary_final == block_final)

    cell0 = block_final[0]
    if 0 <= cell0 < q:
        tape_symbol, final_state = ca.decode_ca_symbol(cell0, reduction.tm)
    else:
        tape_symbol, final_state = -1, -1
    accept = bool(
        0 <= final_state < dfa.n_states and dfa.accepting[final_state]
    )

    bit_slp = recode_block_slp_to_bits(target, b)
    expanded_bits = slp_mod.slp_expand(bit_slp, max_len=max_len * b + b)
    expected_bits = bc.encode_blocks_to_bits(row_symbols, b)
    bits_match = bool(expanded_bits == expected_bits)

    table_materialized = False
    table_matches_rule = False
    if qblock ** 3 <= materialize_cap_entries:
        block_table = bc.qary_to_block_table(q, b, qtable)
        table_materialized = True
        table_fn = bc.block_table_rule_fn(qblock, block_table)
        table_matches_rule = all(
            table_fn(l, c, r) == block_rule(l, c, r)
            for l in range(qblock)
            for c in range(qblock)
            for r in range(qblock)
        )

    return {
        "source": "SLP-DFA-membership",
        "source_nodes": source.node_count,
        "source_length": slp_mod.slp_length(source),
        "dfa_states": dfa.n_states,
        "q_ca": q,
        "block_width": b,
        "block_alphabet": qblock,
        "block_rule_table_entries": qblock ** 3,
        "block_rule_table_bits": bc.block_table_bits(b),
        "target_nodes": target.node_count,
        "target_length": n,
        "target_binary_slp_nodes": bit_slp.node_count,
        "target_binary_slp_length": slp_mod.slp_length(bit_slp),
        "T": n,
        "target_cell": 0,
        "final_state": final_state,
        "expected_state": source_state,
        "accept": accept,
        "expected_accept": source_accept,
        "qary_rows_equal_block_rows": rows_match,
        "encoded_bit_slp_matches": bits_match,
        "block_table_materialized": table_materialized,
        "materialized_table_matches_rule": bool(table_matches_rule),
        "all_match": bool(
            rows_match
            and bits_match
            and final_state == source_state
            and accept == source_accept
        ),
    }


# ---------------------------------------------------------------------------
# Small deterministic test fixtures local to this lane
# ---------------------------------------------------------------------------


def small_circuits() -> List[Tuple[str, cc.Circuit]]:
    return [
        ("not1", cc.circuit_from_spec(1, [("NOT", 0, None)])),
        ("and2", cc.circuit_from_spec(2, [("AND", 0, 1)])),
        ("nand2", cc.circuit_from_spec(2, [("NAND", 0, 1)])),
        ("fanout2", cc.circuit_from_spec(2, [("NAND", 0, 1), ("XOR", 0, 2)])),
        ("three2", cc.circuit_from_spec(3, [("AND", 0, 1), ("OR", 2, 3)])),
    ]


def small_dfas() -> List[Tuple[str, cw.DFA]]:
    parity = cw.DFA(
        n_states=2,
        alphabet_size=2,
        transition=((0, 1), (1, 0)),
        start_state=0,
        accepting=(False, True),
    )
    contains_11 = cw.DFA(
        n_states=3,
        alphabet_size=2,
        transition=(
            (0, 1),
            (0, 2),
            (2, 2),
        ),
        start_state=0,
        accepting=(False, False, True),
    )
    return [("parity", parity), ("contains_11", contains_11)]


def reduction_catalog() -> List[Dict[str, object]]:
    """Machine-readable catalogue of lane-B3 constructions and hypotheses."""
    return [
        {
            "id": "B3-R1-block-encoding",
            "source": "q-ary radius-one CA (rule f, alphabet q)",
            "target": "binary block CA BlockCA(b), b=ceil_log2(q), alphabet {0,1}^b, radius one over blocks",
            "construction": "identity symbol embedding s -> b-bit code s; block rule F(psi(l),psi(c),psi(r))=psi(f(l,c,r)); unused codes map to 0",
            "axis": "rule table size q^3 entries -> block table 2^(3b) entries of b bits; polynomial-equivalent for q=2^b or q in (2^(b-1),2^b]",
            "verified": "exact trajectory equality on exhaustive q=2 rule/ring instances and selected nonlinear q=3,4,5,8 rules; table conversion equality checked",
            "status": "proved",
            "hypotheses": "symbolwise block embedding; ring boundary; deterministic synchronous radius-one update",
        },
        {
            "id": "B3-R2-no-direct-block-simulation",
            "source": "q-ary CA with q>=3",
            "target": "impossible: one synchronous step of a binary radius-one CA under a symbolwise injective width-L code",
            "construction": "output block depends on left neighbour only via its last code bit and right neighbour only via its first code bit; pigeonhole gives colliding left symbols for every injective code with q>=3",
            "axis": "obstruction to zero-overhead transfer from block/q-ary CA to fixed binary radius-one; does not rule out auxiliary-cell/time-dilation simulation",
            "verified": "exhaustive 256 binary rules x 24 injective encodings for q=3 and q=4 (12,288 witness pairs); L=3 samples for q=5,8; positive q=2 boundary check",
            "status": "proved",
            "hypotheses": "symbolwise injective block encoding; exact one-step commutation required; radius-one binary rule; no auxiliary cells or multi-step schedule",
        },
        {
            "id": "B3-R3-block-hardness-transfer",
            "source": "q-ary fixed universal rule R_U (compiled from a fixed universal TM) or CVP/compressed-word instances",
            "target": "fixed binary block CA BlockCA(b) prediction; also Wang tiling over block alphabet and block-SLP rows",
            "construction": "lift R_U/q-ary tables to block rules via B3-R1; P-complete unary-T, PSPACE-complete explicit-row binary-T, EXPTIME-complete SLP-row binary-T for fixed R_U under standard UTM existence",
            "axis": "fixed block width b=ceil_log2(q); fixed block rule table (no rule-in-input); rows encoded blockwise; T binary/unary as stated",
            "verified": "5 circuits all inputs through CVP->TM->CA->block CA and 4 NAND instances through block Wang tiling; 2 DFAs x explicit words and 3 compressed grammars through block CA; binary-block SLP recoding exact",
            "status": "proved for q-ary/block models under standard fixed-UTM hypothesis; not transferred to fixed single-bit radius-one (see B3-R2)",
            "hypotheses": "standard existence of a fixed deterministic universal TM (not Rule-110 speculation); absorbing halt convention; ring interpolation for space-bounded machines; T budget exact",
        },
        {
            "id": "B3-R4-rule-model-separation",
            "source": "fixed binary radius-one CA (256 rules) vs q-ary/block rule-in-input and fixed block rules",
            "target": "model-separation theorem and rule-count/size comparison",
            "construction": "binary radius-one rule count 256=2^8; q-ary rules q^(q^3); block rules (2^b)^((2^b)^3) >= 2^128 for b>=2; rule table in input grows as q^3 while binary field is 8 bits",
            "axis": "input-encoding separation, not an unconditional complexity-class separation; fixed rule hardness transfers to fixed block rules but needs a simulation gadget for single-bit radius-one",
            "verified": "exact rule counts and table-bit inequalities for q=2..8 and sample q=14,30,64,66; no-go exhaustive checks from B3-R2",
            "status": "proved",
            "hypotheses": "declared models; finite rule count for radius-one binary; standard many-one reduction framework",
        },
    ]
