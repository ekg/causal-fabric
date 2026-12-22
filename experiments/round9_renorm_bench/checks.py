"""Exact finite benchmark panels, invariants, and explicit failure cases.

All computations are deterministic exact finite arithmetic.  The panels below
are declared bounded scans: they are supporting evidence, never a claim about
asymptotic behavior.
"""
from __future__ import annotations

from itertools import product
from typing import Any, Dict, Iterable, List, Tuple

from . import core

ALL_RULES: Tuple[int, ...] = tuple(range(256))
SELECTED_RULES: Tuple[int, ...] = (
    0,
    30,
    60,
    90,
    102,
    110,
    128,
    150,
    170,
    184,
    204,
    240,
    255,
)
ABLATION_RULES: Tuple[int, ...] = (
    0,
    60,
    90,
    102,
    110,
    128,
    150,
    170,
    184,
)

PANELS: Tuple[Dict[str, Any], ...] = (
    {
        "name": "base",
        "description": "all 256 rules, widths 1..3, horizons 0..3, full4 boundary, current_edges",
        "rules": ALL_RULES,
        "widths": (1, 2, 3),
        "horizons": (0, 1, 2, 3),
        "alphabets": ("full4",),
        "observations": ("current_edges",),
    },
    {
        "name": "selected_w4_w5",
        "description": "13 selected rules, widths 4..5, horizons 0..3, full4 boundary, current_edges",
        "rules": SELECTED_RULES,
        "widths": (4, 5),
        "horizons": (0, 1, 2, 3),
        "alphabets": ("full4",),
        "observations": ("current_edges",),
    },
    {
        "name": "wide_horizon_w4_w5",
        "description": "13 selected rules, widths 4..5, horizons 4..8, refinement-only (above direct signature cap at T>=4)",
        "rules": SELECTED_RULES,
        "widths": (4, 5),
        "horizons": (4, 5, 6, 7, 8),
        "alphabets": ("full4",),
        "observations": ("current_edges",),
    },
    {
        "name": "ablation_conventions",
        "description": "9 selected rules, widths 2..3, horizons 0..2, 3 boundary alphabets, all 8 observation conventions",
        "rules": ABLATION_RULES,
        "widths": (2, 3),
        "horizons": (0, 1, 2),
        "alphabets": ("full4", "symmetric2", "zero1"),
        "observations": core.OBS_CONVENTIONS,
    },
)

REPLAY_WORD_LENGTH = 3
AFFINE_SCAN_WIDTHS: Tuple[int, ...] = tuple(range(1, 9))
AFFINE_SCAN_HORIZONS: Tuple[int, ...] = tuple(range(0, 7))
AFFINE_ALPHABET_WIDTHS: Tuple[int, ...] = (1, 2, 3, 4)
AFFINE_ALPHABET_HORIZONS: Tuple[int, ...] = (0, 1, 2, 3)
OBS_FORMULA_SCAN_WIDTHS: Tuple[int, ...] = (1, 2, 3, 4)
OBS_FORMULA_SCAN_HORIZONS: Tuple[int, ...] = (0, 1, 2, 3)


def model_declaration() -> Dict[str, Any]:
    return {
        "lane": "round9_renorm_bench",
        "field": "Boolean/GF(2) bits; exact integer counts; no floating point, sampling or wall-clock timing",
        "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
        "state": "x in {0,1}^w; bit i is cell i; all 2^w initial rows (declared initial-state set)",
        "transition": "x'_i = f_R(l_i, x_i, h_i); l_i=u_L if i==0 else x_{i-1}; h_i=u_R if i==w-1 else x_{i+1}",
        "boundary_input": "u=(u_L,u_R) in declared alphabet U; all input words U^T; 2 physical boundary ports",
        "default_output": "current_edges y_t=(x_{t,0}, x_{t,w-1}) as two 1-bit ports; w=1 both ports read the same bit",
        "horizon": "T>=0; declared input words are all U^T; state-output conventions observe o(x_0)..o(x_T); post_edges observes o(x_1)..o(x_T)",
        "quotient_semantics": "horizon-T behavioral partition by input-word traces / refinement; stabilized fixed point is the minimal causal realization",
        "initial_state_set": "all rows",
        "encoding": "state index i in {0,1}^w as integer sum_i x_i 2^i; quotient classes numbered by first state",
        "cost_vector_components_kept_separate": [
            "q_horizon / q_stabilized",
            "state_bits_horizon / state_bits_stabilized = ceil(log2 q)",
            "input alphabet bits, output alphabet size and symbol bits",
            "transition/output table entries",
            "program_bits_table_* (table bits) and program_bits_rule (8-bit local rule table)",
            "interface_bits_per_step (physical input+output port bits)",
            "encoder_table_bits_* (declared microscopic-state to quotient-class encoder)",
            "clock_bits (0: autonomous free-running transducer, no explicit clock state)",
        ],
        "evidence_scope": "bounded exact finite panels only; no asymptotic or generic complexity claim",
    }


def partition_blocks(classes: Iterable[int]) -> Tuple[Tuple[int, ...], ...]:
    groups: Dict[int, List[int]] = {}
    for state, cid in enumerate(classes):
        groups.setdefault(cid, []).append(state)
    return tuple(sorted(tuple(sorted(g)) for g in groups.values()))


def _collect_configs() -> Tuple[List[Tuple[Any, ...]], Dict[Tuple[Any, ...], int]]:
    configs = set()
    max_horizon: Dict[Tuple[Any, ...], int] = {}
    for panel in PANELS:
        cap = max(panel["horizons"])
        for rule in panel["rules"]:
            for w in panel["widths"]:
                for alphabet_name in panel["alphabets"]:
                    for obs in panel["observations"]:
                        cfg = (rule, w, alphabet_name, obs)
                        configs.add(cfg)
                        if cfg not in max_horizon or cap > max_horizon[cfg]:
                            max_horizon[cfg] = cap
    return sorted(configs), max_horizon


def _signature_check(
    cfg: Tuple[Any, ...], T: int, refinement_classes: Tuple[int, ...]
) -> Dict[str, Any]:
    rule, w, alphabet_name, obs = cfg
    alphabet = core.BOUNDARY_ALPHABETS[alphabet_name]
    n_words = len(alphabet) ** T
    sig_classes, sig_q = core.direct_signature_partition(
        rule, w, alphabet, obs, T, max_words=core.SIGNATURE_MAX_WORDS
    )
    ref_blocks = partition_blocks(refinement_classes)
    sig_blocks = partition_blocks(sig_classes)
    return {
        "words": n_words,
        "q_signature": sig_q,
        "q_refinement": len(ref_blocks),
        "blocks_equal": ref_blocks == sig_blocks,
        "ok": ref_blocks == sig_blocks and sig_q == len(ref_blocks),
    }


def run_benchmark() -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Run all declared panels and check batteries.

    Returns ``(results, cost_rows)``; ``run_all`` writes the cost rows to the
    committed JSON/CSV tables and embeds ``results`` in ``data/results.json``.
    """
    configs, max_horizon = _collect_configs()
    profiles: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    stabilized_profiles: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    for cfg in configs:
        rule, w, alphabet_name, obs = cfg
        alphabet = core.BOUNDARY_ALPHABETS[alphabet_name]
        profiles[cfg] = core.profile(
            rule, w, alphabet, obs, max_horizon=max_horizon[cfg], stabilize=False
        )
        stabilized_profiles[cfg] = core.profile(
            rule, w, alphabet, obs, max_horizon=0, stabilize=True
        )

    rows: List[Dict[str, Any]] = []
    panel_meta: List[Dict[str, Any]] = []
    signature_cache: Dict[Tuple[Tuple[Any, ...], int], Dict[str, Any]] = {}
    q_failures: List[Dict[str, Any]] = []
    q_row_checks = 0
    q_inequality_checks = 0
    q_stab_failures: List[Dict[str, Any]] = []
    monotone_failures: List[Dict[str, Any]] = []
    monotone_checks = 0

    for panel in PANELS:
        panel_rows = 0
        for rule in panel["rules"]:
            for w in panel["widths"]:
                for alphabet_name in panel["alphabets"]:
                    alphabet = core.BOUNDARY_ALPHABETS[alphabet_name]
                    for obs in panel["observations"]:
                        cfg = (rule, w, alphabet_name, obs)
                        prof = profiles[cfg]
                        stab_prof = stabilized_profiles[cfg]
                        q_stabilized = stab_prof["counts"][-1]
                        if not stab_prof["stabilized"] or q_stabilized < 1:
                            q_stab_failures.append(
                                {
                                    "rule": rule,
                                    "w": w,
                                    "boundary_alphabet": alphabet_name,
                                    "observation": obs,
                                    "stabilized": stab_prof["stabilized"],
                                    "q_stabilized": q_stabilized,
                                }
                            )
                        counts = prof["counts"]
                        for T in panel["horizons"]:
                            q_horizon = counts[T] if T < len(counts) else counts[-1]
                            hclasses = (
                                prof["partitions"][T]
                                if T < len(prof["partitions"])
                                else prof["partitions"][-1]
                            )
                            # definition-based signature check when within declared cap
                            n_words = len(alphabet) ** T
                            if n_words <= core.SIGNATURE_MAX_WORDS:
                                key = (cfg, T)
                                if key not in signature_cache:
                                    signature_cache[key] = _signature_check(
                                        cfg, T, hclasses
                                    )
                            row = {
                                "panel": panel["name"],
                                **core.cost_vector(
                                    rule,
                                    w,
                                    alphabet_name,
                                    obs,
                                    T,
                                    q_horizon,
                                    q_stabilized,
                                ),
                            }
                            rows.append(row)
                            panel_rows += 1

                            q_row_checks += 1
                            q_inequality_checks += 3
                            if not (1 <= q_horizon <= (1 << w)):
                                q_failures.append(
                                    {
                                        "rule": rule,
                                        "w": w,
                                        "T": T,
                                        "q_horizon": q_horizon,
                                        "bound": 1 << w,
                                    }
                                )
                            if not (1 <= q_stabilized <= (1 << w)):
                                q_failures.append(
                                    {
                                        "rule": rule,
                                        "w": w,
                                        "T": T,
                                        "q_stabilized": q_stabilized,
                                        "bound": 1 << w,
                                    }
                                )
                            if q_horizon > q_stabilized:
                                q_failures.append(
                                    {
                                        "rule": rule,
                                        "w": w,
                                        "T": T,
                                        "q_horizon": q_horizon,
                                        "q_stabilized": q_stabilized,
                                    }
                                )
        panel_meta.append(
            {
                "name": panel["name"],
                "description": panel["description"],
                "rule_count": len(panel["rules"]),
                "rules": list(panel["rules"]),
                "widths": list(panel["widths"]),
                "horizons": list(panel["horizons"]),
                "boundary_alphabets": list(panel["alphabets"]),
                "observations": list(panel["observations"]),
                "row_count": panel_rows,
            }
        )

    # monotonicity of horizon class counts up to each config's computed cap
    for cfg in configs:
        counts = profiles[cfg]["counts"]
        for i in range(1, len(counts)):
            monotone_checks += 1
            if counts[i] < counts[i - 1]:
                monotone_failures.append(
                    {
                        "rule": cfg[0],
                        "w": cfg[1],
                        "boundary_alphabet": cfg[2],
                        "observation": cfg[3],
                        "depth": i,
                        "counts": list(counts),
                    }
                )

    # quotient construction, idempotence and bounded behavior replay
    quotients: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
    idempotence_failures: List[Dict[str, Any]] = []
    replay_failures: List[Dict[str, Any]] = []
    replay_state_word_checks = 0
    for cfg in configs:
        rule, w, alphabet_name, obs = cfg
        alphabet = core.BOUNDARY_ALPHABETS[alphabet_name]
        qt = core.quotient_transducer(rule, w, alphabet, obs)
        quotients[cfg] = qt
        q = qt["q"]
        if not (qt["transition_well_defined"] and qt["output_well_defined"]):
            idempotence_failures.append(
                {
                    "rule": rule,
                    "w": w,
                    "boundary_alphabet": alphabet_name,
                    "observation": obs,
                    "transition_well_defined": qt["transition_well_defined"],
                    "output_well_defined": qt["output_well_defined"],
                }
            )
        rem = core.minimize_raw_automaton(
            q,
            qt["trans"],
            outputs=qt["outputs"],
            mealy_outputs=qt["mealy_outputs"],
            initial_observed=(obs != "post_edges"),
        )
        if not (
            rem["stabilized"]
            and rem["class_count"] == q
            and len(set(rem["classes"])) == q
        ):
            idempotence_failures.append(
                {
                    "rule": rule,
                    "w": w,
                    "boundary_alphabet": alphabet_name,
                    "observation": obs,
                    "q": q,
                    "reminimized_q": rem["class_count"],
                    "stabilized": rem["stabilized"],
                }
            )

        # bounded replay: raw transition vs stabilized quotient transition
        trans = core.transition_table(rule, w, alphabet)
        underlying = "current_edges" if obs == "post_edges" else obs
        out_syms = [
            core.observation_symbol(w, s, underlying)
            for s in range(1 << w)
        ]
        initial_observed = obs != "post_edges"
        qtrans = qt["trans"]
        qout = qt["outputs"]
        qmealy = qt["mealy_outputs"]
        classes = qt["classes"]
        words = list(product(range(len(alphabet)), repeat=REPLAY_WORD_LENGTH))
        for state in range(1 << w):
            c0 = classes[state]
            for word in words:
                cur = state
                qcur = c0
                raw_trace: List[Any] = []
                quotient_trace: List[Any] = []
                if initial_observed:
                    raw_trace.append(out_syms[cur])
                    quotient_trace.append(qout[qcur])
                for b in word:
                    cur = trans[cur][b]
                    raw_trace.append(out_syms[cur])
                    if initial_observed:
                        qcur = qtrans[qcur][b]
                        quotient_trace.append(qout[qcur])
                    else:
                        quotient_trace.append(qmealy[qcur][b])
                        qcur = qtrans[qcur][b]
                replay_state_word_checks += 1
                if tuple(raw_trace) != tuple(quotient_trace) and len(
                    replay_failures
                ) < 20:
                    replay_failures.append(
                        {
                            "rule": rule,
                            "w": w,
                            "boundary_alphabet": alphabet_name,
                            "observation": obs,
                            "state": state,
                            "word": list(word),
                            "raw_trace": raw_trace,
                            "quotient_trace": quotient_trace,
                        }
                    )

    # additive rank formula agreement on the 16 affine rules
    affine_checks = 0
    affine_failures: List[Dict[str, Any]] = []
    for rule, (a, b, c), e in core.affine_rules():
        for w in AFFINE_SCAN_WIDTHS:
            for T in AFFINE_SCAN_HORIZONS:
                got = core.horizon_state_count(
                    rule, w, core.U_FULL4, "current_edges", T
                )
                predicted = core.formula_state_count(a, b, c, w, T)
                affine_checks += 1
                if got != predicted:
                    affine_failures.append(
                        {
                            "rule": rule,
                            "w": w,
                            "T": T,
                            "q_horizon": got,
                            "formula_states": predicted,
                            "affine_coeffs": [a, b, c],
                        }
                    )

    # affine alphabet invariance (constant forcing cancels in state differences)
    affine_alphabet_checks = 0
    affine_alphabet_failures: List[Dict[str, Any]] = []
    for rule, (a, b, c), e in core.affine_rules():
        for w in AFFINE_ALPHABET_WIDTHS:
            for T in AFFINE_ALPHABET_HORIZONS:
                base_q = core.horizon_state_count(
                    rule, w, core.U_FULL4, "current_edges", T
                )
                for alphabet_name in ("symmetric2", "zero1"):
                    got = core.horizon_state_count(
                        rule,
                        w,
                        core.BOUNDARY_ALPHABETS[alphabet_name],
                        "current_edges",
                        T,
                    )
                    affine_alphabet_checks += 1
                    if got != base_q:
                        affine_alphabet_failures.append(
                            {
                                "rule": rule,
                                "w": w,
                                "T": T,
                                "boundary_alphabet": alphabet_name,
                                "q_horizon": got,
                                "q_full4": base_q,
                            }
                        )

    # ------------------------------------------------------------------
    # Explicit failure cases
    # ------------------------------------------------------------------
    affine_rule_set = {rule for rule, _abc, _e in core.affine_rules()}
    non_affine_mismatches: List[Dict[str, Any]] = []
    for rule in ALL_RULES:
        if rule in affine_rule_set:
            continue
        for w in (1, 2, 3):
            for T in (0, 1, 2, 3):
                got = core.horizon_state_count(
                    rule, w, core.U_FULL4, "current_edges", T
                )
                predicted = core.linear_part_formula_states(rule, w, T)
                if got != predicted:
                    non_affine_mismatches.append(
                        {
                            "rule": rule,
                            "w": w,
                            "T": T,
                            "boundary_alphabet": "full4",
                            "observation": "current_edges",
                            "q_horizon": got,
                            "linear_part_formula_states": predicted,
                            "linear_part_coeffs": list(
                                core.linear_part_coeffs(rule)
                            ),
                            "direction": "q_gt_formula"
                            if got > predicted
                            else "q_lt_formula",
                        }
                    )
    non_affine_mismatches.sort(
        key=lambda r: (r["w"], r["T"], r["rule"])
    )
    mismatch_by_rule: Dict[int, int] = {}
    for entry in non_affine_mismatches:
        mismatch_by_rule[entry["rule"]] = mismatch_by_rule.get(entry["rule"], 0) + 1

    def _case(
        rule: int, w: int, T: int, alphabet_name: str, obs: str
    ) -> Dict[str, Any]:
        alphabet = core.BOUNDARY_ALPHABETS[alphabet_name]
        got = core.horizon_state_count(rule, w, alphabet, obs, T)
        aff = core.affine_parts(rule)
        if aff is not None:
            (a, b, c), _e = aff
            predicted = core.formula_state_count(a, b, c, w, T)
            prediction_kind = "affine_current_edge_formula"
        else:
            predicted = core.linear_part_formula_states(rule, w, T)
            prediction_kind = "extrapolated_linear_part_formula"
        return {
            "rule": rule,
            "w": w,
            "T": T,
            "boundary_alphabet": alphabet_name,
            "observation": obs,
            "q_horizon": got,
            "predicted": predicted,
            "prediction_kind": prediction_kind,
            "matches": got == predicted,
        }

    witness_q_gt = next(
        (r for r in non_affine_mismatches if r["q_horizon"] > r["linear_part_formula_states"]),
        None,
    )
    witness_q_lt = next(
        (r for r in non_affine_mismatches if r["q_horizon"] < r["linear_part_formula_states"]),
        None,
    )

    # alternate observation conventions vs the current-edge additive formula
    obs_scan: List[Dict[str, Any]] = []
    for obs in core.OBS_CONVENTIONS:
        checks = 0
        mismatches: List[Dict[str, Any]] = []
        for rule, (a, b, c), e in core.affine_rules():
            for w in OBS_FORMULA_SCAN_WIDTHS:
                for T in OBS_FORMULA_SCAN_HORIZONS:
                    got = core.horizon_state_count(
                        rule, w, core.U_FULL4, obs, T
                    )
                    predicted = core.formula_state_count(a, b, c, w, T)
                    checks += 1
                    if got != predicted:
                        mismatches.append(
                            {
                                "rule": rule,
                                "w": w,
                                "T": T,
                                "q_horizon": got,
                                "formula_states": predicted,
                            }
                        )
        mismatches.sort(key=lambda r: (r["w"], r["T"], r["rule"]))
        obs_scan.append(
            {
                "observation": obs,
                "checks": checks,
                "mismatch_count": len(mismatches),
                "first_mismatches": mismatches[:5],
            }
        )

    obs_break_witnesses = [
        _case(170, 3, 1, "full4", "left_edge"),
        _case(170, 3, 1, "full4", "right_edge"),
        _case(170, 3, 1, "full4", "edge_xor"),
        _case(170, 3, 1, "full4", "post_edges"),
        _case(90, 3, 0, "full4", "full_state"),
        _case(90, 3, 0, "full4", "full_bundled"),
    ]
    obs_control_witnesses = [
        _case(170, 3, 1, "full4", "current_edges"),
        _case(170, 3, 1, "full4", "edges_bundled"),
    ]

    # boundary alphabet changes nonlinear quotients but not affine ones
    alphabet_nonlinear: List[Dict[str, Any]] = []
    for rule in ALL_RULES:
        if rule in affine_rule_set:
            continue
        for w in (1, 2, 3):
            for T in (0, 1, 2):
                q_full = core.horizon_state_count(
                    rule, w, core.U_FULL4, "current_edges", T
                )
                q_sym = core.horizon_state_count(
                    rule, w, core.U_SYMMETRIC2, "current_edges", T
                )
                q_zero = core.horizon_state_count(
                    rule, w, core.U_ZERO1, "current_edges", T
                )
                if not (q_full == q_sym == q_zero):
                    alphabet_nonlinear.append(
                        {
                            "rule": rule,
                            "w": w,
                            "T": T,
                            "observation": "current_edges",
                            "q_full4": q_full,
                            "q_symmetric2": q_sym,
                            "q_zero1": q_zero,
                        }
                    )
    alphabet_nonlinear.sort(key=lambda r: (r["w"], r["T"], r["rule"]))

    # port partition comparison at fixed information partition
    port_comparison = [
        _case(170, 3, 1, "full4", "current_edges"),
        _case(170, 3, 1, "full4", "edges_bundled"),
        _case(90, 3, 0, "full4", "current_edges"),
        _case(90, 3, 0, "full4", "edges_bundled"),
    ]

    # compact quotient examples (useful for notes/tests)
    example_rules = (0, 60, 90, 102, 110, 128, 150, 170, 184, 204, 240, 255)
    quotient_examples: List[Dict[str, Any]] = []
    for rule in example_rules:
        for w in (3, 4):
            cfg = (rule, w, "full4", "current_edges")
            if cfg not in profiles:
                prof = core.profile(
                    rule, w, core.U_FULL4, "current_edges", max_horizon=3, stabilize=False
                )
                stab = core.profile(
                    rule, w, core.U_FULL4, "current_edges", max_horizon=0, stabilize=True
                )
            else:
                prof = profiles[cfg]
                stab = stabilized_profiles[cfg]
            by_T = {
                str(T): (prof["counts"][T] if T < len(prof["counts"]) else prof["counts"][-1])
                for T in (0, 1, 2, 3)
            }
            quotient_examples.append(
                {
                    "rule": rule,
                    "w": w,
                    "boundary_alphabet": "full4",
                    "observation": "current_edges",
                    "q_horizon_by_T": by_T,
                    "q_stabilized": stab["counts"][-1],
                    "stabilization_round": stab["stabilization_round"],
                }
            )

    signature_failures = [
        {
            "rule": cfg[0],
            "w": cfg[1],
            "boundary_alphabet": cfg[2],
            "observation": cfg[3],
            "T": T,
            **check,
        }
        for (cfg, T), check in sorted(signature_cache.items())
        if not check["ok"]
    ]

    results: Dict[str, Any] = {
        "lane": "round9_renorm_bench",
        "model": model_declaration(),
        "panels": panel_meta,
        "caps": {
            "direct_signature_max_words": core.SIGNATURE_MAX_WORDS,
            "signature_verified_horizons_note": "rows with |U|^T <= cap are checked against exhaustive input-word signatures; T>=4 in wide_horizon uses refinement only",
            "stabilization_cap_rounds": "n_states+1 per config",
            "replay_word_length": REPLAY_WORD_LENGTH,
            "affine_scan_widths": list(AFFINE_SCAN_WIDTHS),
            "affine_scan_horizons": list(AFFINE_SCAN_HORIZONS),
            "affine_alphabet_widths": list(AFFINE_ALPHABET_WIDTHS),
            "affine_alphabet_horizons": list(AFFINE_ALPHABET_HORIZONS),
            "obs_formula_scan_widths": list(OBS_FORMULA_SCAN_WIDTHS),
            "obs_formula_scan_horizons": list(OBS_FORMULA_SCAN_HORIZONS),
            "timing": "timing-free; no wall-clock data in results",
        },
        "counts": {
            "panel_row_count": len(rows),
            "config_count": len(configs),
            "panel_row_counts": {m["name"]: m["row_count"] for m in panel_meta},
            "refinement_vs_signature_checks": len(signature_cache),
            "replay_state_word_checks": replay_state_word_checks,
        },
        "invariants": {
            "quotient_leq_2pw": {
                "row_checks": q_row_checks,
                "inequality_checks": q_inequality_checks,
                "failure_count": len(q_failures),
                "failures": q_failures[:20],
                "stabilized_failure_count": len(q_stab_failures),
                "stabilized_failures": q_stab_failures[:20],
                "statement": "1 <= q_horizon <= q_stabilized <= 2^w for every panel row",
            },
            "horizon_monotone": {
                "checks": monotone_checks,
                "failure_count": len(monotone_failures),
                "failures": monotone_failures[:20],
            },
            "minimization_idempotence": {
                "config_checks": len(configs),
                "failure_count": len(idempotence_failures),
                "failures": idempotence_failures[:20],
                "statement": "quotient well-defined; re-minimizing stabilized quotient returns same state count and singleton classes",
            },
            "behavior_replay_equality": {
                "declared_word_length": REPLAY_WORD_LENGTH,
                "config_checks": len(configs),
                "state_word_checks": replay_state_word_checks,
                "failure_count": len(replay_failures),
                "failures": replay_failures[:20],
                "statement": "for every config and state, raw trace equals stabilized-quotient trace on all input words of exact length 3 (hence all words of length <=3)",
            },
            "refinement_vs_signature": {
                "checks": len(signature_cache),
                "failure_count": len(signature_failures),
                "failures": signature_failures[:20],
                "statement": "Moore/Mealy refinement partition equals exhaustive input-word signature partition whenever |U|^T <= cap",
            },
        },
        "affine_formula_scan": {
            "rule_count": 16,
            "rules": [r for r, _abc, _e in core.affine_rules()],
            "widths": list(AFFINE_SCAN_WIDTHS),
            "horizons": list(AFFINE_SCAN_HORIZONS),
            "checks": affine_checks,
            "failure_count": len(affine_failures),
            "failures": affine_failures[:20],
            "affine_alphabet_invariance": {
                "checks": affine_alphabet_checks,
                "failure_count": len(affine_alphabet_failures),
                "failures": affine_alphabet_failures[:20],
            },
        },
        "failure_cases": {
            "non_affine_vs_linear_part_formula": {
                "scan": "all non-affine rules in 256, w=1..3, T=0..3, full4, current_edges",
                "mismatch_count": len(non_affine_mismatches),
                "rules_affected_count": len(mismatch_by_rule),
                "mismatch_counts_by_rule": [
                    {"rule": r, "count": mismatch_by_rule[r]}
                    for r in sorted(mismatch_by_rule)
                ],
                "first_witnesses": non_affine_mismatches[:12],
                "witness_q_gt_formula": witness_q_gt,
                "witness_q_lt_formula": witness_q_lt,
                "named_rule128_w3_T1": _case(128, 3, 1, "full4", "current_edges"),
                "statement": "extrapolating the affine additive rank formula via a rule's linear ANF part fails on non-affine rules, in both directions",
            },
            "alternate_output_conventions_vs_formula": {
                "scan": "16 affine rules, w=1..4, T=0..3, full4; compared against the current_edges additive formula",
                "per_observation": obs_scan,
                "break_witnesses": obs_break_witnesses,
                "control_witnesses": obs_control_witnesses,
                "port_partition_comparison": port_comparison,
                "statement": "edges_bundled preserves the partition (0 mismatches) but changes output port count; left/right/parity/post_edges/full_state/full_bundled break the current-edge additive formula",
            },
            "boundary_alphabet_nonlinear_witnesses": {
                "scan": "non-affine rules w=1..3 T=0..2, full4 vs symmetric2 vs zero1, current_edges",
                "mismatch_count": len(alphabet_nonlinear),
                "first_witnesses": alphabet_nonlinear[:12],
                "named_rule128_w3_T1": {
                    "q_full4": core.horizon_state_count(128, 3, core.U_FULL4, "current_edges", 1),
                    "q_symmetric2": core.horizon_state_count(128, 3, core.U_SYMMETRIC2, "current_edges", 1),
                    "q_zero1": core.horizon_state_count(128, 3, core.U_ZERO1, "current_edges", 1),
                },
            },
            "named_non_affine_cases": [
                _case(1, 3, 1, "full4", "current_edges"),
                _case(4, 3, 1, "full4", "current_edges"),
                _case(128, 3, 1, "full4", "current_edges"),
            ],
        },
        "quotient_examples": quotient_examples,
        "cost_vector_table": {
            "columns": list(core.COST_VECTOR_COLUMNS),
            "row_count": len(rows),
            "json_file": "data/cost_vectors.json",
            "csv_file": "data/cost_vectors.csv",
            "clock_bits_default": 0,
            "note": "full table is written by run_all.py; components are kept separate and not collapsed into a scalar",
        },
    }
    return results, rows
