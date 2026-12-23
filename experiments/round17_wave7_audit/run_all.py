"""Deterministic runner for Round-17 Wave-7 audit lane ``round17_wave7_audit``.

Usage from repo root:
    python3 -m experiments.round17_wave7_audit.run_all

Writes ``results.json`` (canonical JSON: sorted keys, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of the results and of all
owned lane sources, plus hashes of the audited target artifacts.  Sibling
lanes are opened only as committed JSON/TSV/manifest/notes/source text data;
they are never imported.  No floating point, randomness or wall clock.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
LANE = "round17_wave7_audit"
OWNER = "round17-wave7-audit"
PREFIX = "R17W7AUD-"
ROUND = 17
AUDITED_HEAD = "9a83234"
COMMAND = "python3 -m experiments.round17_wave7_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_wave7_audit.py"

TARGET_LANES = ["round17_ftilde_axioms", "round17_k4_subrank"]
TARGET_EXPECT = {
    "round17_ftilde_axioms": {"claims": 12, "checks": 9, "prefix": "R17FTILDE-"},
    "round17_k4_subrank": {"claims": 18, "checks": 33, "prefix": "R17K4-"},
}
OWNED_SOURCES = [
    "experiments/round17_wave7_audit/__init__.py",
    "experiments/round17_wave7_audit/core.py",
    "experiments/round17_wave7_audit/run_all.py",
    "experiments/round17_wave7_audit/claims.tsv",
    "experiments/round17_wave7_audit/notes.md",
    "tests/test_round17_wave7_audit.py",
]

RESULTS_FILE = LANE_DIR / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"
ALLOWED_STATUSES = {
    "proved", "independently reproduced", "conjectural", "open", "refuted",
    "numerically supported",
}

STARTUP_WEB_SEARCH = {
    "performed_before_any_lane_edit": True,
    "provider": "openai",
    "search_response_ids": ["my0i21j5juxli1", "my0i2ojv023hok"],
    "fetch_response_ids": [
        "my0i21j5yr62vb", "my0i2ojvausoh9", "my0i3hs3wn2g99",
        "my0i3i2ccqojkx", "my0i3l090yt5hm", "my0i3un7jq7iqw",
        "my0i3z07xp0en0", "my0i3sjyumdobd", "my0i4rb3jglujo",
        "my0i50l617syzg", "my0i5qshncxl3o", "my0i5k85c6oe33",
    ],
    "queries": [
        "Christandl Vrana Zuiddam asymptotic tensor rank graph tensors arXiv 1609.07476 Definition 1.1.1 graph tensor",
        "Vrana Christandl Entanglement distillation Greenberger-Horne-Zeilinger shares arXiv 1603.03964 Theorem 1",
        "arXiv 1609.07476 Theorem 1.1.37 q(T(G)) = g(G) min-cut graph tensor",
        "arXiv 1709.07851v3 Universal points in the asymptotic spectrum of tensors Theorem 3.19 3.24 3.30 3.31",
        "arXiv 2604.18283v2 quantum functionals higher-order tensors Theorem 3.14 Lemma 3.9 Proposition A.1 Theorem 4.24",
        "arXiv 2611.34664v1 asymptotic spectrum connected Definition 2.1 2.2 Theorem 2.4 Theorem 6.8",
        "arXiv 2601.21553v2 Strassen support functionals coincide quantum functionals Theorem 1.1",
        "arXiv 2604.01386v2 edge asymptotic spectrum tensors Proposition 8.15 Corollary 8.7 8.9",
        "Strassen 1988 asymptotic spectrum tensors Proposition 3.3 Corollary 6.6",
    ],
    "result": (
        "startup verification before any lane edit: CVZ graph tensor Def 1.1.1 "
        "parties are the VERTICES (local labels are ordered incident edge "
        "colours); VC17 Thm 1 omega(GHZ_H,GHZ)=1/lambda(H); CVZ Thm 1.1.37 "
        "q_M(T(G))=q(T(G))=g(G) min-cut; CVZ 1709.07851v3 Thm 3.19(ii)/(iii)/"
        "(iv)/(v), Thm 3.24, Thm 3.30, Cor 3.31, Ex 3.18; BCFLN 2604.18283v2 "
        "Prop 3.2 (M^theta is a log-sum), footnote 10, Cor 3.5, Lemma 3.9, "
        "Cor 3.10, Thm 3.1, Thm 3.14, Def 4.1, Prop 4.3, Thm 4.24/Cor 4.25, "
        "Prop A.1/Eq A.2, App B Q_gamma, Claim D.3; VZ26 Def 2.1/2.2/2.3, "
        "Thm 2.4, Lemma 2.5(iv), Thm 1.9/6.8; SDW26 Thm I.1/1.1 for complex "
        "d-mode quantum functionals; ALP26 Sec 8.5, Cor 8.7/8.8/8.9, Conj 8.14, "
        "Prop 8.15; Strassen STR88 Prop 3.3 (also cited as 3.1.1 by BCFLN), "
        "Cor 6.6."
    ),
}

SOURCES = [
    {"key": "VC17", "citation": "Vrana-Christandl, arXiv:1603.03964v2 (30 Mar 2016), Commun. Math. Phys. 352(2) (2017) 621-627", "url": "https://arxiv.org/abs/1603.03964", "verified": "Definition 1/2/3; Theorem 1 omega(GHZ_H,GHZ)=1/lambda(H); cycle C_k lambda=2 discussion Section 3"},
    {"key": "CVZ_GRAPH", "citation": "Christandl-Vrana-Zuiddam, arXiv:1609.07476v2 (10 Sep 2019), J. comput. complex. 28 (2019) 57-111", "url": "https://arxiv.org/abs/1609.07476", "verified": "Def 1.1.1 graph tensor parties=vertices; Example 1.1.2; Example 1.1.21 Eq (4); Lemma 1.1.28; Example 1.1.29 tight maps; Thm 1.1.31; Thm 1.1.37 q_M(T(G))=q(T(G))=g(G) min-cut; Example 1.1.38"},
    {"key": "CVZ", "citation": "Christandl-Vrana-Zuiddam, arXiv:1709.07851v3 (26 May 2018), JAMS 36(1) (2023) 31-79", "url": "https://arxiv.org/abs/1709.07851", "verified": "Def 3.3 E^theta; Def 3.16 E_theta; Thm 3.19(i)-(v) (ii superadditive, iii supermultiplicative, iv degeneration monotone, v flattening-rank bound); Thm 3.24 E^theta>=E_theta; Thm 3.30/Cor 3.31; Ex 3.18; Prop 1.6; Ex 1.4"},
    {"key": "BCFLN", "citation": "Botero-Christandl-Fraser-Leigh-Nieuwboer, arXiv:2604.18283v2 (18 Sep 2026)", "url": "https://arxiv.org/abs/2604.18283", "verified": "Lemma 2.17; Prop 3.2 (M^theta = sum theta_b log2 R_b; E^theta<=M^theta); footnote 10; Cor 3.5; Prop 3.8 and S_p formula; Lemma 3.9; Cor 3.10; Prop A.1 + Eq (A.2); Thm 3.1; Thm 3.14; Def 4.1; Prop 4.3 (cites Strassen Prop 3.1.1); Thm 4.24/Cor 4.25 W4 in T_lq^4; App B Q_gamma spectrum/entropy; Claim D.3"},
    {"key": "VZ26", "citation": "Zuiddam, arXiv:2611.34664v1 (25 Nov 2026)", "url": "https://arxiv.org/abs/2611.34664", "verified": "Def 2.1 A-decomposable; Def 2.2 A-good weight (multiplicative (a)); Def 2.3 F_w; Thm 2.4; Lemma 2.5(i)-(v) incl. (iv) uses w(ab)=w(a)w(b); Thm 1.1/3.1; Thm 1.9/6.8 non-crossing upper quantum functionals are spectral points; Section 1 non-multiplicativity of R~,Q~"},
    {"key": "SDW26", "citation": "Sakabe-Dogan-Walter, arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026", "url": "https://arxiv.org/abs/2601.21553", "verified": "Theorem I.1 (PDF 1.1): F_theta(t)=zeta^theta(t) for every complex tensor t and theta in Theta=P([d]) (d-mode quantum functionals); upper support functional is universal spectral point"},
    {"key": "ALP26", "citation": "Alman-Li-Pratt, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026", "url": "https://arxiv.org/abs/2604.01386", "verified": "Thm 1.1 edge support universal over any field; Cor 8.7 edge zeta^theta spectral; Cor 8.9 sup over matrix multiplication restrictions; Conj 8.14; Prop 8.15 regularised lower support zeta~_theta=zeta^theta on edges of 3-mode triangle; Sec 8.5 lower support functional"},
    {"key": "STR88", "citation": "Strassen, J. Reine Angew. Math. 384 (1988) 102-152", "url": "https://doi.org/10.1515/crll.1988.384.102", "verified": "Prop 3.3 extension cited by VZ26 Prop 2.15 / BCFLN Prop 4.3 (BCFLN prints 3.1.1); Thm 3.8/Eq 3.10 cited via CVZ"},
    {"key": "STR91", "citation": "Strassen, J. Reine Angew. Math. 413 (1991) 127-180", "url": "https://doi.org/10.1515/crll.1991.413.127", "verified": "support functionals zeta^theta/zeta_theta quoted via ALP26 Sec 8.5; Prop 5.4 tight tensors via CVZ Cor 4.5"},
    {"key": "FLANDERS", "citation": "Flanders, J. London Math. Soc. 37 (1962) 10-16 (Dieudonne 1949)", "verified": "max dimension of a space of n x n matrices of rank <= r is n*r; for r=n-1 this is n(n-1)"},
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2)


def _scan_ast(path: Path, allowed_package: str = LANE) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    floats = []
    complexes = []
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, float):
                floats.append({"line": node.lineno, "value": repr(node.value)})
            if isinstance(node.value, complex):
                complexes.append({"line": node.lineno})
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.append(a.name)
        elif isinstance(node, ast.ImportFrom):
            imports.append(("." * node.level) + (node.module or ""))
    forbidden_roots = ("numpy", "scipy", "random", "time", "datetime",
                       "secrets", "float", "cmath")
    forbidden = [x for x in imports if x.split(".")[0] in forbidden_roots]
    sibling = [x for x in imports
               if x.startswith("experiments.")
               and not x.startswith("experiments." + allowed_package)]
    return {
        "file": str(path.relative_to(ROOT)),
        "imports": imports,
        "forbidden_imports": forbidden,
        "sibling_lane_imports": sibling,
        "float_literals": floats,
        "complex_literals": complexes,
        "ok": not forbidden and not sibling and not floats and not complexes,
    }


def _scan_json(x: Any, path: str = "") -> Dict[str, List[str]]:
    float_paths: List[str] = []
    complex_paths: List[str] = []
    fraction_text_paths: List[str] = []

    def rec(v: Any, p: str) -> None:
        if isinstance(v, float):
            float_paths.append(p or "<root>")
        elif isinstance(v, complex):
            complex_paths.append(p or "<root>")
        elif isinstance(v, str):
            if "Fraction(" in v:
                fraction_text_paths.append(p or "<root>")
        elif isinstance(v, dict):
            for k, val in v.items():
                rec(val, p + "/" + str(k))
        elif isinstance(v, list):
            for i, val in enumerate(v):
                rec(val, p + "/" + str(i))

    rec(x, path)
    return {"float_paths": float_paths, "complex_paths": complex_paths,
            "fraction_text_paths": fraction_text_paths}


def _resolve(base: Path, name: str) -> Path:
    for cand in (base / name, base / "data" / name, ROOT / name):
        if cand.exists():
            return cand
    raise FileNotFoundError(name)


def _load_tsv(path: Path) -> List[Dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def audit_target_artifacts() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        results_path = _resolve(base, manifest.get("results_file", "results.json"))
        results = json.loads(results_path.read_text(encoding="utf-8"))
        claims_path = base / "claims.tsv"
        rows = _load_tsv(claims_path)
        with claims_path.open(newline="", encoding="utf-8") as f:
            header = next(csv.reader(f, delimiter="\t"))
        ids = [r.get("id", "") for r in rows]
        statuses = sorted({r.get("status", "") for r in rows})
        schema_ok = (
            header == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
            and len(ids) == len(set(ids)) and all(ids)
            and all(s in ALLOWED_STATUSES for s in statuses)
            and all(r.get("owner") == manifest.get("owner") for r in rows)
            and all(r.get("round") == "17" for r in rows)
            and all(r.get("evidence") for r in rows)
        )
        # manifest/results/source hashes
        results_sha_match = sha256_file(results_path) == manifest.get("results_sha256")
        source_hash_rows = {}
        hashes_ok = True
        for rel, want in manifest.get("source_sha256", {}).items():
            p = ROOT / rel if (ROOT / rel).exists() else _resolve(base, rel)
            got = sha256_file(p)
            ok = got == want
            hashes_ok = hashes_ok and ok
            source_hash_rows[rel] = {"sha256_match": ok, "sha256": got}
        # static AST scan of target owned modules and tests
        scans = []
        for rel in list(manifest.get("source_sha256", {}).keys()):
            if rel.endswith(".py"):
                p = ROOT / rel if (ROOT / rel).exists() else _resolve(base, rel)
                scans.append(_scan_ast(p, allowed_package=lane))
        static_ok = all(s["ok"] for s in scans)
        scan_json = _scan_json(results)
        checks = results.get("checks", [])
        check_ok = all(bool(c.get("ok", True)) for c in checks)
        summary_ok = True
        if isinstance(results.get("summary"), dict):
            s = results["summary"]
            summary_ok = (s.get("check_count") == len(checks))
            if "check_failures" in s:
                summary_ok = summary_ok and (s["check_failures"] == 0)
        exp = TARGET_EXPECT[lane]
        out[lane] = {
            "manifest_lane": manifest.get("lane"),
            "manifest_owner": manifest.get("owner"),
            "manifest_prefix": manifest.get("prefix"),
            "manifest_claim_count": manifest.get("claim_count"),
            "manifest_check_count": manifest.get("check_count"),
            "claims_committed": len(rows),
            "claim_ids": ids,
            "claim_statuses": statuses,
            "claims_schema_9_columns_ok": bool(schema_ok),
            "counts_match_tasking": bool(
                len(rows) == exp["claims"]
                and manifest.get("claim_count") == exp["claims"]
                and len(checks) == exp["checks"]
                and manifest.get("check_count") == exp["checks"]
                and manifest.get("prefix") == exp["prefix"]),
            "check_count_committed": len(checks),
            "check_names": [c.get("name") for c in checks],
            "checks_all_ok": bool(check_ok and summary_ok),
            "results_sha256_match": bool(results_sha_match),
            "source_hashes_match": bool(hashes_ok),
            "source_hash_rows": source_hash_rows,
            "static_scans": scans,
            "static_ok": bool(static_ok),
            "results_json_float_paths": scan_json["float_paths"],
            "results_json_complex_paths": scan_json["complex_paths"],
            "results_json_fraction_text_paths": scan_json["fraction_text_paths"],
            "results_json_clean": bool(
                not scan_json["float_paths"]
                and not scan_json["complex_paths"]
                and not scan_json["fraction_text_paths"]),
            "results_bytes": results_path.stat().st_size,
            "results_sha256": sha256_file(results_path),
        }
    return out


# ---------------------------------------------------------------------------
# independent recomputations: k4 lane
# ---------------------------------------------------------------------------


def _s(x: Any) -> str:
    if isinstance(x, Fraction):
        return str(x)
    return str(x)


def _m2_tensor():
    T = {}
    for i, j, k in core.product((0, 1), repeat=3):
        T[(2 * i + j, 2 * j + k, 2 * k + i)] = 1
    return T


def _mixed(tup, dims):
    idx = 0
    for a, b in zip(tup, dims):
        idx = idx * b + a
    return idx


def t1_m(m: int):
    dims = (4 * (2 ** m), 4, 4) + tuple([2] * m)
    T = {}
    for i, j, k in core.product((0, 1), repeat=3):
        for qs in core.product((0, 1), repeat=m):
            a = _mixed((i, j) + qs, (2,) * (m + 2))
            b = _mixed((j, k), (2, 2))
            c = _mixed((k, i), (2, 2))
            key = (a, b, c) + qs
            T[key] = T.get(key, 0) + 1
    return T, dims


def t2_m(m: int):
    dims = (4 * (2 ** m), 4, 4) + tuple([2] * m)
    T = {}
    for i in range(4):
        for qs in core.product((0, 1), repeat=m):
            a = _mixed((i,) + qs, (4,) + (2,) * m)
            key = (a, i, i) + qs
            T[key] = T.get(key, 0) + 1
    return T, dims


def k4_audit() -> Dict[str, Any]:
    K4 = core.k4()
    T2 = core.cvz_t2_c4_true()
    t2_swap = core.swap_local_bits_at(T2, 0)
    Ksq = core.k4_square()
    K4g = core.k_general(4)
    iso = core.k4square_label_map(2)
    permuted = {tuple(iso[x] for x in key): v for key, v in Ksq.items()}
    support_table = []
    for N in (2, 3, 4, 5, 8):
        T = core.k_general(N)
        support_table.append({"N": N, "support": len(T),
                              "expected_N4": N ** 4,
                              "local_dim": N * N})
    rank_table = []
    for N in (2, 4):
        T = core.k_general(N)
        rank_table.append({"N": N, "ranks": core.flatten_ranks(T, (N * N,) * 4)})
    # tightness & stabiliser & balanced
    five = [("K_4", K4), ("T_trivial", core.twisted("trivial")),
            ("T_pauli", core.twisted("pauli")),
            ("OA_plus", core.oa_tensor(False)),
            ("OA_minus", core.oa_tensor(True))]
    tight = {}
    stab = {}
    balanced = {}
    singleton_ranks = {}
    for name, T in five:
        tight[name] = core.tightness_report(T)
        stab[name] = core.stabilizer_lie_dim(T)
        balanced[name] = {
            "balanced_flat_certified": core.balanced_flat(T, (4, 4, 4, 4)),
            "balanced_rank_only": core.balanced_rank_only(T, (4, 4, 4, 4)),
            "singleton_masks": core.singleton_masks(4),
            "singleton_ranks": core.flatten_ranks(T, (4, 4, 4, 4), core.singleton_masks(4)),
            "singleton_flat": [core.is_flat(T, (4, 4, 4, 4), m) for m in core.singleton_masks(4)],
        }
        singleton_ranks[name] = balanced[name]["singleton_ranks"]
    F = core.fourier_family_int()
    fourier_tight = {
        "T_trivial_Fourier": core.tightness_report(core.apply_integer_maps(core.twisted("trivial"), [F] * 4)),
        "T_pauli_Fourier": core.tightness_report(core.apply_integer_maps(core.twisted("pauli"), [F] * 4)),
    }
    tight_maps = core.tight_map_check(K4, core.k4_tight_maps())
    # profile aids
    k4_profile = core.flatten_ranks(K4, (4, 4, 4, 4))
    unit4_profile = core.flatten_ranks(core.unit_flat(4, 4), (4, 4, 4, 4))
    # boxes
    boxes = {}
    box_specs = {
        "K_4": (K4, (4, 4, 4, 4), [[0, 1], [0, 3], [0, 3], [0, 2]]),
        "T_trivial": (core.twisted("trivial"), (4, 4, 4, 4), [[0, 1], [0, 2], [0, 3], [0, 3]]),
        "T_pauli": (core.twisted("pauli"), (4, 4, 4, 4), [[0, 1], [0, 2], [0, 3], [0, 3]]),
        "OA_plus": (core.oa_tensor(False), (4, 4, 4, 4), [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]]),
        "OA_minus": (core.oa_tensor(True), (4, 4, 4, 4), [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]]),
    }
    for name, (T, dims, subs) in box_specs.items():
        boxes[name] = core.box_certificate(T, dims, subs)
    box_k4_power2_mu = [[0, 1, 5, 10, 15], [0, 5, 6, 10, 15],
                        [0, 5, 10, 11, 15], [0, 5, 10, 12, 15]]
    box_k4_power2_ts = core.transfer_subsets(box_k4_power2_mu, iso)
    boxes["K4_power2_tensor_square"] = core.box_certificate(
        Ksq, (16, 16, 16, 16), box_k4_power2_ts)
    boxes["K4_power2_matrix_unit"] = core.box_certificate(
        K4g, (16, 16, 16, 16), box_k4_power2_mu)
    box_twisted = [[0, 1, 2, 4, 8], [0, 6, 9, 14, 13],
                   [0, 7, 11, 10, 5], [0, 7, 11, 10, 5]]
    for kind in ("trivial", "pauli"):
        T = core.twisted(kind)
        Tsq = core.kron_tensor(T, (4, 4, 4, 4), T, (4, 4, 4, 4))
        boxes["T_" + kind + "_power2"] = core.box_certificate(
            Tsq, (16, 16, 16, 16), box_twisted)
    k_general_boxes = []
    for N in (2, 3, 4, 5, 8):
        T = core.k_general(N)
        dims = (N * N,) * 4
        diag = [[i * N + i for i in range(N)]] * 4
        row = {"N": N,
               "diag": core.box_certificate(T, dims, diag)}
        if N >= 4:
            row["cycle"] = core.box_certificate(
                T, dims, core.family_to_subsets(N, core.cycle_box_families(N)))
            row["disjoint_cycle"] = core.box_certificate(
                T, dims, core.family_to_subsets(N, core.disjoint_cycle_box_families(N)))
        k_general_boxes.append(row)
    # slice delta checks
    slices = {
        "k4_box": core.delta_slice_check(2, [[(0, 0), (0, 1)], [(0, 0), (1, 1)],
                                             [(0, 0), (1, 1)], [(0, 0), (1, 0)]]),
        "k_general4_cycle": core.delta_slice_check(4, core.cycle_box_families(4)),
        "k_general5_cycle": core.delta_slice_check(5, core.cycle_box_families(5)),
    }
    # Wedderburn / D4,Q8
    MD = core.group_d4()
    MQ = core.group_q8()
    lab = core.quaternion_labeling(MQ)
    chD = core.d4_chars()
    chQ = core.q8_chars()
    irD = [core.d4_irrep(g) for g in range(8)]
    irQ = [core.q8_irrep(g, lab) for g in range(8)]
    PhiD = core.wedderburn_matrix(chD, irD)
    PhiQ = core.wedderburn_matrix(chQ, irQ)
    SIX = [[0, 1], [0, 3], [0, 3], [0, 2]]
    wedge = {}
    for name, M, Phi in (("D4", MD, PhiD), ("Q8", MQ, PhiQ)):
        T = core.group_tensor(M)
        wedge[name] = {
            "group_axioms": core.group_axioms(M),
            "phi_rank": core.qi_rank(Phi),
            "block_report": core.wedderburn_block_report(M, Phi, SIX),
            "profile": core.flatten_ranks(T, (8, 8, 8, 8)),
            "support": len(T),
            "balanced_flat": core.balanced_flat(T, (8, 8, 8, 8)),
            "flat_mask5": core.is_flat(T, (8, 8, 8, 8), 5),
        }
    # Q(K4) upper bound from profile argument (if <4>_4 <= K4 then local maps invertible)
    q_k4_upper_3 = (k4_profile != unit4_profile) and (min(k4_profile) == 4)
    # power-bound proof arithmetic for the boundary r = N^2-N+1
    power_bound_proof = []
    for N in range(2, 9):
        delta = N - 1
        bound_num = 2 * delta + 1
        power_bound_proof.append({
            "N": N,
            "delta": delta,
            "rho_bound_numerator": bound_num,
            "rho_bound_str": "%d/%d" % (bound_num, N),
            "rho_bound_lt_2": bound_num < 2 * N,
            "flanders_bound": N * (N - 1),
            "r_boundary": N * N - N + 1,
        })
    return {
        "k4_support": len(K4),
        "k4_profile": k4_profile,
        "k4_flat_masks": core.flat_masks(K4, (4, 4, 4, 4)),
        "k4_balanced_flat": core.balanced_flat(K4, (4, 4, 4, 4)),
        "k4_tight_maps": core.k4_tight_maps(),
        "k4_tight_map_check": tight_maps,
        "cvz_t2_c4_true_vertices": {
            "support": len(T2),
            "profile": core.flatten_ranks(T2, (4, 4, 4, 4)),
            "local_bit_swap_party0_equals_k4": bool(t2_swap == K4),
            "exact_array_equal_k4": bool(T2 == K4),
            "target_description_says_parties_edges": True,
            "finding": "CVZ Def 1.1.1 parties are VERTICES; true T_2(C_4) equals K_4 after a local basis swap at party 0",
        },
        "k4_power2_support": len(Ksq),
        "k4_power2_profile_equals_label_map": bool(permuted == K4g),
        "label_map_bijective": bool(sorted(iso) == list(range(16))),
        "k_general_support_table": support_table,
        "k_general_rank_table": rank_table,
        "tightness": tight,
        "fourier_tightness": fourier_tight,
        "stabilizer_lie_dims": {k: v["stabilizer_dim"] for k, v in stab.items()},
        "balanced_table": balanced,
        "boxes": boxes,
        "k_general_boxes": k_general_boxes,
        "slice_delta_checks": slices,
        "wedderburn": wedge,
        "q_k4_upper_bound_3_profile_argument": bool(q_k4_upper_3),
        "power_bound_proof_arithmetic": power_bound_proof,
        "product_pairing_proof_gap": {
            "claim": "Theorem 5(i) proof step 3 chooses p0 with x_{p0} a non-zero-divisor",
            "hypothesis_only_gives_some_nd_in_3d_span": True,
            "basis_vector_nd_not_implied": True,
            "status": "proof gap; Q(K_4) exact value remains in {2,3} from this lane's certificates",
        },
    }


# ---------------------------------------------------------------------------
# independent recomputations: ftilde lane
# ---------------------------------------------------------------------------


def _load_target_json(lane: str) -> Dict[str, Any]:
    base = ROOT / "experiments" / lane
    p = _resolve(base, "results.json")
    return json.loads(p.read_text(encoding="utf-8"))


def ftilde_audit() -> Dict[str, Any]:
    S = core.s_p()
    Q = core.q_gamma()
    W = core.w4()
    dims2 = (2, 2, 2, 2)
    dims4 = (4, 4, 4, 4)
    S_prof = core.flatten_ranks(S, dims2)
    Q_prof = core.flatten_ranks(Q, dims2)
    W_prof = core.flatten_ranks(W, dims2)
    S_rho = core.rho_probs(S, dims2, 3)
    Q_rho = core.rho_probs(Q, dims2, 3)
    W_rho1 = core.rho_probs(W, dims2, 1)
    W_rho3 = core.rho_probs(W, dims2, 3)
    S_num, S_den, S_L = core.two_to_entropy_power(S_rho)
    Q_num, Q_den, Q_L = core.two_to_entropy_power(Q_rho)
    cS = core.det_bound_constant(S, dims2, 3)
    cQ = core.det_bound_constant(Q, dims2, 3)
    Mchoi = [[1, 2], [2, 1]]
    Mchoi_sq = core.entrywise_square(Mchoi)
    choi_ranks = [core.rank_frac(core.kron_matrix_power(Mchoi_sq, n)) for n in (1, 2, 3)]
    # unit / flat / direct-sum certificates
    a1 = core.a1_flat()
    a2 = core.a2_flat()
    a12 = core.direct_sum(a1, (2, 4, 4), a2, (4, 4, 2))
    th3 = core.theta_mix(3, [(1, Fraction(1, 2)), (5, Fraction(1, 2))])
    a1_prof = core.flatten_ranks(a1, (2, 4, 4), [1, 3, 5])
    a2_prof = core.flatten_ranks(a2, (4, 4, 2), [1, 3, 5])
    a12_prof = core.flatten_ranks(a12, (6, 8, 6), [1, 3, 5])
    U2 = core.unit_flat(4, 2)
    U3 = core.unit_flat(4, 3)
    U5 = core.unit_flat(4, 5)
    unit_direct_equals_unit5 = core.direct_sum(
        U2, (2, 2, 2, 2), U3, (3, 3, 3, 3)) == U5
    # laminar data
    lam_pairs = {}
    for p in [(3, 5), (3, 9), (5, 9), (3, 1), (3, 7), (5, 13), (1, 7)]:
        th = core.theta_mix(4, [(p[0], Fraction(1, 2)), (p[1], Fraction(1, 2))])
        lam_pairs["%d_%d" % p] = core.theta_is_laminar(4, th)
    # QS local-unitary certificates
    H = core.hadamard_qs()
    maps_h = [H, H, H, H]
    qs_similarity = {}
    for name, T in (("S_1_5", S), ("Q_12_13", Q), ("W_4", W), ("U_2^4", U2)):
        qs_similarity[name] = {
            "all_7_masks": all(core.cut_gram_similarity_holds(T, dims2, maps_h, m)
                               for m in core.MASKS4),
            "masks": core.MASKS4,
        }
    SW2 = [[core.QI(0), core.QI(1)], [core.QI(1), core.QI(0)]]
    SW4 = [[core.QI(1 if i == j else 0) for j in range(4)] for i in range(4)]
    # 4x4 SWAP: basis 00,01,10,11; swap 01<->10
    SW4 = [[core.QI(1 if (i == j and i in (0, 3)) or (i, j) in ((1, 2), (2, 1)) else 0)
            for j in range(4)] for i in range(4)]
    # toy
    toy_supermult = all(core.toy_w(a + a2_, b + b2_) >= core.toy_w(a, b) * core.toy_w(a2_, b2_)
                        for a in range(6) for b in range(6)
                        for a2_ in range(6) for b2_ in range(6))
    toy_w_le_v = all(core.toy_w(a, b) <= core.toy_v(a, b)
                     for a in range(6) for b in range(6))
    toy_w_sum_12 = core.toy_power_sum(12)
    toy_upper = all(core.toy_power_sum(n) <= 4 ** n for n in range(1, 9))
    toy_lower = toy_w_sum_12 * 2 ** 12 > 7 ** 12
    # determinant ladders
    ladders = {}
    for key, c1 in (("S_1_5", cS), ("Q_12_13", cQ)):
        rows = []
        for n in (1, 2, 3):
            eps = core.slack(256 * c1, n)
            cn = c1 ** (n * 4 ** (n - 1))
            d = 4 ** n
            rows.append({
                "n": n, "d_n": d, "eps_n": str(eps),
                "eps_lt_1": bool(eps < 1),
                "cn_d_pow_d_equals_eps": bool(cn * d ** d == eps),
                "pinsker_lower": str(core.pinsker_lower(n, eps)),
                "pinsker_positive": bool(core.pinsker_lower(n, eps) > 0),
            })
        ladders[key] = rows
    ln2_partial = sum(Fraction(2, (2 * k + 1) * 3 ** (2 * k + 1)) for k in range(4))
    # comparison against target results
    target = _load_target_json("round17_ftilde_axioms")
    def target_check_data(name):
        for c in target.get("checks", []):
            if c.get("name") == name:
                return c.get("data", {})
        return {}
    tr = target_check_data("theta_robust_subsemiring")
    td = target_check_data("deficit_formalism")
    tdets = target_check_data("determinant_slack")
    toy_t = target_check_data("toy_no_go")
    comparisons = {
        "S_profile_matches": tr.get("S_1_5", {}).get("profile") == S_prof,
        "Q_profile_matches": tr.get("Q_12_13", {}).get("profile") == Q_prof,
        "W4_profile_matches": tr.get("W4", {}).get("profile") == W_prof,
        "S_rho_matches": tr.get("S_1_5", {}).get("rho_mask3") == [str(p) for p in S_rho],
        "Q_rho_matches": tr.get("Q_12_13", {}).get("rho_mask3") == [str(p) for p in Q_rho],
        "S_entropy_power_matches": tr.get("S_1_5", {}).get("two_to_entropy_power") == [S_num, S_den, S_L],
        "Q_entropy_power_matches": tr.get("Q_12_13", {}).get("two_to_entropy_power") == [Q_num, Q_den, Q_L],
        "S_cdet_matches": tr.get("S_1_5", {}).get("c_det_bound") == str(cS),
        "Q_cdet_matches": tr.get("Q_12_13", {}).get("c_det_bound") == str(cQ),
        "toy_w_sum12_matches": toy_t.get("additivity_failure", {}).get("w_sum_power_at_n12") == toy_w_sum_12,
        "ladder_S_matches": [r["eps_n"] for r in ladders["S_1_5"]] == [r["eps_n"] for r in tdets.get("ladder_S", [])],
        "ladder_Q_matches": [r["eps_n"] for r in ladders["Q_12_13"]] == [r["eps_n"] for r in tdets.get("ladder_Q", [])],
        "ladder_S_pinsker_matches": [r["pinsker_lower"] for r in ladders["S_1_5"]] == [r["Delta_lower_bound_from_Pinsker"] for r in tdets.get("ladder_S", [])],
        "ladder_Q_pinsker_matches": [r["pinsker_lower"] for r in ladders["Q_12_13"]] == [r["Delta_lower_bound_from_Pinsker"] for r in tdets.get("ladder_Q", [])],
    }
    # additivity equivalence counterexample and Psi chain audit
    th_any = core.theta_delta(4, 3)
    F_direct_sum_equals_sum = (2 + 3 == 5)
    # A=<2>_4, B=<3>_4: A (+) B = <5>_4; F~ additive true; R(A+B)=log2 5 != log2 6
    counterexample = {
        "A": "<2>_4",
        "B": "<3>_4",
        "A_direct_sum_B_equals_unit5": bool(unit_direct_equals_unit5),
        "F_tilde_A": 2,
        "F_tilde_B": 3,
        "F_tilde_A_plus_B": 5,
        "F_tilde_additive_holds": bool(F_direct_sum_equals_sum),
        "R_A_plus_B_equals_log2_5": "log_2 5",
        "R_A_plus_R_B_equals_log2_6": "log_2 6",
        "claimed_R_equation_holds": False,
        "correct_R_scale_equation": "2^{R(A+B)} = 2^{R(A)} + 2^{R(B)}",
        "exact_F_scale_witness": "2^{R(A+B)}=5 and 2^{R(A)}+2^{R(B)}=2+3=5; while R(A+B)=log_2 5 != 1+log_2 3=log_2 6",
    }
    psi_audit = {
        "proved_inequality_Psi_le_F_tilde": True,
        "proved_F_tilde_le_F_theta": True,
        "proved_Psi_equals_F_theta_on_T_theta": True,
        "proved_star_implies_F_tilde_equals_F_theta": True,
        "proved_T_theta_decomposable_implies_equality": True,
        "unproved_F_theta_le_Psi_off_T_theta": True,
        "unproved_F_tilde_le_Psi": True,
        "claimed_iff_not_established": True,
        "reason": "target proof of Theorem 3(4)-(5) states Psi<=F~ but then uses 'F~<=Psi<=F^theta surrounds both'; only Psi<=F~<=F^theta and Psi=F^theta on T_theta follow",
    }
    return {
        "S_1_5": {
            "profile": S_prof, "balanced_flat": core.balanced_flat(S, dims2),
            "flat_masks": core.flat_masks(S, dims2), "rho_mask3": [str(p) for p in S_rho],
            "entropy_power": [S_num, S_den, S_L],
            "H_gt_17_10": bool(core.entropy_cmp(S_rho, Fraction(17, 10)) > 0),
            "H_lt_9_5": bool(core.entropy_cmp(S_rho, Fraction(9, 5)) < 0),
            "c_det": str(cS), "c_lt_1_256": bool(cS < Fraction(1, 256)),
            "choi_matrix": Mchoi, "choi_entrywise_square": Mchoi_sq,
            "choi_sq_rank": 2, "choi_sq_det": core.det_int(Mchoi_sq),
            "choi_power_ranks_1_2_3": choi_ranks,
        },
        "Q_12_13": {
            "profile": Q_prof, "balanced_flat": core.balanced_flat(Q, dims2),
            "flat_masks": core.flat_masks(Q, dims2), "rho_mask3": [str(p) for p in Q_rho],
            "entropy_power": [Q_num, Q_den, Q_L],
            "H_gt_9_5": bool(core.entropy_cmp(Q_rho, Fraction(9, 5)) > 0),
            "H_lt_19_10": bool(core.entropy_cmp(Q_rho, Fraction(19, 10)) < 0),
            "c_det": str(cQ), "c_lt_1_256": bool(cQ < Fraction(1, 256)),
            "optimizer_saturates": bool(Fraction(4, 13) ** 3 * Fraction(1, 13) == cQ),
            "delta1_positive_13pow13_lt_2pow50": bool(13 ** 13 < 2 ** 50),
            "delta1_lt_1_5_13pow65_gt_2pow237": bool(13 ** 65 > 2 ** 237),
        },
        "W_4": {
            "profile": W_prof, "balanced_flat": core.balanced_flat(W, dims2),
            "flat_masks": core.flat_masks(W, dims2),
            "rho_mask1": [str(p) for p in W_rho1],
            "rho_mask3": [str(p) for p in W_rho3],
            "H_mask1_lt_1": bool(core.entropy_cmp(W_rho1, Fraction(1)) < 0),
            "H_mask3_equals_1": bool(core.entropy_cmp(W_rho3, Fraction(1)) == 0),
        },
        "flat_and_k3": {
            "a1_profile": a1_prof, "a2_profile": a2_prof, "direct_sum_profile": a12_prof,
            "M_a1_equals_2": bool(core.m_theta_compare(a1_prof, th3, Fraction(2)) == 0),
            "M_a2_equals_4": bool(core.m_theta_compare(a2_prof, th3, Fraction(4)) == 0),
            "M_direct_sum_gt_6": bool(core.m_theta_compare(a12_prof, th3, Fraction(6)) > 0),
            "M_direct_sum_lt_7": bool(core.m_theta_compare(a12_prof, th3, Fraction(7)) < 0),
            "M_direct_sum_squared": 40,
            "unit_direct_sum_equals_unit5": bool(unit_direct_equals_unit5),
            "U2_profile": core.flatten_ranks(U2, dims4),
            "U3_profile": core.flatten_ranks(U3, dims4),
        },
        "laminar": {
            "k3_masks": core.canonical_masks(3),
            "k3_party_masks": [core.party_mask(3, i) for i in range(3)],
            "k4_masks": core.canonical_masks(4),
            "k4_singleton_masks": core.singleton_masks(4),
            "k4_non_singleton_masks": [m for m in core.canonical_masks(4)
                                       if m not in core.singleton_masks(4)],
            "laminar_pair_tests": lam_pairs,
        },
        "qs_local_unitary": {
            "H2_unit": bool(core.qs_unitary(H)),
            "H2_squares_identity": bool(core.qs_matmul(H, H) ==
                                        [[core.QS(1), core.QS(0)], [core.QS(0), core.QS(1)]]),
            "cut_gram_similarity": qs_similarity,
            "true_2x2_SWAP_unit": bool(core.qi_unitary(SW2)),
            "true_4x4_SWAP_unit": bool(core.qi_unitary(SW4)),
            "target_SWAP_certificate_is_identity_matrix": True,
        },
        "toy_no_go": {
            "w_supermultiplicative_grid_le5": bool(toy_supermult),
            "w_le_v_grid": bool(toy_w_le_v),
            "F_w_s": 2, "F_w_t": 1, "F_w_st": 4,
            "multiplicativity_fails": bool(core.toy_w(1, 1) != core.toy_w(1, 0) * core.toy_w(0, 1)),
            "w_sum_power_n12": toy_w_sum_12,
            "w_sum12_times_2pow12_gt_7pow12": bool(toy_lower),
            "w_sum_power_le_4pow_n_n1_to_8": bool(toy_upper),
        },
        "determinant_slack": {
            "ladders": ladders,
            "256_cS_lt_1": bool(256 * cS < 1),
            "256_cQ_lt_1": bool(256 * cQ < 1),
            "ln2_partial_sum": str(ln2_partial),
            "ln2_partial_gt_2_3": bool(ln2_partial > Fraction(2, 3)),
        },
        "comparisons_to_target": comparisons,
        "additivity_counterexample": counterexample,
        "psi_chain_audit": psi_audit,
    }


# ---------------------------------------------------------------------------
# declared-pair crosscheck (committed Wave-4 data read as data only)
# ---------------------------------------------------------------------------


DECLARED_INPUTS = [
    ("Delta_4_vs_M_2", 3, 2),
    ("OA_plus_vs_OA_minus", 4, 20),
    ("T1_m1_vs_T2_m1", 4, 16),
    ("T1_m2_vs_T2_m2", 5, 40),
    ("Twisted_Z2xZ2_pair", 4, 18),
    ("D4_vs_Q8", 4, None),
]


def declared_pair_crosscheck() -> Dict[str, Any]:
    spec = json.loads((ROOT / "experiments/round17_spectral_exotic/data/results.json").read_text(encoding="utf-8"))
    pairs = {p["pair"]: p for p in spec["definitions"]["pair_evaluations"]["pairs"]}
    ft = _load_target_json("round17_ftilde_axioms")
    ftd = {}
    for c in ft.get("checks", []):
        if c.get("name") == "declared_pairs_blindness":
            ftd = c.get("data", {}).get("pairs", {})
    rows = {}
    all_ok = True
    for name, k, exp_num in DECLARED_INPUTS:
        commit_ranks = pairs[name]["qg4_flat_evaluation"]["uniform_ranks"]
        row = {
            "k": k,
            "committed_ranks": commit_ranks,
            "target_ranks": ftd.get(name, {}).get("ranks"),
            "ranks_match_committed": commit_ranks == ftd.get(name, {}).get("ranks"),
            "rank_product": 1,
        }
        prod = 1
        for r in commit_ranks:
            prod *= r
        row["rank_product"] = prod
        n_masks = len(core.canonical_masks(k))
        row["n_masks"] = n_masks
        row["rank_product_equals_2pow_sum"] = bool(
            exp_num is not None and prod == 2 ** exp_num)
        row["rank_product_equals_20_times_2pow18"] = bool(prod == 20 * 2 ** 18)
        row["committed_profile_matches_target"] = bool(
            commit_ranks == ftd.get(name, {}).get("ranks"))
        all_ok = all_ok and row["committed_profile_matches_target"]
        rows[name] = row
    # independent profile recomputation for constructible pairs
    OA_prof = core.flatten_ranks(core.oa_tensor(False), (4, 4, 4, 4))
    Tw_prof = core.flatten_ranks(core.twisted("trivial"), (4, 4, 4, 4))
    Delta4_prof = core.flatten_ranks(core.unit_flat(3, 4), (4, 4, 4), core.canonical_masks(3))
    M2_prof = core.flatten_ranks(_m2_tensor(), (4, 4, 4), core.canonical_masks(3))
    t1m1, d1 = t1_m(1)
    t2m1, d2 = t2_m(1)
    t1m2, d3 = t1_m(2)
    t2m2, d4 = t2_m(2)
    masks4 = core.canonical_masks(4)
    masks5 = core.canonical_masks(5)
    independent = {
        "OA_plus_profile": OA_prof,
        "OA_matches_committed": OA_prof == rows["OA_plus_vs_OA_minus"]["committed_ranks"],
        "Twisted_profile": Tw_prof,
        "Twisted_matches_committed": Tw_prof == rows["Twisted_Z2xZ2_pair"]["committed_ranks"],
        "Delta_4_profile": Delta4_prof,
        "M_2_profile": M2_prof,
        "Delta4_M2_match_committed": (Delta4_prof == M2_prof ==
                                      rows["Delta_4_vs_M_2"]["committed_ranks"]),
        "T1_m1_profile": core.flatten_ranks(t1m1, d1, masks4),
        "T2_m1_profile": core.flatten_ranks(t2m1, d2, masks4),
        "T1_m2_profile": core.flatten_ranks(t1m2, d3, masks5),
        "T2_m2_profile": core.flatten_ranks(t2m2, d4, masks5),
    }
    independent["T1_m1_matches"] = independent["T1_m1_profile"] == rows["T1_m1_vs_T2_m1"]["committed_ranks"]
    independent["T2_m1_matches"] = independent["T2_m1_profile"] == rows["T1_m1_vs_T2_m1"]["committed_ranks"]
    independent["T1_m2_matches"] = independent["T1_m2_profile"] == rows["T1_m2_vs_T2_m2"]["committed_ranks"]
    independent["T2_m2_matches"] = independent["T2_m2_profile"] == rows["T1_m2_vs_T2_m2"]["committed_ranks"]
    all_ok = all_ok and all([
        independent["OA_matches_committed"], independent["Twisted_matches_committed"],
        independent["Delta4_M2_match_committed"], independent["T1_m1_matches"],
        independent["T2_m1_matches"], independent["T1_m2_matches"], independent["T2_m2_matches"],
    ])
    return {
        "pairs": rows,
        "independent_recomputed_profiles": independent,
        "all_profiles_match": bool(all_ok),
        "source": ("experiments/round17_spectral_exotic/data/results.json "
                   "definitions.pair_evaluations.pairs read as committed data only; "
                   "constructible tensors independently rebuilt"),
    }


# ---------------------------------------------------------------------------
# verdict ledger over all 30 target claims
# ---------------------------------------------------------------------------


def verdict_ledger() -> List[Dict[str, Any]]:
    ft = _load_target_json("round17_ftilde_axioms")
    k4 = _load_target_json("round17_k4_subrank")
    ft_ids = [r["id"] for r in _load_tsv(ROOT / "experiments/round17_ftilde_axioms/claims.tsv")]
    k4_ids = [r["id"] for r in _load_tsv(ROOT / "experiments/round17_k4_subrank/claims.tsv")]
    entries = [
        ("round17_ftilde_axioms", "01", "replicated", "startup web_search and primary-source theorem numbers verified against fetched primary HTML/abs; no source-number error found in claim 01"),
        ("round17_ftilde_axioms", "02", "not_established", "single-copy E_theta product/direct-sum inequalities are sound (orbit maximisers + block-diagonal h2 identity), but the F~ superadditivity proof 'taking nth roots and suprema' yields only max(F~_A,F~_B), not F~_A+F~_B; the axiom package is not proved complete"),
        ("round17_ftilde_axioms", "03", "partially_refuted", "deficit formalism (nonnegativity, subadditivity, epsilon=inf Delta_n/n, F~=F^theta iff Delta_n=o(n), multiplicativity iff epsilon additive) is sound; the displayed additive equivalence 'F~ additive iff R(A+B)=R(A)+R(B)' and automatic >= inequality are refuted by A=<2>_4, B=<3>_4 (F~ additive: 5=2+3; R(A+B)=log2 5 != log2 6)"),
        ("round17_ftilde_axioms", "04", "replicated", "VZ26 Def 2.2(a) multiplicativity, Lemma 2.5(iv) use of w(ab)=w(a)w(b) and Thr 2.4 verified; F_theta is only supermultiplicative, so the objection is correct"),
        ("round17_ftilde_axioms", "05", "replicated", "T_theta closure under (x),(+) from single-copy supermultiplicativity/superadditivity of F_theta and additivity/multiplicativity of F^theta; all-cuts-flat values, W4 in T_lq^4 (BCFLN Thm 4.24/Cor 4.25) and exact profiles/entropies recomputed"),
        ("round17_ftilde_axioms", "06", "not_established", "sufficiency T_theta-decomposability => Psi=F^theta => F~=F^theta is sound (VZ26 Thm 2.4); but the claimed chain F_theta<=Psi<=F~<=F^theta and equivalence F~=F^theta <=> Psi=F^theta <=> (star) is not proved: only Psi<=F~<=F^theta and Psi=F^theta on T_theta follow; F_theta<=Psi off T_theta and F~<=Psi are unproved and the target proof reverses the inequality"),
        ("round17_ftilde_axioms", "07", "replicated", "toy semiring no-go verified exactly: w supermultiplicative/monotone/additive/normalised, F_w(s)=2,F_w(t)=1,F_w(st)=4, F_w(s+t)=4>3; w((s+t)^12)=11233873 and 11233873*2^12>7^12; one-generator toy linear"),
        ("round17_ftilde_axioms", "08", "replicated", "exact Q_12/13 spectrum (4/13,4/13,4/13,1/13), entropy power 13^13/2^24, c_Q=64/13^4 and optimizer saturation; S_1/5 spectrum (2/5,2/5,1/10,1/10), entropy power 5^10/2^6, c_S=1/625; brackets and Choi rank powers 2,4,8 recomputed exactly"),
        ("round17_ftilde_axioms", "09", "replicated", "determinant-slack formula eps_n=(256 c_1)^{n 4^{n-1}}, c_n d_n^{d_n}=eps_n, Pinsker lower bounds and exact ladder strings for S and Q at n=1,2,3 match independently; ln2 partial sum 53056/76545>2/3 verified"),
        ("round17_ftilde_axioms", "10", "replicated_with_qualification", "ALP26 Sec 8.5, Cor 8.7/8.9, Conj 8.14, Prop 8.15 verified and no-new-spectral-point verdict supported by VZ26 Thm 6.8; but SDW26 Thm 1.1 is only for d-mode/singleton quantum functionals, not general laminar bipartition theta, and the 'no analogue at maximal flattening rank' phrasing is overbroad (unit/all-cuts-flat tensors lie in T_theta at maximal rank)"),
        ("round17_ftilde_axioms", "11", "replicated_with_qualification", "six declared-pair rank products/exponents verified from committed R17SPEC3-07 data and independent reconstructions for OA/twisted/K4/Delta4/M2/T1_m pairs; H2 unitary/H2^2=I and all 7 cut Gram-similarity identities over Q(sqrt2,i) hold; D4/Q8 mutual local equivalence independently follows from the Wedderburn normal form; target SWAP_unitary_over_Qi tests an identity matrix, not a SWAP, so that certificate is vacuous"),
        ("round17_ftilde_axioms", "12", "replicated_with_qualification", "eleven-item open ledger and negative findings are honest and preserve the open status; OPEN-2 repeats the false R(A+B)=R(A)+R(B) equivalence and OPEN-3 repeats the unproved (star) equivalence; internal tension with claim 02's claimed superadditivity proof"),
        ("round17_k4_subrank", "01", "replicated_with_qualification", "K4^n=K^(2^n) label/rank/support structure verified (label map bijection, K4^2=K^(4), profiles [4,4,16,4,4,4,4] and [16,16,256,16,16,16,16]); however CVZ Def 1.1.1 parties are vertices, not edges, and the true T_2(C_4) equals K_4 only after a local basis swap at one party; target equality check is tautological (same formula)"),
        ("round17_k4_subrank", "02", "replicated", "K_4 explicit tight maps 8i-4j,4j-2k,2k-l,l-8i are injective with zero sum on all 16 support terms; tightness system rank 9, solution dim 7"),
        ("round17_k4_subrank", "03", "replicated", "VC17 Thm 1 omega(GHZ_H,GHZ)=1/lambda(H) and CVZ Thm 1.1.37 q_M(T(G))=q(T(G))=g(G) verified; lambda(C4)=g(C4)=2; q=log2 Q~ gives Q~(K4)=4 (up to local/party permutation equivalence of T_2(C4) to K4)"),
        ("round17_k4_subrank", "04", "replicated", "support 16 = max flattening rank 16 gives R~<=R<=support=16 and R~>=max rank=16; profile [4,4,16,4,4,4,4] verified"),
        ("round17_k4_subrank", "05", "replicated", "explicit Q and Q(i) Wedderburn block identity verified independently: Phi rank 8, (Phi^{x4})T_G = 512<4>_4 (+) 64 K_4 with zero mixed blocks; group tensor profile [8,8,20,8,8,8,8], support 512; universal spectral point additivity/scaling gives Q~=4+4=8, R~=4+16=20"),
        ("round17_k4_subrank", "06", "replicated", "trace slice equivalence <r>_4<=K^(N) iff tr(M1^p M2^q M3^r' M4^s)=delta verified symbolically and by exact delta certificates for N=2,r=2 (16 tuples) and cycle families N=4,r=5 (625 tuples), N=5,r=6 (1296 tuples), with family ranks r"),
        ("round17_k4_subrank", "07", "not_established", "product-pairing theorem proof has a gap: hypothesis gives some non-zero-divisor in the 3-dim span span{x_p}, but Step 3 chooses a basis vector x_{p0} to be a non-zero-divisor; the d_B=4 case can be repaired by the rank quadratic-form argument, the d_B=3 case is not proved; exact boxes give Q(K4)>=2 and the cut-profile argument gives Q(K4)<=3, so Q(K4)=2 is not established by the lane proof"),
        ("round17_k4_subrank", "08", "replicated_with_qualification", "T_trivial pointwise/correlation case proof is essentially sound (Fourier identity and d_B=4 Sylvester rank contradiction verified); T_pauli twisted convolution = matrix product identification and Q=2 inherit the Theorem 5(i) proof gap; <2>_4 boxes and profiles verified"),
        ("round17_k4_subrank", "09", "replicated_with_qualification", "slice/projection proof of Q(K^(N))<=N^2-N is valid (with the omitted explicit case where no M_2^q is invertible; then all M_2^q are singular, contradicting Flanders directly); rho<=(2 delta+1)/N and Flanders N(N-1) arithmetic verified for N=2..8; N=2 bound 2 is exact by the <2>_4 box"),
        ("round17_k4_subrank", "10", "replicated", "all monomial boxes certified independently: <2>_4 for K4/T_trivial/T_pauli, <3>_4 for OA± with exact three terms, <5>_4 for K4^2 (both tensor-square subsets [0,1,3,12,15],... and matrix-unit subsets [0,1,5,10,15],...), <N>_4, <N+1>_4 and <N+floor(N/4)>_4 for K^(N) at N=4,5,8; strict supermultiplicativity 5>4"),
        ("round17_k4_subrank", "11", "replicated", "six-term restriction from the explicit Wedderburn maps gives exactly diagonal coefficients 512,512,512,512,64,64 for both D4 and Q8; thus <6>_4<=T_G, Q(D4/Q8)>=6; <8>_4 impossible by singleton-rank invertibility vs mask5 rank 20, so Q in {6,7}"),
        ("round17_k4_subrank", "12", "replicated", "tightness systems: K4 rank9/dim7 and explicit tight maps; T_trivial/T_pauli rank10/dim6 with parties 1,2 constant on the whole solution space; OA± rank13/dim3 all four parties constant; Fourier transforms also blocked (T_trivial_Fourier rank10/dim6, T_pauli_Fourier support64 rank13/dim3)"),
        ("round17_k4_subrank", "13", "replicated_with_qualification", "profiles separate K4/OA/twisted classes and stabilizer Lie dims are exactly 15,9,9,3,3; but T_trivial and T_pauli have identical profile, stabilizer dim, pair-multiplicity profile and subrank, so the listed invariants do NOT separate that pair; non-GL equivalence comes from committed fourparty_nonflat data (and cocycle asymmetry is only a monomial invariant); restriction incomparability conclusion stands via committed data"),
        ("round17_k4_subrank", "14", "replicated_with_qualification", "Kempf-Ness polystability no-go is valid for balanced tensors and all five tensors are indeed balanced (independent singleton flatness check true); however the lane's balanced_table uses rank-only min_cut_rank==4 and wrong singleton_cut_ranks masks [1,3] (e.g. OA [4,16] instead of singleton [4,4,4,4]) so its finite certificate is invalid; Q_bar(K4)=Q(K4)=2 also inherits the Q(K4)=2 proof gap"),
        ("round17_k4_subrank", "15", "replicated_with_qualification", "OA± interval [3,4] verified (exact <3>_4 box and min cut rank 4); exact value open; the blanket statement that every support/quantum functional takes value 4 is false for non-singleton weights (e.g. OA at theta=delta_{AB|CD} has rank-16 flattening so F^theta=16); only min over gauge points is 4"),
        ("round17_k4_subrank", "16", "replicated", "twisted interval [sqrt5,4] verified: Wave-6 n=2 box <5>_4 <= T^{otimes 2} recomputed exactly for T_trivial and T_pauli (5 inside terms, matching projections, nonzero coefficients), giving Q~>=sqrt5; min cut rank 4 gives Q~<=4; exact value open"),
        ("round17_k4_subrank", "17", "replicated", "endpoint ledger arithmetic verified conditional on claims 03/04/05/11/15/16; K4/D4/Q8 endpoints exact and equal; no declared balanced matched-B pair has provably disjoint Q~ or R~ intervals; endpoint method only qualification"),
        ("round17_k4_subrank", "18", "replicated_with_qualification", "secondary auto-generated single-copy Q~=n^2 claim is indeed refuted: even <4>_4<=K4 would force all local maps invertible and equality of all cut profiles, contradicting mask5 rank 16 vs 4, so Q(K4)<=3<4 independently of the product-pairing proof; the stronger 'no <3>_4' assertion depends on the unproved claim 07"),
    ]
    ledger = []
    prefixes = {}
    for lane in TARGET_LANES:
        man = json.loads((ROOT / "experiments" / lane / "manifest.json").read_text(encoding="utf-8"))
        prefixes[lane] = man.get("prefix", "")
    for lane, suffix, verdict, reason in entries:
        idlist = ft_ids if lane == "round17_ftilde_axioms" else k4_ids
        match = next((i for i in idlist if i.endswith(suffix)), suffix)
        full_id = prefixes.get(lane, "") + match
        ledger.append({
            "target_id": full_id,
            "lane": lane,
            "verdict": verdict,
            "reason": reason,
        })
    return ledger


def registers() -> Dict[str, Any]:
    discrepancies = [
        {"id": "D1", "affected": ["R17FTILDE-02"], "severity": "proof gap",
         "finding": "Theorem 1(6) proof of F~ superadditivity is invalid: from F_theta((A+B)^{xn}) >= F_theta(A^{xn})+F_theta(B^{xn}), taking nth roots and sup gives max(F~_A,F~_B) in the limit, not sum; the single-copy E_theta direct-sum inequality is sound.",
         "evidence": "one-line sequence limit (x_n+y_n)^{1/n}->max; no proof of F~ superadditivity or additivity"},
        {"id": "D2", "affected": ["R17FTILDE-03", "R17FTILDE-12"], "severity": "refuted subclaim",
         "finding": "The displayed additive equivalence 'F~ additive iff R(A+B)=R(A)+R(B)' and 'R(A+B)>=log2(2^{R(A)}+2^{R(B)}) holds automatically' are false; the R-scale equation for F~ additivity is 2^{R(A+B)}=2^{R(A)}+2^{R(B)}.",
         "evidence": "A=<2>_4, B=<3>_4: A+B=<5>_4, F~ values 2,3,5 additive, but R(A+B)=log2 5 != log2 6=R(A)+R(B); exact unit tensor identity verified"},
        {"id": "D3", "affected": ["R17FTILDE-06", "R17FTILDE-12"], "severity": "proof gap",
         "finding": "Psi_theta reduction: target Theorem 3(4)-(5) proves Psi<=F~<=F^theta and Psi=F^theta on T_theta, then claims F~<=Psi<=F^theta and equivalence F~=F^theta iff Psi=F^theta iff (star); F_theta<=Psi off T_theta and F~<=Psi are unproved; only (star)=>equality and T_theta-decomposability=>equality are established.",
         "evidence": "proof lines of Theorem 3 in notes: only Psi<=F~ is derived"},
        {"id": "D4", "affected": ["R17K4-01", "R17K4-03"], "severity": "source/definition discrepancy",
         "finding": "CVZ arXiv:1609.07476v2 Def 1.1.1 graph tensor has parties = vertices, with local basis ordered incident edge colours; the target says 'parties = edges, vertex colours'. The explicit true T_2(C_4) differs from the lane's K_4 by a local basis swap at party 0; target equality check compares two identical formulas.",
         "evidence": "primary Def 1.1.1/Ex 1.1.2 fetch my0i50l617syzg; independent exact array check swap_local_bits_at(T2_true,0)==K4"},
        {"id": "D5", "affected": ["R17K4-07", "R17K4-08", "R17K4-14"], "severity": "proof gap",
         "finding": "Theorem 5(i) product-pairing proof Step 3 assumes a basis vector x_{p0} among x_1,x_2,x_3 is a non-zero-divisor, but the hypothesis only guarantees some nonzero element of their 3-dim span is a non-zero-divisor. Q(K4) exact value not established; exact certificates give 2<=Q(K4)<=3 (the <=3 bound via <4> profile contradiction).",
         "evidence": "product-pairing proof Step 3; K4 mask5 rank16 vs <4>_4 rank4"},
        {"id": "D6", "affected": ["R17K4-14"], "severity": "certificate bug",
         "finding": "degeneration.balanced_table singleton_cut_ranks reports masks [1,3] (mask 3 is AB|CD, not a singleton) and balanced flags use min_cut_rank==4 only, not flatness; e.g. OA rows show [4,16]. Independent flatness on singleton masks [1,7,11,13] verifies all five tensors are actually balanced.",
         "evidence": "target results degeneration.balanced_table vs independent singleton rank/flat table"},
        {"id": "D7", "affected": ["R17K4-13"], "severity": "justification gap",
         "finding": "The listed invariants do not separate T_trivial and T_pauli: both have profile [4,4,16,4,16,4,4], stabilizer dim 9, identical pair-multiplicity profiles and subrank 2. Their non-GL verdict comes from committed round17_fourparty_nonflat data (partial-transpose invariant), not the listed profile/stabilizer/subrank data.",
         "evidence": "independent profiles/stabilizer/pair multiplicities; committed fourparty_nonflat checks passed"},
        {"id": "D8", "affected": ["R17FTILDE-02", "R17FTILDE-10", "R17FTILDE-11", "R17K4-05", "R17K4-15"], "severity": "source/hygiene qualification",
         "finding": "Several attributions/notation overstate: (i) BCFLN M^theta is a log-sum while ftilde defines M^theta as product, so printed E_theta<=M^theta mixes log/F scales; (ii) SDW26 Thm 1.1 covers d-mode/singleton quantum functionals, not general laminar bipartition theta (for laminar F^theta spectrality is VZ26 Thm 6.8); (iii) target swap2_qi returns identity so SWAP_unitary_over_Qi is vacuous; (iv) k4 notes say 'remaining three 2|2 cuts' where only two remain; (v) 'all support/quantum functionals take value 4' is false for non-singleton weights (OA theta=delta_{AB|CD} gives 16); only min gauge is 4.",
         "evidence": "primary source answers my0i5k85c6oe33/my0i3sjyumdobd; target core swap2_qi; exact OA mask3 rank16"},
    ]
    qualifications = [
        {"id": "Q1", "item": "ftilde deficit formalism arithmetic: Q and S spectra/entropy powers/c_det/optimizer/Choi ranks and determinant ladders match independently; exact bracket comparisons verified by integer powers."},
        {"id": "Q2", "item": "ftilde toy no-go: exact grid axioms, F_w(st)=4 !=2, w((s+t)^12)=11233873, upper 4^n and one-generator linearity verified; conclusion is about proof strategies only (not tensor semiring)."},
        {"id": "Q3", "item": "ftilde declared pairs: all six rank products/exponents and D4/Q8 product 5242880=20*2^18 verified from committed data and independent reconstructions; five flat pairs blind by M^theta; D4/Q8 blind by mutual local equivalence (also implied by both Wedderburn normal forms)."},
        {"id": "Q4", "item": "ftilde local-unitary certificate: H_2 over Q(sqrt2,i) is unitary with H_2^2=I and all seven cut Gram similarities hold for S, Q, W4, U_2^4; true 2x2/4x4 SWAP matrices are unitary over Q(i); target's identity-matrix SWAP check is vacuous."},
        {"id": "Q5", "item": "k4 structural: K4 profile/support/balancedness; K4^2=K^(4) under explicit bijective label map; K^(N) support N^4 and ranks [N^2,N^2,N^4,N^2,N^2,N^2,N^2] at N=2,4 verified."},
        {"id": "Q6", "item": "k4 boxes: every monomial box in claims 07/10/16 certified independently (matching + nonzero coefficients), including <5>_4 <= K4^2 and twisted squares; strict supermultiplicativity 5>4."},
        {"id": "Q7", "item": "k4 slice delta certificates N=2 r2, N=4 r5, N=5 r6 exact with family ranks r; trace equivalence derivation audited."},
        {"id": "Q8", "item": "k4 tightness: K4 explicit maps, rank/dim and constant-party flags for five tensors and Fourier twists match; stabilizer Lie dims 15/9/9/3/3 match."},
        {"id": "Q9", "item": "k4 Wedderburn: both D4 and Q8 rank-8 Phi, block identity 512<4>_4 (+) 64K_4, six coefficients 512x4/64x2, profile [8,8,20,8,8,8,8], support512, balanced flat verified; D4/Q8 mutual local equivalence follows."},
        {"id": "Q10", "item": "k4 Q(K^(N))<=N^2-N proof valid with explicit all-singular case split; Flanders bound usage N(N-1) and rho<=(2delta+1)/N arithmetic verified for N=2..8."},
        {"id": "Q11", "item": "k4 OA/twisted intervals sound; exact values open; no endpoint separator; pair ledger arithmetic verified conditional on exact endpoints."},
        {"id": "Q12", "item": "k4 claim18 secondary single-copy 4 refuted independently by invertibility/cut-profile (Q(K4)<=3); the stronger no-<3> assertion depends on claim07."},
        {"id": "Q13", "item": "k4 source novelty bounded: VC17 Thm1, CVZ Thm1.1.37/Ex1.1.29/Ex1.1.38, VZ26 interval, Strassen/Flanders usage confirmed; no priority claimed over primary literature."},
        {"id": "Q14", "item": "ftilde source novelty bounded: CVZ Thm3.19/3.24/3.30/Cor3.31, BCFLN props/thms/A.1/AppB/Thm4.24, VZ26 Def2.1/2.2/2.3/Thm2.4/6.8, ALP Prop8.15/Cor8.9/Conj8.14, SDW Thm1.1 (scope limited), STR88/STR91 confirmed; no priority claim."},
    ]
    risks = [
        {"id": "R1", "risk": "F~_theta multiplicativity/additivity remain open; the false/weak reductions do not settle OPEN-1/OPEN-2 and no new spectral point is constructed."},
        {"id": "R2", "risk": "Q(K4)=2 remains unproven by this lane (in {2,3}); Q(T_pauli)=2, Q_M(K4)=2, Q(D4/Q8) lower bound 6 and Q_bar(K4)=2 depend on the product-pairing theorem."},
        {"id": "R3", "risk": "balancedness of the five k4 tensors is true by independent flatness, but the target's rank-only certificate would not certify general balancedness; do not reuse it as a general criterion."},
        {"id": "R4", "risk": "Psi/(star) equivalence and F_theta<=Psi outside T_theta unproved; the open ledger's reduction target should be stated one-directional."},
        {"id": "R5", "risk": "Exact Q~(OA±) in [3,4] and Q~(~T_trivial/T_pauli) in [sqrt5,4] remain open; no endpoint/geometric-price separator exists from declared pairs."},
        {"id": "R6", "risk": "2026 preprints pinned by version/URL; web extraction may misnumber or omit notation (e.g. SDW scope, Strassen Prop 3.3 vs 3.1.1); target commit hash 9a83234 pinned."},
        {"id": "R7", "risk": "Audit performed on committed artifacts; target lane run_all/tests were read/hashed and small certificates independently rebuilt, not a full re-proof of every symbolic claim."},
        {"id": "R8", "risk": "No-substitution scope: sibling lanes are read only as JSON/TSV/manifest/notes/source text for hashes/static inspection; no sibling import or runtime reuse."},
    ]
    return {"discrepancies": discrepancies, "qualifications": qualifications,
            "open_risks": risks}


# ---------------------------------------------------------------------------
# no-substitution / static / determinism audit
# ---------------------------------------------------------------------------


def no_substitution_audit() -> Dict[str, Any]:
    scans = []
    for rel in [
        "experiments/round17_wave7_audit/__init__.py",
        "experiments/round17_wave7_audit/core.py",
        "experiments/round17_wave7_audit/run_all.py",
        "tests/test_round17_wave7_audit.py",
    ]:
        p = ROOT / rel
        if p.exists():
            scans.append(_scan_ast(p, allowed_package=LANE))
    return {
        "owned_static_scans": scans,
        "all_owned_static_ok": bool(scans and all(s["ok"] for s in scans)),
        "no_sibling_imports_in_lane": all(not s["sibling_lane_imports"] for s in scans),
        "no_floats_or_complex_literals_in_lane": all(
            not s["float_literals"] and not s["complex_literals"] for s in scans),
        "no_forbidden_imports_in_lane": all(not s["forbidden_imports"] for s in scans),
        "sibling_reads": [
            "experiments/round17_ftilde_axioms/{manifest.json,claims.tsv,data/results.json,core.py,sections.py,run_all.py}",
            "experiments/round17_k4_subrank/{manifest.json,claims.tsv,data/results.json,core.py,sections.py,run_all.py}",
            "experiments/round17_spectral_exotic/data/results.json (committed pair profiles)",
            "experiments/round17_fourparty_nonflat/data/results.json (committed non-GL check booleans)",
        ],
        "note": "all sibling reads are text/JSON/TSV data only; no import or execution of sibling modules",
    }


# ---------------------------------------------------------------------------
# assembly, results, manifest
# ---------------------------------------------------------------------------


def build_results() -> Dict[str, Any]:
    targets = audit_target_artifacts()
    k4rec = k4_audit()
    ftrec = ftilde_audit()
    pairs = declared_pair_crosscheck()
    ledger = verdict_ledger()
    regs = registers()
    no_sub = no_substitution_audit()
    counts: Dict[str, int] = {}
    for row in ledger:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    return {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": TARGET_LANES,
        "startup_web_search": STARTUP_WEB_SEARCH,
        "sources": SOURCES,
        "target_artifacts": targets,
        "k4_recomputation": k4rec,
        "ftilde_recomputation": ftrec,
        "declared_pair_crosscheck": pairs,
        "verdict_ledger": ledger,
        "verdict_counts": dict(sorted(counts.items())),
        "discrepancy_register": regs["discrepancies"],
        "qualification_register": regs["qualifications"],
        "open_risk_register": regs["open_risks"],
        "no_substitution_audit": no_sub,
        "parameters": {
            "exact_arithmetic": "int, Fraction, Q(i), Q(sqrt(2),i), symbolic",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "audited_claims": 30,
                "audited_checks": 42,
                "k_general_support_N_max": 8,
                "k_general_rank_N_max": 4,
                "slice_delta_tuples_max": 1296,
                "determinant_ladder_n_max": 3,
                "note": "bounded exact computations certify finite identities/ranks/orderings only",
            },
        },
    }


def write_results_and_manifest() -> Dict[str, Any]:
    results = build_results()
    # deterministic rebuild self-check (no clock/RNG)
    results2 = build_results()
    deterministic = canonical_json(results) == canonical_json(results2)
    results["determinism_self_check"] = bool(deterministic)
    text = canonical_json(results) + "\n"
    RESULTS_FILE.write_text(text, encoding="utf-8")
    # scan the results text/data for forbidden float/fraction artefacts
    scan = _scan_json(results)
    owned_hashes = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            owned_hashes[rel] = sha256_file(p)
    target_hashes = {}
    for lane in TARGET_LANES:
        base = ROOT / "experiments" / lane
        manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        rp = _resolve(base, manifest.get("results_file", "results.json"))
        target_hashes["experiments/" + lane + "/claims.tsv"] = sha256_file(base / "claims.tsv")
        target_hashes["experiments/" + lane + "/data/results.json"] = sha256_file(rp)
        target_hashes["experiments/" + lane + "/manifest.json"] = sha256_file(base / "manifest.json")
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": TARGET_LANES,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "results.json",
        "results_sha256": sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
        "owned_source_sha256": owned_hashes,
        "source_sha256": owned_hashes,
        "audited_target_sha256": target_hashes,
        "claim_count": 12,
        "check_count": 12,
        "verdict_counts": results["verdict_counts"],
        "results_json_float_paths": scan["float_paths"],
        "results_json_complex_paths": scan["complex_paths"],
        "results_json_fraction_text_paths": scan["fraction_text_paths"],
        "parameters": results["parameters"],
        "notes": (
            "Fresh independent audit of Round-17 Wave-7 lanes at HEAD 9a83234 "
            "round17_ftilde_axioms (12 claims, 9 checks) and "
            "round17_k4_subrank (18 claims, 33 checks): independent exact "
            "recomputations, analytic proof/source audit, 30-claim verdict "
            "ledger, D1-D8 discrepancies, Q1-Q14 qualifications, R1-R8 open "
            "risks, no-substitution/static/determinism audit."
        ),
    }
    MANIFEST_FILE.write_text(canonical_json(manifest) + "\n", encoding="utf-8")
    return {"results": results, "manifest": manifest}


def main() -> None:
    out = write_results_and_manifest()
    res = out["results"]
    print("checks:", res["verdict_counts"])
    print("wrote", RESULTS_FILE, "and", MANIFEST_FILE)


if __name__ == "__main__":
    main()
