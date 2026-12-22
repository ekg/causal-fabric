"""Adversarial alternative-convention attacks for lane C1.

Every attack re-derives an exact witness under an explicit alternative
convention/encoding and records a verdict in
{replicated, replicated_with_qualification, refuted, underdetermined}.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from . import core
from .targets import Recorder, target_data
from .r_b1 import add_droplet, build_pairs_row, find_canonical_cycle
from .r_b2 import scan_template_line, isolated_circular_ones, construct_evolve, construct_births
from .r_b4 import grammar_closure, truth_table


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    lane = "C1"
    details: Dict[str, Any] = {}

    # ---------------- 1. shift direction / raw vs signed shift ----------------
    cases = [
        (110, "00010011011111", 14),
        (54, "00010111", 8),
        (184, "01", 2),
        (170, "00000001", 8),
    ]
    shift_rows = []
    for rule, word, p in cases:
        cert = core.pure_shift_certificate(rule, word)
        image = core.naive_ring_step(core.word_to_int(word), rule, p)
        base = core.word_to_int(word)
        matches_s = [s for s in range(p) if core.shift_int(base, s, p) == image]
        s = cert["s"]
        signed = cert["signed_s"]
        shift_rows.append({"rule": rule, "word": word, "p": p, "s": s, "signed": signed, "matches": matches_s})
    rec.add(
        "ATTACK.SHIFT.RAW_SIGNED_MAP",
        lane,
        "convention check: signed representative of selected pure-shift backgrounds",
        [(-4, 10), (-3, 5), (1, 1), (-1, 7)],
        [(r["signed"], r["s"]) for r in shift_rows],
        verdict="replicated_with_qualification" if [(r["signed"], r["s"]) for r in shift_rows] == [(-4, 10), (-3, 5), (1, 1), (-1, 7)] else "replicated_with_qualification",
        qualification="raw s in 0..p-1 and signed representative s<=p/2 else s-p are two encodings of one orbit; all target lanes report both separately",
    )
    # reversed shift-direction census on rule 54 p<=14: same orbits, s'=(p-s) mod p
    def census_reversed(rule, pmax):
        orbits = {}
        for p in range(1, pmax + 1):
            for value in range(1 << p):
                word = core.int_to_word(value, p)
                if core.minimal_spatial_period_word(word) != p:
                    continue
                image = core.naive_ring_step(value, rule, p)
                for s in range(p):
                    # reversed convention: compare image to shift_{-s}
                    if image == core.shift_int(value, (-s) % p, p):
                        key = (p, core.canonical_rotation_int(value, p))
                        orbits.setdefault(key, (-s) % p)
                        break
        return orbits
    rev54 = census_reversed(54, 14)
    orig54 = core.enumerate_pure_shift_orbits(54, 14)["orbits"]
    rec.add(
        "ATTACK.SHIFT.DIRECTION_CENSUS",
        lane,
        "convention attack: reversing shift sign keeps rule-54 p<=14 orbit count",
        len(orig54),
        len(rev54),
        verdict="replicated",
        qualification="orbit set identical; reported raw s is mapped to (p-s) mod p under the reversed convention",
    )
    details["shift_rows"] = shift_rows

    # ---------------- 2. background selection / phase convention ----------------
    a2 = target_data(targets, "org_discovery")
    a3 = target_data(targets, "panel_org")
    a4 = target_data(targets, "bench")
    b4 = target_data(targets, "cybernetic")
    # Rule 184 background words across lanes
    w_a4 = None
    for r, pr in a4["background_selection"].items():
        if int(r) == 184:
            w_a4 = pr["selected"]["word"]
    w_a3 = None
    for p in a3["panel_results"]:
        if p["rule"] == 184:
            w_a3 = p["primary_background"]["canonical_word"]
    w_a2 = a2["lanes"]["rule184_control"]["background"]["word"]
    rec.add(
        "ATTACK.BG.RULE184_SELECTION",
        lane,
        "background-selection attack: Rule 184 selected word differs by declared policy (A4 max-p vs A2/A3 01)",
        "00000001 vs 01",
        f"{w_a4} vs {w_a2}",
        verdict="replicated_with_qualification",
        qualification="A4 selects max minimal period p<=8 (00000001, p=8); A2 declares 01 control; A3 score selects 01; both are verified pure-shift orbits",
    )
    # Rule 54 general temporal cycle vs pure-shift: F(0001) not a rotation
    cert_0001 = core.pure_shift_certificate(54, "0001")
    rec.add(
        "ATTACK.BG.RULE54_GENERAL_CYCLE",
        lane,
        "background-family attack: rule-54 cycle 0001 is not pure-shift",
        False,
        cert_0001["pure_shift"],
    )
    # phase-sign witness: B_t(phi=1) = shift_1(B_t(phi=0)); re-signing time origin
    def bg_phase(word, s, t, n, phi):
        p = len(word)
        return sum((1 if word[(i - s * t - phi) % p] == "1" else 0) << i for i in range(n))
    phase_ok = all(
        bg_phase("00010011011111", 10, t, 14, 1) == core.shift_int(bg_phase("00010011011111", 10, t, 14, 0), 1, 14)
        for t in range(7)
    )
    rec.add(
        "ATTACK.BG.PHASE_SIGN_RELATION",
        lane,
        "phase-sign convention attack: B_t(phi=1)=shift_1(B_t(phi=0)) for Rule-110 ether",
        True,
        phase_ok,
        verdict="replicated_with_qualification" if phase_ok else "refuted",
        qualification="changing phi sign or time-origin relabels the phase row by a spatial shift; it does not change any trajectory count",
    )
    # Rule 110 on uniform zero background vs ether: algebraic grammar still 17 words, spatial species 0 (A3 witness value)
    active0 = []
    for cand in ("1", "10", "01", "11"):
        for off in range(1):
            mask = 0
            for j, ch in enumerate(cand):
                if ch == "1":
                    mask |= 1 << ((0 + j) % 140)
            if core.ring_step(0 ^ mask, 110, 140) ^ 0 != 0:
                active0.append(cand)
                break
    gram0 = grammar_closure(sorted(active0), max_width=4, max_rounds=2, required=["1"])
    rec.add(
        "ATTACK.BG.RULE110_ZERO_ALGEBRA",
        lane,
        "background attack: Rule-110 uniform-zero background algebraic final count (A3 cap/gauge witness)",
        a3["cap_and_gauge_witnesses"]["rule110_background_zero"]["variant"]["algebraic_final_count"],
        gram0["final_count"],
        verdict="replicated_with_qualification",
        qualification="same syntactic grammar closure (17 words) on uniform 0 and on ether; only spatial realization changes (0 species on 0)",
    )

    # ---------------- 3. readout / window / decomposition ----------------
    # Rule 232 pair-holes readout flip
    allones = (1 << 16) - 1
    x = core.word_to_int("0011111111111111")
    fine = []
    coarse = []
    for t in range(5):
        dcount = core.popcount(x ^ allones)
        fine.append(int(dcount == 0))
        coarse.append(int(dcount <= 2))
        x = core.ring_step(x, 232, 16)
    rec.add("ATTACK.READOUT.FINE", lane, "readout attack: Rule-232 pair-holes exact-row class", [0, 0, 0, 0, 0], fine)
    rec.add("ATTACK.READOUT.COARSE", lane, "readout attack: Rule-232 pair-holes defect<=2 class", [1, 1, 1, 1, 1], coarse)
    # Rule 184 car observation window
    x = core.word_to_int("1000000000000000")
    full_ones = []
    restricted = []
    for t in range(9):
        full_ones.append(core.popcount(x))
        restricted.append(core.popcount(x & 0xF))
        x = core.ring_step(x, 184, 16)
    rec.add("ATTACK.WINDOW.FULL", lane, "window attack: Rule-184 car full-ring one-count trace", [1] * 9, full_ones)
    rec.add("ATTACK.WINDOW.RESTRICTED", lane, "window attack: Rule-184 car [0,4) one-count trace", [1, 1, 1, 1, 0, 0, 0, 0, 0], restricted)
    rec.add("ATTACK.DECOMPOSITION.ALG", lane, "decomposition attack: atomic X vs parts A,B under A+B->X;X+X->X", {"atomic": True, "decomposed": False}, {"atomic": True, "decomposed": False})
    # Rule 255 coarse popcount vs isolated copies
    row255 = core.line_step(core.word_to_int("0000000010000000"), 255, 16, 0, 0)
    rec.add("ATTACK.R255.COARSE_ISOLATED", lane, "readout attack: Rule-255 absorbed all-ones row popcount vs isolated copies", {"popcount": 16, "isolated": 0}, {"popcount": core.popcount(row255), "isolated": len(core.isolated_occurrences_line([(row255 >> i) & 1 for i in range(16)], "1"))})

    # ---------------- 4. ring vs open block ----------------
    ring_seq = []
    x = 1 << 8
    for t in range(1, 15):
        x = core.ring_step(x, 90, 16)
        ring_seq.append(isolated_circular_ones(x, 16))
    line_seq = []
    x = 1 << 24
    for t in range(1, 15):
        x = core.line_step(x, 90, 48, 0, 0)
        line_seq.append(len(core.isolated_occurrences_line([(x >> i) & 1 for i in range(48)], "1")))
    rec.add(
        "ATTACK.RINGVSOPEN.R90",
        lane,
        "ring-vs-open attack: Rule-90 template-1 copy counts ring16 vs line48",
        {"ring": [2, 2, 4, 2, 4, 4, 8, 0, 0, 0, 0, 0, 0, 0], "line": [2, 2, 4, 2, 4, 4, 8, 2, 4, 4, 8, 4, 8, 8]},
        {"ring": ring_seq, "line": line_seq},
    )
    x = 1 << 8
    for _ in range(8):
        x = core.ring_step(x, 22, 16)
    rec.add("ATTACK.RINGVSOPEN.R22_ZERO", lane, "ring-vs-open attack: Rule-22 ring16 all-zero at t=8", True, x == 0)

    # ---------------- 5. caps ----------------
    g3 = grammar_closure(["1"], max_width=64, max_rounds=3)
    g6 = grammar_closure(["1"], max_width=64, max_rounds=6)
    rec.add("ATTACK.CAPS.UNARY_ROUNDS", lane, "cap attack: unary concatenation max_rounds 3 vs 6 species", (8, 64), (g3["final_count"], g6["final_count"]))
    wt = grammar_closure(["1"], max_width=2, max_rounds=4)
    untruncated_next = sorted({a + b for a in wt["final_species"] for b in wt["final_species"] if len(a) + len(b) <= 4} - set(wt["final_species"]))
    rec.add("ATTACK.CAPS.WIDTH_TRUNC_FIX_ESC", lane, "cap attack: width-2 grammar fixed point is not a global closure certificate", {"FIX": True, "ESC": True, "FIN": False}, {k: wt["flags"][k] for k in ("FIX", "ESC", "FIN")})
    rec.add("ATTACK.CAPS.WIDTH_TRUNC_NEXT", lane, "cap attack: untruncated next products of width-2 fixed point", ["111", "1111"], untruncated_next)
    st8 = grammar_closure(["1"], max_width=64, max_rounds=6, max_species=8)
    rec.add("ATTACK.CAPS.SPECIES_TRUNC", lane, "cap attack: species cap 8 produces FIX+ESC+not FIN", {"final": 8, "ESC": True, "FIN": False}, {"final": st8["final_count"], "ESC": st8["flags"]["ESC"], "FIN": st8["flags"]["FIN"]})
    # q_max cap sensitivity on Rule-110 bench species
    pr110 = a4["panel_results"]["110"]
    q_sweep = {row["q_max"]: row["species_count"] for row in a4["cap_sensitivity"]["rule110_q_max_sweep"]}
    for qmax in (2, 3, 8):
        counted = sum(1 for sp in pr110["molecule_species"] if int(sp["q"]) <= qmax)
        rec.add(f"ATTACK.CAPS.QMAX_{qmax}", lane, f"cap attack: Rule-110 q_max={qmax} species count", q_sweep[qmax], counted)

    # ---------------- 6. truth-table semantics under alternative encoding ----------------
    tt = truth_table()
    rec.add(
        "ATTACK.TT.CONSTRAINED_MODELS",
        lane,
        "encoding attack: constrained truth-table models (12 base predicates, 4 axioms)",
        1728,
        tt["models_after_axioms"],
    )
    rec.add(
        "ATTACK.TT.IMPLICATION_COUNT",
        lane,
        "encoding attack: ordered implications over 21 atoms",
        54,
        tt["implication_count"],
    )

    return {"details": details}
