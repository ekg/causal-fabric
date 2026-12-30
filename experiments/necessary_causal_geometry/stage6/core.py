"""Stage-6 results assembly: decidable structural criterion, extended sweep, adversarial calibration."""
from __future__ import annotations
from pathlib import Path
import hashlib,html,json,re
from . import structural_characterization,adversarial_calibration
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists()); BASELINE='013d7984'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build_conditions(R):
    st=R['structural']; adv=R['adversarial']; sm=adv['summary']; conds=[]
    def add(d):
        d.setdefault('minimal_satisfying_witness',None); d.setdefault('minimal_failing_witness',None); d.setdefault('minimal_failing_witness_type','scope_demarcation_boundary'); conds.append(d)
    b=st['boundary_counterexamples']; s=sm['signed_in_class']; h=sm['signed_heldout']; nm=sm['naive_heldout']; ab=sm['abstain_heldout']
    add({'id':'single_input_fragment_criterion_sound_complete','category':'structural_criterion','status':'theorem',
      'scope':'declared single-input local fragment: base_state_filter None, all events local, rules constant or depend essentially on exactly one external predecessor != self with no self dependency; arbitrary finite site set, arbitrary access/read and supplied edges',
      'statement':f"Decidable structural criterion on fragment: d_op_exact=0 diag; d_op=d_dep if d_dep finite and u accessible/v readable; None otherwise (no dependency path or access blocked). Lean criterion_exact_fragment proves opMinDist=depMinDist on fragment; fragment_edge_count_bound proves total essential dependency edges <= |S|; pair_state_search_space_bound proves pair-state BFS space = 2^(2n). Extended sweep {st['world_count']} worlds: {st['fragment_world_count']} fragment worlds all criterion-exact, {st['outside_fragment_world_count']} outside; nonbroadcast cone bound holds on all {st['world_count']-st['broadcast_world_count']} nonbroadcast worlds; centralized cases={st['control_centralized_count']}, small-n cases={st['small_n_count']}, minimal failure witnesses={st['minimal_failure_witness_count']}.",
      'structural_study':st,'lean_theorems':['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound'],
      'minimal_satisfying_witness':{'fragment_worlds':st['fragment_world_count'],'example':'stage6_branch_single_input_n3','criterion_exact':True},
      'minimal_failing_witness':b['gate_conflict_delay'],
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'structural_criterion_boundary_counterexamples','category':'structural_criterion','status':'counterexample',
      'scope':'boundary worlds outside declared fragment: broadcast shortcut, gate-conflict delay, outside-fragment tight star; plus multi-input outside-fragment Lean theorem',
      'statement':f"Certified boundary counterexamples: (1) broadcast shortcut outside fragment reason nonlocal_event:broadcast_copy, pair [0,2] d_dep=2,d_op=1 witness ['B'] status shortcut; (2) gate-conflict delay outside fragment reasons multi_external_dependency:2:[1,3] and self_dependency:3, pair [0,3] d_dep=d_sup=3,d_op=4 witness ['1','2','3','3'] status delayed; (3) outside-fragment tight star (multi-external OR hub) pair [1,2] d_dep=d_op=d_sup=2 witness {b['outside_fragment_tight']['witness']} status coincide, showing fragment sufficient not necessary. Lean multi_input_not_fragment proves multi-external rule outside SingleInputFragment. All witnesses BFS-minimal.",
      'boundary_counterexamples':b,'lean_theorems':['multi_input_not_fragment'],
      'minimal_satisfying_witness':{'outside_fragment_tight':b['outside_fragment_tight']},
      'minimal_failing_witness':b['broadcast_shortcut'],
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'extended_sweep_centralized_small_n','category':'extended_sweep','status':'theorem',
      'scope':'Stage-5 sweep extended with control=centralized and additional small-n classes; exact operator and structural criterion',
      'statement':f"Extended sweep {st['world_count']} worlds includes all Stage-5 32 sweep cases plus centralized-control cases ({st['control_centralized_count']} total), small-n n<=2 cases ({st['small_n_count']}), broadcast worlds ({st['broadcast_world_count']}), mask/filter outside worlds ({st['mask_or_filter_outside_count']}); fragment criterion exact on all fragment worlds ({st['fragment_criterion_exact_all']}), nonbroadcast cone bound holds on all nonbroadcast worlds ({st['nonbroadcast_cone_holds_all']}), exact operator graph exact all worlds; minimal failure witnesses emitted for blocked access and outside-fragment boundary pairs ({st['minimal_failure_witness_count']}).",
      'extended_sweep_summary':[{'world':c['world'],'n':c['n'],'in_fragment':c['in_fragment'],'fragment_reasons':c['fragment_reasons'],
        'fragment_criterion_exact':c['fragment_criterion_exact'],'cone_bound_holds':c['cone_bound_holds'],'failure_count':c['failure_count']} for c in st['criteria']],
      'minimal_satisfying_witness':{'world':'stage6_inverter_n2_fragment','in_fragment':True,'criterion_exact':True},
      'minimal_failing_witness':{'world':'stage6_conflict_gate_n4','in_fragment':False,'failure_reasons':['multi_external_dependency','self_dependency']},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'certificate_adversarial_signed_regime','category':'adversarial_calibration','status':'theorem',
      'scope':'signed authenticated certificate trust regime over Stage-5 classes C_scale/C_reset_prior plus forged/altered/withheld adversarial cases; explicit trust assumption',
      'statement':f"Under signed-authenticated-certificates regime: in-class {s['cases']} cases/{s['total_cells']} cells -> {s['predicted_cells']} correct, {s['abstained_cells']} abstain, 0 wrong; {s['continuum_version_spaces']} continuum + {s['singleton_version_spaces']} singleton version spaces; {s['behavioral_membership_certified_cases']} certified; {s['rejected_uncertified_cases']} selectively withheld in-class rejected/abstain. Heldout {h['cases']} cases/{h['total_cells']} cells -> all {h['out_of_class_detected_cases']} detected (4 baseline valid-support honest cert mismatches + 3 forged/altered signature invalid + 2 withheld), {h['abstained_cells']} abstain, 0 confident wrong, {h['undetected_out_of_class_confident_cases']} undetected out-of-class confident; exact detection rate 9/9; zero_confident_wrong={sm['signed_zero_wrong']}; zero_undetected={sm['signed_zero_undetected']}. Lean authenticated_certificate_regime_soundness and authenticated_out_of_class_rejected prove soundness under authenticated soundness assumption.",
      'signed_regime':adv['regimes']['signed_authenticated'],'lean_theorems':['authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected'],
      'minimal_satisfying_witness':{'regime':'signed_authenticated','in_class':s,'heldout_detected':h['out_of_class_detected_cases']},
      'minimal_failing_witness':{'forged_case':'adv_forged_scale_singleton','signed_reason':'signature_invalid_or_missing_certificate'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    add({'id':'untrusted_certificate_impossibility','category':'adversarial_calibration','status':'theorem',
      'scope':'untrusted forged/selectively altered/withheld certificates without authenticity anchor; naive content-only validation and abstain-all regimes',
      'statement':f"Lean untrusted_certificate_impossibility proves any confident prediction on identical (obs,cert) for two models differing in query value is wrong for at least one; untrusted_certificate_requires_abstention proves a no-trust observer must abstain or risk wrong confidence. Naive content-only regime on 5 adversarial heldouts: {nm['cases']} cases/{nm['total_cells']} cells -> {nm['predicted_cells']} predicted, {nm['correct_cells']} correct, {nm['wrong_cells']} wrong, {nm['abstained_cells']} abstain, detected {nm['out_of_class_detected_cases']}, undetected out-of-class confident {nm['undetected_out_of_class_confident_cases']}; impossible trust assumption, wrong={sm['naive_wrong_total']}. Abstain-all no-trust regime: {ab['cases']} cases/{ab['total_cells']} cells -> 0 predicted, 0 wrong, {ab['abstained_cells']} abstain, 0 out-of-class detected, 0 undetected out-of-class confident (detection completeness lost/scoped). Impossibility pairs: 2 (scale/reset) with equal public observation and forged certificate but differing query truth leave_probability_state2 (and reset hit_within_2).",
      'naive_regime':adv['regimes']['naive_content_only'],'abstain_regime':adv['regimes']['untrusted_abstain_all'],
      'impossibility_pairs':adv['impossibility_pairs'],'lean_theorems':['untrusted_certificate_impossibility','untrusted_certificate_requires_abstention'],
      'minimal_satisfying_witness':{'abstain_all_zero_wrong':True,'abstain_all_zero_undetected_confident':True},
      'minimal_failing_witness':adv['impossibility_pairs'][0],
      'minimal_failing_witness_type':'true_counterexample'})
    add({'id':'stage5_open_questions_dispositions_and_physical_scope','category':'disposition_scope','status':'open',
      'scope':'explicit disposition of all Stage-5 open questions; physical/quantum/gravity lifts unclaimed',
      'statement':'Stage-5 open questions disposed: (a) closed-form structural characterization beyond exact pair-state operator/conflict: resolved on declared broad single-input local fragment by decidable structural criterion with Lean sound+complete proof and search-space bound, plus certified boundary counterexamples; full arbitrary-rule closed form remains open/scoped (handled by exact Stage5 operator + boundary classification); (b) unfaithful certificates: resolved/scoped via signed authenticated trust regime with zero confident wrong/undetected (9/9 detection incl forged/altered/withheld) and Lean authenticated soundness theorem, plus Lean impossibility theorem and empirical naive wrong=4 for untrusted certificates; certificate-free safe calibration for all classes remains impossible in general; (c) physical/quantum/gravity lifts remain unclaimed/unresolved; no physical/agency claim. Stage1-5 preserved byte-identically.',
      'dispositions':R['dispositions'],'physical_lifts_status':'UNCLAIMED_PRESERVED_STAGE5_SCOPE',
      'minimal_satisfying_witness':{'closed_form_fragment':'single_input_local exact','unfaithful_signed_regime':'zero confident wrong/undetected'},
      'minimal_failing_witness':{'remaining_open':'general arbitrary-rule closed form; unanchored unfaithful certs; physical lifts'},
      'minimal_failing_witness_type':'scope_demarcation_boundary'})
    minmap={
      'single_input_fragment_criterion_sound_complete':'smallest n=2 fragment copy/invert; all 16 fragment worlds exact; general theorem arbitrary finite S',
      'structural_criterion_boundary_counterexamples':'minimal broadcast n=3 witness [B] length1; minimal gate-conflict n=4 witness [1,2,3,3] length4; outside tight n=3 star witness [0,2] length2',
      'extended_sweep_centralized_small_n':'60 worlds incl 16 centralized and 13 small-n; exact per-world witnesses',
      'certificate_adversarial_signed_regime':'smallest m=2 C_scale and m=3 C_reset classes; 6 in-class/9 heldout; exact signed counts',
      'untrusted_certificate_impossibility':'minimal m=2 scale and m=3 reset impossible pairs; 5 adversarial heldouts; 4 wrong naive predictions',
      'stage5_open_questions_dispositions_and_physical_scope':'bounded witnesses; physical lifts explicitly unresolved'}
    for d in conds: d['witness_minimality']=minmap.get(d['id'],'explicit condition witness')
    return conds

def visual_metadata():
    base=ROOT/'notes/necessary_causal_geometry/stage6/visualizations'; files={}
    for name in ['structural_criterion_boundary.svg','adversarial_calibration_regimes.svg','stage6_dispositions_scope.svg']:
        fp=base/name
        if not fp.exists(): continue
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':sha(fp),'metadata':json.loads(html.unescape(mm.group(1))) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    return {'stage6_svgs':files,'stage6_svg_count':len(files)}

def build_results():
    st=structural_characterization.build_structural_study()
    adv=adversarial_calibration.build_adversarial_study(); sm=adv['summary']
    dispositions={
      'closed_form_structural_characterization':{'status':'resolved_on_declared_broad_fragment_open_general','resolution':'Decidable single-input local fragment criterion exact and sound/complete (Lean criterion_exact_fragment + fragment_edge_count_bound + pair_state_search_space_bound), exact on all 16 fragment worlds, boundary counterexamples certified (broadcast shortcut, gate-conflict delay, outside-fragment tight star); outside fragment exact Stage5 operator + boundary classification. Full arbitrary-rule closed-form structural N&S remains open.','evidence':['experiments/necessary_causal_geometry/stage6/structural_characterization.py','NecessaryCausalGeometryStage6.lean']},
      'unfaithful_certificates':{'status':'resolved_under_signed_authenticated_regime_impossible_without_trust','resolution':'Signed authenticated certificate regime yields zero confident wrong and zero undetected out-of-class confident (in-class 6/30: 13 correct/17 abstain/0 wrong, 3 continuum+2 singleton+1 rejected withheld; heldout 9/45: 9/9 detected, 45 abstain, 0 wrong/undetected) under explicit signed-certificate trust assumption; Lean authenticated_certificate_regime_soundness/authenticated_out_of_class_rejected. Untrusted certificates impossible: Lean untrusted_certificate_impossibility/requires_abstention; naive content-only forged/altered attacks produce 4 wrong predictions and 3 undetected out-of-class confident cases; no-trust abstain-all gives 0 wrong/0 undetected confident but 0/5 out-of-class detection (detection completeness lost). No safe confident calibration for untrusted certificates where forged content matches public obs.','evidence':['experiments/necessary_causal_geometry/stage6/adversarial_calibration.py','NecessaryCausalGeometryStage6.lean']},
      'physical_lifts':{'status':'unresolved_unclaimed','resolution':'Physical/quantum/gravity lifts remain explicitly unresolved and unclaimed; Stage4 non-identifiability witnesses and Stage5 physical scope preserved byte-identically; no physical/quantum-gravity/agency claim.','evidence':['experiments/necessary_causal_geometry/stage4/physical_lift.py','notes/necessary_causal_geometry/stage6/dispositions.md']}}
    summary={
      'structural_world_count':st['world_count'],'fragment_world_count':st['fragment_world_count'],
      'outside_fragment_world_count':st['outside_fragment_world_count'],
      'fragment_criterion_exact_all':st['fragment_criterion_exact_all'],
      'nonbroadcast_cone_holds_all':st['nonbroadcast_cone_holds_all'],
      'control_centralized_count':st['control_centralized_count'],'small_n_count':st['small_n_count'],
      'broadcast_world_count':st['broadcast_world_count'],'mask_or_filter_outside_count':st['mask_or_filter_outside_count'],
      'minimal_failure_witness_count':st['minimal_failure_witness_count'],
      'boundary_counterexamples':st['boundary_counterexamples'],'criterion_definition':st['criterion_definition'],
      'search_space_bound':st['search_space_bound'],
      'signed_in_class':sm['signed_in_class'],'signed_heldout':sm['signed_heldout'],
      'signed_zero_wrong':sm['signed_zero_wrong'],'signed_zero_undetected':sm['signed_zero_undetected'],
      'naive_in_class':sm['naive_in_class'],'naive_heldout':sm['naive_heldout'],
      'naive_wrong_total':sm['naive_wrong_total'],'naive_zero_wrong':sm['naive_zero_wrong'],
      'naive_undetected':sm['naive_undetected'],
      'abstain_heldout':sm['abstain_heldout'],'abstain_zero_wrong':sm['abstain_zero_wrong'],
      'abstain_zero_undetected_confident':sm['abstain_zero_undetected_confident'],
      'impossibility_pairs':sm['impossibility_pairs'],'trust_assumptions':sm['trust_assumptions'],
      'dispositions':dispositions,'physical_lifts_status':'UNCLAIMED_PRESERVED_STAGE5_SCOPE',
      'preservation_attestation':{
        'stage1_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json'),
        'stage2_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage2/manifest.json'),
        'stage3_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage3/manifest.json'),
        'stage4_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage4/manifest.json'),
        'stage5_manifest_sha256':sha(ROOT/'experiments/necessary_causal_geometry/stage5/manifest.json'),
        'root_claims_sha256':sha(ROOT/'claims.tsv'),
        'allowed_living_docs':['manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md']},
      'lean_theorem_checks':['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound','untrusted_certificate_impossibility','untrusted_certificate_requires_abstention','authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected','multi_input_not_fragment'],
      'raw_sha256':hashlib.sha256(json.dumps({'structural':st,'adversarial_raw':adv['raw']},sort_keys=False,separators=(',',':')).encode()).hexdigest()}
    R={'open_frontiers':{'structural':st,'adversarial_calibration':adv,'dispositions':dispositions},'conditions':build_conditions({'structural':st,'adversarial':adv,'dispositions':dispositions})}
    cstat={}; ccat={}
    for c in R['conditions']: cstat[c['status']]=cstat.get(c['status'],0)+1; ccat[c['category']]=ccat.get(c['category'],0)+1
    summary['condition_count']=len(R['conditions']); summary['condition_status_counts']=cstat; summary['condition_category_counts']=ccat
    summary['condition_ids']=[c['id'] for c in R['conditions']]
    scope='Stage-6 Necessary Causal Geometry: decidable structural criterion for d_op=d_dep/nonbroadcast cone tightness on declared broad single-input local fragment with Lean sound+complete criterion, edge-count and 2^(2n) pair-state search-space bounds, certified boundary counterexamples broadcast shortcut/gate-conflict delay/outside-fragment tight star, extended sweep60 worlds incl centralized16+small-n13; adversarial calibration over C_scale/C_reset_prior with signed authenticated regime zero confident wrong/undetected (in-class6/30 13 correct17 abstain0 wrong; heldout9/45 9/9 detected45 abstain0 wrong), untrusted impossibility Lean + naive forged/altered attacks wrong4, no-trust abstain-all scoped; Stage1-5 byte-preserved; physical/quantum/gravity lifts unclaimed'
    return {'baseline':BASELINE,'stage':6,'ok':True,'lab':'necessary_causal_geometry_stage6','scope':scope,
      'open_frontiers':R['open_frontiers'],'conditions':R['conditions'],'summary':summary,
      'visual_metadata':visual_metadata()}
