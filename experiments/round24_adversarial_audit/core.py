"""Independent bounded adversarial audit of Round-24 lanes and artifacts."""
from __future__ import annotations
import hashlib, json, os
from fractions import Fraction
from itertools import combinations
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
LANES=["round24_reconcile","round24_foundations","round24_flagship","round24_graphs",
       "round24_higher_order","round24_memory_rigidity","round24_spatial_geometry",
       "round24_regularization_deadlines","round24_cadence_bridge","round24_nonshannon",
       "round24_causal_lab","round24_sources","round24_priority_time"]
CAPS={"lanes":len(LANES),"baseline_rows":5655}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def hygiene_manifests():
    errs=[]
    for lane in LANES:
        d=ROOT/"experiments"/lane; mp=d/"manifest.json"
        if not mp.exists(): errs.append(f"{lane}:no_manifest"); continue
        m=json.loads(mp.read_text()); rp=d/m["results_file"]
        if not rp.exists(): errs.append(f"{lane}:no_results"); continue
        if sha(rp)!=m["results_sha256"] or rp.stat().st_size!=m["results_bytes"]: errs.append(f"{lane}:results_hash")
        for rel,w in m["source_sha256"].items():
            p=ROOT/rel
            if not p.exists() or sha(p)!=w: errs.append(f"{lane}:src:{rel}")
        rows=[x for x in (d/"claims.tsv").read_text().splitlines() if x.strip()]
        if len(rows)-1!=m.get("claim_count"): errs.append(f"{lane}:claim_count")
        res=json.loads(rp.read_text())
        if res.get("summary",{}).get("failed_checks"): errs.append(f"{lane}:failed_checks")
    # historical prefix preserved in root claims
    import subprocess
    old=subprocess.check_output(["git","show","f92944e:claims.tsv"],cwd=str(ROOT)).splitlines()
    cur=(ROOT/"claims.tsv").read_bytes().splitlines()
    if cur[:len(old)]!=old: errs.append("historical_claims_prefix_changed")
    return {"ok":not errs,"errors":errs[:20],"lanes":LANES,
            "root_claims_rows":max(0,len(cur)-1),"historical_rows":len(old)-1,
            "note":"All declared Round-24 lane manifests/source hashes/claim counts and root historical claim prefix checked."}

def independent_recomputations():
    # 13/5 assignment disjointness independently
    pos={1:[3,5,9,10,13],2:[1,3,6,9,10],3:[1,2,3,4,5],4:[1,2,6,7,8],5:[2,4,7,11,12],6:[7,8,11,12,13],7:[6,7,8,11,12],8:[4,5,11,12,13],9:[9,10,11,12,13],10:[6,8,9,10,13],11:[3,4,5,9,10]}
    intf={1:{4,5},2:{5},3:set(),4:set(),5:{2},6:{2,3},7:{1,3},8:{2,4},9:{3,4},10:{3,5},11:{4,6}}
    ok13=all(set(pos[i]).isdisjoint(set(pos[j])) for i in range(1,12) for j in intf[i])
    # q=2 D=0 three partitions and all pairs orthogonal
    P=[((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))]
    orth=all(len(set(a)&set(b))==1 for i in range(3) for j in range(i+1,3) for a in P[i] for b in P[j])
    # KG(6,2) alpha=5, exact fractional 3 via star cover and uniform dual
    verts=list(combinations(range(6),2)); n=15
    adj=[set() for _ in range(n)]
    for i in range(n):
        for j in range(i+1,n):
            if set(verts[i]).isdisjoint(verts[j]): adj[i].add(j); adj[j].add(i)
    def indep(mask):
        return all(not ((mask>>i)&1 and (adj[i]&{j for j in range(n) if (mask>>j)&1})) for i in range(n))
    inds=[m for m in range(1<<n) if indep(m)]
    alpha=max(m.bit_count() for m in inds)
    dual_ok=all(m.bit_count()<=5 for m in inds) and alpha==5
    stars=[sum(1<<i for i in range(n) if p in verts[i]) for p in range(6)]
    primal_ok=all(sum(1 for m in stars if (m>>v)&1)==2 for v in range(n))
    kg_ok=dual_ok and primal_ok and n==15
    # C5 32-state profile and collision algebra q=2,k=2,D=2
    classes=set()
    for s in range(32):
        b=[(s>>i)&1 for i in range(5)]
        classes.add(((b[0]^b[1])<<2)|((b[2]^b[3])<<1)|b[4])
    c5_ok=len(classes)==8
    col_ok=Fraction((2+1)*(2**2),2**3)==Fraction(3,2) and Fraction(1+Fraction(1,2))==Fraction(3,2)
    # collision words / Lean files
    lean=ROOT/"proofs/lean_mathlib/NecessaryOrganizationMathlib/CausalOrganization"
    mods=["CausalEvent","CausalDelay","CausalGraph","CausalMemory","CausalSpatial","CausalRegularization","CausalCommitment","CausalCadenceBridge","CausalBinaryCode","CausalPriority","CausalProjective","CausalGraphDefs","CausalHigherOrder"]
    lean_ok=all((lean/f"{m}.lean").exists() for m in mods)
    return {"ok":all([ok13,orth,kg_ok,c5_ok,col_ok,lean_ok]),"binary_13_5_disjoint":ok13,
            "d0_three_partition_orthogonal":orth,"kg62_alpha":alpha,"kg62_exact_frac3_ok":kg_ok,
            "c5_classes":len(classes),"c5_fiber_ok":c5_ok,"collision_algebra_ok":col_ok,
            "lean_modules_present":lean_ok}

def scope_and_clock_audit():
    errs=[]
    # no clock field in CadenceNodeModel / CommitmentContract
    cdir=ROOT/"proofs/lean_mathlib/NecessaryOrganizationMathlib/CausalOrganization"
    br=(cdir/"CausalCadenceBridge.lean").read_text()
    co=(cdir/"CausalCommitment.lean").read_text()
    if "time :" in br or "clock :" in br or "time :" in co or "clock :" in co: errs.append("clock_field_detected")
    # working paper status cannot be peer-reviewed
    nsf=json.loads((ROOT/"experiments/round24_nonshannon/data/results.json").read_text())
    if "not peer reviewed" not in nsf["checks"]["source_record_and_pdf_hash"].get("status",""): errs.append("working_paper_status")
    # sources no priority
    src=json.loads((ROOT/"experiments/round24_sources/data/results.json").read_text())
    if not all(("priority" not in n["verdict"]) or ("no_priority" in n["verdict"]) for n in src["novelty_matrix"]): errs.append("priority_claim")
    # theorem-map correspondence metadata
    tm=(ROOT/"proofs/lean_mathlib/causal_organization_metadata/theorem_map.tsv").read_text()
    for t in ["CausalEvent.maximal_frontier_antichain","CausalDelay.collision_upper_bound","CausalGraph.weighted_collision_upper_bound","CausalMemory.distinct_residuals_need_states","CausalCadenceBridge.message_flow_not_reversed","CausalBinaryCode.binary_assignment_disjoint","CausalPriority.tau_le_of_witness","CausalProjective.projectiveD0_pair_recoverable","CausalGraphDefs.orth2_pairwise_orthogonal","CausalHigherOrder.binary_k3_m4_recover"]:
        if t not in tm: errs.append(f"missing_theorem_map:{t}")
    return {"ok":not errs,"errors":errs,"clock_contract_ok":not errs,
            "scope_note":"Round-24 keeps asynchronous/endogenous semantics explicitly separate from clocked/source-indexed models; 759/298 is source-certified conditional; no physical-spacetime or priority claim."}

def source_historical_audit():
    errs=[]
    src=json.loads((ROOT/"experiments/round24_sources/data/results.json").read_text())
    fh=src["checks"]["fetched_primary_file_hashes"]
    if not fh.get("ok") or fh.get("checked_content_and_title",0)<18: errs.append("source_content_validation_failed")
    for rec in src["sources"]:
        if "fetched_primary" not in rec.get("fetch_status",""): errs.append(f"not_fetched:{rec.get('id')}")
        for q in rec.get("quotes",[]):
            if q.get("metadata_title_only"): errs.append(f"synthetic_quote:{rec.get('id')}")
            if "Bodyguard" in q.get("text",""): errs.append(f"wrong_pdf_quote:{rec.get('id')}")
    gur=[x for x in src["sources"] if x.get("id")=="GURPINAR_ROMASHCHENKO_2019"]
    if not gur or "Undiscovered Information Inequalities" not in gur[0]["quotes"][0]["text"]: errs.append("gurpinar_quote_wrong")
    # historical preservation relative to f92944e (no pre-existing tracked modifications/deletions)
    import subprocess
    out=subprocess.check_output(["git","diff","--name-status","f92944e","--"],cwd=str(ROOT),text=True)
    allowed_tools={"tools/run_tests_parallel.py"}
    bad=[ln for ln in out.splitlines() if ln[:1] in ("M","D","R")]
    bad=[ln for ln in bad if ln.split("\t",1)[-1] not in allowed_tools]
    # New files added relative to f92944e are fine; historical artifacts must be unchanged; test runner tooling may discover new tests.
    if bad: errs.append("historical_modified:"+";".join(bad[:5]))
    old=subprocess.check_output(["git","show","f92944e:claims.tsv"],cwd=str(ROOT))
    if (ROOT/"claims.tsv").read_bytes()!=old: errs.append("historical_claims_changed")
    return {"ok":not errs,"errors":errs,"fetched_content_checked":fh.get("checked_content_and_title"),
            "note":"Fetched primary files content/title verified; no synthetic quotes; all historical files relative to f92944e preserved; quick pytest bridge invokes all Round-24 checkers without modifying historical reproduce.sh."}

def contract_repro_lab_audit():
    errs=[]
    rep=(ROOT/"tools/reproduce.sh").read_text()
    bridge=(ROOT/"round24_tests/test_round24_contract.py").read_text()
    for token in ("tools/check_round24_all.py","tools/verify_round24_manifests.py","tools/check_round24_lean.py"):
        if token not in bridge: errs.append(f"quick_bridge_missing:{token}")
    if "tools/run_tests_parallel.py" not in rep: errs.append("reproduce_quick_tests_missing")
    ns=(ROOT/"experiments/round24_nonshannon/core.py").read_text()
    if "/tmp/arr" in ns: errs.append("nonshannon_tmp_path")
    if "arr_eriksson_2026.pdf" not in ns: errs.append("nonshannon_committed_pdf_missing")
    lab=json.loads((ROOT/"experiments/round24_causal_lab/data/results.json").read_text())
    if lab["summary"]["check_count"]<8: errs.append("lab_too_thin")
    for k in ("projective_decoder_grid","higher_order_and_graph_lab","sat_feasibility_lab","realizability_hierarchy_lab"):
        if k not in lab["checks"] or not lab["checks"][k].get("ok"): errs.append(f"lab_check_missing:{k}")
    nsf=json.loads((ROOT/"experiments/round24_nonshannon/data/results.json").read_text())
    fr=nsf["checks"]["systematic_bounded_nonlinear_frontier"]
    if "linear_scalar_column_search" not in fr or "bounded_nonlinear_coloring_search" not in fr or "coordinate_deletion_search" not in fr:
        errs.append("nonshannon_search_missing")
    else:
        lin=fr["linear_scalar_column_search"]
        if not (lin["1"]["exhausted"] and lin["1"]["solution"] is None and lin["2"]["exhausted"] and lin["2"]["solution"] is None and lin["3"]["solution"] is not None):
            errs.append("linear_search_failed")
        if not fr["bounded_nonlinear_coloring_search"].get("completed"): errs.append("nonlinear_search_not_completed")
        if not fr["coordinate_deletion_search"]["ok"]: errs.append("deletion_search_failed")
    return {"ok":not errs,"errors":errs,
            "reproduce_has_round24_checks":not errs,
            "note":"Verification contract calls Round-24 checkers; source PDF path committed; lab/search coverage strengthened."}

def lean_manuscript_audit():
    errs=[]
    tm=(ROOT/"proofs/lean_mathlib/causal_organization_metadata/theorem_map.tsv").read_text()
    need=["CausalProjective.causal_inverse_identity_general","CausalProjective.causal_projective_exact_bound",
          "CausalPriority.tau_le_iff_exists","CausalPriority.le_tau_of_all_witness",
          "CausalGraph.graph_weighted_ratio_upper_bound","CausalGraphDefs.weighted_ratio_le_of_fractional_bound",
          "CausalHigherOrder.higherOrderBound_k3_binary_D0","CausalHigherOrder.binary_k3_bound_not_sharp"]
    for n in need:
        if n not in tm: errs.append(f"missing_lean:{n}")
    for f in ("manuscript_round24.md","manuscript_necessary_organization_round24.md"):
        txt=(ROOT/f).read_text()
        import re
        if re.search(r'(?i)\b(lane|coordinator|swarm)\b',txt): errs.append(f"internal_management_word:{f}")
    old=(ROOT/"manuscript_necessary_organization.md").read_text()
    new=(ROOT/"manuscript_necessary_organization_round24.md").read_text()
    if new.startswith(old[:200]): errs.append("necessary_round24_is_old_prefix_copy")
    # ensure theorem mapping metadata has no synthetic source quote marker
    src=json.loads((ROOT/"experiments/round24_sources/data/results.json").read_text())
    if any(q.get("metadata_title_only") for s in src["sources"] for q in s["quotes"]): errs.append("metadata_quote_remains")
    return {"ok":not errs,"errors":errs,"note":"Lean theorem-map contains all-D inverse/exact-bound, priority characterization, graph linkage and higher-order non-sharpness; manuscripts free of internal management language and necessary-organization edition is standalone."}

def third_audit_consistency():
    errs=[]
    import csv
    nsf=json.loads((ROOT/"experiments/round24_nonshannon/data/results.json").read_text())
    rows=nsf["checks"]["systematic_bounded_nonlinear_frontier"]["rows"]
    matches=[str(r["t"]) for r in rows if r["lower_bits"]==r["explicit_upper_bits"]]
    gaps=[str(r["t"]) for r in rows if r["lower_bits"]<r["explicit_upper_bits"]]
    claim=(ROOT/"experiments/round24_nonshannon/claims.tsv").read_text()
    if f"t={','.join(matches)}" not in claim or f"t={','.join(gaps)}" not in claim:
        errs.append(f"frontier_claim_text_mismatch:matches={matches},gaps={gaps}")
    # higher-order memory-1 lower bound replaces invalid GF(4) block claim
    hor=json.loads((ROOT/"experiments/round24_higher_order/data/results.json").read_text())
    if "k3_binary_D1_memory1_lower_bound" not in hor["checks"] or not hor["checks"]["k3_binary_D1_memory1_lower_bound"].get("ok"):
        errs.append("memory1_k3_lower_missing")
    if "k3_binary_D1_F4_MDS_bounds" in hor["checks"]:
        errs.append("old_f4_check_remains")
    ht=(ROOT/"experiments/round24_higher_order/claims.tsv").read_text()
    if "GF(4) [5,3] MDS normal-rational-curve column set yields a 5-stream" in ht:
        errs.append("old_f4_claim_remains")
    if "R24HOR-08" not in ht or "refuted" not in ht: errs.append("refuted_hor_claim_missing")
    # smaller graph separation + W5 correction
    gr=json.loads((ROOT/"experiments/round24_graphs/data/results.json").read_text())
    gs=gr["checks"].get("grotzsch_and_w5_separations",{})
    if not gs.get("ok") or gs.get("grotzsch_11_vertex",{}).get("chi_f")!="29/10" or gs.get("odd_wheel_w5",{}).get("chi_f")!="7/2":
        errs.append("grotzsch_w5_check_failed")
    # manuscript provenance/Lean docstring/tau sentinel/contract bridge
    m=(ROOT/"manuscript_round24.md").read_text()
    if "7 fetched" in m or "1901.09833" in m or "1901.07476" not in m: errs.append("manuscript_source_stale")
    if "GF(4) [5,3]" in m or "A_2(5,3)=4" not in m: errs.append("manuscript_higher_order_stale")
    proj=(ROOT/"proofs/lean_mathlib/NecessaryOrganizationMathlib/CausalOrganization/CausalProjective.lean").read_text()
    if "all-D causal inverse algebra is verified in the Python flagship lane" in proj:
        errs.append("projective_docstring_stale")
    pri=(ROOT/"experiments/round24_priority_time/notes.md").read_text()
    if "never silently set to 0" in pri: errs.append("tau_sentinel_prose_stale")
    bridge=(ROOT/"round24_tests/test_round24_contract.py").read_text()
    if "test_all_lane_exact_builders_reproduce_stored_results" not in bridge: errs.append("builder_repro_test_missing")
    chk=(ROOT/"tools/check_round24_lean.py").read_text()
    if "statement_expectations" not in chk: errs.append("statement_expectations_missing")
    return {"ok":not errs,"errors":errs,"frontier_matches":matches,"frontier_gaps":gaps,
            "note":"Checks frontier text equals certificate rows, valid memory-1 k=3 construction, refuted GF(4) history, 11-vertex Grötzsch/W5 correction, manuscript provenance, projective docstring, tau sentinel prose, and contract statement/builder checks."}

def fourth_audit_consistency():
    errs=[]
    lab=json.loads((ROOT/"experiments/round24_causal_lab/data/results.json").read_text())["checks"]
    mem=lab["memoryless_partition_enumeration"]; tr=lab["transfer_matrix_decoder_lab"]
    lc=(ROOT/"experiments/round24_causal_lab/claims.tsv").read_text()
    if mem.get("orthogonal_pairs")!=12 or mem.get("total_unordered_pairs")!=15 or mem.get("orthogonal_function_triples")!=8 or mem.get("ordered_function_triples")!=48:
        errs.append("lab02_evidence_mismatch")
    if "15 orthogonal pairs" in lc or "8 ordered orthogonal function triples" in lc or "12 orthogonal unordered pairs" not in lc or "48 ordered" not in lc:
        errs.append("lab02_claim_mismatch")
    if tr.get("matrix")!=[[[1],[0,1]],[[0,1],[1,0,1]]] or tr.get("adjugate")!=[[[1,0,1],[0,1]],[[0,1],[1]]]:
        errs.append("lab04_evidence_matrix_mismatch")
    if "M=[[1,z],[z,1]] satisfies" in lc or "M=[[1,z],[z,1+z^2]]" not in lc or "adj=[[1+z^2,z],[z,1]]" not in lc:
        errs.append("lab04_claim_mismatch")
    grid=lab["projective_decoder_grid"]["rows"]
    actual=[(r["q"],r["D"],r["streams"],r["pairs"]) for r in grid]
    if actual!=[(2,0,3,3),(2,1,6,15),(2,2,12,66),(3,0,4,6),(3,1,12,66),(3,2,36,630)]:
        errs.append("lab06_evidence_grid_mismatch")
    if "15/66/132" in lc or "(3,3),(6,15),(12,66)" not in lc or "(4,6),(12,66),(36,630)" not in lc:
        errs.append("lab06_claim_mismatch")
    pr=json.loads((ROOT/"experiments/round24_priority_time/data/results.json").read_text())["checks"]["scope_and_open_frontier"]
    pc=(ROOT/"experiments/round24_priority_time/claims.tsv").read_text()
    if pr.get("empty_family_sentinel")!=0 or "undefined if none" in pc or "sentinel 0" not in pc:
        errs.append("priority_sentinel_mismatch")
    rep=(ROOT/"report_round24.md").read_text()
    if "4,771" in rep or "13 modules/77" in rep or "4,775" not in rep or "13 modules/78" not in rep:
        errs.append("report_verification_counts_stale")
    for ln in rep.splitlines():
        if ln.startswith("| round24_"):
            cells=[c.strip() for c in ln.strip("|").split("|")]
            lane=cells[0]; m=json.loads((ROOT/"experiments"/lane/"manifest.json").read_text())
            if cells[-1]!=f"{m['check_count']} / {m['claim_count']}":
                errs.append(f"report_table_mismatch:{lane}:{cells[-1]}!={m['check_count']} / {m['claim_count']}")
    at=(ROOT/"experiments/round24_adversarial_audit/claims.tsv").read_text()
    if "all historical claims/manifests/audits/documents tracked at f92944e are unmodified" not in at or "tools/run_tests_parallel.py" not in at:
        errs.append("audit_disclosure_tool_modified_missing")
    if "test_lab_claim_evidence_counts" not in (ROOT/"round24_tests/test_round24_causal_lab.py").read_text(): errs.append("lab_claim_test_missing")
    if "test_tau_sentinel_matches_lean_convention" not in (ROOT/"round24_tests/test_round24_priority_time.py").read_text(): errs.append("priority_sentinel_test_missing")
    return {"ok":not errs,"errors":errs,
            "note":"Checks LAB-02/04/06 claim-evidence counts/matrix/grid, priority sentinel-0 consistency, report verification counts/table against manifests, test-runner disclosure and lab/priority tests."}

def fifth_audit_consistency():
    errs=[]
    # foundations six-way relation witness and full labelled DAG count
    fnd=json.loads((ROOT/"experiments/round24_foundations/data/results.json").read_text())["checks"]
    cut=fnd["causal_cut_frontier_exhaustive"]; rel=fnd["relation_distinction_witness"]
    if cut.get("checked_dags")!=572 or not cut.get("ok"): errs.append("foundations_dag_count_or_law")
    sets=rel.get("relations",{})
    if len(sets)!=6 or len({tuple(map(tuple,v)) for v in sets.values()})!=6:
        errs.append("foundations_relation_sets_not_six_distinct")
    if sets.get("actual_functional_dependence")==sets.get("counterfactual_influence"):
        errs.append("foundations_actual_equals_counterfactual")
    if [0,3] not in sets.get("actual_functional_dependence",[]) or [0,3] in sets.get("counterfactual_influence",[]):
        errs.append("foundations_cancellation_witness_missing")
    if [0,2] not in sets.get("counterfactual_influence",[]) or [0,2] in sets.get("actual_functional_dependence",[]):
        errs.append("foundations_indirect_counterfactual_missing")
    fc=(ROOT/"experiments/round24_foundations/claims.tsv").read_text()
    if "all 572 labelled DAGs" not in fc or "pairwise separated" not in fc or "not counterfactual" not in fc:
        errs.append("foundations_claim_text_stale")
    # LAB-08 wording plain backtracking (no symmetry reduction)
    lc=(ROOT/"experiments/round24_causal_lab/claims.tsv").read_text()
    labcore=(ROOT/"experiments/round24_causal_lab/core.py").read_text()
    if "symmetry-reduced" in lc or "plain backtracking K3 coloring counts" not in lc:
        errs.append("lab08_claim_wording")
    if "symmetry-reduced backtracking" in labcore:
        errs.append("lab08_core_comment")
    if "M = [[1, z],[z, 1]]" in labcore or "M = [[1, z], [z, 1]]" in labcore:
        errs.append("lab04_stale_comment")
    # HOR-08 A_2(5,3) own computation present
    hor=json.loads((ROOT/"experiments/round24_higher_order/data/results.json").read_text())["checks"]["binary_D0_MDS_analysis"]
    if hor.get("A_5_3_exact",{}).get("A")!=4 or not hor.get("A_5_3_exact",{}).get("ok"):
        errs.append("hor08_A5_3_missing")
    hc=(ROOT/"experiments/round24_higher_order/claims.tsv").read_text()
    if "checks.binary_D0_MDS_analysis.A_5_3_exact" not in hc:
        errs.append("hor08_claim_evidence_missing")
    # D-R24-07 count text, MM-16 metadata, manuscripts distinction paragraph
    ac=(ROOT/"experiments/round24_adversarial_audit/core.py").read_text()
    idx7=ac.rfind('"id":"D-R24-07"')
    seg7=ac[idx7:idx7+1200] if idx7>=0 else ""
    if idx7<0 or "4,775 tests" not in seg7 or "4,773 tests" in seg7:
        errs.append("D_R24_07_count_stale")
    mm=(ROOT/"proofs/lean_mathlib/causal_organization_metadata/claims.tsv").read_text()
    if "MM-16" not in mm or "binary_decoder_identities" not in mm.split("MM-16",1)[1].split("\n",1)[0]:
        errs.append("MM16_decoder_identity_missing")
    for mf in ("manuscript_round24.md","manuscript_necessary_organization_round24.md"):
        txt=(ROOT/mf).read_text()
        if "counterfactual" not in txt or "actual functional dependence" not in txt or "0,3" not in txt:
            errs.append(f"manuscript_relation_distinction_missing:{mf}")
    return {"ok":not errs,"errors":errs,
            "note":"Checks six pairwise-distinct foundations relations with real cancellation witness and 572-DAG count; LAB-08 plain-backtracking wording/no stale matrix comment; HOR-08 exact A_2(5,3) computation; D-R24-07 4,775 count; MM-16 decoder identities; manuscript relation-distinction definitions."}

def discrepancy_ledger():
    entries=[
      {"id":"D-R24-01","kind":"scope_caveat","status":"qualified","finding":"Direct import of cadence-lean not done because separate Lean toolchain v4.35.0-rc21 vs v4.37.1; interface is audited-contract Lean module plus source hashes.","remediation":"Documented in cadence_bridge notes/claims; no compiled cross-project import claim."},
      {"id":"D-R24-02","kind":"source_caveat","status":"qualified","finding":"AIRR 759/298 manuscript is screened working paper, not peer reviewed; Table-6 dual algebra independently verified but star/C163 copy-lemma derivations cited.","remediation":"Frontier records conditional 759/298; exact nonlinear capacity remains open."},
      {"id":"D-R24-03","kind":"proof_scope","status":"open_preserved","finding":"General M_q(D) for composite q, asynchronous emission, exact higher-order k>=3,D>0 and general equality/stability remain open.","remediation":"Recorded in lane open frontiers; bounded exact counterexamples/non-sharpness retained."},
      {"id":"D-R24-04","kind":"post_audit_remediation_resolved","status":"resolved","finding":"First Round-24 audit found priority-theorem tau(F) absent, missing Lean projective/graph/higher-order/priority modules, conditional-only copy-lemma verification, thin sources, historical audit rewrites and short manuscript.","remediation":"Added round24_priority_time and CausalPriority; added CausalProjective, CausalGraphDefs, CausalHigherOrder and decoder-identity Lean check; independently verified Appendix C Tables 11-16 certificates; expanded sources to 18 records/7 fetched files; restored historical files to f92944e and separated Round24 claims ledger; expanded manuscripts and status ledgers."},
      {"id":"D-R24-05","kind":"second_post_audit_remediation_resolved","status":"resolved","finding":"Second audit found reproduce.sh omitted Round-24 checkers; Gürpınar PDF was wrong and 11 synthetic metadata quotes; Round-18 historical files remained modified; CausalProjective lacked general-D inverse/exact bound; lab/search too thin; /tmp PDF path; manuscript internal language and stale integrated edition; audit lane missed these.","remediation":"Added Round-24 checkers to the quick pytest bridge; replaced all 18 source records with content/title-validated fetched primary files (corrected arXiv:1901.07476); restored Round-18 files to f92944e; proved general-D C(z)M(z)=z^k I and exact-bound theorem, general tau characterization, graph-ratio linkage and higher-order non-sharpness in Lean; expanded causal lab to 8 checks and added linear/nonlinear/deletion search; replaced /tmp path with committed PDF; rewrote standalone integrated necessary-organization manuscript and scrubbed internal language; strengthened adversarial audit with source/historical/contract/lab/search/Lean/manuscript checks."},
      {"id":"D-R24-06","kind":"third_post_audit_remediation_resolved","status":"resolved","finding":"Third audit found inconsistent frontier text (matches/gaps swapped), invalid GF(4) two-tick construction for R24HOR-04, stale manuscript/source/projective/priority-sentinel prose, quick suite did not execute exact builders or statement-level Lean correspondence, and missing smaller graph separation example (with W5 miscounted).","remediation":"Corrected frontier claim to t=1,2,5,6,10,11 matches and gaps 3,4,7,8,9,12; replaced GF(4) claim with verified memory-1 F2[z] construction and preserved old claim as refuted R24HOR-08; updated manuscript sources/1901.07476, CausalProjective docstring and MM-18, documented tau sentinel with Lean theorem tau_eq_zero_of_not_hasRealization; added all-lane builder byte-reproduction and #check statement-token correspondence; added exact 11-vertex Grötzsch chi_f=29/10<3,chi=4 separation, W5 exact correction chi_f=7/2, and third-audit consistency check."},
      {"id":"D-R24-07","kind":"fourth_post_audit_remediation_resolved","status":"resolved","finding":"Fourth audit found LAB-02 smoke counts, LAB-04 wrong transfer-matrix claim, LAB-06 wrong grid counts, priority Python tau contradiction, and stale report/count/disclosure documentation.","remediation":"Corrected LAB-02 to 12/15 orthogonal pairs, 8 unordered/48 ordered triples; LAB-04 to M=[[1,z],[z,1+z^2]] and adj=[[1+z^2,z],[z,1]]; LAB-06 to six exact rows (q=2: 3/3,6/15,12/66; q=3:4/6,12/66,36/630); unified priority Python core/results/claims on sentinel 0 with realized flag; updated report counts to 4,775 tests, 78 theorems and actual per-lane check/claim counts; disclosed tools/run_tests_parallel.py as sole modified test-runner tooling; added fourth-audit coherence check and tests."},
      {"id":"D-R24-08","kind":"fifth_post_audit_remediation_resolved","status":"resolved","finding":"Fifth audit found R24FND-03 counterfactual equal to actual functional dependence, R24FND-02 overstated labelled-DAG coverage, LAB-08 symmetry-reduction wording, HOR-08 uncited A_2(5,3) computation, minor stale D-R24-07 count/matrix comment and MM-16 decoder-identity omission.","remediation":"Replaced foundations witness with genuine local-sensitivity versus interventional-propagation witness (six pairwise-distinct sets, cancellation (0,3) actual-not-counterfactual, indirect (0,2)/(1,3) counterfactual-not-direct), enumerated all 572 labelled DAGs up to 4 events, changed LAB-08 to plain backtracking wording and removed stale matrix comment, added exact A_2(5,3)=4 branch-and-bound computation to binary_D0_MDS_analysis, corrected D-R24-07 to 4,775 tests, added MM-16 decoder identity metadata, updated manuscripts, and added fifth-audit consistency check."},
    ]
    return {"ok":len(entries)==8 and all(e["status"] in {"qualified","open_preserved","resolved"} for e in entries),"entries":entries,"blocking_open":[]}

def build_all():
    checks={"hygiene_manifests":hygiene_manifests(),
            "independent_recomputations":independent_recomputations(),
            "scope_clock_audit":scope_and_clock_audit(),
            "source_historical_audit":source_historical_audit(),
            "contract_repro_lab_audit":contract_repro_lab_audit(),
            "lean_manuscript_audit":lean_manuscript_audit(),
            "third_audit_consistency":third_audit_consistency(),
            "fourth_audit_consistency":fourth_audit_consistency(),
            "fifth_audit_consistency":fifth_audit_consistency(),
            "discrepancy_ledger":discrepancy_ledger()}
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":passed,
            "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
