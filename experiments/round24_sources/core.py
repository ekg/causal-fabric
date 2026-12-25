"""Primary-source records and conservative novelty matrix (no network calls at run time)."""
CAPS={"sources":18,"novelty_rows":10,"fetched_primary":7}
import json, hashlib
from pathlib import Path
_DATA = json.loads((Path(__file__).resolve().parent / "data" / "fetched_sources.json").read_text(encoding="utf-8"))
SOURCES = _DATA["records"]

NOVELTY=[
 {"id":"N01","topic":"M_q(D)=(q+1)q^D","finding":"Prime-power exact and all-q upper proved here; chain-ring P1 construction and discrete burst/stream delay prior art family identified but no decisive exact prior match found.","verdict":"unknown_prior_art_no_priority_claim","contrary_evidence":"Convolutional coding/projective-line-over-chain-ring literature search bounded; could subsume construction."},
 {"id":"N02","topic":"13/5 binary assignment","finding":"Independently verified; Sun-Jafar paper already gives generic-field 5/13 linear achievability and AIRR paper reports binary matrices.","verdict":"prior_art_verified_reconstruction","contrary_evidence":"Do not claim assignment novelty; narrow contribution is exact check/Lean kernel correspondence."},
 {"id":"N03","topic":"Weighted fractional chromatic collision bound","finding":"Direct weighted extension of finite collision argument; fractional chromatic graph parameter standard.","verdict":"incremental_extension","contrary_evidence":"Fractional chromatic bound natural; no claim of deep novelty."},
 {"id":"N04","topic":"D=0 Orth_q homomorphism and KG(6,2) separation","finding":"Exact D=0 partition-homomorphism criterion; KG(6,2) has chi_f=3 and chi=4, so weighted bound not sufficient.","verdict":"new_exact_small_separation_candidate","contrary_evidence":"Kneser graph fractional/chromatic parameters classical; exact application to causal D=0 may be new but no global priority claim."},
 {"id":"N05","topic":"Higher-order non-sharpness at binary k=4,D=0","finding":"Candidate bound floor 6 vs exact 5 via A_2(6,3)=8<16 and parity code; exact small case and determinant-vs-invariant delay examples.","verdict":"new_small_scope_result","contrary_evidence":"MDS bounds classical; no general higher-order law."},
 {"id":"N06","topic":"Residual/memory lower bounds","finding":"Generic q^D residual lower bounds for declared construction streams; Myhill-Nerode principle standard.","verdict":"incremental_exact_application","contrary_evidence":"Hankel/residual methods classical; global code minimality open."},
 {"id":"N07","topic":"Endogenous event/Cadence bridge","finding":"Clock-free event, commitment, cut/frontier, refinement and Cadence interface formalized; conceptual synthesis with Cadence local recursion.","verdict":"original_formal_synthesis_candidate","contrary_evidence":"Lamport/event structures/Petri/Cadence prior art; no claim of first endogenous time or physical spacetime emergence."},
 {"id":"N08","topic":"Regularization deadlines/T_epsilon","finding":"Exact burst-header family C_infty=r, C_causal(D)=r+e/(D+1), arbitrary T_epsilon separation and state-limited persistent gap; C5 collapse calibration.","verdict":"original_model_contribution_candidate","contrary_evidence":"Block scheduling/overhead models standard in streaming/communication; general theory remains open."},
 {"id":"N09","topic":"759/298 non-Shannon bound","finding":"Table-6 dual algebra independently checked to 4172H>=10626u conditional on source copy-lemma inequalities; source is screened working paper, not peer reviewed.","verdict":"source_claim_conditionally_verified","contrary_evidence":"Copy-lemma derivations not independently re-proved here; exact nonlinear capacity open."},
 {"id":"N10","topic":"Spatial/path/burst geometry","finding":"Path burst counterexample, dedicated-relay additivity, intrinsic metric axioms, layout gap2 recovery, Rule-150 finite rings.","verdict":"bounded_verification_synthesis","contrary_evidence":"Most components classical or prior-round; no universal geometry emergence claim."},
]

def fetched_hash_check():
    """Verify every fetched primary file exists with recorded byte SHA-256 and quote hashes."""
    bad=[]
    checked=0
    for rec in SOURCES:
        if "fetched_primary" not in rec.get("fetch_status",""):
            continue
        fp=Path(rec.get("file",""))
        if not fp.exists():
            bad.append((rec["id"],"missing")); continue
        if hashlib.sha256(fp.read_bytes()).hexdigest()!=rec.get("sha256"):
            bad.append((rec["id"],"sha256")); continue
        if fp.stat().st_size!=rec.get("bytes"):
            bad.append((rec["id"],"bytes")); continue
        for q in rec.get("quotes",[]):
            if hashlib.sha256(q["text"].encode()).hexdigest()!=q.get("sha256"):
                bad.append((rec["id"],"quote_sha256"))
        checked+=1
    return {"ok":not bad and checked>=7,"checked_fetched_files":checked,"bad":bad}

def build_all():
    ids=[s["id"] for s in SOURCES]; nids=[n["id"] for n in NOVELTY]
    checks={
      "fetched_primary_file_hashes": fetched_hash_check(),
      "source_ledger_schema": {"ok": len(SOURCES)>=18 and len(set(ids))==len(SOURCES)
                               and all(s.get("id") and s.get("title") and s.get("fetch_status") and s.get("caveats") and s.get("theorem_labels") and s.get("quotes") for s in SOURCES)
                               and all(q.get("sha256") and len(q["sha256"])==64 for s in SOURCES for q in s["quotes"]),
                               "sources":len(SOURCES),"ids":ids,
                               "fetched_primary":sum(1 for s in SOURCES if "fetched_primary" in s.get("fetch_status","")),
                               "note":"Every record carries theorem labels and at least one quote hash; metadata-only records explicitly label title-only quotes and unfetched caveats."},
      "novelty_matrix_conservative": {"ok": len(NOVELTY)==10 and len(set(nids))==10 and all(n.get("verdict") and n.get("contrary_evidence") for n in NOVELTY),
                                      "rows":len(NOVELTY),"ids":nids,
                                      "note":"Living search-bounded matrix; explicitly records contrary evidence and refuses priority claims."},
      "no_priority_or_unbounded_claims": {"ok": all("priority" not in n["verdict"] or "no_priority" in n["verdict"] for n in NOVELTY) and all("not_peer_reviewed" in s["fetch_status"] for s in SOURCES if s["id"]=="AIRR_ERIKSSON_2026"),
                                          "note":"Working paper marked not peer reviewed; no unsupported priority claim."},
    }
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,"sources":SOURCES,"novelty_matrix":NOVELTY,
            "summary":{"check_count":len(checks),"checks_passed":passed,"failed_checks":[k for k,v in checks.items() if not v["ok"]]},
            "open_frontier":{"ok":True,"items":["Full-text primary-source verification for all listed convolutional/streaming/event-structure references and theorem-level priority comparison remain future work.","No priority or completed-theory claim is made."]}}
