"""Stage-4 results assembly."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[6]))
from experiments.sustained_organization.stage1.stage2.stage3.stage4 import monotonicity
BASELINE='f6f20da5'
PROPS=monotonicity.PROPS
def visual_metadata():
    root=Path(__file__).resolve().parents[6]; out={}
    bp=root/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'; bs=bp.read_text()
    m=re.search(r'<metadata>(.*?)</metadata>',bs); ws=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
    out['boundary_table']={'metadata':json.loads(m.group(1)) if m else None,'max_bar_width':max(ws) if ws else None,
      'sha256':hashlib.sha256(bp.read_bytes()).hexdigest(),'has_all_six_properties':all(k in bs for k in PROPS)}
    files={}
    for name in ['monotonicity_failures.svg','restriction_status.svg','adaptive4_classes_interventions.svg']:
        fp=root/'notes/sustained_organization/stage1/stage2/stage3/stage4/visualizations'/name
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),
          'metadata':json.loads(mm.group(1)) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage4_svgs']=files; out['stage4_svg_count']=len(files); return out
def _status_counts(block):
    c={'necessary':0,'sufficient':0,'open':0}
    for r in block['restrictions'].values():
        for p,d in r['properties'].items(): c[d['status']]=c.get(d['status'],0)+1
    return c
def build_results(m=None,ad=None):
    if m is None: m=monotonicity.build_monotonicity()
    base=Path(__file__).resolve().parent/'data'
    if ad is None: ad=json.loads((base/'adaptive4_summary.json').read_text())
    bs=m['bridge']; pol=ad['summary']['policies']
    summary={
      'stage2_world_total':bs['stage2_world_total'],'stage2_class_count':bs['stage2_class_count'],
      'bridge_formula_ok':bs['formula_ok'],'bridge_coverage_ok':bs['coverage_ok'],
      'base_point_count':len(m['point_tables']['base']),'bandwidth_point_count':len(m['point_tables']['bandwidth']),
      'stochastic_point_count':len(m['point_tables']['stochastic']),'async_point_count':len(m['point_tables']['async']),
      'base_restriction_count':len(m['base']['restrictions']),'bandwidth_restriction_count':len(m['bandwidth']['restrictions']),
      'stochastic_restriction_count':len(m['stochastic']['restrictions']),'async_restriction_count':len(m['async']['restrictions']),
      'base_failure_pair_counts':{p:len(m['base']['base_failure_sets'][p]) for p in PROPS},
      'bandwidth_failure_pair_counts':{p:len(m['bandwidth']['base_failure_sets'][p]) for p in PROPS},
      'stochastic_failure_pair_counts':{p:len(m['stochastic']['base_failure_sets'][p]) for p in PROPS},
      'async_failure_pair_counts':{p:len(m['async']['base_failure_sets'][p]) for p in PROPS},
      'base_restriction_status_counts':_status_counts(m['base']),
      'bandwidth_restriction_status_counts':_status_counts(m['bandwidth']),
      'stochastic_restriction_status_counts':_status_counts(m['stochastic']),
      'async_restriction_status_counts':_status_counts(m['async']),
      'adaptive_case_count':ad['summary']['policies']['passive']['total_cases'],
      'adaptive_structural_class_counts':ad['summary']['case_structural_class_counts'],
      'adaptive_structural_class_count':len(ad['summary']['case_structural_class_counts']),
      'adaptive_n7_n8_case_ids':ad['summary']['n7_n8_case_ids'],
      'randomized_policy_count':len(ad['summary']['randomized_policies']),
      'interventional_policy_count':len(ad['summary']['interventional_policies']),
      'adaptive_zero_in_class_wrong_all':ad['summary']['zero_in_class_wrong_all'],
      'adaptive_policy_metrics':{p:{k:pol[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in pol},
      'nonidentifiability_pairs_certified':sum(1 for c in ad['nonidentifiability_pairs'] if c['no_bounded_query_resolves_class']),
      'intervention_certificates_separating':sum(1 for c in ad['intervention_certificates'] if c['intervention_separates_machines']),
      'intervention_2v3_witness':bool(any(c['is_2_vs_3_witness'] and c['intervention_separates_machines'] for c in ad['intervention_certificates']))
    }
    return {'baseline':BASELINE,'stage':4,'ok':True,'lab':'sustained_organization_stage4',
      'scope':'Stage-4 monotonicity-restoration study over Stage-2 18,688-world family + chain + bounded centralized/bandwidth/stochastic/async subclasses; adaptive lab n=2..8 with 4 structural classes, randomized policies and intervention probe; no physics/agency claims',
      'monotonicity':m,'adaptive_lab':ad,'bridge':bs,'summary':summary,'visual_metadata':visual_metadata()}
