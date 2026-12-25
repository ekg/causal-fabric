"""Round-25 primary-source verification and conservative novelty matrix.

Reuses the 18 content-validated primary PDF/HTML/local-snapshot files committed
in Round 24, re-validates their hashes, quotes and titles, and records a
search-bounded Round-25 novelty matrix with no priority claims.
"""
from __future__ import annotations
import hashlib,json,re,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
_DATA=json.loads((Path(__file__).resolve().parent/"data"/"fetched_sources.json").read_text(encoding="utf-8"))
SOURCES=_DATA["records"]
CAPS={"sources":len(SOURCES),"novelty_rows":13,"primary_records_expected":26}
NOVELTY=[
 {"id":"N25-01","topic":"Maximum-capacity memory lower bound S>=q^(2D)","finding":"Proved in the declared finite-state source-indexed causal class by saturation plus state-history injection; no exact prior match located in bounded search.","verdict":"original_theorem_candidate_no_priority_claim","contrary_evidence":"Myhill-Nerode/Hankel state lower bounds and collision/Cauchy-Schwarz arguments are classical; the specific equality saturation injection may have prior analogues."},
 {"id":"N25-02","topic":"Collision saturation equality conditions","finding":"Derived from equality in Cauchy-Schwarz and conditional first-symbol split in the finite-average collision converse; finite grids checked exactly.","verdict":"incremental_exact_argument","contrary_evidence":"Standard collision/probability equality reasoning; no claim of deep novelty."},
 {"id":"N25-03","topic":"D=1 projective-family erratum","finding":"Corrected Round-24 note: second class at D=1 has all q constant b in F_q, not only b=0; common memory q^2 remains necessary/attained.","verdict":"erratum_verified","contrary_evidence":"Classical projective line over F_q[z]/z^2; direct calculation."},
 {"id":"N25-04","topic":"Cadence operational run-to-event refinement","finding":"Vendored and compiled actual pinned Cadence Recursion/TwoNode core modules (only import prefixes adapted) and proved kernel-checked bridge theorems from actual Cadence.step/run and Node.commit/Schedule consumption to event cuts/frontiers, commitments and residual equivalence; local vendoring disclosed.","verdict":"original_formal_synthesis_candidate","contrary_evidence":"Lamport/event structures/Kahn/Petri and Cadence local recursion prior art; no claim of first endogenous time."},
 {"id":"N25-05","topic":"General causal networks without common source","finding":"Causal trace commutation/refinement and charged observation-channel examples; exact cut-specialization calibration only, no general async capacity law.","verdict":"scoped_model_contribution","contrary_evidence":"Trace theory, asynchronous automata, event structures and timing-channel literature are prior; general theorem open."},
 {"id":"N25-06","topic":"Observable occurrence/order/silence charging","finding":"Two-independent-source example shows uncharged arrival-order observation creates one free bit; charging order symbol costs one explicit bit.","verdict":"explanatory_example","contrary_evidence":"Timing/covert-channel and asynchronous observation literature standard; example is a formal calibration."},
 {"id":"N25-07","topic":"Decoder-window endpoint and initialization checks","finding":"Exact finite-field checks verify pair output words through s+D determine X_s for declared small grids; algebraic inverse identity all-D is Round-24 Lean.","verdict":"bounded_exact_calibration","contrary_evidence":"Convolutional/streaming/projective coding decoder theory prior; finite checks calibration only."},
 {"id":"N25-08","topic":"Complete suboptimal memory-capacity region","finding":"Complete Pareto region proved for the declared projective polynomial subfamily with equality rigidity/private-local memory and exact nonlinear/time-varying labs; arbitrary nonlinear all-parameter classification left as research direction.","verdict":"scoped_model_contribution","contrary_evidence":"General memory-capacity tradeoffs and nonlinear extremizer classifications remain open beyond declared class."},
 {"id":"N25-09","topic":"Matroid rank connection for D=0 compatibility","finding":"q+1 projective functionals form uniform rank-2 matroid U_{2,q+1}; pair independence equals orthogonal partition family (q=2,3 exact).","verdict":"scoped_model_contribution","contrary_evidence":"Classical matroid/projective geometry; no new matroid theorem or priority claim."},
 {"id":"N25-10","topic":"Orthogonal array / MOLS connection","finding":"Balanced pairwise orthogonal partitions are OA(q^2,q+1,q,2) and q-1 MOLS for q=2,3; symmetry-reduced search independently gives max family 3 at q=2.","verdict":"scoped_model_contribution","contrary_evidence":"Classical design theory; finite scoped computation."},
 {"id":"N25-11","topic":"Tensor flattening rank connection","finding":"Compatibility tensor mode ranks and pair injective joint map with image size q^2 (linear rank 2) computed exactly for q=2,3; flattening ranks recorded as necessary bounds only.","verdict":"scoped_model_contribution","contrary_evidence":"Standard tensor flattening bounds; no tensor rank separation claimed."},
 {"id":"N25-12","topic":"Distributed cut-residual communication bound","finding":"H residual histories need ceil(log_q H) q-ary symbols; common-source D-cut 2D, k independent sources 2Dk.","verdict":"scoped_model_contribution","contrary_evidence":"Distributed functional compression literature broader; our finite cut-residual task is scoped."},
 {"id":"N25-13","topic":"Causal regulation state lower bound","finding":"Delay-D source-pair regulator needs q^(2D) joint states; suffix-shift regulator attains; declared delay-D tracking regulator model and deterministic feedback action table.","verdict":"scoped_model_contribution","contrary_evidence":"Control/estimation literature has broad delay/loss models; our finite deterministic regulator is scoped."},
]

_NOV_URLS={
 "N25-01":("https://www.cs.columbia.edu/~tal/3261/fall24/Handouts/3_Myhill_Nerode.pdf",["Myhill-Nerode distinguishable-prefix/state lower-bound context"]),
 "N25-02":("https://arxiv.org/abs/1104.3602",["four-variable non-Shannon inequalities context"]),
 "N25-03":("https://arxiv.org/abs/1901.07476",["copy lemma / projective background context"]),
 "N25-04":("https://github.com/ekg/cadence-lean",["Cadence Recursion.lean step/run; Now.lean local present"]),
 "N25-05":("https://doi.org/10.1007/3-540-17906-2_31",["event structures / causal order"]),
 "N25-06":("https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf",["Shannon entropy/coding foundations; observation channels context"]),
 "N25-07":("https://arxiv.org/abs/1102.3526",["causal linear codes / anytime reliability"]),
 "N25-08":("https://arxiv.org/abs/1104.3602",["open non-Shannon/frontier context"]),
}
_NOV_URLS.update({
 "N25-09":("https://people.math.sc.edu/cooper/math776/matroid.pdf",["rank axioms (R1)-(R4)","uniform rank-2 matroid context"]),
 "N25-10":("https://www.sfu.ca/~mdevos/notes/comb_struct/latin.pdf",["Latin squares / orthogonal arrays context"]),
 "N25-11":("https://arxiv.org/pdf/2210.01183",["tensor rank/flattening context"]),
 "N25-12":("https://www.mit.edu/~medard/itmanet/papers/dcc.pdf",["distributed functional compression context"]),
 "N25-13":("https://people.kth.se/~kallej/papers/State_Estimation_TAC2024_Soleymani.pdf",["causal encoder-decoder under delay/loss context"]),
})
for _n in NOVELTY:
    _u,_l=_NOV_URLS[_n["id"]]
    _n["url"]=_u; _n["theorem_labels"]=_l
    # Explicitly mark generic context rows vs topic-aligned records.
    _n["support_scope"]=("generic_context_only_no_theorem_level_support"
                         if _n["id"] in {"N25-02","N25-03","N25-06","N25-08"}
                         else "topic_aligned_prior_or_project_context")

def _source_text(path):
    if path.suffix.lower()==".pdf":
        from pypdf import PdfReader
        r=PdfReader(str(path)); return "\n".join((p.extract_text() or "") for p in r.pages[:3])
    if path.suffix.lower() in (".html",".htm"):
        s=path.read_text(encoding="utf-8",errors="ignore")
        s=re.sub(r"<script.*?</script>|<style.*?</style>"," ",s,flags=re.S|re.I)
        s=re.sub(r"<[^>]+>"," ",s); return html.unescape(s)
    return path.read_text(encoding="utf-8",errors="ignore")
def _norm(s):
    s="".join(ch if (ch.isprintable() or ch in "\n\t") else " " for ch in s)
    return " ".join(s.split())
def _canon(s):
    import unicodedata
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    return " ".join(re.findall(r"[a-z0-9]+",s))
def source_validation():
    bad=[]; checked=0
    for rec in SOURCES:
        if "fetched_primary" not in rec.get("fetch_status",""): bad.append((rec["id"],"not_fetched")); continue
        p=ROOT/rec["file"]
        if not p.exists(): bad.append((rec["id"],"missing")); continue
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=rec["sha256"]: bad.append((rec["id"],"sha")); continue
        if p.stat().st_size!=rec.get("bytes"): bad.append((rec["id"],"size")); continue
        text=_norm(_source_text(p)); qt=[]
        for q in rec.get("quotes",[]):
            qn=_norm(q.get("text",""))
            if hashlib.sha256(q.get("text","").encode()).hexdigest()!=q.get("sha256"): bad.append((rec["id"],"quote_hash")); break
            if len(qn)<40 or qn not in text: bad.append((rec["id"],"quote_content")); break
            qt.append(qn)
        toks=[w for w in _canon(rec.get("title","")).split() if len(w)>=4]
        if not toks or sum(1 for w in toks if w in _canon(text))/len(toks)<0.6:
            bad.append((rec["id"],"title_content")); continue
        if not rec.get("url") or not rec.get("version") or not rec.get("theorem_labels"):
            bad.append((rec["id"],"metadata_missing")); continue
        checked+=1
    return {"ok":not bad and checked>=CAPS["primary_records_expected"],"checked":checked,"bad":bad,
            "note":"All 18 inherited primary files plus 8 new Round-25 primary PDFs (26 total) revalidated by hash, normalized quote substring/hash and title-token content check."}

def novelty_check():
    ok=(len(NOVELTY)==13 and len({n["id"] for n in NOVELTY})==13
        and all(n.get("verdict") and n.get("contrary_evidence") and n.get("support_scope") for n in NOVELTY)
        and all("priority" not in n["verdict"] or "no_priority" in n["verdict"] for n in NOVELTY))
    return {"ok":ok,"rows":len(NOVELTY),"ids":[n["id"] for n in NOVELTY],
            "generic_context_only_rows":[n["id"] for n in NOVELTY if n.get("support_scope")=="generic_context_only_no_theorem_level_support"],
            "note":"Bounded source search with 13 conservative rows; no priority claim; generic-context rows explicitly marked as not theorem-level prior support."}

def build_all():
    sv=source_validation(); nv=novelty_check()
    checks={"primary_source_content_validation":sv,"novelty_matrix_conservative":nv,
            "no_priority_claim":{"ok":all("no_priority" in n["verdict"] or n["verdict"] in {"incremental_exact_argument","erratum_verified","explanatory_example","bounded_exact_calibration","scoped_model_contribution","original_formal_synthesis_candidate","original_theorem_candidate_no_priority_claim","open_frontier_no_claim"} for n in NOVELTY)}}
    return {"checks":checks,"sources":SOURCES,"novelty_matrix":NOVELTY,
            "summary":{"check_count":len(checks),"checks_passed":sum(1 for v in checks.values() if v["ok"]),"failed_checks":[k for k,v in checks.items() if not v["ok"]]},
            "open_frontier":{"ok":True,"items":["Deeper theorem-level priority search for the memory theorem and causal-network generalization remains bounded/open; no priority claim is made."]}}
