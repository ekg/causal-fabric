"""Deterministic accessible SVG visualizations for Autonomous Organization Dialectic Stage 1.

Reads ``data/raw.json`` when present and otherwise deterministically rebuilds the
same four study sections from the stage-1 Python modules.  Writes exactly three
accessible SVG documents plus ``metadata.json`` whose ``semantic_values`` carry
the exact raw sections for ``generational_organization``,
``resource_condensation``, ``adaptive_topology_organization`` and
``cross_family``.

CLI::

    python visualize.py                 # generate SVGs + metadata.json
    python visualize.py --json          # generate and print full metadata
    python visualize.py --check --json  # verify files against fresh recomputation
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple, Union
from xml.sax.saxutils import escape as xml_escape

HERE = Path(__file__).resolve().parent
DEFAULT_RAW = HERE / "data" / "raw.json"


def _find_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / ".git").exists() or (candidate / "DIRECTION.md").exists():
            return candidate
    return start.parent


ROOT = _find_root(HERE)
DEFAULT_OUT = (
    ROOT
    / "notes"
    / "autonomous_organization"
    / "dialectic"
    / "stage1"
    / "visualizations"
)

METADATA_SCHEMA = "autonomous_dialectic_stage1_visual_metadata_v1"
STAGE = "autonomous_organization_dialectic_stage1"
SVG_WIDTH = 960
FIGURE_ORDER = (
    "generational_growth.svg",
    "family_comparison.svg",
    "rule_scale_boundaries.svg",
)
SECTION_KEYS = (
    "generational_organization",
    "resource_condensation",
    "adaptive_topology_organization",
    "cross_family",
)
METADATA_FILENAME = "metadata.json"


# ---------------------------------------------------------------------------
# Deterministic serialization / hashing helpers
# ---------------------------------------------------------------------------

def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_text(text: str) -> str:
    return _sha256_bytes(text.encode("utf-8"))


def _dget(obj: Any, *path: Any, default: Any = None) -> Any:
    cur = obj
    for key in path:
        if isinstance(cur, Mapping) and key in cur:
            cur = cur[key]
        else:
            return default
    return cur


def _fmt(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _escape_text(text: Any) -> str:
    return xml_escape(str(text))


def _escape_attr(text: Any) -> str:
    return html.escape(str(text), quote=True)


def _wrap_lines(text: Any, max_chars: int) -> List[str]:
    words = str(text).split()
    if not words:
        return [""]
    lines: List[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# SVG primitives and accessible wrapper
# ---------------------------------------------------------------------------

def _text(
    x: Union[int, float],
    y: Union[int, float],
    text: Any,
    size: int = 12,
    fill: str = "#111827",
    weight: Optional[str] = None,
    anchor: Optional[str] = None,
) -> str:
    attrs = [
        f'x="{int(x)}"',
        f'y="{int(y)}"',
        f'font-family="sans-serif"',
        f'font-size="{int(size)}"',
        f'fill="{fill}"',
    ]
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    return f'<text {" ".join(attrs)}>{_escape_text(text)}</text>'


def _add_wrapped(
    parts: List[str],
    y: int,
    text: Any,
    x: int = 32,
    size: int = 11,
    fill: str = "#111827",
    weight: Optional[str] = None,
    max_chars: int = 140,
    leading: int = 15,
) -> int:
    for line in _wrap_lines(text, max_chars=max_chars):
        parts.append(_text(x, y, line, size=size, fill=fill, weight=weight))
        y += leading
    return y


def _svg_document(
    title: str,
    desc: str,
    embedded: Mapping[str, Any],
    body: str,
    height: int,
) -> str:
    meta_escaped = _escape_text(_canonical_json(embedded))
    title_escaped = _escape_text(title)
    desc_escaped = _escape_text(desc)
    aria_escaped = _escape_attr(title)
    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" '
                f'height="{int(height)}" viewBox="0 0 {SVG_WIDTH} {int(height)}" '
                f'role="img" aria-label="{aria_escaped}" font-family="sans-serif">'
            ),
            f"<title>{title_escaped}</title>",
            f"<desc>{desc_escaped}</desc>",
            f"<metadata>{meta_escaped}</metadata>",
            f'<rect x="0" y="0" width="{SVG_WIDTH}" height="{int(height)}" fill="#f8fafc"/>',
            f'<text x="24" y="34" font-size="15" font-weight="bold" fill="#0f172a">{title_escaped}</text>',
            body,
            "</svg>",
            "",
        ]
    )


def _bar(
    parts: List[str],
    x_label: int,
    y: int,
    label: str,
    value: Optional[float],
    value_text: str,
    max_value: float,
    bar_x: int,
    bar_width: int,
    bar_height: int = 16,
    color: str = "#2563eb",
    label_size: int = 11,
) -> None:
    parts.append(_text(x_label, y + 12, label, size=label_size, fill="#1f2937"))
    parts.append(
        f'<rect x="{bar_x}" y="{y}" width="{bar_width}" height="{bar_height}" rx="2" '
        'fill="#e2e8f0" stroke="#cbd5e1"/>'
    )
    if value is not None and max_value > 0:
        width = max(1.0, min(float(bar_width), float(value) / float(max_value) * bar_width))
        parts.append(
            f'<rect x="{bar_x}" y="{y}" width="{width:.1f}" height="{bar_height}" rx="2" '
            f'fill="{color}"/>'
        )
        text_x = bar_x + width + 6
    else:
        text_x = bar_x + 6
    parts.append(_text(text_x, y + 12, value_text, size=10, fill="#334155"))


STATE_FILLS = {
    0: "#e2e8f0",  # vacant
    1: "#f59e0b",  # raw
    2: "#2563eb",  # scaffold / catalyst
    3: "#16a34a",  # role
    4: "#7c3aed",  # condensation role
}


def _state_strip(
    parts: List[str],
    x: int,
    y: int,
    state: Sequence[Any],
    cell: int = 24,
) -> None:
    if not isinstance(state, Sequence) or isinstance(state, (str, bytes)):
        return
    for i, value in enumerate(state):
        try:
            iv = int(value)
        except (TypeError, ValueError):
            iv = -1
        fill = STATE_FILLS.get(iv, "#fecaca")
        cx = x + i * cell
        parts.append(
            f'<rect x="{cx}" y="{y}" width="{cell - 2}" height="{cell - 2}" rx="3" '
            f'fill="{fill}" stroke="#94a3b8"/>'
        )
        label = str(iv) if iv >= 0 else "?"
        text_fill = "#ffffff" if iv in (2, 3, 4) else "#0f172a"
        parts.append(
            _text(cx + (cell - 2) / 2, y + 15, label, size=9, fill=text_fill, anchor="middle")
        )


# ---------------------------------------------------------------------------
# Input loading: raw.json or deterministic module-output fallback
# ---------------------------------------------------------------------------

def _module_outputs_raw() -> Dict[str, Any]:
    """Deterministically reconstruct the raw study sections from module outputs."""
    module_dir = str(HERE)
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)
    import generational_organization as gen  # type: ignore
    import resource_condensation as con  # type: ignore
    import adaptive_topology_organization as ada  # type: ignore
    import cross_family as cross  # type: ignore

    # Call each build_study() directly with no monkeypatching or aliases.
    gen_study = gen.build_study()
    con_study = con.build_study()
    ada_study = ada.build_study()
    cross_study = cross.build_study()

    return {
        "schema": "autonomous_dialectic_stage1_v1",
        "generational_organization": gen_study,
        "resource_condensation": con_study,
        "adaptive_topology_organization": ada_study,
        "cross_family": cross_study,
    }


def _resolve_raw_path(raw: Optional[Union[str, Path]]) -> Optional[Path]:
    if raw is None:
        return DEFAULT_RAW
    path = Path(raw)
    if not path.is_absolute() and not path.exists():
        candidate = ROOT / path
        if candidate.exists():
            path = candidate
    return path


def _load_inputs(
    raw: Optional[Union[Mapping[str, Any], str, Path]] = None,
) -> Tuple[Dict[str, Any], str, str, str]:
    """Return (raw_object, raw_sha256, source_label, source_kind)."""
    if isinstance(raw, Mapping):
        raw_obj = json.loads(json.dumps(raw))
        raw_sha = _sha256_text(_canonical_json(raw_obj))
        return raw_obj, raw_sha, "<in-memory>", "in_memory"

    path = _resolve_raw_path(raw)
    if path is not None and path.is_file():
        data = path.read_bytes()
        raw_obj = json.loads(data.decode("utf-8"))
        try:
            label = path.resolve().relative_to(ROOT.resolve()).as_posix()
        except ValueError:
            label = str(path.resolve())
        return raw_obj, _sha256_bytes(data), label, "raw.json"

    raw_obj = _module_outputs_raw()
    raw_sha = _sha256_text(_canonical_json(raw_obj))
    return raw_obj, raw_sha, "<module_outputs>", "module_outputs"


def _extract_sections(raw_obj: Mapping[str, Any]) -> Dict[str, Any]:
    missing = [key for key in SECTION_KEYS if key not in raw_obj]
    if missing:
        raise KeyError(f"raw study missing required sections: {missing}")
    return {key: json.loads(json.dumps(raw_obj[key])) for key in SECTION_KEYS}


# ---------------------------------------------------------------------------
# Figure 1: generational organization growth
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Deterministic narrative fragments shared across figure panels
# ---------------------------------------------------------------------------

_LITERAL_TOPOLOGY_COMPREHENSION = (
    "{g: (_dget(_dget(sched, 'per_topology', default={}), g, "
    "'goal_word_count'), _dget(_dget(sched, 'per_topology', default={}), g, "
    "'total_enabled_disruption_free_words')) for g in "
    "('path','cycle','star','grid2x3')}"
)


def _compact_values(values: Any) -> str:
    return "[" + ",".join(str(item) for item in values) + "]"


def _generational_description(sched: Mapping[str, Any]) -> str:
    return (
        "Path6 local-event growth trace from raw monomers to a scaffold>=3, role>=2 "
        "alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE chain, with exact intact/prevented/"
        "removed costs, equal-cost retained-vs-removed intervention controls, first-role "
        "causal enablement, selected-witness recovery qualified against the exhaustive "
        "all-reachable goal-damage recovery boundary, corrected star role-scaffold "
        "adjacency witness and 4-vertex simple-path obstruction, grid2x3 no-catalyze "
        "control, rule variants, representation relabeling invariance, scale "
        "lower-bound checks and the schedule-dependence boundary "
        f"(path6 {sched['path6_goal_words_count']}/"
        f"{sched['path6_enabled_disruption_free_length5_total']} "
        "enabled disruption-free length-5 goal words; exact length-6 path6 "
        f"enumeration: {sched['path6_enabled_disruption_free_length6_total']} enabled "
        "disruption-free six-event words, ALL "
        f"{sched['path6_length6_terminal_without_disruption_count']} terminal "
        "without disruption, "
        f"{sched['path6_length6_goal_failing_count']} fail the organization goal, "
        f"{sched['path6_length6_goal_words_count']} reach it, with only "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end "
        "words as a subset; existential local formation, not schedule-independent "
        "organization)."
    )


def _generational_schedule_text(sched: Mapping[str, Any]) -> str:
    witness = _dget(sched, "all_scaffold_dead_end_witness", default={})
    return (
        "path6 enabled disruption-free length-5 words="
        f"{_fmt(_dget(sched, 'path6_enabled_disruption_free_length5_total'))}, "
        f"goal_words={_fmt(_dget(sched, 'path6_goal_words_count'))}, "
        f"auditor_counts_match={_fmt(_dget(sched, 'path6_auditor_counts_match'))}; "
        f"length6_total={_fmt(_dget(sched, 'path6_enabled_disruption_free_length6_total'))}, "
        "length6_terminal_without_disruption="
        f"{_fmt(_dget(sched, 'path6_length6_terminal_without_disruption_count'))}, "
        f"length6_goal_words={_fmt(_dget(sched, 'path6_length6_goal_words_count'))}, "
        f"length6_goal_failing={_fmt(_dget(sched, 'path6_length6_goal_failing_count'))}, "
        "length6_all_scaffold_dead_ends="
        f"{_fmt(_dget(sched, 'path6_length6_all_scaffold_dead_end_count'))}; "
        f"per_topology_counts={_LITERAL_TOPOLOGY_COMPREHENSION}; "
        f"dead_end_word={_fmt(_dget(witness, 'word'))}, "
        f"dead_end_final_state={_fmt(_dget(witness, 'final_state'))}, "
        "dead_end_enabled_non_disruption_actions="
        f"{_fmt(_dget(witness, 'enabled_non_disruption_actions'))}; "
        "dead_end_subset_qualification="
        f"{_fmt(_dget(sched, 'path6_length6_dead_end_subset_qualification'))}; "
        "existential_local_formation="
        f"{_fmt(_dget(sched, 'existence_vs_schedule_independence', 'existential_local_formation'))}, "
        "schedule_independent_organization="
        f"{_fmt(_dget(sched, 'existence_vs_schedule_independence', 'schedule_independent_organization'))}; "
        f"carried_question={_fmt(_dget(sched, 'carried_question_disposition', 'status'))}. "
        f"lesson: {_dget(sched, 'lesson', default='')}"
    )


def _family_comparison_description(sections: Mapping[str, Any]) -> str:
    cross = sections["cross_family"]
    gen = sections["generational_organization"]
    fb = cross["family_B_resource_condensation"]
    bp = fb["all_reachable_goal_damage_recovery_by_graph"]["path"]
    fc = cross["family_C_adaptive_topology_network"]
    a_rec = fc["all_reachable_goal_damage_recovery"]
    sel = fc["selected_witness_damage_recovery"]
    opt = fc["all_optimal_goal_endpoints_recovery"]
    seven = fc["all_reachable_seven_site_goal_profiles"]
    enc = fc["site_local_node_colour_encoding"]["state_action_verification"]
    sched = gen["scheduling_dependence"]
    return (
        "Side-by-side comparison of the distinct generational and adaptive "
        "topology-register local-event mechanisms plus the resource-condensation "
        "cost-model delayed-projection boundary across path, cycle, star and "
        "grid2x3 fabrics: intact, prevented and removed organization costs, "
        "equal-cost retained-vs-removed intervention controls, first-role "
        "enablement, qualified selected-witness vs all-reachable goal-damage "
        "recovery boundary (A all-reachable <=1 / selected witness 1; B selected "
        f"witness 1 but all-reachable path6 {bp['total_cases']} cases with "
        f"{bp['cost1_cases']} cost1 and {bp['more_than_1_cases']} >1 max {bp['max_repair_cost']}; "
        "C selected optimal witness and all "
        f"{opt['total_optimal_endpoints']} optimal endpoints "
        f"{sel['cost1_cases']} cost1/{sel['cost3_cases']} cost3/"
        f"{sel['unrecoverable_cases']} irrecoverable node-0 count profile "
        f"({opt['profile_deviations']} deviations), but their repair actions "
        "differ by active-edge endpoint topology "
        f"({opt['distinct_repair_action_mapping_count']} distinct action mappings; edges "
        "{01,02,03} node-2 repair activate_02 while activate_12 is disabled; selected "
        "{01,12,23} uses activate_12); exhaustive per-goal seven-site comparison: "
        f"{seven['total_seven_site_goals']} reachable seven-site goals, "
        f"{seven['strictly_worse_than_selected']} strictly worse sorted profiles than selected "
        f"{_compact_values(seven['selected_witness_sorted_profile'])}, "
        f"{seven['equal_to_selected']} equal, {seven['strictly_better_than_selected']} better, worst "
        f"{_compact_values(seven['worst_sorted_profile'])} at edges "
        f"{{{','.join(seven['worst_profile_example_active_edges'])}}}; broader exhaustive "
        f"{a_rec['reachable_goal_states']} goals/{a_rec['total_cases']} cases "
        f"{{0:{a_rec['cost0_cases']},1:{a_rec['cost1_cases']},2:{a_rec['cost2_cases']},"
        f"3:{a_rec['cost3_cases']},unrecoverable:{a_rec['unrecoverable_cases']}}} include "
        f"{seven['all_reachable_scope_distinction']['extra_edge_goal_states']} extra-edge goals "
        f"and {a_rec['cost0_cases']} cost-0 cases; honest verification method: "
        "A/B reverse-BFS all cases plus forward-BFS selected examples only, C "
        f"reverse-BFS all cases plus exhaustive forward-BFS all {a_rec['total_cases']} cases), "
        "schedule-dependence boundary "
        f"(path6 {sched['path6_goal_words_count']}/"
        f"{sched['path6_enabled_disruption_free_length5_total']} "
        "enabled disruption-free length-5 goal words; exact length-6 path6 "
        f"enumeration: {sched['path6_enabled_disruption_free_length6_total']} enabled "
        "disruption-free six-event words, ALL "
        f"{sched['path6_length6_terminal_without_disruption_count']} terminal without "
        f"disruption, {sched['path6_length6_goal_failing_count']} fail the goal, "
        f"{sched['path6_length6_goal_words_count']} reach it, with only "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end "
        "words as a subset; existential local formation, not schedule-independent "
        "organization), corrected star path obstruction and condensation "
        "projection evidence (DOUBLE->vacant, catalyst/role->scaffold/role, extra "
        "cost 1), topology invariance, the family C site-local richer node-colour "
        f"encoding equivalence ({enc['total_state_action_pairs']:,} state/action pairs, "
        f"{enc['discrepancies']} discrepancies, max {enc['max_changed_node_colours']} node "
        "colour changed; separate edge-register sites not intrinsically necessary), "
        "the all-pairs complete supplied potential interaction index vs emergent "
        "active links distinction, and the cross-family shared principles and scope "
        "limits."
    )


def _family_comparison_adaptive_text(sections: Mapping[str, Any]) -> str:
    ada = sections["adaptive_topology_organization"]
    ada_enc = _dget(ada, "site_local_node_colour_encoding", default={})
    ada_rec = _dget(ada, "all_reachable_goal_damage_recovery", default={})
    ada_sel = _dget(ada, "selected_witness_damage_recovery", default={})
    ada_all = _dget(ada, "all_optimal_goal_endpoints_recovery", default={})
    return (
        f"Family C adaptive topology (n={_fmt(_dget(ada, 'n'))}): "
        f"intact={_fmt(_dget(ada, 'intact', 'optimal', 'min_events'))}, "
        f"path witness={_fmt(_dget(ada, 'intact', 'path_witness'))} "
        f"cost={_fmt(_dget(ada, 'intact', 'path_witness_cost'))}, "
        f"prevented reachable={_fmt(_dget(ada, 'prevented', 'optimal', 'reachable'))}, "
        f"removed total={_fmt(_dget(ada, 'removed', 'total_min'))}, "
        "no_activation_before_edge_formation="
        f"{_fmt(_dget(ada, 'causal_accessibility', 'no_activation_before_edge_formation'))}, "
        "each_new_persistent_edge_enables_activation="
        f"{_fmt(_dget(ada, 'causal_accessibility', 'each_new_persistent_edge_enables_activation'))}, "
        "bond_disabled reachable="
        f"{_fmt(_dget(ada, 'rule_variants', 'bond_disabled', 'goal_reachable'))}, "
        "activate_disabled reachable="
        f"{_fmt(_dget(ada, 'rule_variants', 'activate_disabled', 'goal_reachable'))}; "
        "potential_interaction_structure="
        f"{_fmt(_dget(ada, 'potential_interaction_structure'))}; "
        "separate_edge_register_sites_intrinsically_necessary="
        f"{_fmt(_dget(ada_enc, 'separate_edge_register_sites_intrinsically_necessary'))}, "
        "site_local_richer_node_colour_encoding_equivalent="
        f"{_fmt(_dget(ada_enc, 'site_local_richer_node_colour_encoding_equivalent'))}, "
        f"encoding pairs={_fmt(_dget(ada_enc, 'state_action_verification', 'total_state_action_pairs'))}, "
        f"discrepancies={_fmt(_dget(ada_enc, 'state_action_verification', 'discrepancies'))}, "
        "max_changed_node_colours="
        f"{_fmt(_dget(ada_enc, 'state_action_verification', 'max_changed_node_colours'))}; "
        f"all-reachable recovery goals={_fmt(_dget(ada_rec, 'reachable_goal_states'))}, "
        f"cases={_fmt(_dget(ada_rec, 'total_cases'))} "
        f"(cost0={_fmt(_dget(ada_rec, 'cost0_cases'))}, "
        f"cost1={_fmt(_dget(ada_rec, 'cost1_cases'))}, "
        f"cost2={_fmt(_dget(ada_rec, 'cost2_cases'))}, "
        f"cost3={_fmt(_dget(ada_rec, 'cost3_cases'))}, "
        f"unrecoverable={_fmt(_dget(ada_rec, 'unrecoverable_cases'))}, "
        f"irrecoverable_node_0={_fmt(_dget(ada_rec, 'irrecoverable_node_0_disruptions'))}, "
        f"max={_fmt(_dget(ada_rec, 'max_repair_cost'))}, "
        f"all_recover_in_1={_fmt(_dget(ada_rec, 'all_recover_in_1'))}); "
        "selected optimal-witness endpoint: active_structure_sites="
        f"{_fmt(_dget(ada_sel, 'active_structure_sites'))}, "
        f"cost1={_fmt(_dget(ada_sel, 'cost1_cases'))}, "
        f"cost3={_fmt(_dget(ada_sel, 'cost3_cases'))}, "
        f"unrecoverable={_fmt(_dget(ada_sel, 'unrecoverable_cases'))}, "
        f"node_0_irrecoverable={_fmt(_dget(ada_sel, 'node_0_irrecoverable'))}, "
        f"profile={_fmt(_dget(ada_sel, 'profile_signature'))}; "
        f"all_optimal_endpoints={_fmt(_dget(ada_all, 'total_optimal_endpoints'))}, "
        f"optimal_words={_fmt(_dget(ada_all, 'total_optimal_words'))}, "
        f"deviations={_fmt(_dget(ada_all, 'profile_deviations'))}, "
        "all_endpoints_share_identical_repair_actions="
        f"{_fmt(_dget(ada_all, 'all_endpoints_share_identical_repair_actions'))}, "
        "distinct_repair_action_mapping_count="
        f"{_fmt(_dget(ada_all, 'distinct_repair_action_mapping_count'))}, "
        "node2_edges_01_02_03_repair="
        f"{_fmt(_dget(ada_all, 'node2_repair_action_dependence_evidence', 'endpoint_edges_01_02_03', 'repair_witness'))}, "
        "node2_edges_01_02_03_activate_12_enabled="
        f"{_fmt(_dget(ada_all, 'node2_repair_action_dependence_evidence', 'endpoint_edges_01_02_03', 'activate_12_enabled_after_disruption'))}; "
        f"seven_site_goal_profiles: total={_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'total_seven_site_goals'))}, "
        f"strictly_worse={_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'strictly_worse_than_selected'))}, "
        f"equal={_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'equal_to_selected'))}, "
        f"better={_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'strictly_better_than_selected'))}, "
        f"worst={_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'worst_sorted_profile'))}, "
        "worst_edges="
        f"{_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'worst_profile_example_active_edges'))}; "
        "selected_witness_not_one_step=True, exhaustive_not_harsher=False "
        "(prior not-harsher claim refuted: 10/16 strictly worse)."
    )


def _family_comparison_verification_text(sections: Mapping[str, Any]) -> str:
    cross = sections["cross_family"]
    sched = _dget(cross, "scheduling_dependence", default={})
    verif = _dget(cross, "recovery_verification_method", default={})
    return (
        f"Recovery verification method: {_fmt(_dget(verif, 'cross_family_statement'))} "
        f"Schedule dependence: path6 goal words={_fmt(_dget(sched, 'path6_goal_words_count'))}/"
        f"{_fmt(_dget(sched, 'path6_enabled_disruption_free_length5_total'))}; "
        f"length6_total={_fmt(_dget(sched, 'path6_enabled_disruption_free_length6_total'))}, "
        "length6_terminal_without_disruption="
        f"{_fmt(_dget(sched, 'path6_length6_terminal_without_disruption_count'))}, "
        f"length6_goal_words={_fmt(_dget(sched, 'path6_length6_goal_words_count'))}, "
        f"length6_goal_failing={_fmt(_dget(sched, 'path6_length6_goal_failing_count'))}, "
        "length6_all_scaffold_dead_ends="
        f"{_fmt(_dget(sched, 'path6_length6_all_scaffold_dead_end_count'))}; "
        "existential_local_formation="
        f"{_fmt(_dget(sched, 'existence_vs_schedule_independence', 'existential_local_formation'))}, "
        "schedule_independent_organization="
        f"{_fmt(_dget(sched, 'existence_vs_schedule_independence', 'schedule_independent_organization'))}; "
        f"dead_end_word={_fmt(_dget(sched, 'all_scaffold_dead_end_witness', 'word'))}, "
        "dead_end_enabled_non_disruption_actions="
        f"{_fmt(_dget(sched, 'all_scaffold_dead_end_witness', 'enabled_non_disruption_actions'))}."
    )


def _family_comparison_recovery_line(sections: Mapping[str, Any]) -> str:
    cross = sections["cross_family"]
    fam_a = _dget(cross, "family_A_role_catalyzed_generations", default={})
    fam_b = _dget(cross, "family_B_resource_condensation", default={})
    fam_c = _dget(cross, "family_C_adaptive_topology_network", default={})
    return (
        "Recovery boundary: A path all-reachable cases="
        f"{_fmt(_dget(fam_a, 'all_reachable_goal_damage_recovery_by_graph', 'path', 'total_cases'))} "
        f">1={_fmt(_dget(fam_a, 'all_reachable_goal_damage_recovery_by_graph', 'path', 'more_than_1_cases'))}; "
        "B path all-reachable cases="
        f"{_fmt(_dget(fam_b, 'all_reachable_goal_damage_recovery_by_graph', 'path', 'total_cases'))} "
        f"cost1={_fmt(_dget(fam_b, 'all_reachable_goal_damage_recovery_by_graph', 'path', 'cost1_cases'))}, "
        f">1={_fmt(_dget(fam_b, 'all_reachable_goal_damage_recovery_by_graph', 'path', 'more_than_1_cases'))}, "
        f"max={_fmt(_dget(fam_b, 'all_reachable_goal_damage_recovery_by_graph', 'path', 'max_repair_cost'))}; "
        "C adaptive goals="
        f"{_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'reachable_goal_states'))}, "
        f"cases={_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'total_cases'))} "
        f"(cost0={_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'cost0_cases'))}, "
        f"cost1={_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'cost1_cases'))}, "
        f"cost2={_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'cost2_cases'))}, "
        f"cost3={_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'cost3_cases'))}, "
        f"irrecoverable={_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'unrecoverable_cases'))}, "
        "irrecoverable_node_0="
        f"{_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'irrecoverable_node_0_disruptions'))}, "
        f"max={_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'max_repair_cost'))}, "
        "all_recover_in_1="
        f"{_fmt(_dget(fam_c, 'all_reachable_goal_damage_recovery', 'all_recover_in_1'))}); "
        "selected witness A/B=1 event but B all-reachable path6 53 >1 (example goal "
        "[3,4,3,3,4,0] disrupt_0 needs 3 events); C selected optimal witness and all 6 "
        "optimal endpoints 3 cost1/3 cost3/1 irrecoverable node-0 count profile "
        "(0 deviations) but repair actions are endpoint-specific: 6 distinct "
        "action mappings; edges {01,02,03} node-2 repair activate_02 while "
        "activate_12 is disabled, selected {01,12,23} uses activate_12; per-goal "
        "seven-site profiles: 10/16 strictly worse than selected "
        "[1,1,1,3,3,3,unrecoverable], 6 equal, 0 better, worst "
        "[1,2,2,3,3,3,unrecoverable] at edges {03,13,23}; broader 38 goals include "
        "22 extra-edge goals and 84 cost-0 cases; verification A/B reverse-BFS all + "
        "forward-BFS selected examples only, C reverse-BFS all + exhaustive "
        "forward-BFS all 296 cases."
    )


def _rule_scale_description(sections: Mapping[str, Any]) -> str:
    ada = sections["adaptive_topology_organization"]
    a_rec = ada["all_reachable_goal_damage_recovery"]
    sel = ada["selected_witness_damage_recovery"]
    opt = ada["all_optimal_goal_endpoints_recovery"]
    seven = a_rec["all_reachable_seven_site_goal_profiles"]
    enc = ada["site_local_node_colour_encoding"]["state_action_verification"]
    sched = sections["generational_organization"]["scheduling_dependence"]
    return (
        "Rule-variant reachability and exact costs, corrected star simple-path "
        "obstruction and role-scaffold adjacency witness, grid2x3 no-catalyze "
        "control, explicit condensation organize rule (old states 0/1/2; raw "
        "permitted), condensation cost-model delayed-projection classification and "
        "projection evidence, adaptive topology bond/activate necessity variants, "
        "connectivity counterexample and 2(n-1) path-chain scale for n=4..7, "
        "representation relabeling invariance, family C site-local richer "
        f"node-colour encoding equivalence ({enc['total_state_action_pairs']:,} state/action pairs, "
        f"{enc['discrepancies']} discrepancies, max {enc['max_changed_node_colours']} node colour "
        "changed; separate edge-register sites not intrinsically necessary), "
        "all-pairs complete supplied potential interaction index vs emergent active "
        "links, adaptive all-reachable recovery boundary "
        f"({a_rec['reachable_goal_states']} goals, {a_rec['total_cases']} cases, "
        f"{a_rec['unrecoverable_cases']} irrecoverable node-0 disruptions, "
        f"{a_rec['cost3_cases']} cost-3 cases; selected optimal witness and all "
        f"{opt['total_optimal_endpoints']} optimal endpoints "
        f"{sel['cost1_cases']} cost1/{sel['cost3_cases']} cost3/"
        f"{sel['unrecoverable_cases']} irrecoverable node-0 count profile with "
        f"{opt['profile_deviations']} deviations but "
        f"{opt['distinct_repair_action_mapping_count']} distinct endpoint-specific repair-action "
        "mappings: edges {01,02,03} node-2 repair activate_02 while activate_12 "
        "disabled, selected {01,12,23} uses activate_12; per-goal seven-site "
        f"comparison: {seven['total_seven_site_goals']} goals, "
        f"{seven['strictly_worse_than_selected']} strictly worse than selected "
        f"{_compact_values(seven['selected_witness_sorted_profile'])}, "
        f"{seven['equal_to_selected']} equal, {seven['strictly_better_than_selected']} better, worst "
        f"{_compact_values(seven['worst_sorted_profile'])} at edges "
        f"{{{','.join(seven['worst_profile_example_active_edges'])}}}; reverse-BFS all cases "
        f"plus exhaustive forward-BFS all {a_rec['total_cases']} cases), "
        "schedule-dependence boundary (path6 "
        f"{sched['path6_goal_words_count']}/{sched['path6_enabled_disruption_free_length5_total']} "
        "enabled disruption-free length-5 goal words; exact length-6 path6 "
        f"enumeration: {sched['path6_enabled_disruption_free_length6_total']} enabled "
        "disruption-free six-event words, ALL "
        f"{sched['path6_length6_terminal_without_disruption_count']} terminal without "
        f"disruption, {sched['path6_length6_goal_failing_count']} fail the goal, "
        f"{sched['path6_length6_goal_words_count']} reach it, with only "
        f"{sched['path6_length6_all_scaffold_dead_end_count']} all-scaffold dead-end words "
        "as a subset; existential local formation not schedule independence), "
        "scale lower-bound schedules and counterexample boundaries with explicit "
        "scope limits."
    )


def _rule_scale_adaptive_text(sections: Mapping[str, Any]) -> str:
    ada = sections["adaptive_topology_organization"]
    cross = sections["cross_family"]
    ada_rec = _dget(ada, "all_reachable_goal_damage_recovery", default={})
    ada_sel = _dget(ada, "selected_witness_damage_recovery", default={})
    ada_all = _dget(ada, "all_optimal_goal_endpoints_recovery", default={})
    sched = _dget(sections["generational_organization"], "scheduling_dependence", default={})
    verif = _dget(cross, "recovery_verification_method", default={})
    return (
        "Adaptive all-reachable recovery boundary: reachable_goal_states="
        f"{_fmt(_dget(ada_rec, 'reachable_goal_states'))}, "
        f"total_cases={_fmt(_dget(ada_rec, 'total_cases'))}, "
        f"cost0={_fmt(_dget(ada_rec, 'cost0_cases'))}, "
        f"cost1={_fmt(_dget(ada_rec, 'cost1_cases'))}, "
        f"cost2={_fmt(_dget(ada_rec, 'cost2_cases'))}, "
        f"cost3={_fmt(_dget(ada_rec, 'cost3_cases'))}, "
        f"unrecoverable={_fmt(_dget(ada_rec, 'unrecoverable_cases'))} "
        "(irrecoverable_node_0_disruptions="
        f"{_fmt(_dget(ada_rec, 'irrecoverable_node_0_disruptions'))}), "
        f"max_repair_cost={_fmt(_dget(ada_rec, 'max_repair_cost'))}, "
        f"all_recover_in_1={_fmt(_dget(ada_rec, 'all_recover_in_1'))}; "
        "node0_irrecoverability_exhaustive_check_passed="
        f"{_fmt(_dget(ada_rec, 'node0_irrecoverability_exhaustive_check_passed'))}; "
        "selected_optimal_witness profile="
        f"{_fmt(_dget(ada_sel, 'profile_signature'))} "
        f"(sites={_fmt(_dget(ada_sel, 'active_structure_sites'))}, "
        f"node_0_irrecoverable={_fmt(_dget(ada_sel, 'node_0_irrecoverable'))}); "
        f"all_optimal_endpoints={_fmt(_dget(ada_all, 'total_optimal_endpoints'))} "
        f"(words={_fmt(_dget(ada_all, 'total_optimal_words'))}, "
        f"deviations={_fmt(_dget(ada_all, 'profile_deviations'))}, "
        "distinct_repair_action_mappings="
        f"{_fmt(_dget(ada_all, 'distinct_repair_action_mapping_count'))}, "
        "all_endpoints_share_identical_repair_actions="
        f"{_fmt(_dget(ada_all, 'all_endpoints_share_identical_repair_actions'))}, "
        "node2_edges_01_02_03_repair="
        f"{_fmt(_dget(ada_all, 'node2_repair_action_dependence_evidence', 'endpoint_edges_01_02_03', 'repair_witness'))}); "
        "seven_site_goal_profiles: total="
        f"{_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'total_seven_site_goals'))}, "
        "strictly_worse="
        f"{_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'strictly_worse_than_selected'))}, "
        f"equal={_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'equal_to_selected'))}, "
        f"better={_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'strictly_better_than_selected'))}, "
        "worst="
        f"{_fmt(_dget(ada_rec, 'all_reachable_seven_site_goal_profiles', 'worst_sorted_profile'))}; "
        f"verification={_fmt(_dget(verif, 'cross_family_statement'))} "
        "Schedule dependence: path6 goal words="
        f"{_fmt(_dget(sched, 'path6_goal_words_count'))}/"
        f"{_fmt(_dget(sched, 'path6_enabled_disruption_free_length5_total'))}, "
        f"length6_total={_fmt(_dget(sched, 'path6_enabled_disruption_free_length6_total'))}, "
        "length6_terminal_without_disruption="
        f"{_fmt(_dget(sched, 'path6_length6_terminal_without_disruption_count'))}, "
        f"length6_goal_words={_fmt(_dget(sched, 'path6_length6_goal_words_count'))}, "
        f"length6_goal_failing={_fmt(_dget(sched, 'path6_length6_goal_failing_count'))}, "
        "length6_all_scaffold_dead_ends="
        f"{_fmt(_dget(sched, 'path6_length6_all_scaffold_dead_end_count'))}, "
        "dead_end_enabled_non_disruption_actions="
        f"{_fmt(_dget(sched, 'all_scaffold_dead_end_witness', 'enabled_non_disruption_actions'))}, "
        "schedule_independent_organization="
        f"{_fmt(_dget(sched, 'existence_vs_schedule_independence', 'schedule_independent_organization'))}."
    )


def _render_generational(sections: Mapping[str, Any]) -> Tuple[str, str, str, Dict[str, Any], int]:
    gen = sections["generational_organization"]
    by_graph = _dget(gen, "by_graph", default={})
    path = _dget(by_graph, "path", default={})
    trace = _dget(path, "intact", "growth_trace", "steps", default=[])
    rule_variants = _dget(gen, "rule_variants_path6", default={})
    representation = _dget(gen, "representation_variant", default={})
    scale = _dget(gen, "scale", default={})
    counterexamples = _dget(gen, "counterexamples", default=[])
    star_witness = _dget(gen, "star_role_scaffold_adjacency_witness", default={})
    grid_no_catalyze = _dget(gen, "intact_no_catalyze_grid", default={})
    sched = _dget(gen, "scheduling_dependence", default={})

    title = (
        "Generational organization: autonomous cumulative scaffold/role growth "
        "and matched controls"
    )
    desc = _generational_description(sched)

    embedded = {
        "figure": "generational_growth",
        "stage": STAGE,
        "section": "generational_organization",
        "by_graph_summary": {
            graph: {
                "intact_optimal": _dget(data, "intact", "optimal"),
                "prevented_optimal": _dget(data, "prevented", "optimal"),
                "removed": _dget(data, "removed"),
                "causal_enablement": _dget(data, "causal_enablement"),
                "equal_cost_control": _dget(data, "equal_cost_control"),
                "witness_all_single_site_recoverable": _dget(
                    data, "witness_all_single_site_recoverable"
                ),
                "witness_max_repair_cost": _dget(data, "witness_max_repair_cost"),
                "all_reachable_goal_damage_recovery": _dget(
                    data, "all_reachable_goal_damage_recovery"
                ),
            }
            for graph, data in by_graph.items()
        },
        "path_growth_trace": trace,
        "rule_variants_path6": rule_variants,
        "star_role_scaffold_adjacency_witness": star_witness,
        "intact_no_catalyze_grid": grid_no_catalyze,
        "representation_variant": representation,
        "scheduling_dependence": sched,
        "scale_summary": {
            "min_events_formula": _dget(scale, "min_events_formula"),
            "capacity_formula": _dget(scale, "capacity_formula"),
            "checks_total": _dget(scale, "checks_total"),
            "all_schedules_optimal": _dget(scale, "all_schedules_optimal"),
            "exact_n6_L4_check": _dget(scale, "exact_n6_L4_check"),
            "exact_n6_L6_check": _dget(scale, "exact_n6_L6_check"),
            "counterexamples": _dget(scale, "counterexamples"),
        },
        "counterexamples": counterexamples,
    }

    parts: List[str] = []
    y = 62
    y = _add_wrapped(
        parts,
        y,
        "Rule: " + str(_dget(gen, "rule_summary", default="")),
        size=10,
        fill="#334155",
        max_chars=150,
        leading=14,
    )
    y = _add_wrapped(
        parts,
        y,
        "Goal: " + str(_dget(gen, "goal", default="")),
        size=10,
        fill="#334155",
        max_chars=150,
        leading=14,
    )
    y += 8

    # State legend.
    parts.append(_text(24, y, "Site-state legend", size=12, weight="bold"))
    legend = [(0, "vacant"), (1, "raw"), (2, "scaffold"), (3, "role")]
    lx = 160
    for val, label in legend:
        parts.append(
            f'<rect x="{lx}" y="{y - 11}" width="14" height="14" rx="2" '
            f'fill="{STATE_FILLS[val]}" stroke="#94a3b8"/>'
        )
        parts.append(_text(lx + 19, y, f"{val} {label}", size=10, fill="#334155"))
        lx += 105
    y += 20

    # Growth trace cards.
    parts.append(
        _text(
            24,
            y,
            f"Path6 intact growth trace ({len(trace)} steps; "
            f"strictly cumulative={_fmt(_dget(path, 'intact', 'growth_trace', 'strictly_cumulative'))})",
            size=13,
            weight="bold",
        )
    )
    y += 20
    organized = _dget(path, "intact", "growth_trace", "organized_counts", default=[])
    max_org = max([int(v) for v in organized] or [1])
    for step in trace:
        step_no = _dget(step, "step", default="?")
        event = _dget(step, "event", default=None)
        scaffold = _dget(step, "scaffold", default=0)
        role = _dget(step, "role", default=0)
        raw_count = _dget(step, "raw", default=0)
        org_count = int(scaffold) + int(role)
        chain = _dget(step, "chain", default=None)
        label = f"step {step_no}: event={_fmt(event)} scaffold={scaffold} role={role} raw={raw_count} organized={org_count}"
        parts.append(_text(34, y + 12, label, size=10, fill="#1f2937"))
        _state_strip(parts, 560, y, _dget(step, "state", default=[]), cell=24)
        # Inline cumulative bar.
        bar_x = 740
        bar_w = 100
        parts.append(
            f'<rect x="{bar_x}" y="{y + 1}" width="{bar_w}" height="14" rx="2" '
            'fill="#e2e8f0" stroke="#cbd5e1"/>'
        )
        if max_org > 0:
            fill_w = max(1.0, min(bar_w, org_count / max_org * bar_w))
            parts.append(
                f'<rect x="{bar_x}" y="{y + 1}" width="{fill_w:.1f}" height="14" rx="2" '
                'fill="#0f766e"/>'
            )
        parts.append(_text(bar_x + bar_w + 6, y + 12, f"chain={_fmt(chain)}", size=9, fill="#475569"))
        y += 28
    y += 4

    # Matched comparison bars.
    parts.append(_text(24, y, "Matched intact / prevented / removed and causal enablement", size=13, weight="bold"))
    y += 20
    metrics: List[Tuple[str, Optional[int], str, str]] = [
        (
            "path intact min events",
            _dget(path, "intact", "optimal", "min_events"),
            "min_events",
            "#2563eb",
        ),
        (
            "path removed total min",
            _dget(path, "removed", "total_min"),
            "prefix + remaining",
            "#dc2626",
        ),
        (
            "path first role intact",
            _dget(path, "causal_enablement", "first_role_intact", "min_events"),
            "first role cost",
            "#16a34a",
        ),
        (
            "path first role removed total",
            _dget(
                path,
                "causal_enablement",
                "first_role_removed_total",
            ),
            "after disruption",
            "#9333ea",
        ),
    ]
    max_metric = max([int(v) for _, v, _, _ in metrics if isinstance(v, (int, float))] or [1])
    for label, value, value_text, color in metrics:
        _bar(
            parts,
            34,
            y,
            label,
            value if isinstance(value, (int, float)) else None,
            _fmt(value) if value is not None else "unreachable",
            max_metric,
            320,
            280,
            color=color,
        )
        y += 24
    prevented = _dget(path, "prevented", "optimal", "reachable")
    parts.append(
        _text(
            34,
            y + 10,
            f"path prevented goal reachable={_fmt(prevented)}; matched budget={_fmt(_dget(path, 'budget'))}; "
            f"removed matched-budget goal_reached={_fmt(_dget(path, 'removed', 'at_matched_budget', 'goal_reached'))}",
            size=10,
            fill="#334155",
        )
    )
    y += 26

    # Topology table summary.
    parts.append(_text(24, y, "Topology outcomes", size=13, weight="bold"))
    y += 18
    for graph in ("path", "cycle", "star", "grid2x3"):
        data = _dget(by_graph, graph, default={})
        parts.append(
            _text(
                34,
                y,
                f"{graph}: intact={_fmt(_dget(data, 'intact', 'optimal', 'min_events'))} "
                f"(reachable={_fmt(_dget(data, 'intact', 'optimal', 'reachable'))}), "
                f"prevented={_fmt(_dget(data, 'prevented', 'optimal', 'reachable'))}, "
                f"removed total={_fmt(_dget(data, 'removed', 'total_min'))}, "
                f"count-only={_fmt(_dget(data, 'count_only_goal', 'optimal', 'min_events'))}, "
                f"first-role intact={_fmt(_dget(data, 'causal_enablement', 'first_role_intact', 'min_events'))}, "
                f"witness recoverable={_fmt(_dget(data, 'witness_all_single_site_recoverable'))}, "
                f"witness max repair={_fmt(_dget(data, 'witness_max_repair_cost'))}, "
                f"all-reachable recovery cases={_fmt(_dget(data, 'all_reachable_goal_damage_recovery', 'total_cases'))} "
                f"({_fmt(_dget(data, 'all_reachable_goal_damage_recovery', 'more_than_1_cases'))} >1, max "
                f"{_fmt(_dget(data, 'all_reachable_goal_damage_recovery', 'max_repair_cost'))})",
                size=10,
                fill="#1f2937",
            )
        )
        y += 15
    y += 6

    # Schedule-dependence boundary.
    parts.append(
        _text(
            24,
            y,
            "Schedule dependence boundary (existential formation, NOT schedule independence)",
            size=13,
            weight="bold",
        )
    )
    y += 18
    y = _add_wrapped(
        parts,
        y,
        _generational_schedule_text(sched),
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y += 4

    # All-reachable goal-damage recovery boundary.
    parts.append(
        _text(
            24,
            y,
            "Recovery boundary: selected witness vs ALL reachable goal states",
            size=13,
            weight="bold",
        )
    )
    y += 18
    for graph in ("path", "cycle", "star", "grid2x3"):
        rec = _dget(by_graph, graph, "all_reachable_goal_damage_recovery", default={})
        y = _add_wrapped(
            parts,
            y,
            f"{graph}: reachable_goal_states={_fmt(_dget(rec, 'reachable_goal_states'))}, "
            f"total_cases={_fmt(_dget(rec, 'total_cases'))}, "
            f"cost1={_fmt(_dget(rec, 'cost1_cases'))}, "
            f">1={_fmt(_dget(rec, 'more_than_1_cases'))}, "
            f"max={_fmt(_dget(rec, 'max_repair_cost'))}, "
            f"all_recover_in_1={_fmt(_dget(rec, 'all_recover_in_1'))}; "
            f"lesson: {_dget(rec, 'lesson', default='')}",
            x=34,
            size=9,
            fill="#1f2937",
            max_chars=155,
            leading=13,
        )
    y += 4

    # Equal-cost intervention controls.
    parts.append(_text(24, y, "Equal-cost intervention controls (idle vacant site 5; retained vs removed vs no-op)", size=13, weight="bold"))
    y += 18
    for graph in ("path", "cycle", "star", "grid2x3"):
        ec = _dget(by_graph, graph, "equal_cost_control", default={})
        y = _add_wrapped(
            parts,
            y,
            f"{graph}: retained prefix={_fmt(_dget(ec, 'retained', 'prefix'))} "
            f"cost={_fmt(_dget(ec, 'retained', 'prefix_cost'))} "
            f"post remaining={_fmt(_dget(ec, 'retained_post_goal_min'))} "
            f"total={_fmt(_dget(ec, 'retained_total_min'))} "
            f"success@budget={_fmt(_dget(ec, 'goal_success_at_matched_budget', 'retained'))}; "
            f"removed prefix={_fmt(_dget(ec, 'removed', 'prefix'))} "
            f"post remaining={_fmt(_dget(ec, 'removed_post_goal_min'))} "
            f"total={_fmt(_dget(ec, 'removed_total_min'))} "
            f"success@budget={_fmt(_dget(ec, 'goal_success_at_matched_budget', 'removed'))}; "
            f"matched budget={_fmt(_dget(ec, 'matched_equal_prefix_budget'))}; "
            f"no-op prefix={_fmt(_dget(ec, 'noop_initial_control', 'prefix'))} "
            f"total={_fmt(_dget(ec, 'noop_total_min'))} "
            f"equals removed={_fmt(_dget(ec, 'noop_equals_removed_total'))}",
            x=34,
            size=9,
            fill="#1f2937",
            max_chars=155,
            leading=13,
        )
    ec_path = _dget(by_graph, "path", "equal_cost_control", default={})
    y = _add_wrapped(
        parts,
        y,
        "Equal-cost control lesson: " + str(_dget(ec_path, "lesson", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y += 4

    # Star correction and grid no-catalyze control.
    parts.append(_text(24, y, "Star obstruction correction and grid no-catalyze control", size=13, weight="bold"))
    y += 18
    y = _add_wrapped(
        parts,
        y,
        f"star_role_scaffold_adjacency_witness: word={_fmt(_dget(star_witness, 'word'))}, "
        f"valid_word={_fmt(_dget(star_witness, 'valid_word'))}, "
        f"final_state={_fmt(_dget(star_witness, 'final_state'))}, "
        f"role_sites={_fmt(_dget(star_witness, 'role_sites'))}, "
        f"scaffold_sites={_fmt(_dget(star_witness, 'scaffold_sites'))}, "
        f"role_scaffold_adjacency={_fmt(_dget(star_witness, 'role_scaffold_adjacency'))}, "
        f"role_adjacent_newly_catalyzed_scaffold={_fmt(_dget(star_witness, 'role_adjacent_newly_catalyzed_scaffold'))}, "
        f"alternating_chain_length3={_fmt(_dget(star_witness, 'alternating_chain_length3'))}, "
        f"alternating_chain_length4={_fmt(_dget(star_witness, 'alternating_chain_length4'))}. "
        f"Star6 max simple path vertices={_fmt(_dget(star_witness, 'star_max_simple_path_vertices'))}; "
        f"lesson: {_dget(star_witness, 'lesson', default='')}",
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y = _add_wrapped(
        parts,
        y,
        f"intact_no_catalyze_grid: reachable={_fmt(_dget(grid_no_catalyze, 'goal_reachable'))}, "
        f"min_events={_fmt(_dget(grid_no_catalyze, 'min_events'))}, "
        f"witness={_fmt(_dget(grid_no_catalyze, 'witness'))}, "
        f"catalyze_events={_fmt(_dget(grid_no_catalyze, 'catalyze_events_in_witness'))}, "
        f"final_state={_fmt(_dget(grid_no_catalyze, 'final_state'))}, "
        f"final_chain={_fmt(_dget(grid_no_catalyze, 'final_alternating_chain'))}; "
        f"lesson: {_dget(grid_no_catalyze, 'lesson', default='')}",
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y += 4

    # Rule variants and representation.
    parts.append(_text(24, y, "Rule variants (path6) and representation invariance", size=13, weight="bold"))
    y += 18
    for name, data in rule_variants.items():
        parts.append(
            _text(
                34,
                y,
                f"{name}: reachable={_fmt(_dget(data, 'goal_reachable'))}, "
                f"min_events={_fmt(_dget(data, 'min_events'))}, witness={_fmt(_dget(data, 'witness'))}",
                size=10,
                fill="#1f2937",
            )
        )
        y += 14
    parts.append(
        _text(
            34,
            y,
            f"representation invariant={_fmt(_dget(representation, 'representation_invariant'))}; "
            f"canonical={_fmt(_dget(representation, 'canonical_min_events'))}; "
            f"symbolic={_fmt(_dget(representation, 'symbolic_min_events'))}; "
            f"witnesses_equal={_fmt(_dget(representation, 'witnesses_equal'))}",
            size=10,
            fill="#1f2937",
        )
    )
    y += 18

    # Scale and counterexamples.
    exact_l4 = _dget(scale, "exact_n6_L4_check", default={})
    exact_l6 = _dget(scale, "exact_n6_L6_check", default={})
    parts.append(_text(24, y, "Scale checks and counterexamples", size=13, weight="bold"))
    y += 18
    y = _add_wrapped(
        parts,
        y,
        f"scale checks={_fmt(_dget(scale, 'checks_total'))}; "
        f"all_schedules_optimal={_fmt(_dget(scale, 'all_schedules_optimal'))}; "
        f"formula min_events=max(L,5), capacity n>=max(L,5); "
        f"exact n6 L4 BFS min={_fmt(_dget(exact_l4, 'min_events'))}, "
        f"expected max(L,5)={_fmt(_dget(exact_l4, 'expected_min_events'))}, "
        f"matches={_fmt(_dget(exact_l4, 'matches'))}; "
        f"exact n6 L6 BFS min={_fmt(_dget(exact_l6, 'min_events'))}, "
        f"expected max(L,5)={_fmt(_dget(exact_l6, 'expected_min_events'))}, "
        f"matches={_fmt(_dget(exact_l6, 'matches'))}",
        x=34,
        size=10,
        fill="#1f2937",
        max_chars=145,
        leading=14,
    )
    y = _add_wrapped(
        parts,
        y,
        "Scale principle: " + str(_dget(scale, "principle", default="")),
        x=34,
        size=10,
        fill="#475569",
        max_chars=145,
        leading=14,
    )
    y += 2
    for item in counterexamples:
        y = _add_wrapped(
            parts,
            y,
            f"counterexample {_dget(item, 'name')}: {_dget(item, 'evidence')} -- {_dget(item, 'lesson')}",
            x=34,
            size=9,
            fill="#7c2d12",
            max_chars=155,
            leading=13,
        )
    y = _add_wrapped(
        parts,
        y,
        "Scope: " + str(_dget(gen, "scope", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y += 18
    height = max(360, y)
    return title, desc, "\n".join(parts), embedded, height


# ---------------------------------------------------------------------------
# Figure 2: cross-family comparison
# ---------------------------------------------------------------------------

def _render_family_comparison(
    sections: Mapping[str, Any],
) -> Tuple[str, str, str, Dict[str, Any], int]:
    gen = sections["generational_organization"]
    con = sections["resource_condensation"]
    ada = sections["adaptive_topology_organization"]
    cross = sections["cross_family"]
    gen_by = _dget(gen, "by_graph", default={})
    con_by = _dget(con, "by_graph", default={})
    ada_enc = _dget(ada, "site_local_node_colour_encoding", default={})
    ada_rec = _dget(ada, "all_reachable_goal_damage_recovery", default={})
    ada_sel = _dget(ada, "selected_witness_damage_recovery", default={})
    ada_all = _dget(ada, "all_optimal_goal_endpoints_recovery", default={})
    sched = _dget(cross, "scheduling_dependence", default={})
    verif = _dget(cross, "recovery_verification_method", default={})

    title = (
        "Cross-family comparison: generational organization, condensation "
        "delayed-projection boundary, and adaptive topology-register network"
    )
    desc = _family_comparison_description(sections)
    embedded = {
        "figure": "family_comparison",
        "stage": STAGE,
        "sections": [
            "generational_organization",
            "resource_condensation",
            "adaptive_topology_organization",
            "cross_family",
        ],
        "generational_by_graph": {
            g: {
                "intact": _dget(d, "intact", "optimal"),
                "prevented": _dget(d, "prevented", "optimal"),
                "removed": _dget(d, "removed"),
                "equal_cost_control": _dget(d, "equal_cost_control"),
                "causal_enablement": _dget(d, "causal_enablement"),
                "witness_all_single_site_recoverable": _dget(
                    d, "witness_all_single_site_recoverable"
                ),
                "witness_max_repair_cost": _dget(d, "witness_max_repair_cost"),
                "all_reachable_goal_damage_recovery": _dget(
                    d, "all_reachable_goal_damage_recovery"
                ),
            }
            for g, d in gen_by.items()
        },
        "condensation_by_graph": {
            g: {
                "intact": _dget(d, "intact", "optimal"),
                "prevented": _dget(d, "prevented", "optimal"),
                "removed": _dget(d, "removed"),
                "equal_cost_control": _dget(d, "equal_cost_control"),
                "causal_enablement": _dget(d, "causal_enablement"),
                "witness_all_single_site_recoverable": _dget(
                    d, "witness_all_single_site_recoverable"
                ),
                "witness_max_repair_cost": _dget(d, "witness_max_repair_cost"),
                "all_reachable_goal_damage_recovery": _dget(
                    d, "all_reachable_goal_damage_recovery"
                ),
            }
            for g, d in con_by.items()
        },
        "adaptive_topology_organization": ada,
        "adaptive_site_local_node_colour_encoding": _dget(
            ada, "site_local_node_colour_encoding", default={}
        ),
        "adaptive_all_reachable_goal_damage_recovery": _dget(
            ada, "all_reachable_goal_damage_recovery", default={}
        ),
        "adaptive_selected_witness_damage_recovery": ada_sel,
        "adaptive_all_optimal_goal_endpoints_recovery": ada_all,
        "scheduling_dependence": sched,
        "recovery_verification_method": verif,
        "refuted_prior_interpretations": _dget(
            cross, "refuted_prior_interpretations", default={}
        ),
        "adaptive_potential_interaction_structure": _dget(
            ada, "potential_interaction_structure"
        ),
        "adaptive_emergent_active_links": _dget(
            ada, "emergent_active_links", default={}
        ),
        "recovery_boundary_comparison": _dget(
            cross, "recovery_boundary_comparison", default={}
        ),
        "condensation_rule_summary": _dget(con, "rule_summary"),
        "condensation_organize_allowed_old_states": _dget(con, "organize_allowed_old_states"),
        "cross_family": cross,
    }

    parts: List[str] = []
    y = 62
    y = _add_wrapped(
        parts,
        y,
        "Distinct mechanisms tested: family A (role-catalyzed generational scaffold/role) "
        "and family C (adaptive topology-register edge formation). Family B (resource "
        "condensation) is explicitly classified as cost_model_boundary_delayed_projection, "
        "not an independent organizational mechanism. Each panel compares the same "
        "path/cycle/star/grid2x3 fabrics for A/B and the n=4 adaptive topology world "
        "for C; all structures/edges start from local initial conditions with no "
        "supplied scaffold/catalyst/role/active edge. Family C declares an all-pairs "
        "complete potential interaction index (edge registers/events for every node "
        "pair i<j, supplied read-index/action structure) while active links/topology "
        "are emergent; separate edge-register sites are NOT intrinsically necessary "
        "(a site-local richer node-colour encoding reproduces all 22,528 state/action "
        "pairs with 0 discrepancies and max 1 node colour changed).",
        size=10,
        fill="#334155",
        max_chars=150,
        leading=14,
    )
    y += 8

    topologies = ("path", "cycle", "star", "grid2x3")

    # Intact cost bars for both families.
    parts.append(_text(24, y, "Intact goal minimum events (lower is easier; missing/unreachable marked)", size=13, weight="bold"))
    y += 20
    max_cost = 1
    for g in topologies:
        for data in (_dget(gen_by, g, default={}), _dget(con_by, g, default={})):
            val = _dget(data, "intact", "optimal", "min_events")
            if isinstance(val, (int, float)):
                max_cost = max(max_cost, int(val))
    for g in topologies:
        gval = _dget(gen_by, g, "intact", "optimal", "min_events")
        cval = _dget(con_by, g, "intact", "optimal", "min_events")
        _bar(
            parts,
            34,
            y,
            f"{g} generational (A)",
            gval if isinstance(gval, (int, float)) else None,
            f"{_fmt(gval)}" if gval is not None else "unreachable",
            max_cost,
            330,
            260,
            color="#2563eb",
            label_size=10,
        )
        y += 21
        _bar(
            parts,
            34,
            y,
            f"{g} condensation (B, delayed projection)",
            cval if isinstance(cval, (int, float)) else None,
            f"{_fmt(cval)}" if cval is not None else "unreachable",
            max_cost,
            330,
            260,
            color="#0f766e",
            label_size=10,
        )
        y += 24
    ada_intact = _dget(ada, "intact", "optimal", "min_events")
    _bar(
        parts,
        34,
        y,
        "n=4 adaptive topology (C, distinct)",
        ada_intact if isinstance(ada_intact, (int, float)) else None,
        f"{_fmt(ada_intact)}" if ada_intact is not None else "unreachable",
        max(max_cost, int(ada_intact) if isinstance(ada_intact, (int, float)) else 1),
        330,
        260,
        color="#7c3aed",
        label_size=10,
    )
    y += 24
    y += 4

    # Removed total cost bars.
    parts.append(_text(24, y, "Removed-history total minimum events (disrupt seed then reach goal)", size=13, weight="bold"))
    y += 20
    max_removed = 1
    for g in topologies:
        for data in (_dget(gen_by, g, default={}), _dget(con_by, g, default={})):
            val = _dget(data, "removed", "total_min")
            if isinstance(val, (int, float)):
                max_removed = max(max_removed, int(val))
    for g in topologies:
        gval = _dget(gen_by, g, "removed", "total_min")
        cval = _dget(con_by, g, "removed", "total_min")
        _bar(
            parts,
            34,
            y,
            f"{g} generational (A)",
            gval if isinstance(gval, (int, float)) else None,
            f"{_fmt(gval)}" if gval is not None else "unreachable",
            max_removed,
            330,
            260,
            color="#dc2626",
            label_size=10,
        )
        y += 21
        _bar(
            parts,
            34,
            y,
            f"{g} condensation (B)",
            cval if isinstance(cval, (int, float)) else None,
            f"{_fmt(cval)}" if cval is not None else "unreachable",
            max_removed,
            330,
            260,
            color="#b45309",
            label_size=10,
        )
        y += 24
    y += 4

    # First-role and prevention facts.
    parts.append(_text(24, y, "Causal enablement, prevention and recovery by fabric", size=13, weight="bold"))
    y += 18
    for label, by in (("Family A generational", gen_by), ("Family B condensation (delayed projection)", con_by)):
        y = _add_wrapped(parts, y, label, x=34, size=11, weight="bold", max_chars=145, leading=14)
        for g in topologies:
            data = _dget(by, g, default={})
            ce = _dget(data, "causal_enablement", default={})
            removed_total = _dget(data, "removed", "total_min")
            first_role = _dget(ce, "first_role_intact", "min_events")
            first_role_removed = _dget(ce, "first_role_removed_total")
            if first_role_removed is None and _dget(ce, "first_role_removed_post", "min_events") is not None:
                first_role_removed = int(_dget(data, "removed", "prefix_cost", default=0)) + int(
                    _dget(ce, "first_role_removed_post", "min_events")
                )
            rec = _dget(data, "all_reachable_goal_damage_recovery", default={})
            parts.append(
                _text(
                    44,
                    y,
                    f"{g}: intact={_fmt(_dget(data, 'intact', 'optimal', 'min_events'))}, "
                    f"prevented reachable={_fmt(_dget(data, 'prevented', 'optimal', 'reachable'))}, "
                    f"removed total={_fmt(removed_total)}, first role intact={_fmt(first_role)}, "
                    f"first role removed total={_fmt(first_role_removed)}, "
                    f"witness recoverable={_fmt(_dget(data, 'witness_all_single_site_recoverable'))}, "
                    f"witness max repair={_fmt(_dget(data, 'witness_max_repair_cost'))}, "
                    f"all-reachable cases={_fmt(_dget(rec, 'total_cases'))} "
                    f"(>1={_fmt(_dget(rec, 'more_than_1_cases'))}, max={_fmt(_dget(rec, 'max_repair_cost'))})",
                    size=9,
                    fill="#1f2937",
                )
            )
            y += 13
        y += 4
    y = _add_wrapped(
        parts,
        y,
        _family_comparison_adaptive_text(sections),
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y = _add_wrapped(
        parts,
        y,
        _family_comparison_verification_text(sections),
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y += 4

    # Equal-cost intervention controls.
    parts.append(_text(24, y, "Equal-cost intervention controls (idle vacant site 5; equal prefix cost)", size=13, weight="bold"))
    y += 18
    for label, by in (("Family A generational", gen_by), ("Family B condensation", con_by)):
        for g in topologies:
            ec = _dget(by, g, "equal_cost_control", default={})
            y = _add_wrapped(
                parts,
                y,
                f"{label} {g}: retained remaining={_fmt(_dget(ec, 'retained_post_goal_min'))} "
                f"total={_fmt(_dget(ec, 'retained_total_min'))} "
                f"success@budget={_fmt(_dget(ec, 'goal_success_at_matched_budget', 'retained'))}; "
                f"removed remaining={_fmt(_dget(ec, 'removed_post_goal_min'))} "
                f"total={_fmt(_dget(ec, 'removed_total_min'))} "
                f"success@budget={_fmt(_dget(ec, 'goal_success_at_matched_budget', 'removed'))}; "
                f"matched budget={_fmt(_dget(ec, 'matched_equal_prefix_budget'))}; "
                f"no-op total={_fmt(_dget(ec, 'noop_total_min'))} "
                f"equals removed={_fmt(_dget(ec, 'noop_equals_removed_total'))}",
                x=44,
                size=9,
                fill="#1f2937",
                max_chars=155,
                leading=13,
            )
        y += 2
    ec_cross = _dget(cross, "equal_cost_control", default={})
    y = _add_wrapped(
        parts,
        y,
        "Equal-cost control lesson: " + str(_dget(ec_cross, "lesson", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y += 4

    # Cross-family invariant booleans and shared principles.
    fam_a = _dget(cross, "family_A_role_catalyzed_generations", default={})
    fam_b = _dget(cross, "family_B_resource_condensation", default={})
    fam_c = _dget(cross, "family_C_adaptive_topology_network", default={})
    proj = _dget(cross, "condensation_cost_model_boundary", default={})
    ec_a = _dget(cross, "equal_cost_control", "family_A_role_catalyzed_generations", default={})
    ec_b = _dget(cross, "equal_cost_control", "family_B_resource_condensation", default={})
    ec_c = _dget(cross, "equal_cost_control", "family_C_adaptive_topology_network", default={})
    parts.append(_text(24, y, "Cross-family key invariants and shared principles", size=13, weight="bold"))
    y += 18
    invariant_lines = [
        f"Family A: path intact={_fmt(_dget(fam_a, 'path_intact_min_events'))}, "
        f"removed total={_fmt(_dget(fam_a, 'path_removed_total_min'))}, "
        f"prevented reachable={_fmt(_dget(fam_a, 'path_prevented_reachable'))}, "
        f"first role intact={_fmt(_dget(fam_a, 'first_role_intact'))}, "
        f"first role removed total={_fmt(_dget(fam_a, 'first_role_removed_total'))}, "
        f"star alternating reachable={_fmt(_dget(fam_a, 'star_alternating_goal_reachable'))}, "
        f"star count-only min={_fmt(_dget(fam_a, 'star_count_only_min'))}, "
        f"scale checks={_fmt(_dget(fam_a, 'scale_checks'))}, "
        f"all optimal={_fmt(_dget(fam_a, 'scale_all_optimal'))}, "
        f"representation invariant={_fmt(_dget(fam_a, 'representation_invariant'))}",
        f"Family B: mechanism_classification={_fmt(_dget(fam_b, 'mechanism_classification'))}, "
        f"independent={_fmt(_dget(fam_b, 'independent_organizational_mechanism'))}, "
        f"path intact={_fmt(_dget(fam_b, 'path_intact_min_events'))}, "
        f"removed total={_fmt(_dget(fam_b, 'path_removed_total_min'))}, "
        f"prevented reachable={_fmt(_dget(fam_b, 'path_prevented_reachable'))}, "
        f"first catalyst intact={_fmt(_dget(fam_b, 'first_catalyst_intact'))}, "
        f"first role intact={_fmt(_dget(fam_b, 'first_role_intact'))}, "
        f"first role removed total={_fmt(_dget(fam_b, 'first_role_removed_total'))}, "
        f"all topologies intact6={_fmt(_dget(fam_b, 'all_topologies_intact_cost6'))}, "
        f"prevented unreachable={_fmt(_dget(fam_b, 'all_topologies_prevented_unreachable'))}, "
        f"removed total9={_fmt(_dget(fam_b, 'all_topologies_removed_total9'))}, "
        f"scale checks={_fmt(_dget(fam_b, 'scale_checks'))}, "
        f"all optimal={_fmt(_dget(fam_b, 'scale_all_optimal'))}",
        f"Family C adaptive topology (distinct): classification={_fmt(_dget(fam_c, 'mechanism_classification'))}, "
        f"independent={_fmt(_dget(fam_c, 'independent_organizational_mechanism'))}, "
        f"isomorphic_to_site_color_baselines={_fmt(_dget(fam_c, 'isomorphic_to_site_color_baselines'))}, "
        f"separate_edge_register_sites_intrinsically_necessary={_fmt(_dget(fam_c, 'separate_edge_register_sites_intrinsically_necessary'))}, "
        f"site_local_richer_node_colour_encoding_equivalent={_fmt(_dget(fam_c, 'site_local_richer_node_colour_encoding_equivalent'))}, "
        f"potential_interaction_structure={_fmt(_dget(fam_c, 'potential_interaction_structure'))}, "
        f"encoding pairs={_fmt(_dget(fam_c, 'site_local_node_colour_encoding', 'state_action_verification', 'total_state_action_pairs'))}, "
        f"discrepancies={_fmt(_dget(fam_c, 'site_local_node_colour_encoding', 'state_action_verification', 'discrepancies'))}, "
        f"max_changed_node_colours={_fmt(_dget(fam_c, 'site_local_node_colour_encoding', 'state_action_verification', 'max_changed_node_colours'))}, "
        f"n4 intact={_fmt(_dget(fam_c, 'n4_intact_min_events'))}, "
        f"path witness cost={_fmt(_dget(fam_c, 'n4_path_witness_cost'))}, "
        f"prevented reachable={_fmt(_dget(fam_c, 'n4_prevented_reachable'))}, "
        f"removed total={_fmt(_dget(fam_c, 'n4_removed_total_min'))}, "
        f"no_activation_before_edge_formation={_fmt(_dget(fam_c, 'no_activation_before_edge_formation'))}, "
        f"each_persistent_edge_enables_activation={_fmt(_dget(fam_c, 'each_new_persistent_edge_enables_activation'))}, "
        f"scale formula={_fmt(_dget(fam_c, 'scale_formula'))}, checks={_fmt(_dget(fam_c, 'scale_checks'))}, "
        f"all optimal={_fmt(_dget(fam_c, 'scale_all_optimal'))}, "
        f"exact n4 BFS min={_fmt(_dget(fam_c, 'exact_n4_bfs_min_events'))}, "
        f"matches={_fmt(_dget(fam_c, 'exact_n4_bfs_matches'))}",
        f"Condensation projection boundary: classification={_fmt(_dget(proj, 'classification'))}, "
        f"independent={_fmt(_dget(proj, 'independent_organizational_mechanism'))}, "
        f"all graphs projected transition relation equals generational no-catalyze="
        f"{_fmt(_dget(proj, 'all_graphs_projected_transition_relation_equals_generational_no_catalyze'))}, "
        f"all non-empty organization profiles extra cost one="
        f"{_fmt(_dget(proj, 'all_graphs_nonempty_profiles_extra_one_event'))}, "
        f"extra cost per organized projection={_fmt(_dget(proj, 'extra_cost_per_organized_projection'))}",
        _family_comparison_recovery_line(sections),
        f"Equal-cost control A: retained remaining={_fmt(_dget(ec_a, 'retained_post_goal_min'))}, "
        f"removed remaining={_fmt(_dget(ec_a, 'removed_post_goal_min'))}, "
        f"retained total={_fmt(_dget(ec_a, 'retained_total_min'))}, "
        f"removed total={_fmt(_dget(ec_a, 'removed_total_min'))}, "
        f"matched budget={_fmt(_dget(ec_a, 'matched_equal_prefix_budget'))}, "
        f"retained success={_fmt(_dget(ec_a, 'retained_goal_success_at_matched_budget'))}, "
        f"removed success={_fmt(_dget(ec_a, 'removed_goal_success_at_matched_budget'))}, "
        f"no-op total={_fmt(_dget(ec_a, 'noop_total_min'))}, "
        f"star matched budget={_fmt(_dget(ec_a, 'star_matched_equal_prefix_budget'))}",
        f"Equal-cost control B: retained remaining={_fmt(_dget(ec_b, 'retained_post_goal_min'))}, "
        f"removed remaining={_fmt(_dget(ec_b, 'removed_post_goal_min'))}, "
        f"retained total={_fmt(_dget(ec_b, 'retained_total_min'))}, "
        f"removed total={_fmt(_dget(ec_b, 'removed_total_min'))}, "
        f"matched budget={_fmt(_dget(ec_b, 'matched_equal_prefix_budget'))}, "
        f"retained success={_fmt(_dget(ec_b, 'retained_goal_success_at_matched_budget'))}, "
        f"removed success={_fmt(_dget(ec_b, 'removed_goal_success_at_matched_budget'))}, "
        f"no-op total={_fmt(_dget(ec_b, 'noop_total_min'))}",
        f"Equal-cost control C: retained remaining={_fmt(_dget(ec_c, 'retained_post_goal_min'))}, "
        f"removed remaining={_fmt(_dget(ec_c, 'removed_post_goal_min'))}, "
        f"retained total={_fmt(_dget(ec_c, 'retained_total_min'))}, "
        f"removed total={_fmt(_dget(ec_c, 'removed_total_min'))}, "
        f"matched budget={_fmt(_dget(ec_c, 'matched_equal_prefix_budget'))}, "
        f"retained success={_fmt(_dget(ec_c, 'retained_goal_success_at_matched_budget'))}, "
        f"removed success={_fmt(_dget(ec_c, 'removed_goal_success_at_matched_budget'))}, "
        f"no-op total={_fmt(_dget(ec_c, 'noop_total_min'))}",
    ]
    for line in invariant_lines:
        y = _add_wrapped(parts, y, line, x=34, size=10, fill="#1f2937", max_chars=145, leading=14)
    y += 2
    for principle in _dget(cross, "shared_principles", default=[]):
        y = _add_wrapped(
            parts,
            y,
            "shared principle: " + str(principle),
            x=34,
            size=9,
            fill="#334155",
            max_chars=155,
            leading=13,
        )
    y += 2
    tensions = _dget(cross, "tensions_resolved_scoped", default={})
    for key, value in tensions.items():
        y = _add_wrapped(
            parts,
            y,
            f"tension {key}: {value}",
            x=34,
            size=9,
            fill="#475569",
            max_chars=155,
            leading=13,
        )
    y = _add_wrapped(
        parts,
        y,
        "Scope: " + str(_dget(cross, "scope", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y += 18
    height = max(360, y)
    return title, desc, "\n".join(parts), embedded, height


# ---------------------------------------------------------------------------
# Figure 3: rule, representation and scale boundaries
# ---------------------------------------------------------------------------

def _render_rule_scale_boundaries(
    sections: Mapping[str, Any],
) -> Tuple[str, str, str, Dict[str, Any], int]:
    gen = sections["generational_organization"]
    con = sections["resource_condensation"]
    ada = sections["adaptive_topology_organization"]
    cross = sections["cross_family"]
    gen_by = _dget(gen, "by_graph", default={})
    con_by = _dget(con, "by_graph", default={})
    gen_variants = _dget(gen, "rule_variants_path6", default={})
    con_variants = _dget(con, "rule_variants_path6", default={})
    ada_variants = _dget(ada, "rule_variants", default={})
    gen_scale = _dget(gen, "scale", default={})
    con_scale = _dget(con, "scale", default={})
    ada_scale = _dget(ada, "scale", default={})
    ada_enc = _dget(ada, "site_local_node_colour_encoding", default={})
    ada_rec = _dget(ada, "all_reachable_goal_damage_recovery", default={})
    ada_sel = _dget(ada, "selected_witness_damage_recovery", default={})
    ada_all = _dget(ada, "all_optimal_goal_endpoints_recovery", default={})
    sched = _dget(gen, "scheduling_dependence", default={})
    verif = _dget(cross, "recovery_verification_method", default={})
    representation = _dget(gen, "representation_variant", default={})
    gen_counterexamples = _dget(gen, "counterexamples", default=[])
    con_counterexamples = _dget(con, "counterexamples", default=[])
    ada_counterexamples = _dget(ada, "counterexamples", default=[])
    star_witness = _dget(gen, "star_role_scaffold_adjacency_witness", default={})
    grid_no_catalyze = _dget(gen, "intact_no_catalyze_grid", default={})
    con_rule_summary = _dget(con, "rule_summary", default="")
    con_organize_allowed = _dget(con, "organize_allowed_old_states", default=[])

    title = (
        "Rule, representation equivalence and scale boundaries across the distinct "
        "mechanisms and condensation projection boundary"
    )
    desc = _rule_scale_description(sections)
    embedded = {
        "figure": "rule_scale_boundaries",
        "stage": STAGE,
        "sections": [
            "generational_organization",
            "resource_condensation",
            "adaptive_topology_organization",
            "cross_family",
        ],
        "generational_rule_variants": gen_variants,
        "condensation_rule_variants": con_variants,
        "adaptive_rule_variants": ada_variants,
        "adaptive_causal_accessibility": _dget(ada, "causal_accessibility", default={}),
        "adaptive_site_local_node_colour_encoding": ada_enc,
        "adaptive_all_reachable_goal_damage_recovery": ada_rec,
        "adaptive_selected_witness_damage_recovery": ada_sel,
        "adaptive_all_optimal_goal_endpoints_recovery": ada_all,
        "scheduling_dependence": sched,
        "recovery_verification_method": verif,
        "adaptive_potential_interaction_structure": _dget(
            ada, "potential_interaction_structure"
        ),
        "adaptive_emergent_active_links": _dget(
            ada, "emergent_active_links", default={}
        ),
        "condensation_rule_summary": con_rule_summary,
        "condensation_organize_allowed_old_states": con_organize_allowed,
        "condensation_cost_model_boundary": _dget(
            cross, "condensation_cost_model_boundary", default={}
        ),
        "star_role_scaffold_adjacency_witness": star_witness,
        "intact_no_catalyze_grid": grid_no_catalyze,
        "representation_variant": representation,
        "generational_scale": {
            "principle": _dget(gen_scale, "principle"),
            "min_events_formula": _dget(gen_scale, "min_events_formula"),
            "capacity_formula": _dget(gen_scale, "capacity_formula"),
            "checks_total": _dget(gen_scale, "checks_total"),
            "all_schedules_optimal": _dget(gen_scale, "all_schedules_optimal"),
            "exact_n6_L4_check": _dget(gen_scale, "exact_n6_L4_check"),
            "exact_n6_L6_check": _dget(gen_scale, "exact_n6_L6_check"),
            "counterexamples": _dget(gen_scale, "counterexamples"),
        },
        "adaptive_scale": {
            "principle": _dget(ada_scale, "principle"),
            "min_events_formula": _dget(ada_scale, "min_events_formula"),
            "checks_total": _dget(ada_scale, "checks_total"),
            "all_schedules_optimal": _dget(ada_scale, "all_schedules_optimal"),
            "rows": _dget(ada_scale, "rows"),
            "exact_n4_bfs_check": _dget(ada_scale, "exact_n4_bfs_check"),
            "exact_n5_bfs_check": _dget(ada_scale, "exact_n5_bfs_check"),
        },
        "condensation_scale": {
            "principle": _dget(con_scale, "principle"),
            "checks_total": _dget(con_scale, "checks_total"),
            "all_schedules_optimal": _dget(con_scale, "all_schedules_optimal"),
            "exact_n6_bfs_checks": _dget(con_scale, "exact_n6_bfs_checks"),
            "exact_n6_all_match": _dget(con_scale, "exact_n6_all_match"),
        },
        "counterexamples": {
            "generational_organization": gen_counterexamples,
            "resource_condensation": con_counterexamples,
            "adaptive_topology_organization": ada_counterexamples,
        },
        "scope": _dget(cross, "scope"),
    }

    parts: List[str] = []
    y = 62
    y = _add_wrapped(
        parts,
        y,
        "Boundary controls vary nucleation thresholds, scaffold/catalyst growth, role rules "
        "and disruption, and for the adaptive topology-register world vary bond/activate "
        "availability and connectivity; scale schedules check the one-site-write "
        "first-writer lower bound (k new structure/edge sites require >= k local events). "
        "Condensation is classified as a cost-model delayed projection, not an independent "
        "organizational mechanism.",
        size=10,
        fill="#334155",
        max_chars=150,
        leading=14,
    )
    y += 8

    # Condensation rule clarification and cost-model boundary.
    y = _add_wrapped(
        parts,
        y,
        "Condensation rule clarification: " + str(con_rule_summary)
        + f" organize_allowed_old_states={_fmt(con_organize_allowed)} "
        "(old states 0=vacant, 1=raw, 2=double are all accepted; raw is permitted). "
        "Cost-model classification: cost_model_boundary_delayed_projection, independent "
        "organizational mechanism=false; projecting DOUBLE->vacant and catalyst/role->"
        "scaffold/role makes projected reachable states equal and projected transition "
        "edges equal to the generational no-catalyze relation on all four graphs, with "
        "extra cost 1 for every non-empty organization count profile.",
        x=34,
        size=10,
        fill="#334155",
        max_chars=150,
        leading=14,
    )
    y += 4

    # Corrected star obstruction and grid no-catalyze boundary.
    parts.append(_text(24, y, "Boundary clarifications: star path obstruction and grid no-catalyze control", size=13, weight="bold"))
    y += 18
    y = _add_wrapped(
        parts,
        y,
        f"star_role_scaffold_adjacency_witness: word={_fmt(_dget(star_witness, 'word'))}, "
        f"valid_word={_fmt(_dget(star_witness, 'valid_word'))}, "
        f"final_state={_fmt(_dget(star_witness, 'final_state'))}, "
        f"role_scaffold_adjacency={_fmt(_dget(star_witness, 'role_scaffold_adjacency'))}, "
        f"alternating_chain_length3={_fmt(_dget(star_witness, 'alternating_chain_length3'))}, "
        f"alternating_chain_length4={_fmt(_dget(star_witness, 'alternating_chain_length4'))}, "
        f"star_max_simple_path_vertices={_fmt(_dget(star_witness, 'star_max_simple_path_vertices'))}. "
        "The star obstruction is absence of a 4-vertex simple path, not inability of a role to neighbor a scaffold.",
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y = _add_wrapped(
        parts,
        y,
        f"intact_no_catalyze_grid: reachable={_fmt(_dget(grid_no_catalyze, 'goal_reachable'))}, "
        f"min_events={_fmt(_dget(grid_no_catalyze, 'min_events'))}, "
        f"witness={_fmt(_dget(grid_no_catalyze, 'witness'))}, "
        f"catalyze_events={_fmt(_dget(grid_no_catalyze, 'catalyze_events_in_witness'))}, "
        f"final_chain={_fmt(_dget(grid_no_catalyze, 'final_alternating_chain'))}. "
        "Final adjacency does not establish causal generation by catalysis.",
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y += 4

    # Rule variant bars.
    parts.append(_text(24, y, "Rule variants on path6 (intact/prevented as declared)", size=13, weight="bold"))
    y += 20
    gen_base = _dget(gen_by, "path", "intact", "optimal", "min_events")
    con_base = _dget(con_by, "path", "intact", "optimal", "min_events")
    variant_rows: List[Tuple[str, Optional[int], str, str]] = [
        (
            "A base intact",
            gen_base,
            f"base={_fmt(gen_base)}",
            "#2563eb",
        ),
    ]
    for name, data in gen_variants.items():
        variant_rows.append(
            (
                f"A {name}",
                _dget(data, "min_events"),
                f"reachable={_fmt(_dget(data, 'goal_reachable'))}, min={_fmt(_dget(data, 'min_events'))}",
                "#60a5fa",
            )
        )
    variant_rows.append(
        (
            "B base intact",
            con_base,
            f"base={_fmt(con_base)}",
            "#0f766e",
        )
    )
    for name, data in con_variants.items():
        variant_rows.append(
            (
                f"B {name}",
                _dget(data, "min_events"),
                f"reachable={_fmt(_dget(data, 'goal_reachable'))}, min={_fmt(_dget(data, 'min_events'))}",
                "#14b8a6",
            )
        )
    max_variant = max(
        [int(v) for _, v, _, _ in variant_rows if isinstance(v, (int, float))] or [1]
    )
    for label, value, value_text, color in variant_rows:
        _bar(
            parts,
            34,
            y,
            label,
            value if isinstance(value, (int, float)) else None,
            value_text,
            max_variant,
            370,
            300,
            color=color,
            label_size=10,
        )
        y += 23
    y += 4

    # Representation and scale panels.
    parts.append(_text(24, y, "Representation relabeling, site-local encoding and scale schedule checks", size=13, weight="bold"))
    y += 18
    y = _add_wrapped(
        parts,
        y,
        f"Representation variant: canonical_min_events={_fmt(_dget(representation, 'canonical_min_events'))}, "
        f"symbolic_min_events={_fmt(_dget(representation, 'symbolic_min_events'))}, "
        f"witnesses_equal={_fmt(_dget(representation, 'witnesses_equal'))}, "
        f"representation_invariant={_fmt(_dget(representation, 'representation_invariant'))}",
        x=34,
        size=10,
        fill="#1f2937",
        max_chars=145,
        leading=14,
    )
    y = _add_wrapped(
        parts,
        y,
        f"Adaptive site-local richer node-colour encoding: sites=4, alphabets=2/4/8/16, "
        f"actions={_fmt(_dget(ada_enc, 'actions', 'count'))}, "
        f"pairs={_fmt(_dget(ada_enc, 'state_action_verification', 'total_state_action_pairs'))}, "
        f"enabled={_fmt(_dget(ada_enc, 'state_action_verification', 'enabled_pairs'))}, "
        f"disabled={_fmt(_dget(ada_enc, 'state_action_verification', 'disabled_pairs'))}, "
        f"discrepancies={_fmt(_dget(ada_enc, 'state_action_verification', 'discrepancies'))}, "
        f"max_changed_node_colours={_fmt(_dget(ada_enc, 'state_action_verification', 'max_changed_node_colours'))}, "
        f"goal_discrepancies={_fmt(_dget(ada_enc, 'state_action_verification', 'goal_predicate_discrepancies'))}; "
        f"separate_edge_register_sites_intrinsically_necessary={_fmt(_dget(ada_enc, 'separate_edge_register_sites_intrinsically_necessary'))}, "
        f"site_local_richer_node_colour_encoding_equivalent={_fmt(_dget(ada_enc, 'site_local_richer_node_colour_encoding_equivalent'))}; "
        f"potential_interaction_structure={_fmt(_dget(ada, 'potential_interaction_structure'))} "
        "(all-pairs complete supplied potential interaction index vs emergent active links).",
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    gen_exact_l4 = _dget(gen_scale, "exact_n6_L4_check", default={})
    gen_exact_l6 = _dget(gen_scale, "exact_n6_L6_check", default={})
    con_exact = _dget(con_scale, "exact_n6_bfs_checks", default=[])
    con_matches = (
        sum(1 for row in con_exact if _dget(row, "matches") is True)
        if isinstance(con_exact, list)
        else 0
    )
    y = _add_wrapped(
        parts,
        y,
        f"Generational scale: checks={_fmt(_dget(gen_scale, 'checks_total'))}, "
        f"all_schedules_optimal={_fmt(_dget(gen_scale, 'all_schedules_optimal'))}, "
        f"min_events=max(L,5), capacity n>=max(L,5), "
        f"exact n6 L4 BFS min={_fmt(_dget(gen_exact_l4, 'min_events'))}, "
        f"expected max(L,5)={_fmt(_dget(gen_exact_l4, 'expected_min_events'))}, "
        f"matches={_fmt(_dget(gen_exact_l4, 'matches'))}; "
        f"exact n6 L6 BFS min={_fmt(_dget(gen_exact_l6, 'min_events'))}, "
        f"expected max(L,5)={_fmt(_dget(gen_exact_l6, 'expected_min_events'))}, "
        f"matches={_fmt(_dget(gen_exact_l6, 'matches'))}",
        x=34,
        size=10,
        fill="#1f2937",
        max_chars=145,
        leading=14,
    )
    y = _add_wrapped(
        parts,
        y,
        "Generational scale principle: " + str(_dget(gen_scale, "principle", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y = _add_wrapped(
        parts,
        y,
        f"Condensation scale: checks={_fmt(_dget(con_scale, 'checks_total'))}, "
        f"all_schedules_optimal={_fmt(_dget(con_scale, 'all_schedules_optimal'))}, "
        f"exact n6 BFS checks={len(con_exact) if isinstance(con_exact, list) else 0}, "
        f"exact n6 matches={con_matches}, "
        f"exact_n6_all_match={_fmt(_dget(con_scale, 'exact_n6_all_match'))}",
        x=34,
        size=10,
        fill="#1f2937",
        max_chars=145,
        leading=14,
    )
    y = _add_wrapped(
        parts,
        y,
        "Condensation scale principle: " + str(_dget(con_scale, "principle", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    ada_exact4 = _dget(ada_scale, "exact_n4_bfs_check", default={})
    ada_exact5 = _dget(ada_scale, "exact_n5_bfs_check", default={})
    y = _add_wrapped(
        parts,
        y,
        f"Adaptive topology scale: checks={_fmt(_dget(ada_scale, 'checks_total'))}, "
        f"n values={_fmt([_dget(row, 'n') for row in _dget(ada_scale, 'rows', default=[])] if isinstance(_dget(ada_scale, 'rows', default=[]), list) else [])}, "
        f"all_schedules_optimal={_fmt(_dget(ada_scale, 'all_schedules_optimal'))}, "
        f"min_events=2*(n-1), exact n=4 BFS min={_fmt(_dget(ada_exact4, 'min_events'))} "
        f"(matches={_fmt(_dget(ada_exact4, 'matches'))}, states={_fmt(_dget(ada_exact4, 'states_explored'))}), "
        f"exact n=5 BFS min={_fmt(_dget(ada_exact5, 'min_events'))} "
        f"(matches={_fmt(_dget(ada_exact5, 'matches'))})",
        x=34,
        size=10,
        fill="#1f2937",
        max_chars=145,
        leading=14,
    )
    y = _add_wrapped(
        parts,
        y,
        "Adaptive topology scale principle: " + str(_dget(ada_scale, "principle", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y = _add_wrapped(
        parts,
        y,
        _rule_scale_adaptive_text(sections),
        x=34,
        size=9,
        fill="#1f2937",
        max_chars=155,
        leading=13,
    )
    y += 4

    # Exact BFS rows for condensation, generational and adaptive topology.
    parts.append(_text(24, y, "Exact BFS scale checks (n=6 path; adaptive n=4,5)", size=13, weight="bold"))
    y += 18
    if isinstance(con_exact, list):
        for row in con_exact:
            parts.append(
                _text(
                    34,
                    y,
                    f"condensation k={_dget(row, 'k')}, r={_dget(row, 'r')}: "
                    f"min_events={_dget(row, 'min_events')}, "
                    f"expected k+r+1={_dget(row, 'expected_k_plus_r_plus_1')}, "
                    f"matches={_dget(row, 'matches')}, witness={_fmt(_dget(row, 'witness'))}",
                    size=9,
                    fill="#1f2937",
                )
            )
            y += 13
    for label, exact in (("L=4", gen_exact_l4), ("L=6", gen_exact_l6)):
        parts.append(
            _text(
                34,
                y,
                f"generational {label}: min_events={_dget(exact, 'min_events')}, "
                f"expected max(L,5)={_dget(exact, 'expected_min_events')}, "
                f"matches={_dget(exact, 'matches')}, witness={_fmt(_dget(exact, 'witness'))}",
                size=9,
                fill="#1f2937",
            )
        )
        y += 13
    for label, exact in (("n=4", ada_exact4), ("n=5", ada_exact5)):
        parts.append(
            _text(
                34,
                y,
                f"adaptive topology {label}: min_events={_dget(exact, 'min_events')}, "
                f"expected 2*(n-1)={_dget(exact, 'expected_min_events')}, "
                f"matches={_dget(exact, 'matches')}, witness={_fmt(_dget(exact, 'witness'))}",
                size=9,
                fill="#1f2937",
            )
        )
        y += 13

    # Counterexamples and scope.
    parts.append(_text(24, y, "Counterexamples delimiting rule/topology assumptions", size=13, weight="bold"))
    y += 18
    for family_label, items in (
        ("A", gen_counterexamples),
        ("B", con_counterexamples),
        ("C", ada_counterexamples),
    ):
        for item in items:
            y = _add_wrapped(
                parts,
                y,
                f"{family_label} {_dget(item, 'name')}: {_dget(item, 'evidence')} -- {_dget(item, 'lesson')}",
                x=34,
                size=9,
                fill="#7c2d12",
                max_chars=155,
                leading=13,
            )
    y += 2
    y = _add_wrapped(
        parts,
        y,
        "Cross-family scope: " + str(_dget(cross, "scope", default="")),
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y = _add_wrapped(
        parts,
        y,
        "No physical curvature, quantum, gravity, agency or evolutionary-selection claim is made; "
        "all worlds are finite deterministic local-event systems.",
        x=34,
        size=9,
        fill="#475569",
        max_chars=155,
        leading=13,
    )
    y += 18
    height = max(360, y)
    return title, desc, "\n".join(parts), embedded, height


# ---------------------------------------------------------------------------
# Metadata / output assembly
# ---------------------------------------------------------------------------

def _summary_key_values(sections: Mapping[str, Any]) -> Dict[str, Any]:
    gen = sections["generational_organization"]
    con = sections["resource_condensation"]
    cross = sections["cross_family"]
    gen_by = _dget(gen, "by_graph", default={})
    con_by = _dget(con, "by_graph", default={})
    gen_path = _dget(gen_by, "path", default={})
    con_path = _dget(con_by, "path", default={})
    gen_star = _dget(gen_by, "star", default={})
    gen_variants = _dget(gen, "rule_variants_path6", default={})
    con_variants = _dget(con, "rule_variants_path6", default={})
    gen_scale = _dget(gen, "scale", default={})
    con_scale = _dget(con, "scale", default={})
    rep = _dget(gen, "representation_variant", default={})
    fam_a = _dget(cross, "family_A_role_catalyzed_generations", default={})
    fam_b = _dget(cross, "family_B_resource_condensation", default={})
    fam_c = _dget(cross, "family_C_adaptive_topology_network", default={})
    star_witness = _dget(gen, "star_role_scaffold_adjacency_witness", default={})
    grid_no_catalyze = _dget(gen, "intact_no_catalyze_grid", default={})
    con_rule_summary = _dget(con, "rule_summary", default="")
    con_organize_allowed = _dget(con, "organize_allowed_old_states", default=[])
    cross_equal_cost = _dget(cross, "equal_cost_control", default={})
    proj_boundary = _dget(cross, "condensation_cost_model_boundary", default={})
    gen_sched = _dget(gen, "scheduling_dependence", default={})
    ada_sel = _dget(
        sections["adaptive_topology_organization"],
        "selected_witness_damage_recovery",
        default={},
    )
    ada_all = _dget(
        sections["adaptive_topology_organization"],
        "all_optimal_goal_endpoints_recovery",
        default={},
    )
    cross_sched = _dget(cross, "scheduling_dependence", default={})
    ada_section = sections["adaptive_topology_organization"]
    ada_recovery_kv = _dget(
        ada_section, "all_reachable_goal_damage_recovery", default={}
    )
    ada_seven_kv = _dget(
        ada_section, "all_reachable_seven_site_goal_profiles", default={}
    )
    ada_node2_kv = _dget(
        ada_section, "node2_repair_action_dependence_evidence", default={}
    )
    gen_scheduling_key_map = (
        ("scheduling_path6_total", "path6_enabled_disruption_free_length5_total"),
        ("scheduling_path6_goal_words", "path6_goal_words_count"),
        ("scheduling_path6_auditor_counts_match", "path6_auditor_counts_match"),
        (
            "scheduling_path6_length6_total",
            "path6_enabled_disruption_free_length6_total",
        ),
        (
            "scheduling_path6_length6_terminal_without_disruption",
            "path6_length6_terminal_without_disruption_count",
        ),
        (
            "scheduling_path6_length6_goal_words",
            "path6_length6_goal_words_count",
        ),
        (
            "scheduling_path6_length6_goal_failing",
            "path6_length6_goal_failing_count",
        ),
        (
            "scheduling_path6_length6_all_scaffold_dead_ends",
            "path6_length6_all_scaffold_dead_end_count",
        ),
        (
            "scheduling_path6_length6_all_terminal_without_disruption",
            "path6_length6_all_terminal_without_disruption",
        ),
    )

    return {
        "generational_organization": {
            "path_intact_min_events": _dget(gen_path, "intact", "optimal", "min_events"),
            "path_intact_reachable": _dget(gen_path, "intact", "optimal", "reachable"),
            "path_intact_witness": _dget(gen_path, "intact", "optimal", "witness"),
            "path_prevented_reachable": _dget(gen_path, "prevented", "optimal", "reachable"),
            "path_removed_total_min": _dget(gen_path, "removed", "total_min"),
            "path_first_role_intact": _dget(gen_path, "causal_enablement", "first_role_intact", "min_events"),
            "path_first_role_removed_total": _dget(
                gen_path, "causal_enablement", "first_role_removed_total"
            ),
            "path_witness_all_single_site_recoverable": _dget(
                gen_path, "witness_all_single_site_recoverable"
            ),
            "path_witness_max_repair_cost": _dget(gen_path, "witness_max_repair_cost"),
            "path_all_reachable_goal_damage_recovery": _dget(
                gen_path, "all_reachable_goal_damage_recovery"
            ),
            "star_intact_reachable": _dget(gen_star, "intact", "optimal", "reachable"),
            "star_count_only_min": _dget(gen_star, "count_only_goal", "optimal", "min_events"),
            "star_role_scaffold_adjacency_witness": star_witness,
            "star_max_simple_path_vertices": _dget(star_witness, "star_max_simple_path_vertices"),
            "star_alternating_chain_length3": _dget(star_witness, "alternating_chain_length3"),
            "star_alternating_chain_length4": _dget(star_witness, "alternating_chain_length4"),
            "intact_no_catalyze_grid": grid_no_catalyze,
            "grid_no_catalyze_min_events": _dget(grid_no_catalyze, "min_events"),
            "path_equal_cost_control": _dget(gen_path, "equal_cost_control", default={}),
            "no_catalyze_min": _dget(gen_variants, "intact_no_catalyze", "min_events"),
            "no_grow_min": _dget(gen_variants, "intact_no_grow", "min_events"),
            "role_scaffold_only_min": _dget(gen_variants, "intact_role_scaffold_only", "min_events"),
            "no_catalyze_count_only_min": _dget(
                gen_variants, "intact_no_catalyze_count_only", "min_events"
            ),
            "representation_invariant": _dget(rep, "representation_invariant"),
            "scale_checks": _dget(gen_scale, "checks_total"),
            "scale_all_schedules_optimal": _dget(gen_scale, "all_schedules_optimal"),
            "scale_min_events_formula": _dget(gen_scale, "min_events_formula"),
            "scale_capacity_formula": _dget(gen_scale, "capacity_formula"),
            "exact_n6_L4_min_events": _dget(gen_scale, "exact_n6_L4_check", "min_events"),
            "exact_n6_L4_matches": _dget(gen_scale, "exact_n6_L4_check", "matches"),
            "exact_n6_L6_min_events": _dget(gen_scale, "exact_n6_L6_check", "min_events"),
            "exact_n6_L6_matches": _dget(gen_scale, "exact_n6_L6_check", "matches"),
            **{
                output_key: _dget(gen_sched, source_key)
                for output_key, source_key in gen_scheduling_key_map
            },
            "scheduling_per_topology_counts": {
                g: {
                    "goal_word_count": _dget(
                        gen_sched, "per_topology", g, "goal_word_count"
                    ),
                    "total_enabled_disruption_free_words": _dget(
                        gen_sched,
                        "per_topology",
                        g,
                        "total_enabled_disruption_free_words",
                    ),
                }
                for g in ("path", "cycle", "star", "grid2x3")
            },
            "scheduling_dead_end_witness": _dget(
                gen_sched, "all_scaffold_dead_end_witness", default={}
            ),
            "existential_local_formation": _dget(
                gen_sched,
                "existence_vs_schedule_independence",
                "existential_local_formation",
            ),
            "schedule_independent_organization": _dget(
                gen_sched,
                "existence_vs_schedule_independence",
                "schedule_independent_organization",
            ),
            "carried_scheduling_question": _dget(
                gen_sched, "carried_question_disposition", default={}
            ),
            "goal": _dget(gen, "goal"),
        },
        "resource_condensation": {
            "path_intact_min_events": _dget(con_path, "intact", "optimal", "min_events"),
            "path_intact_reachable": _dget(con_path, "intact", "optimal", "reachable"),
            "path_intact_witness": _dget(con_path, "intact", "optimal", "witness"),
            "path_prevented_reachable": _dget(con_path, "prevented", "optimal", "reachable"),
            "path_removed_total_min": _dget(con_path, "removed", "total_min"),
            "path_first_catalyst_intact": _dget(
                con_path, "causal_enablement", "first_catalyst_intact", "min_events"
            ),
            "path_first_role_intact": _dget(con_path, "causal_enablement", "first_role_intact", "min_events"),
            "path_first_role_removed_total": _dget(
                con_path, "causal_enablement", "first_role_removed_total"
            ),
            "path_witness_all_single_site_recoverable": _dget(
                con_path, "witness_all_single_site_recoverable"
            ),
            "path_witness_max_repair_cost": _dget(con_path, "witness_max_repair_cost"),
            "path_all_reachable_goal_damage_recovery": _dget(
                con_path, "all_reachable_goal_damage_recovery"
            ),
            "mechanism_classification": _dget(
                con, "mechanism_classification", default="cost_model_boundary_delayed_projection"
            ),
            "rule_summary": con_rule_summary,
            "organize_allowed_old_states": con_organize_allowed,
            "path_equal_cost_control": _dget(con_path, "equal_cost_control", default={}),
            "all_topologies_intact_cost6": _dget(fam_b, "all_topologies_intact_cost6"),
            "all_topologies_prevented_unreachable": _dget(
                fam_b, "all_topologies_prevented_unreachable"
            ),
            "all_topologies_removed_total9": _dget(fam_b, "all_topologies_removed_total9"),
            "threshold1_prevented_min": _dget(
                con_variants, "path_threshold1_prevented", "min_events"
            ),
            "threshold3_intact_reachable": _dget(
                con_variants, "path_threshold3_intact", "goal_reachable"
            ),
            "no_grow_intact_reachable": _dget(
                con_variants, "path_no_grow_intact", "goal_reachable"
            ),
            "no_organize_intact_reachable": _dget(
                con_variants, "path_no_organize_intact", "goal_reachable"
            ),
            "scale_checks": _dget(con_scale, "checks_total"),
            "scale_all_schedules_optimal": _dget(con_scale, "all_schedules_optimal"),
            "exact_n6_all_match": _dget(con_scale, "exact_n6_all_match"),
            "goal": "catalyst>=3 and role>=2",
        },
        "adaptive_topology_organization": {
            "n": _dget(sections["adaptive_topology_organization"], "n"),
            "intact_min_events": _dget(
                sections["adaptive_topology_organization"], "intact", "optimal", "min_events"
            ),
            "path_witness": _dget(
                sections["adaptive_topology_organization"], "intact", "path_witness"
            ),
            "path_witness_cost": _dget(
                sections["adaptive_topology_organization"], "intact", "path_witness_cost"
            ),
            "prevented_reachable": _dget(
                sections["adaptive_topology_organization"], "prevented", "optimal", "reachable"
            ),
            "removed_total_min": _dget(
                sections["adaptive_topology_organization"], "removed", "total_min"
            ),
            "removed_post_equals_initial": _dget(
                sections["adaptive_topology_organization"], "removed", "post_equals_initial"
            ),
            "equal_cost_control": _dget(
                sections["adaptive_topology_organization"], "equal_cost_control", default={}
            ),
            "no_activation_before_edge_formation": _dget(
                sections["adaptive_topology_organization"], "causal_accessibility", "no_activation_before_edge_formation"
            ),
            "each_new_persistent_edge_enables_activation": _dget(
                sections["adaptive_topology_organization"], "causal_accessibility", "each_new_persistent_edge_enables_activation"
            ),
            "bond_disabled_goal_reachable": _dget(
                sections["adaptive_topology_organization"], "rule_variants", "bond_disabled", "goal_reachable"
            ),
            "activate_disabled_goal_reachable": _dget(
                sections["adaptive_topology_organization"], "rule_variants", "activate_disabled", "goal_reachable"
            ),
            "scale_checks": _dget(
                sections["adaptive_topology_organization"], "scale", "checks_total"
            ),
            "scale_all_schedules_optimal": _dget(
                sections["adaptive_topology_organization"], "scale", "all_schedules_optimal"
            ),
            "scale_min_events_formula": _dget(
                sections["adaptive_topology_organization"], "scale", "min_events_formula"
            ),
            "exact_n4_bfs_min_events": _dget(
                sections["adaptive_topology_organization"], "scale", "exact_n4_bfs_check", "min_events"
            ),
            "exact_n4_bfs_matches": _dget(
                sections["adaptive_topology_organization"], "scale", "exact_n4_bfs_check", "matches"
            ),
            "potential_interaction_structure": _dget(
                sections["adaptive_topology_organization"], "potential_interaction_structure"
            ),
            "potential_interaction_structure_lesson": _dget(
                sections["adaptive_topology_organization"], "potential_interaction_structure_lesson"
            ),
            "emergent_active_links": _dget(
                sections["adaptive_topology_organization"], "emergent_active_links", default={}
            ),
            "site_local_node_colour_encoding": _dget(
                sections["adaptive_topology_organization"], "site_local_node_colour_encoding", default={}
            ),
            "all_reachable_goal_damage_recovery": ada_recovery_kv,
            "all_reachable_seven_site_goal_profiles": ada_seven_kv,
            "selected_witness_damage_recovery": ada_sel,
            "all_optimal_goal_endpoints_recovery": ada_all,
            "node2_repair_action_dependence_evidence": ada_node2_kv,
            "refuted_prior_interpretations": _dget(
                ada_section,
                "refuted_prior_interpretations",
                default={},
            ),
            "goal": _dget(sections["adaptive_topology_organization"], "goal"),
        },
        "cross_family": {
            "family_A_mechanism_classification": _dget(fam_a, "mechanism_classification"),
            "family_B_mechanism_classification": _dget(fam_b, "mechanism_classification"),
            "family_B_independent_organizational_mechanism": _dget(
                fam_b, "independent_organizational_mechanism"
            ),
            "family_C_mechanism_classification": _dget(fam_c, "mechanism_classification"),
            "family_C_independent_organizational_mechanism": _dget(
                fam_c, "independent_organizational_mechanism"
            ),
            "family_C_isomorphic_to_site_color_baselines": _dget(
                fam_c, "isomorphic_to_site_color_baselines"
            ),
            "family_C_isomorphic_to_site_color_baselines_note": _dget(
                fam_c, "isomorphic_to_site_color_baselines_note"
            ),
            "family_C_separate_edge_register_sites_intrinsically_necessary": _dget(
                fam_c, "separate_edge_register_sites_intrinsically_necessary"
            ),
            "family_C_site_local_richer_node_colour_encoding_equivalent": _dget(
                fam_c, "site_local_richer_node_colour_encoding_equivalent"
            ),
            "family_C_potential_interaction_structure": _dget(
                fam_c, "potential_interaction_structure"
            ),
            "family_C_emergent_active_links": _dget(fam_c, "emergent_active_links", default={}),
            "family_C_all_reachable_goal_damage_recovery": _dget(
                fam_c, "all_reachable_goal_damage_recovery", default={}
            ),
            "recovery_boundary_comparison": _dget(
                cross, "recovery_boundary_comparison", default={}
            ),
            "family_C_n4_intact_min_events": _dget(fam_c, "n4_intact_min_events"),
            "family_C_n4_removed_total_min": _dget(fam_c, "n4_removed_total_min"),
            "family_C_n4_prevented_reachable": _dget(fam_c, "n4_prevented_reachable"),
            "family_C_no_activation_before_edge_formation": _dget(
                fam_c, "no_activation_before_edge_formation"
            ),
            "family_C_each_new_persistent_edge_enables_activation": _dget(
                fam_c, "each_new_persistent_edge_enables_activation"
            ),
            "family_C_scale_checks": _dget(fam_c, "scale_checks"),
            "family_C_scale_all_optimal": _dget(fam_c, "scale_all_optimal"),
            "family_C_scale_formula": _dget(fam_c, "scale_formula"),
            "condensation_projection_classification": _dget(proj_boundary, "classification"),
            "condensation_projection_all_graphs_match_no_catalyze": _dget(
                proj_boundary,
                "all_graphs_projected_transition_relation_equals_generational_no_catalyze",
            ),
            "condensation_projection_all_nonempty_extra_one": _dget(
                proj_boundary, "all_graphs_nonempty_profiles_extra_one_event"
            ),
            "condensation_projection_extra_cost": _dget(
                proj_boundary, "extra_cost_per_organized_projection"
            ),
            "family_A_path_all_reachable_recovery": _dget(
                fam_a, "all_reachable_goal_damage_recovery_by_graph", "path"
            ),
            "family_B_path_all_reachable_recovery": _dget(
                fam_b, "all_reachable_goal_damage_recovery_by_graph", "path"
            ),
            "family_A_path_intact_min_events": _dget(fam_a, "path_intact_min_events"),
            "family_A_path_removed_total_min": _dget(fam_a, "path_removed_total_min"),
            "family_A_path_prevented_reachable": _dget(fam_a, "path_prevented_reachable"),
            "family_A_first_role_intact": _dget(fam_a, "first_role_intact"),
            "family_A_first_role_removed_total": _dget(fam_a, "first_role_removed_total"),
            "family_A_star_alternating_goal_reachable": _dget(
                fam_a, "star_alternating_goal_reachable"
            ),
            "family_A_star_count_only_min": _dget(fam_a, "star_count_only_min"),
            "family_A_scale_checks": _dget(fam_a, "scale_checks"),
            "family_A_scale_all_optimal": _dget(fam_a, "scale_all_optimal"),
            "family_A_representation_invariant": _dget(fam_a, "representation_invariant"),
            "family_B_path_intact_min_events": _dget(fam_b, "path_intact_min_events"),
            "family_B_path_removed_total_min": _dget(fam_b, "path_removed_total_min"),
            "family_B_path_prevented_reachable": _dget(fam_b, "path_prevented_reachable"),
            "family_B_first_catalyst_intact": _dget(fam_b, "first_catalyst_intact"),
            "family_B_first_role_intact": _dget(fam_b, "first_role_intact"),
            "family_B_first_role_removed_total": _dget(fam_b, "first_role_removed_total"),
            "family_B_all_topologies_intact_cost6": _dget(fam_b, "all_topologies_intact_cost6"),
            "family_B_all_topologies_prevented_unreachable": _dget(
                fam_b, "all_topologies_prevented_unreachable"
            ),
            "family_B_all_topologies_removed_total9": _dget(fam_b, "all_topologies_removed_total9"),
            "family_B_scale_checks": _dget(fam_b, "scale_checks"),
            "family_B_scale_all_optimal": _dget(fam_b, "scale_all_optimal"),
            "scheduling_dependence": cross_sched,
            "carried_question_dispositions": _dget(
                cross, "carried_question_dispositions", default={}
            ),
            "recovery_verification_method": _dget(
                cross, "recovery_verification_method", default={}
            ),
            "refuted_prior_interpretations": _dget(
                cross, "refuted_prior_interpretations", default={}
            ),
            "equal_cost_control": cross_equal_cost,
            "shared_principles": _dget(cross, "shared_principles", default=[]),
            "tensions_resolved_scoped": _dget(cross, "tensions_resolved_scoped", default={}),
            "scope": _dget(cross, "scope"),
        },
    }


def _build_outputs(
    raw_obj: Mapping[str, Any],
    raw_sha256: str,
    raw_label: str,
    source_kind: str,
) -> Tuple[Dict[str, str], Dict[str, Any], str]:
    sections = _extract_sections(raw_obj)
    renderers = {
        "generational_growth.svg": _render_generational,
        "family_comparison.svg": _render_family_comparison,
        "rule_scale_boundaries.svg": _render_rule_scale_boundaries,
    }

    rendered: Dict[str, Tuple[str, str, str, Dict[str, Any], int]] = {}
    for name in FIGURE_ORDER:
        rendered[name] = renderers[name](sections)

    svg_texts: Dict[str, str] = {}
    figures_meta: Dict[str, Dict[str, Any]] = {}
    for name in FIGURE_ORDER:
        title, desc, body, embedded, height = rendered[name]
        svg_text = _svg_document(title, desc, embedded, body, height)
        svg_texts[name] = svg_text
        svg_bytes = svg_text.encode("utf-8")
        embedded_canonical = _canonical_json(embedded)
        try:
            rel_path = (
                DEFAULT_OUT / name
            ).resolve().relative_to(ROOT.resolve()).as_posix()
        except ValueError:
            rel_path = str((DEFAULT_OUT / name).resolve())
        figures_meta[name] = {
            "path": rel_path,
            "title": title,
            "desc": desc,
            "aria_label": title,
            "role": "img",
            "viewBox": [SVG_WIDTH, int(height)],
            "bytes": len(svg_bytes),
            "sha256": _sha256_bytes(svg_bytes),
            "embedded_metadata": embedded,
            "embedded_metadata_sha256": _sha256_bytes(
                embedded_canonical.encode("utf-8")
            ),
        }

    semantic_values = {key: sections[key] for key in SECTION_KEYS}
    semantic_sha = _sha256_text(_canonical_json(semantic_values))
    key_values = _summary_key_values(sections)
    checksums: Dict[str, str] = {
        "raw.json": raw_sha256,
        "semantics": semantic_sha,
    }
    for name in FIGURE_ORDER:
        checksums[name] = figures_meta[name]["sha256"]
        checksums[f"embedded_metadata/{name}"] = figures_meta[name][
            "embedded_metadata_sha256"
        ]

    metadata_doc: Dict[str, Any] = {
        "schema": METADATA_SCHEMA,
        "stage": STAGE,
        "visualizer": "experiments/autonomous_organization/dialectic/stage1/visualize.py",
        "source": {
            "path": raw_label,
            "sha256": raw_sha256,
            "schema": raw_obj.get("schema"),
            "kind": source_kind,
        },
        "figure_order": list(FIGURE_ORDER),
        "svg_count": len(FIGURE_ORDER),
        "figures": figures_meta,
        "semantic_values": semantic_values,
        "semantic_values_sha256": semantic_sha,
        "key_values": key_values,
        "checksums": checksums,
        "raw_sha256": raw_sha256,
        "svg_accessibility_required": [
            "XML <title>",
            "XML <desc>",
            'role="img"',
            "aria-label",
        ],
    }
    metadata_text = (
        json.dumps(metadata_doc, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    )
    return svg_texts, metadata_doc, metadata_text


def compute_outputs(
    raw: Optional[Union[Mapping[str, Any], str, Path]] = None,
) -> Dict[str, Any]:
    """Compute SVG texts and metadata without writing files."""
    raw_obj, raw_sha, raw_label, source_kind = _load_inputs(raw)
    svg_texts, metadata_doc, metadata_text = _build_outputs(
        raw_obj, raw_sha, raw_label, source_kind
    )
    return {
        "metadata": metadata_doc,
        "metadata_text": metadata_text,
        "svg_texts": svg_texts,
    }


# ---------------------------------------------------------------------------
# Writing and validation
# ---------------------------------------------------------------------------

def _resolve_out_dir(out_dir: Optional[Union[str, Path]]) -> Path:
    if out_dir is None:
        return DEFAULT_OUT
    return Path(out_dir)


def generate(
    raw: Optional[Union[Mapping[str, Any], str, Path]] = None,
    out_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    raw_obj, raw_sha, raw_label, source_kind = _load_inputs(raw)
    svg_texts, metadata_doc, metadata_text = _build_outputs(
        raw_obj, raw_sha, raw_label, source_kind
    )
    out = _resolve_out_dir(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name in FIGURE_ORDER:
        (out / name).write_bytes(svg_texts[name].encode("utf-8"))
    (out / METADATA_FILENAME).write_bytes(metadata_text.encode("utf-8"))
    return metadata_doc


def _validate_svg(
    name: str, text: str, expected_embedded: Mapping[str, Any]
) -> List[str]:
    errors: List[str] = []
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError as exc:
        return [f"svg_xml_error:{name}:{exc}"]
    tag = root.tag.rsplit("}", 1)[-1]
    if tag != "svg":
        errors.append(f"svg_root:{name}:{tag}")
    if root.attrib.get("role") != "img":
        errors.append(f"svg_role_img:{name}")
    aria = root.attrib.get("aria-label", "")
    if not aria.strip():
        errors.append(f"svg_aria_label:{name}")
    titles = [el for el in root if el.tag.rsplit("}", 1)[-1] == "title"]
    descs = [el for el in root if el.tag.rsplit("}", 1)[-1] == "desc"]
    metas = [el for el in root if el.tag.rsplit("}", 1)[-1] == "metadata"]
    if not titles or not "".join(titles[0].itertext()).strip():
        errors.append(f"svg_title:{name}")
    if not descs or not "".join(descs[0].itertext()).strip():
        errors.append(f"svg_desc:{name}")
    if metas:
        try:
            parsed = json.loads("".join(metas[0].itertext()))
        except json.JSONDecodeError as exc:
            errors.append(f"svg_metadata_json:{name}:{exc}")
        else:
            if parsed != expected_embedded:
                errors.append(f"svg_embedded_metadata_mismatch:{name}")
    if not any(el.tag.rsplit("}", 1)[-1] in ("rect", "text") for el in root.iter()):
        errors.append(f"svg_empty:{name}")
    return errors


def check(
    raw: Optional[Union[Mapping[str, Any], str, Path]] = None,
    out_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    out = _resolve_out_dir(out_dir)
    errors: List[str] = []
    try:
        raw_obj, raw_sha, raw_label, source_kind = _load_inputs(raw)
        expected_svgs, expected_meta, expected_meta_text = _build_outputs(
            raw_obj, raw_sha, raw_label, source_kind
        )
        sections = _extract_sections(raw_obj)
    except Exception as exc:  # report input/recomputation failures without traceback
        return {
            "ok": False,
            "errors": [f"input_error:{type(exc).__name__}:{exc}"],
            "checked_svg_count": len(FIGURE_ORDER),
            "out_dir": str(out),
            "raw_path": None,
            "raw_sha256": None,
            "semantics_sha256": None,
            "svg_sha256": {},
            "metadata_sha256": None,
        }

    present_svgs = sorted(p.name for p in out.glob("*.svg")) if out.is_dir() else []
    if present_svgs != sorted(FIGURE_ORDER):
        errors.append(
            f"svg_set_mismatch:expected={list(FIGURE_ORDER)}:actual={present_svgs}"
        )

    for name in FIGURE_ORDER:
        path = out / name
        expected_text = expected_svgs[name]
        if not path.exists():
            errors.append(f"missing_file:{name}")
            continue
        actual_bytes = path.read_bytes()
        actual_text = actual_bytes.decode("utf-8", errors="replace")
        expected_bytes = expected_text.encode("utf-8")
        if actual_bytes != expected_bytes:
            errors.append(f"content_mismatch:{name}")
        errors.extend(
            _validate_svg(
                name,
                actual_text,
                expected_meta["figures"][name]["embedded_metadata"],
            )
        )
        if _sha256_bytes(actual_bytes) != expected_meta["figures"][name]["sha256"]:
            errors.append(f"svg_sha_mismatch:{name}")

    meta_path = out / METADATA_FILENAME
    if not meta_path.exists():
        errors.append(f"missing_file:{METADATA_FILENAME}")
    else:
        actual_meta_bytes = meta_path.read_bytes()
        if actual_meta_bytes != expected_meta_text.encode("utf-8"):
            errors.append(f"content_mismatch:{METADATA_FILENAME}")
        try:
            actual_meta = json.loads(actual_meta_bytes.decode("utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"metadata_json_error:{exc}")
            actual_meta = None
        if isinstance(actual_meta, dict):
            if actual_meta != expected_meta:
                errors.append("metadata_semantics_mismatch")
            if actual_meta.get("schema") != METADATA_SCHEMA:
                errors.append(f"metadata_schema_mismatch:{actual_meta.get('schema')}")
            if actual_meta.get("svg_count") != len(FIGURE_ORDER):
                errors.append("metadata_svg_count_mismatch")
            if actual_meta.get("figure_order") != list(FIGURE_ORDER):
                errors.append("metadata_figure_order_mismatch")
            figures = actual_meta.get("figures", {})
            if not isinstance(figures, dict) or set(figures) != set(FIGURE_ORDER):
                errors.append("metadata_figures_map_mismatch")
            semantic = actual_meta.get("semantic_values")
            if not isinstance(semantic, dict):
                errors.append("metadata_semantic_values_not_object")
            else:
                if set(semantic) != set(SECTION_KEYS):
                    errors.append("metadata_semantic_values_section_keys_mismatch")
                for key in SECTION_KEYS:
                    if semantic.get(key) != sections.get(key):
                        errors.append(f"metadata_semantic_values_vs_raw_mismatch:{key}")
            if actual_meta.get("raw_sha256") != raw_sha:
                errors.append("metadata_raw_sha256_mismatch")
            source = actual_meta.get("source", {})
            if not isinstance(source, dict) or source.get("sha256") != raw_sha:
                errors.append("metadata_source_raw_checksum_mismatch")
            checksums = actual_meta.get("checksums", {})
            if not isinstance(checksums, dict):
                errors.append("metadata_checksums_not_object")
                checksums = {}
            if checksums.get("raw.json") != raw_sha:
                errors.append("checksums_raw_mismatch")
            if checksums.get("semantics") != actual_meta.get("semantic_values_sha256"):
                errors.append("checksums_semantics_mismatch")
            if actual_meta.get("semantic_values_sha256") != _sha256_text(
                _canonical_json(expected_meta["semantic_values"])
            ):
                errors.append("metadata_semantic_sha_mismatch")
            for name in FIGURE_ORDER:
                p = out / name
                if p.exists():
                    actual_sha = _sha256_bytes(p.read_bytes())
                    if checksums.get(name) != actual_sha:
                        errors.append(f"checksums_svg_mismatch:{name}")
                    fig = figures.get(name, {}) if isinstance(figures, dict) else {}
                    if fig.get("sha256") != actual_sha:
                        errors.append(f"figures_sha_mismatch:{name}")
                    if fig.get("role") != "img":
                        errors.append(f"figures_role_mismatch:{name}")

    return {
        "ok": not errors,
        "errors": errors,
        "checked_svg_count": len(FIGURE_ORDER),
        "out_dir": str(out),
        "raw_path": raw_label,
        "raw_source": source_kind,
        "raw_sha256": raw_sha,
        "semantics_sha256": expected_meta["semantic_values_sha256"],
        "svg_sha256": {
            name: expected_meta["figures"][name]["sha256"] for name in FIGURE_ORDER
        },
        "metadata_sha256": _sha256_text(expected_meta_text),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--raw",
        default=None,
        help="Path to raw.json (default: data/raw.json; falls back to module outputs if absent)",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="Output directory (default: notes/autonomous_organization/dialectic/stage1/visualizations)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify existing SVGs and metadata against fresh deterministic recomputation",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print full metadata JSON after generation (check output is always JSON)",
    )
    args = parser.parse_args(argv)

    if args.check:
        report = check(args.raw, args.out_dir)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["ok"] else 1

    metadata = generate(args.raw, args.out_dir)
    if args.json:
        print(json.dumps(metadata, indent=2, sort_keys=True))
    else:
        out = _resolve_out_dir(args.out_dir)
        print(
            json.dumps(
                {
                    "ok": True,
                    "out_dir": str(out),
                    "svg_count": metadata["svg_count"],
                    "raw_source": metadata["source"]["kind"],
                    "raw_sha256": metadata["source"]["sha256"],
                    "semantics_sha256": metadata["semantic_values_sha256"],
                    "figures": {
                        name: {
                            "bytes": metadata["figures"][name]["bytes"],
                            "sha256": metadata["figures"][name]["sha256"],
                        }
                        for name in FIGURE_ORDER
                    },
                },
                indent=2,
                sort_keys=True,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
