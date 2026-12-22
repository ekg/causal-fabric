"""Separate cost units for quotients/replacements and boundary processes.

No single vague scalar is produced.  Persistent bits, transition/output table
bits, encoder bits, interface tables, lifting relations, process generator
state/table bits and runtime operations are reported in distinct named fields.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from experiments.contextual_ca import core

TRACE_BIT_WIDTH = {"pair": 2, "left": 1, "right": 1, "parity": 1, "none": 0}


def ceil_log2(n: int) -> int:
    return core.ceil_log2(max(1, n))


def final_bit_width(mode: str, state_bits: int) -> int:
    if mode == "full":
        return int(state_bits)
    if mode in ("parity", "site0", "siteR"):
        return 1
    if mode == "none":
        return 0
    raise KeyError(f"unknown final mode {mode!r}")


def layered_cost_accounting(
    class_counts: Sequence[int],
    transition_entries_by_layer: Sequence[int],
    trace_label_bits_by_time: Sequence[int],
    final_label_bits: int,
    *,
    full_state_bits: int,
    full_state_count: Optional[int] = None,
    initial_state_count: int,
    reachable_states: Optional[Sequence[Sequence[int]]] = None,
    alphabet_size: int = 4,
    interface_output_width: int = 2,
    include_generic_interface: bool = False,
    runtime_full_ops_per_step: int = 0,
) -> dict:
    kk = [int(k) for k in class_counts]
    h = len(kk) - 1
    widths = [ceil_log2(k) for k in kk]
    max_classes = max(kk)
    persistent_bits = ceil_log2(max_classes)
    entries = [int(e) for e in transition_entries_by_layer]
    if len(entries) != h:
        raise ValueError("transition_entries_by_layer must have length h")
    trans_exercised_bits = sum(
        entries[t] * widths[t + 1] for t in range(h)
    )
    trans_full_bits = sum(
        kk[t] * alphabet_size * widths[t + 1] for t in range(h)
    )
    trans_full_entries = sum(kk[t] * alphabet_size for t in range(h))
    trace_bits = sum(
        kk[t] * int(trace_label_bits_by_time[t]) for t in range(h)
    )
    final_bits = kk[h] * int(final_label_bits)
    initial_encoder_bits = int(initial_state_count) * widths[0]
    all_layer_encoder_bits = None
    if reachable_states is not None:
        if len(reachable_states) != h + 1:
            raise ValueError("reachable_states must have length h+1")
        all_layer_encoder_bits = sum(
            len(reachable_states[t]) * widths[t] for t in range(h + 1)
        )
    iface_generic = interface_output_width * sum(kk[t] for t in range(h))
    standalone_no_iface = (
        initial_encoder_bits + trans_full_bits + trace_bits + final_bits
    )
    standalone_with_generic_iface = standalone_no_iface + iface_generic
    full_desc_no_iface = None
    full_desc_with_generic_iface = None
    if all_layer_encoder_bits is not None:
        full_desc_no_iface = (
            persistent_bits + trans_exercised_bits + trace_bits + final_bits
            + all_layer_encoder_bits
        )
        full_desc_with_generic_iface = full_desc_no_iface + iface_generic
    full_count = (1 << full_state_bits) if full_state_count is None else int(full_state_count)
    full_state_table_bits = full_count * alphabet_size * ceil_log2(full_count)
    return {
        "class_counts": kk,
        "max_class_count": max_classes,
        "persistent_bits": persistent_bits,
        "transition_entries_exercised_total": sum(entries),
        "transition_entries_exercised_by_layer": entries,
        "transition_entries_full_alphabet_total": trans_full_entries,
        "transition_table_bits_exercised_total": trans_exercised_bits,
        "transition_table_bits_full_alphabet_total": trans_full_bits,
        "trace_output_storage_bits": trace_bits,
        "final_output_storage_bits": final_bits,
        "initial_encoder_bits": initial_encoder_bits,
        "all_layer_encoder_bits": all_layer_encoder_bits,
        "interface_output_table_bits_generic": iface_generic,
        "interface_output_charged_in_headline": bool(include_generic_interface),
        "standalone_replacement_description_bits_full_alphabet_no_iface": standalone_no_iface,
        "standalone_replacement_description_bits_full_alphabet_with_generic_iface": standalone_with_generic_iface,
        "region_full_description_bits_exercised_no_iface": full_desc_no_iface,
        "region_full_description_bits_exercised_with_generic_iface": full_desc_with_generic_iface,
        "full_state_persistent_bits": int(full_state_bits),
        "full_state_count": full_count,
        "full_state_transition_table_bits_free_alphabet": full_state_table_bits,
        "runtime_lookup_ops_per_step": 1,
        "replacement_runtime_cell_evals_per_step": 0,
        "full_state_runtime_cell_evals_per_step": int(runtime_full_ops_per_step),
        "alphabet_size_for_full_table": int(alphabet_size),
        "units_note": (
            "persistent bits are online state width; table/encoder/interface bits are "
            "description units; runtime ops are separate and not converted into bits"
        ),
    }


def add_lifting_accounting(
    acct: dict,
    class_counts: Sequence[int],
    lifting_pairs: Optional[Sequence[Sequence[tuple]]],
) -> dict:
    out = dict(acct)
    if lifting_pairs is None:
        out["lifting_relation_pairs_noninitial"] = None
        out["lifting_relation_bits_noninitial"] = None
        out["conservative_description_with_lifting_bits"] = None
        return out
    kk = [int(k) for k in class_counts]
    pairs_noninitial = 0
    bits = 0
    for t, pairs in enumerate(lifting_pairs):
        if t == 0:
            continue
        pairs_noninitial += len(pairs)
        bits += len(pairs) * ceil_log2(kk[t])
    out["lifting_relation_pairs_noninitial"] = pairs_noninitial
    out["lifting_relation_bits_noninitial"] = bits
    base = out["standalone_replacement_description_bits_full_alphabet_with_generic_iface"]
    out["conservative_description_with_lifting_bits"] = base + bits
    return out


def ca_quotient_accounting(
    quot: dict,
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    alphabet_size: int = 4,
    include_generic_interface: bool = False,
) -> dict:
    trace_bits = [TRACE_BIT_WIDTH[m] for m in trace_modes]
    entries = [
        sum(len(row) for row in quot["transition_table"][t]) for t in range(h)
    ]
    return layered_cost_accounting(
        quot["class_counts"],
        entries,
        trace_bits,
        final_bit_width(final_mode, w),
        full_state_bits=w,
        full_state_count=1 << w,
        initial_state_count=len(quot["reachable_states"][0]),
        reachable_states=quot["reachable_states"],
        alphabet_size=alphabet_size,
        include_generic_interface=include_generic_interface,
        runtime_full_ops_per_step=w,
    )


def ca_replacement_accounting(
    repl: dict,
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    alphabet_size: int = 4,
    include_generic_interface: bool = True,
    lifting_pairs: Optional[Sequence[Sequence[tuple]]] = None,
) -> dict:
    trace_bits = [TRACE_BIT_WIDTH[m] for m in trace_modes]
    entries = [len(repl["transition_table"][t]) for t in range(h)]
    reachable = repl.get("reachable_states")
    acct = layered_cost_accounting(
        repl["class_counts"],
        entries,
        trace_bits,
        final_bit_width(final_mode, w),
        full_state_bits=w,
        full_state_count=1 << w,
        initial_state_count=len(repl["initial_map"]),
        reachable_states=reachable,
        alphabet_size=alphabet_size,
        include_generic_interface=include_generic_interface,
        runtime_full_ops_per_step=w,
    )
    if repl.get("interface_outputs") is not None:
        acct["interface_output_table_bits_generic"] = 2 * sum(
            int(k) for k in repl["class_counts"][:h]
        )
    return add_lifting_accounting(acct, repl["class_counts"], lifting_pairs)


def fsm_quotient_accounting(
    quot: dict,
    n_states: int,
    h: int,
    *,
    final_label_bits: int = 1,
    alphabet_size: int = 2,
) -> dict:
    entries = [
        sum(len(row) for row in quot["transition_table"][t]) for t in range(h)
    ]
    return layered_cost_accounting(
        quot["class_counts"],
        entries,
        [0] * h,
        final_label_bits,
        full_state_bits=ceil_log2(n_states),
        full_state_count=n_states,
        initial_state_count=len(quot["reachable_states"][0]),
        reachable_states=quot["reachable_states"],
        alphabet_size=alphabet_size,
        include_generic_interface=False,
        runtime_full_ops_per_step=1,
    )


def fsm_replacement_accounting(
    repl: dict,
    n_states: int,
    h: int,
    *,
    final_label_bits: int = 1,
    alphabet_size: int = 2,
) -> dict:
    entries = [len(repl["transition_table"][t]) for t in range(h)]
    return layered_cost_accounting(
        repl["class_counts"],
        entries,
        [0] * h,
        final_label_bits,
        full_state_bits=ceil_log2(n_states),
        full_state_count=n_states,
        initial_state_count=len(repl["initial_map"]),
        reachable_states=repl.get("reachable_states"),
        alphabet_size=alphabet_size,
        include_generic_interface=False,
        runtime_full_ops_per_step=1,
    )


def combine_region_process(
    region_acct: dict,
    process_acct: dict,
    *,
    full_state_region_bits: int,
    process_online_state_bits: Optional[int] = None,
    process_table_bits: Optional[int] = None,
) -> dict:
    """Explicit combined accounting under stated sharing conventions.

    Region bits and environment state bits are separate subsystems; both
    conventions are reported rather than silently added.
    """
    proc_state_bits = (
        int(process_acct["process_online_state_bits"])
        if process_online_state_bits is None
        else int(process_online_state_bits)
    )
    proc_table_bits = (
        int(process_acct.get("process_transition_table_bits", 0))
        if process_table_bits is None
        else int(process_table_bits)
    )
    region_bits = int(region_acct["persistent_bits"])
    return {
        "region_persistent_bits": region_bits,
        "process_online_state_bits": proc_state_bits,
        "combined_persistent_bits_region_plus_process": region_bits + proc_state_bits,
        "full_state_region_bits": int(full_state_region_bits),
        "full_system_state_bits_region_full_plus_process": int(full_state_region_bits) + proc_state_bits,
        "region_full_description_exercised_with_generic_iface": region_acct.get(
            "region_full_description_bits_exercised_with_generic_iface"
        ),
        "standalone_replacement_description_with_generic_iface": region_acct.get(
            "standalone_replacement_description_bits_full_alphabet_with_generic_iface"
        ),
        "process_table_bits": proc_table_bits,
        "combined_description_region_plus_process_table": (
            (region_acct.get("region_full_description_bits_exercised_with_generic_iface") or 0)
            + proc_table_bits
        ),
        "accounting_note": (
            "combined_persistent_bits adds hidden/predictive process state to region state; "
            "the robust-alphabet baseline has zero process state bits (per-time inputs free). "
            "Whether the environment state is pre-existing or must be stored is a stated convention."
        ),
    }
