"""Stage-3 atlas + adaptive policy results."""
from __future__ import annotations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from experiments.sustained_organization.stage1.stage2.stage3 import atlas
BASELINE='567f812e'
def visual_metadata():
    import hashlib,re
    root=Path(__file__).resolve().parents[5]
    out={}
    bp=root/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'
    bs=bp.read_text(); m=re.search(r'<metadata>(.*?)</metadata>',bs)
    rectw=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
    vb=re.search(r'viewBox="0 0 (\d+) (\d+)"',bs)
    out['boundary_table']={'file':'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg','sha256':hashlib.sha256(bp.read_bytes()).hexdigest(),
      'metadata':json.loads(m.group(1)) if m else None,'viewBox':[int(vb.group(1)),int(vb.group(2))] if vb else None,
      'bar_widths':rectw,'max_bar_width':max(rectw) if rectw else None,'has_all_six_properties':all(k in bs for k in ['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability'])}
    files={}
    for name in ['tradeoff_frontiers.svg','adaptive_policy_comparison.svg','nonidentifiability_pairs.svg']:
        fp=root/'notes/sustained_organization/stage1/stage2/stage3/visualizations'/name
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),'metadata':json.loads(mm.group(1)) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage3_svgs']=files; out['stage3_svg_count']=len(files)
    return out

def build_results():
    a=atlas.build_atlas()
    base=Path(__file__).resolve().parent/'data'
    ad=json.loads((base/'adaptive3_summary.json').read_text())
    props=list(a['atlas'].keys())
    psum={}
    for p in props:
        x=a['atlas'][p]
        psum[p]={'pareto_frontier':x['pareto_frontier'],'frontier_by_dimension':x['frontier_by_dimension'],
                 'minimal_satisfying_witness':x['minimal_satisfying_witness'],
                 'necessary_points':x['necessary_points'],'contingent_points':x['contingent_points'],
                 'sufficiency_points':x['sufficiency_points'],'point_count':len(x['points'])}
    policies={k:v for k,v in ad['summary']['policies'].items()}
    summary={'family_worlds':a['family_worlds'],'family_orbits':a['family_orbits'],'encoding_invariant':a['encoding_invariant'],
      'resource_points':a['point_count'],'world_instances_total':a['world_instances_total'],
      'property_count':len(props),
      'all_properties_have_frontier':all(len(a['atlas'][p]['pareto_frontier'])>0 for p in props),
      'policy_count':len(policies),'passive_cell_compatible':policies['passive']['cell_compatible_set'],
      'stage2_policy_cell_compatible':policies['stage2_len3_budget3']['cell_compatible_set'],
      'variable_cell_compatible':policies['variable_depth_budget4']['cell_compatible_set'],
      'multistep_cell_compatible':policies['multistep_budget5']['cell_compatible_set'],
      'passive_out_wrong':policies['passive']['out_of_class_wrong_cells'],
      'stage2_policy_out_wrong':policies['stage2_len3_budget3']['out_of_class_wrong_cells'],
      'variable_out_wrong':policies['variable_depth_budget4']['out_of_class_wrong_cells'],
      'multistep_out_wrong':policies['multistep_budget5']['out_of_class_wrong_cells'],
      'all_policies_zero_in_class_wrong':all(v['in_class_wrong_cells']==0 for v in policies.values()),
      'improved_policy_count':len(ad['summary']['policies_improving_both_vs_stage2_policy']),
      'unreachable_pair_count':len(ad['summary']['unreachable_pairs']),
      'all_unreachable_pairs_certified':all(x['no_bounded_query_resolves_class'] for x in ad['summary']['unreachable_pairs']),
      'adaptive_policy_summaries':{k:{kk:policies[k][kk] for kk in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','total_queries_used']} for k in policies}}
    return {'baseline':BASELINE,'stage':3,'ok':True,'lab':'sustained_organization_stage3',
      'scope':'Stage-3 Pareto tradeoff atlas over Stage-2 18,688-world family plus centralized 1-site 2-bit/4-bit classes; adaptive lab comparing passive, disjoint len-3, variable-depth len-3/4/5, and multi-step budgeted policies on main n=2-3 + adversarial n=4-6/unreachable pairs; no physical/agency claims',
      'atlas':a,'adaptive_lab':ad,'property_summary':psum,'summary':summary,'visual_metadata':visual_metadata()}
