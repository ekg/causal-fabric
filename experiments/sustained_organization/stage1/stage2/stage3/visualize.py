"""Generate deterministic Stage-3 SVG figures with embedded metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3 import atlas
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=560):
 m=json.dumps(meta,sort_keys=True,separators=(',',':'))
 (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def main():
 a=atlas.build_atlas(); ad=json.loads((HERE/'data/adaptive3_summary.json').read_text())
 # 1) tradeoff frontiers
 b=''
 for i,p in enumerate(PROPS):
  x=a['atlas'][p]; f=x['pareto_frontier']; fb=x['frontier_by_dimension']
  txt=', '.join(f for f in f)
  b+=f'<text x="25" y="{75+i*65}" font-size="14" font-family="sans-serif">{p}: frontier {esc(txt)}; min per dim (components={fb["components"]["min"]}, memory={fb["memory_bits"]["min"]}, comm={fb["communication_degree"]["min"]}, depth={fb["causal_depth"]["min"]}, shared={fb["shared_organization"]["min"]})</text>'
  b+=f'<text x="25" y="{95+i*65}" font-size="12" font-family="sans-serif">necessary points: {esc(", ".join(x["necessary_points"]) or "none")}; contingent points: {len(x["contingent_points"])}</text>'
 b+='<text x="25" y="505" font-size="13" font-family="sans-serif">18,688 Stage-2 worlds + centralized 1-site 2-bit/4-bit bounded classes; 14 resource points; no scalar necessary_lower_bound.</text>'
 b+='<text x="25" y="530" font-size="12" font-family="sans-serif">Pareto frontier over (components, memory_bits, communication_degree, causal_depth, shared_organization).</text>'
 svg('tradeoff_frontiers.svg','Multidimensional Pareto frontiers across six organization properties',b,{'figure':'tradeoff_frontiers','stage':3,'properties':6,'resource_points':a['point_count'],'worlds':a['family_worlds']})
 # 2) adaptive policy comparison
 pols=[('passive',ad['summary']['policies']['passive']),('stage2_len3_budget3',ad['summary']['policies']['stage2_len3_budget3']),('variable_depth_budget4',ad['summary']['policies']['variable_depth_budget4']),('multistep_budget5',ad['summary']['policies']['multistep_budget5'])]
 b='<text x="25" y="70" font-size="14" font-family="sans-serif">Policy (query depths / budget) — compatible cells (lower better) — out-of-class wrong cells (lower better) — queries used</text>'
 for i,(k,v) in enumerate(pols):
  y=95+i*75
  w=max(1,int(v['cell_compatible_set']/341*480))
  b+=f'<text x="25" y="{y+20}" font-size="14" font-family="sans-serif">{k}: compatible={v["cell_compatible_set"]}, out_wrong={v["out_of_class_wrong_cells"]}, unique={v["unique_recovery_cases"]}, abstain={v["abstention_cases"]}, queries={v["total_queries_used"]}</text>'
  b+=f'<rect x="25" y="{y+28}" width="{w}" height="25" fill="#4b7bec"/><text x="{35+w}" y="{y+46}" font-size="12">compatible cells {v["cell_compatible_set"]}</text>'
 b+='<text x="25" y="430" font-size="13" font-family="sans-serif">All four policies: zero in-class wrong cells; variable_depth_budget4 and multistep_budget5 both improve compatible-set ambiguity and out-of-class wrong cells relative to the Stage-2 length-3 budget-3 policy.</text>'
 b+='<text x="25" y="455" font-size="13" font-family="sans-serif">32 cases (18 main n=2-3 + 14 adversarial up to n=6 including 4 unreachable-state pairs); targets are held-out length-6 words.</text>'
 b+='<text x="25" y="480" font-size="13" font-family="sans-serif">Observer version space: all n<=3 Boolean Moore machines consistent with initial depth-2 traces + queried word traces; hidden oracle lives only in evaluator.</text>'
 svg('adaptive_policy_comparison.svg','Budgeted adaptive query policies: ambiguity and out-of-class safety',b,{'figure':'adaptive_policy_comparison','stage':3,'policies':4,'compatible_cells':{k:v['cell_compatible_set'] for k,v in pols},'out_of_class_wrong':{k:v['out_of_class_wrong_cells'] for k,v in pols},'queries':{k:v['total_queries_used'] for k,v in pols}})
 # 3) nonidentifiability pairs
 b=''
 for i,p in enumerate(ad['summary']['unreachable_pairs']):
  y=80+i*85
  b+=f'<text x="25" y="{y}" font-size="15" font-family="sans-serif">{p["pair"]}: same full traces up to length 6 = {p["same_full_traces_up_to_6"]}; unreachable in b = {p["unreachable_states_b"]}; terminal SCC counts = {p["terminal_scc_counts"]}; classes = {p["hidden_classes"]}</text>'
  b+=f'<text x="25" y="{y+24}" font-size="13" font-family="sans-serif">no_bounded_query_resolves_class = {p["no_bounded_query_resolves_class"]}</text>'
 b+='<text x="25" y="455" font-size="13" font-family="sans-serif">In each pair, machine b adds an unreachable state to machine a: every word query from the initial observable state gives identical output,</text>'
 b+='<text x="25" y="480" font-size="13" font-family="sans-serif">but the hidden structural class (unique terminal SCC including unreachable states) differs. Certified for n=2/3, 3/4, 4/5, 5/6.</text>'
 svg('nonidentifiability_pairs.svg','General non-identifiability certificates for unreachable-state pairs',b,{'figure':'nonidentifiability_pairs','stage':3,'pairs':len(ad['summary']['unreachable_pairs']),'all_certified':all(p['no_bounded_query_resolves_class'] for p in ad['summary']['unreachable_pairs'])})
 return len(list(OUT.glob('*.svg')))
if __name__=='__main__':
 print('wrote',main())
