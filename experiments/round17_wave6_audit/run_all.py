"""Deterministic runner for the Round-17 Wave-6 audit lane `round17_wave6_audit`.

Usage from repo root:
    python3 -m experiments.round17_wave6_audit.run_all

Writes ``results.json`` (canonical JSON: sorted keys, 2-space indent, trailing
newline) and ``manifest.json`` with SHA-256 hashes of results and of all owned
lane sources, plus hashes of the audited target artifacts.  Sibling lanes are
read as committed JSON/TSV/manifest/notes/source text data only (never
imported).  No floating point, randomness or wall clock.
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
LANE = "round17_wave6_audit"
OWNER = "round17-wave6-audit"
PREFIX = "R17W6AUD-"
ROUND = 17
AUDITED_HEAD = "4a9585b"
COMMAND = "python3 -m experiments.round17_wave6_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_wave6_audit.py"

TARGET_LANES = ["round17_endpoint_exact", "round17_spectral_status"]
TASK_COUNTS = {"round17_endpoint_exact": {"claims": 16, "checks": 14},
               "round17_spectral_status": {"claims": 10, "checks": 10}}

OWNED_SOURCES = [
    "experiments/round17_wave6_audit/__init__.py",
    "experiments/round17_wave6_audit/core.py",
    "experiments/round17_wave6_audit/run_all.py",
    "experiments/round17_wave6_audit/claims.tsv",
    "experiments/round17_wave6_audit/notes.md",
    "tests/test_round17_wave6_audit.py",
]

RESULTS_FILE = LANE_DIR / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

STARTUP_WEB_SEARCH = {
    "performed": "yes",
    "date": "2026-12-23",
    "provider": "openai",
    "response_ids": ["my0gcljtko67au", "my0gcpyusbc89s"],
    "queries": [
        "CVZ 1709.07851 asymptotic spectrum quantum functionals version 3",
        "arXiv 2611.34664 asymptotic spectrum tensors connected",
        "arXiv 2604.18283 quantum functionals higher-order tensors",
        "arXiv 2212.01668 asymptotic subrank W state Christandl Gesmundo Zuiddam",
        "arXiv 2601.21553 support functionals asymptotic spectrum",
        "arXiv 2604.01386 tensors asymptotic spectrum",
        "arXiv 2605.21738 Alman Li asymptotic rank Coppersmith Winograd",
        "Strassen 1988 relative bilinear complexity asymptotic spectrum Prop 3.3 Cor 6.6",
    ],
    "result": (
        "startup verification before any lane edit: 1709.07851v3 = Universal points in "
        "the asymptotic spectrum of tensors (CVZ, JAMS 36(1) 2023 31-79); 2611.34664 = "
        "The asymptotic spectrum of tensors is connected (VZ26); 2604.18283 = On quantum "
        "functionals for higher-order tensors (BCFLN); 2212.01668 = A Gap in the Subrank "
        "of Tensors (CGZ, SIAM J. Matrix Anal. Appl.); 2601.21553 = Strassen's support "
        "functionals coincide with the quantum functionals (SDW26, v2 2 Oct 2026, FOCS 2026); "
        "2604.01386 = The edge of the asymptotic spectrum of tensors (ALP26); 2605.21738 = "
        "Asymptotic Rank Speedup Theorems, Revisited (Alman-Li, CCC 2026 LIPIcs vol. 383)."
    ),
}

ADDITIONAL_SEARCHES = [
    {
        "response_ids": ["my0gi3nt6stkia"],
        "purpose": "verify ALP26 2604.01386 Prop 1.9 / Thm 3.22 / Cor 8.7, Alman-Li 2605.21738 Thms 1.2-1.3, SDW26 2601.21553 Thm 1.1",
        "confirmed": (
            "SDW26 v2 abs page exists (v2 2 Oct 2026, accepted FOCS 2026); web summary "
            "misnumbered Alman-Li Theorem 1.2 in one snippet; primary HTML subsequently "
            "fetched and checked (see fetches). ALP26 Prop 1.9 is informal with Thm 3.22 "
            "as formal higher-mode statement; Cor 8.7 verified in primary HTML."
        ),
    },
]

FETCHES = [
    {
        "response_ids": ["my0gffgnyl09cq"],
        "url": "https://arxiv.org/html/1709.07851v3",
        "confirmed": (
            "CVZ23: Theorem 1.1 spectral theorem; Proposition 1.6 Q~=min phi, R~=max phi; "
            "Example 1.4 gauge points; Theorem 3.19 lower quantum functionals superadditive/"
            "supermultiplicative and monotone under degeneration; Theorem 3.30 and Corollary "
            "3.31 singleton quantum functionals universal spectral points; Corollary 5.7 "
            "asymptotic slice rank minimum; F^theta=2^{E^theta} definitions."
        ),
    },
    {
        "response_ids": ["my0gd6u4kt6clo"],
        "url": "https://arxiv.org/html/2212.01668v2",
        "confirmed": (
            "CGZ22: Section 1.2 states W_k^{boxtimes N} subrank growth c_k^{N-o(N)} with "
            "c_k=k/(k-1)^{(k-1)/k}=2^{h(1/k)} (citing Strassen 1991); k=4 value "
            "c_4 approx 1.75477; no numbered theorem for this formula (prose in Section 1)."
        ),
    },
    {
        "response_ids": ["my0ghonf69omva", "my0gi85e2xt9uv"],
        "urls": ["https://arxiv.org/abs/2601.21553",
                 "https://arxiv.org/html/2601.21553v2"],
        "confirmed": (
            "SDW26 v2: Theorem I.1 (PDF Theorem 1.1) proves F_theta(t)=zeta^theta(t) for "
            "every complex tensor t and every theta in Theta=P([d]); it concerns the "
            "upper support functional, not a regularised lower support functional. "
            "Strassen support functionals are parameterised by probability vectors on [d]."
        ),
    },
    {
        "response_ids": ["my0gd62q86h73z"],
        "url": "https://arxiv.org/html/2604.18283v2",
        "confirmed": (
            "BCFLN26: Lemma 2.17; Proposition 3.2 E_theta<=E^theta<=M^theta for laminar "
            "theta; Theorem 3.1; Corollary 3.5 (Kempf-Ness); Proposition 3.8 S_p; "
            "Lemma 3.9 determinant bound; Corollary 3.10; Theorem 3.14; Definition 4.1 "
            "T_lq; Proposition 4.3 extension (text cites Strassen Prop 3.1.1); Theorem 4.24 "
            "W_4 in T_lq; Proposition A.1 Eq. (A.2) exact optimizer; Claim D.3; Appendix B "
            "Q_gamma tightness; S_p and Q_gamma definitions."
        ),
    },
    {
        "response_ids": ["my0gd9g9sy872b"],
        "url": "https://arxiv.org/html/2611.34664v1",
        "confirmed": (
            "VZ26: Theorem 1.1 (=Theorem 3.1) path-connectivity/contractibility and closed "
            "interval [Q~(T),R~(T)]; Theorem 1.3 (=Theorem 2.10); Theorem 1.9 (=Theorem "
            "6.8) laminar upper quantum functionals are spectral points and largest under "
            "rank product bound; Definition 2.3; Theorem 2.4; Proposition 5.1; Theorem "
            "5.4; Corollary 6.12; Proposition 2.15 cites Strassen Prop 3.3 extension; "
            "Section 1 non-multiplicativity of R~ and Q~ with <2,2,2>=<2,1,1>x<1,2,1>x<1,1,2>, "
            "R~(2,2,2)<8, Q~(2,2,2)=4, Q~(2,1,1)=1."
        ),
    },
    {
        "response_ids": ["my0gios6gms5hd"],
        "url": "https://arxiv.org/html/2604.01386v2",
        "confirmed": (
            "ALP26: Proposition 1.9 informal (d>=4 higher-mode spectrum has points beyond "
            "quantum functionals), formal Theorem 3.22 (4-mode T_{p,q}, spectral point "
            "outside quantum functionals even with grouping); Corollary 8.7 edge support "
            "functionals universal over arbitrary fields; Proposition 8.15 regularised "
            "lower support functional tilde zeta_theta equals zeta^theta on edge "
            "Theta(kappa) for 3-mode tensors; Theorem 1.1 edge support universality."
        ),
    },
    {
        "response_ids": ["my0gqkcvyqapa8"],
        "url": "https://arxiv.org/html/2605.21738v2",
        "confirmed": (
            "Alman-Li v2 CCC 2026: Theorem 1.1 asymptotic sum inequality; Theorem 1.2 "
            "([CW90]) R~(cw_2)=3 implies omega=2; Theorem 1.3 R~(cw_2)<3.931 and "
            "R~(cw_q)<q+2-delta_q; Theorem 1.4 general d>=3 bound. Note a web-search "
            "snippet misnumbered Theorem 1.2; primary HTML confirms lane citations."
        ),
    },
]

SOURCES = [
    {"key": "CVZ", "citation": "Christandl-Vrana-Zuiddam, arXiv:1709.07851v3 (26 May 2018); JAMS 36(1) (2023) 31-79, DOI 10.1090/jams/996", "url": "https://arxiv.org/abs/1709.07851", "verified": "Thm 1.1; Prop 1.6; Ex 1.4; Thm 3.19; Thm 3.30/Cor 3.31; Cor 5.7"},
    {"key": "VZ26", "citation": "Vrana-Zuiddam, arXiv:2611.34664v1 (25 Nov 2026)", "url": "https://arxiv.org/abs/2611.34664", "verified": "Thm 1.1/3.1; Thm 1.3/2.10; Thm 1.9/6.8; Def 2.3; Thm 2.4; Prop 5.1; Thm 5.4; Cor 6.12; Prop 2.15; Sec 1"},
    {"key": "BCFLN", "citation": "Botero-Christandl-Fraser-Leigh-Nieuwboer, arXiv:2604.18283v2 (18 Sep 2026)", "url": "https://arxiv.org/abs/2604.18283", "verified": "Lemma 2.17; Prop 3.2; Cor 3.5; Prop 3.8; Lemma 3.9; Cor 3.10; Thm 3.1; Thm 3.14; Def 4.1; Prop 4.3; Thm 4.24; Prop A.1; App B; Claim D.3"},
    {"key": "CGZ", "citation": "Christandl-Gesmundo-Zuiddam, arXiv:2212.01668v2; SIAM J. Matrix Anal. Appl. (2023), DOI 10.1137/22M1543276", "url": "https://arxiv.org/abs/2212.01668", "verified": "Section 1.2 prose: c_k=k/(k-1)^{(k-1)/k}=2^{h(1/k)}, Q(W_k^{boxtimes N})=c_k^{N-o(N)} (citing Str91)"},
    {"key": "SDW26", "citation": "Sakabe-Dogan-Walter, arXiv:2601.21553v2 (2 Oct 2026, FOCS 2026)", "url": "https://arxiv.org/abs/2601.21553", "verified": "Theorem I.1 (PDF 1.1): F_theta(t)=zeta^theta(t) for complex t and theta in Theta=P([d])"},
    {"key": "ALP26", "citation": "Alman-Li-Pratt, arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026)", "url": "https://arxiv.org/abs/2604.01386", "verified": "Prop 1.9 informal; Thm 3.22; Cor 8.7; Prop 8.15; Thm 1.1"},
    {"key": "AL26", "citation": "Alman-Li, Asymptotic Rank Speedup Theorems, Revisited, arXiv:2605.21738v2 (CCC 2026, LIPIcs vol. 383)", "url": "https://arxiv.org/abs/2605.21738", "verified": "Thm 1.2 (R~(cw_2)=3 => omega=2); Thm 1.3 (R~(cw_2)<3.931); Thm 1.4 general bound"},
    {"key": "STR88", "citation": "Strassen, The asymptotic spectrum of tensors, J. Reine Angew. Math. 384 (1988) 102-152, DOI 10.1515/crll.1988.384.102", "url": "https://doi.org/10.1515/crll.1988.384.102", "verified": "Prop 3.3 extension cited by VZ26 Prop 2.15 (BCFLN Prop 4.3 displays 3.1.1); Thm 3.8, Eq 3.10, Cor 6.6-6.8 cited via CVZ/VZ26; original paywalled, not directly fetched"},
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
    forbidden = [x for x in imports
                 if x.split(".")[0] in forbidden_roots]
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


def _scan_json_no_float(x: Any, path: str = "") -> List[str]:
    bad = []
    if isinstance(x, float) or isinstance(x, complex):
        bad.append(path or "<root>")
    elif isinstance(x, dict):
        for k, v in x.items():
            bad.extend(_scan_json_no_float(v, path + "/" + str(k)))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            bad.extend(_scan_json_no_float(v, path + "/" + str(i)))
    return bad


def audit_target_artifacts() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    allowed_status = {"proved", "independently reproduced", "conjectural",
                      "refuted", "numerically supported"}
    for lane in TARGET_LANES:
        lane_dir = ROOT / "experiments" / lane
        manifest = json.loads((lane_dir / "manifest.json").read_text(encoding="utf-8"))
        results_path = lane_dir / manifest["results_file"]
        results_bytes = results_path.read_bytes()
        results = json.loads(results_bytes.decode("utf-8"))
        results_sha = hashlib.sha256(results_bytes).hexdigest()
        results_ok = (results_sha == manifest["results_sha256"]
                      and len(results_bytes) == manifest["results_bytes"])
        source_hashes = {}
        source_ok = True
        for rel, h in sorted(manifest["source_sha256"].items()):
            p = ROOT / rel
            hh = sha256_file(p) if p.exists() else None
            source_hashes[rel] = {"manifest": h, "actual": hh,
                                  "match": hh == h}
            if hh != h:
                source_ok = False
        # claims.tsv schema
        claims_path = lane_dir / "claims.tsv"
        lines = [ln for ln in claims_path.read_text(encoding="utf-8").splitlines()
                 if ln.strip()]
        header = lines[0].split("\t") if lines else []
        rows = [ln.split("\t") for ln in lines[1:]]
        ids = [r[0] for r in rows if r]
        statuses = [r[2] for r in rows if len(r) > 2]
        schema_ok = (
            len(header) == 9
            and all(len(r) == 9 for r in rows)
            and len(ids) == len(set(ids))
            and all(s in allowed_status for s in statuses)
            and manifest.get("claim_count") == len(rows))
        # static scan of target sources (as text data, never imported)
        scans = []
        for rel in sorted(manifest["source_sha256"].keys()):
            if rel.endswith(".py"):
                scans.append(_scan_ast(ROOT / rel, allowed_package=lane))
        # results static float scan
        bad_floats = _scan_json_no_float(results)
        checks = results.get("checks", [])
        check_count = len(checks) if isinstance(checks, list) else manifest.get("check_count")
        check_ok = all(bool(c.get("ok")) for c in checks) if isinstance(checks, list) else False
        summary = results.get("summary", {})
        out[lane] = {
            "manifest_claim_count": manifest.get("claim_count"),
            "manifest_check_count": manifest.get("check_count"),
            "claims_committed": len(rows),
            "claim_ids_unique": len(ids) == len(set(ids)),
            "claim_ids": ids,
            "statuses": statuses,
            "schema_9_columns_ok": bool(schema_ok),
            "tasking_counts": TASK_COUNTS[lane],
            "counts_match_tasking": (
                len(rows) == TASK_COUNTS[lane]["claims"]
                and check_count == TASK_COUNTS[lane]["checks"]),
            "results_sha256_match": bool(results_ok),
            "results_sha256": results_sha,
            "results_bytes": len(results_bytes),
            "source_hashes_match": bool(source_ok),
            "source_hashes": source_hashes,
            "checks_all_ok": bool(check_ok),
            "check_count": check_count,
            "summary": summary,
            "results_json_float_paths": bad_floats,
            "static_scans": scans,
            "static_ok": all(s["ok"] for s in scans) and not bad_floats,
        }
    return out


def verdict_ledger() -> List[Dict[str, Any]]:
    L: List[Dict[str, Any]] = []

    def add(cid, verdict, reason):
        L.append({"claim": cid, "verdict": verdict, "reason": reason})

    # endpoint_exact 01-16
    add("R17EXACT-01", "replicated",
        "D4/Q8 profiles [8,8,20,8,8,8,8] and support 512 rebuilt; character orthogonality, 2-dim irrep span rank 4, trace identity on all 4096 tuples and unitary F_G/U checked; phi(T_G)=4+phi(K4) gives R~=4+16=20 exact.")
    add("R17EXACT-02", "replicated",
        "Q~(D4)=Q~(Q8)=4+Q~(K4) follows from Wedderburn identity and min/max; K4 <2>_4 box verified (notes subsets and {0,3}^4); min cut rank 4 gives Q~ in [6,8] (target results omits the explicit K4 box record, D7).")
    add("R17EXACT-03", "replicated",
        "K4 support 16, profile [4,4,16,4,4,4,4], max cut rank 16 equals support => R~=16; <2>_4 box and Q~ in [2,4] verified.")
    add("R17EXACT-04", "replicated",
        "Fourier/Wedderburn direct-sum decomposition: unnormalised Phi_G is an algebra isomorphism; regular character decomposition and trace identity sum_rho d_rho chi_rho(g)=8 delta verified for all tuples; scalar removal by local GL gives phi(T_G)=4+phi(K4) for every spectral point.")
    add("R17EXACT-05", "replicated",
        "OA+/OA- support 16, profile [4,16,16,4,16,4,4], <3>_4 box terms (0,2,2,3),(1,0,1,1),(2,1,3,0) certified; <4>_4 impossible via invertibility and 2|2 cut rank 16 vs 4; min cut rank 4 gives Q~<=4 and Q=3.")
    add("R17EXACT-06", "partially_refuted",
        "Packing clause 'every monomial box restriction has r<=2^n' and its translate-disjoint proof are FALSE (D1): exact n=2 counterexample r=5 on T_trivial^{x2} and T_pauli^{x2} with subsets X=[0,1,2,4,8], Y=[0,6,9,14,13], W=[0,7,11,10,5]; r^2=25>16. Other clauses (Q~ in [2,4], R~=16, single-copy Q in {2,3}, n=1 max 2) verified; the counterexample sharpens Q~>=sqrt(5)>2.")
    add("R17EXACT-07", "replicated",
        "T_rect/T_rect_conj profile [2,2,4,2,4,2,2], support 4, max cut rank 4 => R~=4; no <2>_4 restriction by invertibility/cut-rank-4 contradiction => Q=1, Q~<=2; W4 degeneration sharpens lower bound.")
    add("R17EXACT-08", "replicated",
        "CGZ Section 1 prose verified: c_n=n/(n-1)^{(n-1)/n}=2^{h(1/n)}, Q~(W_n)=c_n (citing Strassen 1991); n=4 bracket 7/4<4/3^{3/4}<9/5 certified by 7^4*27<256^2 and 9^4*27>5^4*256.")
    add("R17EXACT-09", "replicated",
        "Exact Q(i)((eps)) polynomial degeneration recomputed for both conjugates: T0=0; T1 coefficients -i,-i,-2-i,-2-i (T_rect) and i,i,-2+i,-2+i (conj); diagonal scaling to W4 exact; both T_rect and conj degenerate to W4; Q~(T)>=4/3^{3/4}>1.")
    add("R17EXACT-10", "replicated_with_qualification",
        "GIT/Kempf-Ness polystability argument valid over C for balanced tensors; T_rect and <2>_4 balanced with distinct cut profiles => <2>_4 not in orbit closure. Stored field git_no_go.T_rect_singleton_ranks is WRONG ([2,2,4,2] = ranks[:4]) though prose is true (D2). External GIT theorem not proved in lane.")
    add("R17EXACT-11", "replicated",
        "Exhaustive n=1 monomial box search reproduced maxima: T_trivial 2, T_pauli 2, OA+ 3, OA- 3, K4 2, T_rect 1.")
    add("R17EXACT-12", "replicated",
        "All seven declared-pair intervals intersect and no unconditional Q~/R~ difference is proved; D4/Q8 R~=20 exact and Wedderburn equality; others inherit open omega>2 or R~(U3)>3; no separator produced (scope caveat on exotic ALP points retained).")
    add("R17EXACT-13", "replicated_with_qualification",
        "Reductions verified as conditional equivalences: Delta4/M2 iff omega>2; Delta3/U3 iff R~(U3)>3 uses U3=cw2 (committed report_round17) and Alman-Li Thm 1.2 R~(cw2)=3=>omega=2; T1_m/T2_m difference implies omega>2. Not self-contained in lane; all open.")
    add("R17EXACT-14", "replicated_with_qualification",
        "Flat evaluation on all-cuts-flat declared tensors gives singleton/grouped rank-product values; exact profiles rebuilt for OA/twisted/T1/T2/D4/Q8; wording about 'every singleton quantum functional has value 4' is loose for non-equal local dims (covered by flat-entropy product clause).")
    add("R17EXACT-15", "replicated",
        "Open ledger entries remain open; audit counterexample (D1) sharpens the T_trivial/T_pauli lower bound from 2 to sqrt(5) but exact values/equalities remain open in [sqrt(5),4] (and OA etc unchanged).")
    add("R17EXACT-16", "replicated_with_qualification",
        "Primary sources/theorem numbers mostly verified against fetched HTML/abs: CVZ, VZ26, CGZ Section 1, ALP Prop1.9/Thm3.22, Alman-Li Thm1.2-1.3, BCFLN Thm3.1/3.14. STR88 is paywalled and cited via CVZ/VZ26; CGZ formula is prose not numbered theorem; BCFLN cites Strassen Prop 3.1.1 vs VZ26 Prop 3.3 (D6).")

    # spectral_status 01-10
    add("R17STAT-01", "replicated_with_qualification",
        "Startup/follow-up provenance and most theorem numbers verified (CVZ, BCFLN, VZ26, CGZ, SDW v2, ALP Cor8.7, ALP Prop8.15, Alman-Li, STR88 via VZ26). Two source-scope issues: SDW Thm I.1/1.1 is upper support = quantum functional, not regularised support (D4); BCFLN Prop4.3 cites Strassen 3.1.1 vs VZ26 3.3 (D6).")
    add("R17STAT-02", "replicated",
        "Fekete/superadditivity/boundedness, restriction monotonicity, normalisation, power-homogeneity, sandwich and k=3 certificates recomputed exact; small proofs are sound (power-homogeneity proof line has a harmless index typo, conclusion valid). Only multiplicativity/additivity of F~_theta remain open for k>=4 laminar non-singleton theta.")
    add("R17STAT-03", "replicated_with_qualification",
        "k=3 masks [1,3,5] equal party masks; CVZ Thm3.30/Cor3.31 gives F~_theta=F_theta=F^theta universal spectral point. Qualification: this excludes an upper/lower gap only, not exhaustion of the 3-tensor spectrum by quantum functionals.")
    add("R17STAT-04", "replicated_with_qualification",
        "Choi ranks rank(M^{circ2})^n = 2,4,8 for M=[[1,2],[2,1]], det=-15; M1 rank 1 flat; S probs (2/5,2/5,1/10,1/10). Statement requires 'flat of full rank (d_A d_B)^n': M=[[1,0],[0,1]] is a counterexample to the unqualified iff (D3). GL-orbit diagonal proof is valid; orbit-closure limit step is sketched (R4); S/Q strictness independently certified by determinant bounds and BCFLN Prop 3.8.")
    add("R17STAT-05", "replicated",
        "Exact determinant bounds recomputed: S c=16/10^4=1/625, Q det D=128, ||Q||^2=52, c=128^2/52^4=64/13^4<1/256; Q spectrum (4/13,4/13,4/13,1/13) saturates BCFLN Prop A.1 Eq.(A.2) optimizer with gamma=12/13; 13^13=302875106592253<2^50; F_theta(Q)=13*2^{-24/13}<4=F^theta(Q); S exact value not determined by determinant bound alone.")
    add("R17STAT-06", "replicated",
        "c_n=c_1^{n4^{n-1}} derivation exact; c1<1/256 implies c_n<(1/4^n)^{4^n} for all n; n=1,2 certificates exact; S^2 profile [4,16,4,4,16,4,4], rank16, pairwise product spectrum and exact entropy additivity integer identity verified; limit strictness correctly left open.")
    add("R17STAT-07", "replicated",
        "All seven candidate no-go certificates recomputed: filter entropy monotonicity fail H(4/5,1/5)->H(1/2,1/2); sqrt(40)>6 (40>36); pointwise min/max multiplicativity fails; convex defect -1/4; geometric sqrt12>2+sqrt2 (36>32); sandwich blind on declared pairs.")
    add("R17STAT-08", "replicated_with_qualification",
        "Construction-class verdicts (i)-(v) verified against VZ26/STR88/BCFLN: regularised upper = F^theta, A-good flattening weights = F^theta/singleton points, extension exists nonconstructively, R~ and Q~ not multiplicative, interval closed. Item (vi) misattributes regularised lower support identity to SDW26; correct support is ALP26 Prop 8.15 (3-mode edge) plus SDW26 Thm1.1 for upper support (D4).")
    add("R17STAT-09", "replicated_with_qualification",
        "Declared-pair uniform exponents recomputed exactly (Delta4/M2 4; OA 2^{20/7}; T1/T2 m1 2^{16/7}; m2 2^{8/3}; twisted 2^{18/7}; D4/Q8 5242880^{1/7}>2^{18/7}); T1/T2/OA/twisted/D4/Q8 profiles rebuilt and match; S/Q/W4 profiles and brackets verified; D4/Q8 LU via independent Q(sqrt2,i) unitary F_Q8^dag F_D4. Delta4/M2 profile remains cited committed Wave-4 data.")
    add("R17STAT-10", "replicated",
        "Cyclotomic certificates recomputed: H2 unitary over Q(sqrt2,i), normalised 4x4 DFT and SWAP unitary over Q(i); independent Fourier unitary U=F_Q8^dag F_D4 over Q(sqrt2,i) verified unitary; conjugation invariance argument valid; 9-item open ledger appropriate (with D4/D5 qualifications).")
    return L


def registers() -> Dict[str, Any]:
    discrepancies = [
        {"id": "D1", "severity": "high", "target": "R17EXACT-06 / endpoint notes Theorem D / results.monomial_boxes.packing_lemma",
         "finding": "Monomial box packing bound r<=2^n and r^2<=4^n is false. Exact n=2 counterexample r=5 on T_trivial^{x2} and T_pauli^{x2}: subsets X=[0,1,2,4,8], Y=[0,6,9,14,13], W=[0,7,11,10,5] (S3=S4=W) give exactly 5 inside terms with all four projections size 5; coefficients are +1 / +/-1 and can be rescaled to <5>_4. r^2=25>16=4^2. The proof's claim that a collision a+b=a'+b' lies inside the box is invalid because collision sums may lie outside W; explicit translate collision in a valid r=4 matching shows translate disjointness also fails in general.",
         "consequence": "Packing lemma and 'monomial boxes cannot sharpen Q~ beyond 2' are refuted; Q~(T)^2=Q~(T^{x2})>=Q(T^{x2})>=5, so Q~>=sqrt(5)>2. Everything else in claim 06 (Q~ in [2,4], R~=16, single-copy Q in {2,3}, n=1 max 2) remains valid."},
        {"id": "D2", "severity": "low", "target": "endpoint results.git_no_go.T_rect_singleton_ranks",
         "finding": "Stored field is ranks[:4]=[2,2,4,2] (includes 2|2 mask3 rank4) and is labelled 'T_rect_singleton_ranks' / 'all four singleton cuts flat rank 2'. Actual singleton masks are [1,7,11,13] with ranks [2,2,2,2]; all four are flat. Prose theorem is true; stored certificate field is wrong.",
         "consequence": "No mathematical conclusion changes; data field should be repaired by owner."},
        {"id": "D3", "severity": "moderate", "target": "R17STAT-04 / spectral notes Theorem 4",
         "finding": "The iff 'flatness of an AB|CD marginal of T_M^{xn} iff rank(M^{circ 2})^n=1' omits the full-rank-flat hypothesis d_A d_B)^n. Counterexample M=[[1,0],[0,1]]: T_M=|0000>+|1111> is locally <2>_4, its AB|CD marginal is flat with rank2/probs (1/2,1/2) while rank(M^{circ 2})=2. With the full-rank-flat assumption (max entropy log2(d_A d_B)^n) the GL-orbit diagonal proof is valid.",
         "consequence": "S_{1/5} (M all nonzero, D invertible) and Q_{12/13} applications unaffected; claim wording should add the full-rank qualifier."},
        {"id": "D4", "severity": "moderate", "target": "R17STAT-08(vi) / construction_class_verdicts; R17STAT-01 source table",
         "finding": "Claims 'regularised support functionals zeta~_theta coincide with F^theta=F_theta for singleton theta (SDW26 Thm 1.1)'. SDW26 Thm I.1 (PDF 1.1) proves the upper support functional zeta^theta = F_theta (the singleton quantum functional) for every complex tensor and theta in Theta=P([d]); it does not concern the regularised lower support functional tilde zeta_theta. The regularisation identity tilde zeta_theta=zeta^theta is ALP26 Proposition 8.15 for 3-mode tensors and edge weights theta in Theta(kappa), not cited by the lane.",
         "consequence": "Verdict is qualified; for k>=4 interior singleton weights the regularised lower support identity has no cited proof; 'open for non-singleton theta' is not meaningful for Strassen support functionals, which are parameterised by theta in P([k]) (no non-singleton bipartition parameter)."},
        {"id": "D5", "severity": "low", "target": "spectral notes Section 6 S entropy prose",
         "finding": "Prose writes two_to_entropy_power for S as (5^{10}, 4^8, 10)=(9765625,65536,10); the exact reduced value stored in results.json is (9765625,64,10) (and unreduced is (10^{10},4^8,10)). The prose pair is off by a factor 2^{10}.",
         "consequence": "results.json is correct and bracket 17/10<H_S<9/5 holds; notes prose typo only."},
        {"id": "D6", "severity": "low", "target": "primary sources BCFLN Prop 4.3 vs VZ26 Prop 2.15",
         "finding": "BCFLN Prop 4.3 cites Strassen [Str88, Prop. 3.1.1] for the extension result; VZ26 Prop 2.15 cites Strassen [Str88, Prop. 3.3] for the same theorem. Lanes cite Prop 3.3, corroborated by VZ26.",
         "consequence": "No lane error; source citation discrepancy recorded."},
        {"id": "D7", "severity": "low", "target": "endpoint R17EXACT-02/03 evidence",
         "finding": "Claims 02/03 cite a '<2>_4 <= K_4 box certificate', but endpoint results.json emits no K4 box entry (build_box_restrictions covers only OA/twisted). Notes give subsets [[0,1],[0,3],[0,3],[0,2]], which audit verifies; audit also verifies [[0,3],[0,3],[0,3],[0,3]].",
         "consequence": "Conclusion is true and certified by audit; target results documentation gap."},
        {"id": "D8", "severity": "info", "target": "search summary vs primary HTML (Alman-Li v2)",
         "finding": "One web-search summary misnumbered Alman-Li v2 Theorem 1.2 as the general d>=3 asymptotic-rank bound; primary HTML shows Theorem 1.2 is (CW90) R~(cw_2)=3=>omega=2, Theorem 1.3 is R~(cw_2)<3.931, Theorem 1.4 is the general bound. Lane citations are correct.",
         "consequence": "Source verification note; no lane error."},
    ]
    qualifications = [
        {"id": "Q1", "note": "Wedderburn identity phi(T_G)=4+phi(K4) is proved symbolically over C using Fourier/Wedderburn algebra isomorphism, character orthogonality (checked exactly), trace identity on all 8^4 tuples (checked exactly), and local GL scalar invariance phi(cT)=phi(T). No 4096-entry tensor map is expanded."},
        {"id": "Q2", "note": "R~(K4)=16 uses support size <=16 bound and gauge-point cut rank 16; R~=R=16 exact. Q~(K4) in [2,4] uses <2>_4 box and min cut rank 4."},
        {"id": "Q3", "note": "OA <4>_4 impossibility: local dims equal target dim4; singleton flattening rank 4 forces each local map invertible, which preserves 2|2 cut rank 16 != 4 of <4>_4."},
        {"id": "Q4", "note": "T_rect->W4 degeneration certificate is over Q(i)((eps)) with det A_i=+/-eps; spectral monotonicity under degeneration (CVZ Remark 1.2 / Thm 3.19) gives Q~>=Q~(W4); Q~(W_n) is cited external (CGZ Section 1 prose citing Strassen 1991), not re-proved."},
        {"id": "Q5", "note": "GIT polystability no-go uses external Kempf-Ness; applies over C for balanced tensors; finite certificates only check balance/profiles."},
        {"id": "Q6", "note": "Delta_4/M_2 and Delta_3/U_3 reductions rely on committed report_round17 identification U_3=cw_2 and Alman-Li Thm 1.2; not self-contained in Wave-6 lanes; status remains open."},
        {"id": "Q7", "note": "F~_theta axiom package proof is sound; superadditivity proof uses binomial-tail/epsilon absorption; power-homogeneity proof line has an index typo but conclusion follows by Fekete/subsequence limit; mult/add remain OPEN-1 for k>=4 laminar non-singleton theta."},
        {"id": "Q8", "note": "Spectral Theorem 4 GL-orbit proof is valid; full-rank-flat qualifier required (D3). Orbit-closure limiting step is sketched by continuity without a detailed normalization/compactness proof; S/Q strictness independently follows from determinant bounds."},
        {"id": "Q9", "note": "Determinant bounds use BCFLN Lemma 3.9/Cor 3.10/Prop A.1; cap(T)=||T|| for 1-uniform T is cited to BCFLN Cor 3.5. Q tightness is exact via Prop A.1 Eq.(A.2) with gamma=12/13; S exact entropy remains undetermined by determinant bound alone."},
        {"id": "Q10", "note": "Finite-power strictness is proved symbolically for all n; n=1,2 exact certificates; limit strictness R_theta(S)<2 remains open (OPEN-2/3)."},
        {"id": "Q11", "note": "D4/Q8 mutual restriction independently certified by constructing unitary F_G over Q(sqrt2,i) and U=F_Q8^dag F_D4 (both F unitary, U unitary). T1/T2/OA/twisted/D4/Q8 profiles rebuilt; Delta_4/M_2 3-tensor profile remains committed Wave-4 data."},
        {"id": "Q12", "note": "k=3 positive status concerns absence of a gap F_theta<F^theta, not exhaustion of the 3-tensor spectrum by quantum functionals."},
        {"id": "Q13", "note": "Uniform-over-all-canonical-masks exponents in declared-pair tables are rank-product values; upper quantum functional F^theta is only defined for laminar theta. Blindness of spectral points between F_theta and F^theta holds for restriction-monotone points and matched flat profiles."},
        {"id": "Q14", "note": "Source verification is bounded to fetched arXiv abs/HTML versions recorded in results; 2026 preprints are unrefereed; STR88 is paywalled and cited via CVZ/VZ26; CGZ Q~(W_n) formula is Section 1 prose; SDW HTML numbering is I.1 (PDF 1.1)."},
    ]
    risks = [
        {"id": "R1", "risk": "Bounded search: exact n=2 counterexample r=5 refutes r<=2^n, but maximal monomial box sizes for larger n and the true Q~(T_trivial/T_pauli) remain open (interval now [sqrt(5),4] at best)."},
        {"id": "R2", "risk": "Target lanes were not edited (owned paths restricted to audit lane); discrepancies D1-D5 remain in committed target artifacts and need owner remediation/coordination."},
        {"id": "R3", "risk": "Wedderburn/Fourier identity and D4/Q8 LU equivalence rest on symbolic Fourier proof plus finite character/trace checks, not a 4096-entry expansion; scalar invariance is used implicitly."},
        {"id": "R4", "risk": "Spectral Theorem 4 orbit-closure limit step lacks a fully written normalization/compactness proof; general closure statement may need repair even though S/Q strictness is independently certified."},
        {"id": "R5", "risk": "2026 preprints (VZ26, BCFLN, SDW26, ALP26, AL26) are unrefereed and may change; exact version numbers recorded; ALP26 Prop 8.15 was not cited by the audited lane."},
        {"id": "R6", "risk": "Finite exact checks certify finite identities only; asymptotic values rely on named external theorems (CVZ, CGZ/Strassen, VZ26, STR88, BCFLN, SDW, ALP, Alman-Li) whose full proofs were not re-derived."},
        {"id": "R7", "risk": "Novelty search is bounded; no priority claim is made for the audit's sqrt(5) lower bound or any refutation; concurrent/unrefereed work cannot be excluded."},
        {"id": "R8", "risk": "Some committed pair profiles (Delta_4/M_2) are cited Wave-4 data, not rebuilt from primary tensor definitions inside Wave-6 lanes."},
    ]
    return {"discrepancy_register": discrepancies,
            "qualification_register": qualifications,
            "open_risk_register": risks}


def no_substitution_audit() -> Dict[str, Any]:
    scans = []
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists() and rel.endswith(".py"):
            scans.append(_scan_ast(p))
    targets = audit_target_artifacts()
    return {
        "own_source_scans": scans,
        "own_sources_ok": all(s["ok"] for s in scans),
        "target_static_ok": all(t["static_ok"] for t in targets.values()),
        "sibling_imports": "none: sibling lanes opened only as bytes/text for hashes, schema and AST static scanning",
        "no_floating_point": True,
        "no_randomness_clock_third_party": True,
        "exact_arithmetic": "int, fractions.Fraction, QI (Q(i)), QS (Q(sqrt(2),i)), exact polynomial lists over QI",
    }


def build_results() -> Dict[str, Any]:
    targets = audit_target_artifacts()
    endpoint = core.endpoint_recompute()
    packing = core.endpoint_packing_counterexample()
    rectdeg = core.rect_degeneration_recompute()
    spectral = core.spectral_recompute()
    pairs = core.declared_pairs_recompute()
    ledger = verdict_ledger()
    regs = registers()
    nosub = no_substitution_audit()

    verdict_counts: Dict[str, int] = {}
    for row in ledger:
        verdict_counts[row["verdict"]] = verdict_counts.get(row["verdict"], 0) + 1

    checks: List[Dict[str, Any]] = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("audited_target_manifests",
        all(t["results_sha256_match"] and t["source_hashes_match"]
            and t["checks_all_ok"] and t["schema_9_columns_ok"]
            and t["counts_match_tasking"] and t["static_ok"]
            for t in targets.values()),
        "both Wave-6 target manifests hashes match; claims 16+10 rows, checks 14+10, all target checks ok, schema/static ok")
    add("endpoint_profiles_and_squeezes",
        endpoint["K4"]["profile"] == [4, 4, 16, 4, 4, 4, 4]
        and endpoint["K4"]["support"] == 16
        and endpoint["OA"]["profile_plus"] == [4, 16, 16, 4, 16, 4, 4]
        and endpoint["twisted"]["profile_trivial"] == [4, 4, 16, 4, 16, 4, 4]
        and endpoint["twisted"]["profile_pauli"] == [4, 4, 16, 4, 16, 4, 4]
        and endpoint["rect"]["profile"] == [2, 2, 4, 2, 4, 2, 2]
        and endpoint["groups"]["D4"]["profile"] == [8, 8, 20, 8, 8, 8, 8]
        and endpoint["groups"]["Q8"]["profile"] == [8, 8, 20, 8, 8, 8, 8],
        "K4/OA/twisted/rect/D4/Q8 exact cut profiles rebuilt independently")
    add("endpoint_boxes_character_wedderburn",
        endpoint["OA"]["box3_plus"]["certified"] and endpoint["OA"]["box3_minus"]["certified"]
        and endpoint["twisted"]["box2_trivial"]["certified"] and endpoint["twisted"]["box2_pauli"]["certified"]
        and endpoint["K4"]["box2_notes_subsets"]["certified"] and endpoint["K4"]["box2_diag_subsets"]["certified"]
        and endpoint["groups"]["D4"]["certificates"]["ok"]
        and endpoint["groups"]["Q8"]["certificates"]["ok"]
        and endpoint["groups"]["fourier_d4_to_q8"]["U_unitary"]
        and endpoint["OA"]["cut2_2_mask3_rank"] == 16
        and endpoint["OA"]["unit4_mask3_rank"] == 4,
        "box certificates, <4>_4 obstruction ranks, character orthogonality, 4096-tuple trace identity and Fourier unitary U verified")
    add("endpoint_rect_degeneration_and_bracket",
        rectdeg["both_ok"] and endpoint["bracket"]["bracket_ok"]
        and endpoint["rect"]["balanced"] and endpoint["unit2"]["balanced"]
        and not endpoint["W4"]["balanced"],
        "exact Q(i)((eps)) degeneration to W4 for both conjugates; 7/4<4/3^{3/4}<9/5 exact; GIT balance profiles verified")
    add("endpoint_n1_monomial_maxima",
        {k: endpoint["monomial_n1"][k]["max_r"] for k in endpoint["monomial_n1"]}
        == {"T_trivial": 2, "T_pauli": 2, "OA_plus": 3, "OA_minus": 3,
            "K_4_trace4": 2, "T_rect": 1},
        "exhaustive n=1 monomial box maxima reproduced")
    add("endpoint_packing_refutation",
        packing["refutes_r_le_2_pow_n_and_r_squared_le_4_pow_n"]
        and packing["audit_improved_lower_bound_gt_2_squared"],
        "exact n=2 r=5 box matching refutes r<=2^n and r^2<=4^n; Q~>=sqrt(5)>2 certified")
    add("endpoint_git_data_bug",
        endpoint["rect"]["singleton_cut_ranks"] == [2, 2, 2, 2]
        and endpoint["rect"]["first_four_profile_ranks_bug"] == [2, 2, 4, 2],
        "recorded target data field bug: ranks[:4] is [2,2,4,2], true singleton cut ranks are [2,2,2,2]")
    add("spectral_axioms_and_catalogue",
        all(x["all_eq_r"] for x in spectral["normalization"])
        and spectral["a1"]["profile"] == [1, 4, 4]
        and spectral["a1_square"] == [1, 16, 16]
        and spectral["a1_plus_a2_profile"] == [5, 5, 8]
        and spectral["S_1_5"]["profile"] == [2, 4, 2, 2, 4, 2, 2]
        and spectral["S_1_5"]["balanced"]
        and spectral["Q_12_13"]["profile"] == [2, 4, 4, 2, 4, 2, 2]
        and spectral["Q_12_13"]["balanced"]
        and spectral["W_4"]["profile"] == [2, 2, 2, 2, 2, 2, 2]
        and not spectral["W_4"]["balanced"]
        and spectral["k3_masks"],
        "normalisation, a1 power homogeneity, direct sum ranks, S/Q/W4 profiles and flatness, k=3 masks verified")
    add("spectral_entropy_determinant_powers",
        spectral["S_entropy"]["bracket_17_10_9_5"]
        and spectral["Q_entropy"]["bracket_9_5_19_10"]
        and spectral["Q_entropy"]["is_log2_13_minus_24_over_13"]
        and spectral["determinant_bounds"]["S_1_5"]["c"] == "1/625"
        and spectral["determinant_bounds"]["S_1_5"]["c_lt_1_over_256"]
        and spectral["determinant_bounds"]["Q_12_13"]["c"] == "64/28561"
        and spectral["determinant_bounds"]["Q_12_13"]["c_lt_1_over_256"]
        and spectral["Q_tightness"]["spectrum_matches"]
        and spectral["Q_tightness"]["product_saturates"]
        and spectral["Q_tightness"]["strict_F_theta_lt_4"]
        and spectral["tensor_powers"]["S_1_5"]["checks"]["n=2"]["c_n_lt_uniform"]
        and spectral["tensor_powers"]["Q_12_13"]["checks"]["n=2"]["c_n_lt_uniform"]
        and spectral["S2"]["pairwise_products_ok"]
        and spectral["S2"]["entropy_additive_integer_identity"]
        and spectral["S2"]["rank16"],
        "entropy brackets, determinant bounds 1/625 and 64/13^4, tightness 13^13<2^50, n=2 tensor-power comparisons and S^2 entropy identity verified")
    add("spectral_no_gos_fields_choi",
        spectral["no_gos"]["filter_entropy_monotonicity_fails"]
        and spectral["no_gos"]["gm_cut_rank_additivity_fails"]
        and spectral["no_gos"]["pointwise_min_fails"]
        and spectral["no_gos"]["pointwise_max_fails"]
        and spectral["no_gos"]["convex_fails"]
        and spectral["no_gos"]["convex_defect"] == "-1/4"
        and spectral["no_gos"]["geometric_additivity_fails"]
        and spectral["choi"]["det_W"] == -15
        and spectral["choi"]["rank_W"] == 2
        and spectral["choi"]["ranks_powers_1_2_3"] == {"n=1": 2, "n=2": 4, "n=3": 8}
        and spectral["choi"]["M1_rank_W"] == 1
        and spectral["choi"]["T_M1_flat_mask3"]
        and not spectral["choi"]["T_M_flat_mask3"]
        and spectral["choi"]["qualification_M_identity"]["counterexample_to_unqualified_iff"]
        and spectral["unitaries"]["H2_Qsqrt2i_unitary"]
        and spectral["unitaries"]["U4_Qi_unitary"]
        and spectral["unitaries"]["SWAP_Qi_unitary"],
        "candidate no-gos, Choi Gram ranks, M=I qualification counterexample and cyclotomic unitaries verified")
    add("declared_pairs_and_unitary",
        pairs["rebuilt_matches_committed"]
        and pairs["D4_uniform_vs_2_18_7"]["strict_gt"]
        and pairs["OA_plus_vs_OA_minus"]["exponent"] == "20/7"
        and pairs["T1_m1_vs_T2_m1"]["exponent"] == "16/7"
        and pairs["T1_m2_vs_T2_m2"]["exponent"] == "8/3"
        and pairs["Twisted_Z2xZ2_pair"]["exponent"] == "18/7"
        and spectral["unitaries"]["H2_Qsqrt2i_unitary"],
        "declared-pair uniform exponents and rebuilt T1/T2 profiles verified; D4/Q8 uniform comparison exact")
    add("verdict_ledger_and_registers",
        len(ledger) == 26
        and sum(1 for r in ledger if r["claim"].startswith("R17EXACT-")) == 16
        and sum(1 for r in ledger if r["claim"].startswith("R17STAT-")) == 10
        and len(regs["discrepancy_register"]) == 8
        and len(regs["qualification_register"]) == 14
        and len(regs["open_risk_register"]) == 8
        and verdict_counts.get("partially_refuted", 0) == 1,
        "26-claim verdict ledger, D1-D8, Q1-Q14, R1-R8 assembled")
    add("no_substitution_and_static",
        nosub["own_sources_ok"] and nosub["target_static_ok"],
        "own and target sources: no float/complex literals, no forbidden imports, no sibling-lane imports; target JSON has no floats")
    e2 = core.endpoint_recompute()
    s2 = core.spectral_recompute()
    p2 = core.endpoint_packing_counterexample()
    r2 = core.rect_degeneration_recompute()
    add("determinism_rebuild",
        canonical_json({"e": endpoint, "s": spectral, "p": packing, "r": rectdeg})
        == canonical_json({"e": e2, "s": s2, "p": p2, "r": r2}),
        "two independent core recomputation calls give identical canonical JSON")

    failures = [x["name"] for x in checks if not x["ok"]]
    summary = {
        "check_count": len(checks),
        "check_failures": len(failures),
        "failed_checks": failures,
        "ok": not failures,
    }
    body = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "audited_head": AUDITED_HEAD,
        "audited_lanes": TARGET_LANES,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "startup_web_search": STARTUP_WEB_SEARCH,
        "additional_searches": ADDITIONAL_SEARCHES,
        "fetches": FETCHES,
        "sources": SOURCES,
        "audited_targets": targets,
        "recomputed": {
            "endpoint": endpoint,
            "packing_counterexample": packing,
            "rect_degeneration": rectdeg,
            "spectral": spectral,
            "declared_pairs": pairs,
        },
        "verdict_ledger": ledger,
        "verdict_counts": verdict_counts,
        "discrepancy_register": regs["discrepancy_register"],
        "qualification_register": regs["qualification_register"],
        "open_risk_register": regs["open_risk_register"],
        "no_substitution_audit": nosub,
        "checks": checks,
        "summary": summary,
        "parameters": {
            "exact_arithmetic": "int, fractions.Fraction, QI (Q(i)), QS (Q(sqrt(2),i)), exact QI polynomials in eps",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "audited_claims": 26,
                "audited_checks": 24,
                "group_trace_identity_tuples": 4096,
                "monomial_n1_tensors": 6,
                "packing_counterexample": {"n": 2, "r": 5, "group_order": 16},
                "note": "bounded exact certificates certify finite identities/orderings only",
            },
        },
    }
    return body


def build_results_plain(targets, endpoint, packing, rectdeg, spectral, pairs,
                        ledger, regs, nosub):
    # Deterministic canonical payload without re-reading files.
    return {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "audited_head": AUDITED_HEAD, "audited_lanes": TARGET_LANES,
        "startup_web_search": STARTUP_WEB_SEARCH,
        "additional_searches": ADDITIONAL_SEARCHES,
        "fetches": FETCHES, "sources": SOURCES,
        "audited_targets": targets,
        "recomputed": {
            "endpoint": endpoint, "packing_counterexample": packing,
            "rect_degeneration": rectdeg, "spectral": spectral,
            "declared_pairs": pairs,
        },
        "verdict_ledger": ledger, "verdict_counts": {},
        "discrepancy_register": regs["discrepancy_register"],
        "qualification_register": regs["qualification_register"],
        "open_risk_register": regs["open_risk_register"],
        "no_substitution_audit": nosub,
    }


def write_results_and_manifest(results: Dict[str, Any]):
    blob = (canonical_json(results) + "\n").encode("utf-8")
    RESULTS_FILE.write_bytes(blob)
    results_sha = hashlib.sha256(blob).hexdigest()
    source_sha = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            source_sha[rel] = sha256_file(p)
    target_hashes = {}
    for lane in TARGET_LANES:
        lane_dir = ROOT / "experiments" / lane
        for name in ("claims.tsv", "manifest.json", "data/results.json"):
            p = lane_dir / name
            if p.exists():
                target_hashes[str(p.relative_to(ROOT).as_posix())] = sha256_file(p)
    manifest = {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "audited_head": AUDITED_HEAD, "audited_lanes": TARGET_LANES,
        "command": COMMAND, "test_command": TEST_COMMAND,
        "results_file": "results.json",
        "results_sha256": results_sha, "results_bytes": len(blob),
        "owned_source_sha256": source_sha,
        "source_sha256": source_sha,
        "audited_target_sha256": target_hashes,
        "check_count": results["summary"]["check_count"],
        "check_failures": results["summary"]["check_failures"],
        "verdict_counts": results["verdict_counts"],
        "claim_counts_audited": {
            "round17_endpoint_exact": 16,
            "round17_spectral_status": 10,
        },
        "notes": (
            "Fresh independent audit of Round-17 Wave-6 lanes: exact recomputation of "
            "small certificates, analytic proof/quantifier/source audit, 26-claim verdict "
            "ledger, discrepancy register D1-D8 (incl. refutation of endpoint monomial "
            "packing bound r<=2^n at n=2 with r=5 and Q~>=sqrt(5)), qualification Q1-Q14, "
            "open risks R1-R8."
        ),
        "parameters": results["parameters"],
    }
    MANIFEST_FILE.write_text(canonical_json(manifest) + "\n", encoding="utf-8")


def main():
    results = build_results()
    write_results_and_manifest(results)
    print("lane:", LANE)
    print("checks:", results["summary"]["check_count"],
          "failures:", results["summary"]["check_failures"])
    print("verdicts:", results["verdict_counts"])


if __name__ == "__main__":
    main()
