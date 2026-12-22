"""Explicit reduction constructors and a machine-readable reduction catalogue.

The catalogue records each source problem, target CA variant, rule/horizon/
row-representation axes, the local construction actually implemented here,
the bounded verification evidence, and the status (proved locally, cited, or
conjectural).  Runtime verification lives in ``checks.py``.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import ca_core as ca
from . import circuits as cc
from . import compressed_word as cw
from . import slp as slp_mod
from . import succinct as su
from . import tiling as tl


def cvp_reduction(
    circuit: cc.Circuit,
    inputs: Sequence[int],
    compiled: Optional[cc.CompiledCircuitTM] = None,
    table: Optional[Sequence[int]] = None,
) -> Dict[str, object]:
    """Explicit CVP -> deterministic TM -> q-ary radius-one CA reduction."""
    if compiled is None:
        compiled = cc.circuit_to_tm(circuit)
    expected = cc.eval_circuit(circuit, inputs)
    tm_out, steps = cc.run_compiled_circuit_tm(compiled, inputs)
    use_table = table is not None or compiled.q_ca <= 200
    ca_out = cc.run_compiled_circuit_ca(
        compiled, inputs, use_table=use_table, table=table
    )
    return {
        "source": "CVP",
        "circuit_inputs": tuple(int(v) & 1 for v in inputs),
        "n_inputs": circuit.n_inputs,
        "n_gates": circuit.n_gates,
        "expected": expected,
        "tm_output": tm_out,
        "ca_output": ca_out,
        "tm_states": compiled.tm.n_states,
        "tape_length": compiled.tape_length,
        "q_ca": compiled.q_ca,
        "rule_table_entries": compiled.q_ca ** 3,
        "rule_table_materialized": use_table,
        "tm_steps": compiled.steps_to_halt,
        "observed_tm_steps": steps,
        "target_cell": compiled.output_pos,
        "all_match": bool(expected == tm_out == ca_out and steps == compiled.steps_to_halt),
    }


def compiled_ca_trajectory(
    compiled: cc.CompiledCircuitTM, inputs: Sequence[int]
) -> Dict[str, object]:
    """Materialize the CA trajectory of a small compiled circuit instance."""
    table = ca.tm_ca_rule_table(compiled.tm, max_alphabet=200)
    row = compiled.initial_ca_row(inputs)
    q = compiled.q_ca
    rows = [row]
    for _ in range(compiled.steps_to_halt):
        row = ca.simulate_qary_ring(row, q, table, 1)
        rows.append(row)
    return {
        "rows": rows,
        "q": q,
        "tm": compiled.tm,
        "table": table,
        "steps": compiled.steps_to_halt,
        "output_pos": compiled.output_pos,
    }


def cvp_to_wang_tiling(
    circuit: cc.Circuit, inputs: Sequence[int]
) -> Dict[str, object]:
    """CVP -> TM -> CA -> Wang tiling (deterministic cylindrical tiling)."""
    compiled = cc.circuit_to_tm(circuit)
    if compiled.q_ca > 200:
        raise ValueError("trajectory materialization requires small q_ca")
    traj = compiled_ca_trajectory(compiled, inputs)
    rows = traj["rows"]
    q = traj["q"]
    table = traj["table"]
    grid = tl.tiling_from_ca_trajectory(rows, q, table)
    valid = tl.check_wang_grid(grid)
    top = tl.top_north_colors(grid)
    output_symbol = top[compiled.output_pos]
    output_bit = ca.tape_symbol_of_ca_symbol(output_symbol, compiled.tm)
    expected = cc.eval_circuit(circuit, inputs)
    return {
        "grid_height": len(grid),
        "grid_width": len(grid[0]),
        "valid": valid,
        "bottom_south_colors": tl.bottom_south_colors(grid),
        "top_north_colors": top,
        "output_bit": output_bit,
        "expected": expected,
        "all_match": bool(valid and output_bit == expected),
    }


def succinct_reduction(
    succinct: su.SuccinctCircuit, inputs: Sequence[int], size_cap: int = 64
) -> Dict[str, object]:
    """Expand a small succinct circuit and check direct/CA evaluation agreement."""
    expanded = su.expand_succinct(succinct, size_cap=size_cap)
    exp_out = cc.eval_circuit(expanded, inputs)
    direct_out = su.eval_succinct_direct(succinct, inputs)
    result: Dict[str, object] = {
        "source": "SuccinctCVP",
        "address_bits": succinct.address_bits,
        "S": succinct.n_gates,
        "n_inputs": succinct.n_inputs,
        "expanded_gates": expanded.n_gates,
        "expanded_output": exp_out,
        "direct_output": direct_out,
        "matches": bool(exp_out == direct_out),
    }
    # For very small expanded circuits also run through the CA compiler.
    if expanded.n_gates <= 2:
        red = cvp_reduction(expanded, inputs)
        result["cvp_reduction"] = red
        result["matches"] = bool(result["matches"] and red["all_match"])
    return result


def compressed_word_reduction(
    dfa: cw.DFA,
    source: slp_mod.SLPBuilder,
    max_len: int = 200000,
) -> Dict[str, object]:
    reduction = cw.sweep_reduction_for_dfa(dfa)
    source_state = cw.slp_eval_dfa(source, dfa)
    res = reduction.predict_expanded(source, max_len=max_len)
    expected_accept = bool(dfa.accepting[source_state])
    target = reduction.target_slp_from_source(source)
    return {
        "source": "SLP-DFA-membership",
        "source_nodes": source.node_count,
        "source_length": slp_mod.slp_length(source),
        "dfa_states": dfa.n_states,
        "q_ca": reduction.q,
        "rule_table_entries": len(reduction.rule_table),
        "target_nodes": target.node_count,
        "target_length": slp_mod.slp_length(target),
        "T_binary_bits": max(1, res["T"].bit_length()),
        "T": res["T"],
        "target_cell": 0,
        "final_state": res["value"],
        "expected_state": source_state,
        "accept": res["accept"],
        "expected_accept": expected_accept,
        "all_match": bool(
            res["value"] == source_state
            and res["accept"] == expected_accept
            and slp_mod.slp_length(target) == slp_mod.slp_length(source)
        ),
    }


def reduction_catalog() -> List[Dict[str, object]]:
    """Descriptive catalogue of reductions and their exact hypotheses."""
    return [
        {
            "id": "R1-CVP-TM-CA",
            "source": "Circuit Value Problem (single-output Boolean circuit, unbounded fan-out)",
            "target": "q-ary radius-one CA prediction, rule table in input (table size q^3 polynomial in circuit size)",
            "rule_axis": "rule in input; q depends on circuit size; no fixed binary rule claimed by this construction",
            "T_axis": "T unary (straight-line TM halts in polynomial steps)",
            "row_axis": "explicit row of length n_inputs+n_gates (a polynomial-size SLP also encodes it)",
            "construction": "compile circuit evaluation to a straight-line single-tape TM; tm_ca rule simulates one TM step per CA step",
            "verified": "small circuits evaluated for all input assignments against direct circuit evaluation and direct TM simulation",
            "status": "proved locally for the TM->CA compiler and finite circuit instances; P-completeness of the ambient CA prediction variant follows externally from CVP P-completeness and the poly reduction",
        },
        {
            "id": "R2-CVP-WANG",
            "source": "CVP",
            "target": "bounded deterministic cylindrical Wang tiling with fixed south boundary and designated top column",
            "rule_axis": "tile set derived from the CA rule table; deterministic upward",
            "T_axis": "height T unary",
            "row_axis": "bottom boundary row explicit",
            "construction": "CA trajectory -> Wang tile tuple (north=f(l,c,h), south=c, east=(c,h), west=(l,c))",
            "verified": "small compiled circuit trajectories produce valid Wang grids and the top colour decodes the circuit output",
            "status": "proved locally for the trajectory-to-tiling bijection; finite instances checked",
        },
        {
            "id": "R3-SUCCINCT-EXPTIME",
            "source": "Succinct Circuit Value Problem (descriptor circuit D on m address bits)",
            "target": "q-ary radius-one CA prediction, fixed universal rule, T binary, SLP row seed+padding",
            "rule_axis": "fixed q-ary universal rule (compile a fixed universal TM); rule-in-input also possible by compiling a language-specific decider",
            "T_axis": "T binary (exponential in descriptor size)",
            "row_axis": "SLP row: descriptor/input seed followed by exponentially many blank symbols (O(seed + log width) nodes)",
            "construction": "fixed universal TM evaluates the implicit circuit; compile TM to CA; encode seed+blank row by SLP_seed_padding",
            "verified": "small descriptors expanded and evaluated by explicit circuit and direct recursive evaluator; pipeline through CA checked where S<=2 gates; seed+padding SLP verified for exponential widths by point queries",
            "status": "reduction wrapper proved locally; EXPTIME-completeness of succinct CVP cited external (standard theorem) and hypothesis recorded",
        },
        {
            "id": "R4-COMPRESSED-WORD-P",
            "source": "SLP-compressed word membership in a fixed finite DFA/monoid",
            "target": "q-ary radius-one CA prediction, rule table in input, T=N (binary), SLP row",
            "rule_axis": "rule in input (moving-head sweep DFA; fixed small table for a fixed DFA)",
            "T_axis": "T=N=|w| binary (sweep consumes one symbol per step; ring width N>=2)",
            "row_axis": "target SLP obtained from source SLP by replacing only its leftmost terminal (size <= g+depth)",
            "construction": "moving-head TM consumes word and returns to cell 0 with final DFA state; tm_ca compiler",
            "verified": "small words and SLPs across two DFAs; state and acceptance match bottom-up O(g*s) evaluation",
            "status": "proved locally; source problem in P by finite-monoid bottom-up evaluation (Round 6 baseline)",
        },
        {
            "id": "R5-COMPRESSED-MEMBERSHIP-WRAPPER",
            "source": "SLP-compressed membership in a fixed deterministic linear language (cited PSPACE-complete)",
            "target": "SLP-compressed CA prediction, fixed universal rule, T binary, seed+padding row",
            "rule_axis": "fixed q-ary universal rule (fixed universal TM simulator)",
            "T_axis": "T binary exponential in grammar size g",
            "row_axis": "SLP row encodes grammar description seed (O(g log g) bits) plus blank padding to exponential width",
            "construction": "encode_slp_description + slp_seed_padding; universal TM decides compressed membership in exponential time/space",
            "verified": "description encoder and seed+padding SLP verified exactly on small grammars; general reduction stated under cited PSPACE-completeness and universal-simulation hypotheses",
            "status": "encoding proved locally; compressed membership PSPACE-completeness cited external (Lohrey 2006 Cor. 6.7, reported in Round-5 audit); general class transfer recorded as conditional",
        },
        {
            "id": "R6-PERIODIC-COLLAPSE",
            "source": "CA prediction with a purely periodic row w=block^repeats",
            "target": "prediction on the p-cell ring; no EXPTIME hardness from width alone",
            "rule_axis": "any fixed rule",
            "T_axis": "arbitrary binary T reducible to p-ring orbit cycle detection",
            "row_axis": "purely repeated row; p=O(log input) gives polynomial state space",
            "construction": "translation-invariance homomorphism i -> i mod p; exact cycle detection on p-cell ring",
            "verified": "exact equality between N-ring and p-ring evolutions across small blocks, rules, repeats, steps; huge-T cycle jumps checked against direct iteration",
            "status": "proved locally (lemma and exact checks)",
        },
        {
            "id": "R7-BINARY-RULE110",
            "source": "Rule 110 prediction (fixed binary radius-one rule 110)",
            "target": "G2 fixed binary radius-one CA model",
            "rule_axis": "fixed binary rule (rule 110)",
            "T_axis": "unary T: cited P-complete; binary T: class transfer conditional on Rule-110 ring simulation",
            "row_axis": "explicit/poly row for unary T; periodic-background+seed SLP row for binary T",
            "construction": "external Neary-Woods P-completeness with unary time; wrapper by SLP encoding of explicit rows; conditional transfer via Rule-110 TM simulation",
            "verified": "only the SLP wrapper, cone algorithm, Rule-110 nonlinearity and small exact simulations are verified locally; Rule-110 universality/P-completeness is cited, not reproved",
            "status": "cited/conditional; not claimed as a locally verified gadget construction",
        },
    ]
