import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; OUT=Path('notes/sustained_organization/stage1/visualizations'); OUT.mkdir(parents=True,exist_ok=True)
r=json.loads((HERE/'data/results.json').read_text()); s=r['summary']
def svg(name,title,body):
    txt=f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520"><rect width="900" height="520" fill="#fafafa"/><text x="30" y="40" font-size="22" font-family="sans-serif" font-weight="bold">{title}</text>{body}</svg>'
    (OUT/name).write_text(txt)
bars=[('distinction_closed',s['distinction_closed']),('static_viable',s['static_viable']),('periodic_viable',s['periodic_viable']),('repairable',s['repairable']),('static_not_repairable',s['static_not_repairable']),('noise_full_cycle',s['noise_full_cycle'])]
b=''
for i,(k,v) in enumerate(bars):
    y=80+i*52; w=int(v/128*600); b+=f'<text x="30" y="{y+20}" font-size="15" font-family="sans-serif">{k} = {v}</text><rect x="280" y="{y}" width="{w}" height="28" fill="#4b7bec"/><text x="{290+w}" y="{y+20}" font-size="14">{v}</text>'
svg('world_taxonomy.svg','Exhaustive 256 two-component worlds: persistence vs repair separations',b)
b='<rect x="40" y="90" width="180" height="90" rx="10" fill="#d1f2eb"/><text x="55" y="140" font-size="14">Generator: 18 hidden Moore worlds</text>'
b+='<rect x="300" y="90" width="200" height="90" rx="10" fill="#fdebd0"/><text x="315" y="125" font-size="14">Observer A / B</text><text x="315" y="150" font-size="12">isolated sandbox: public only</text>'
b+='<rect x="580" y="90" width="250" height="90" rx="10" fill="#e8daef"/><text x="595" y="125" font-size="14">Evaluator: reveal after prediction</text><text x="595" y="150" font-size="12">284/288 predicted correct; 4 abstain; 0 wrong</text>'
b+='<text x="40" y="250" font-size="16" font-family="sans-serif">Adversary: 10 cases; indistinguishable pair certified: '+str(s['adversarial_pair_certified'])+'</text>'
b+='<text x="40" y="285" font-size="16" font-family="sans-serif">Passive single-word classes: '+str(s['passive_word_000_classes'])+' vs active classes: '+str(s['active_classes'])+'</text>'
b+='<text x="40" y="320" font-size="16" font-family="sans-serif">Hidden structural terminal-SCC class: no observer prediction; adversarial pair changes class</text>'
svg('blinded_pipeline.svg','Three-team blinded Moore laboratory (held-out query prediction)',b)
b='<text x="40" y="90" font-size="16" font-family="sans-serif">Centralized degeneracy control: 1 site, 2-bit memory, 0 communication rounds, 1 repair action restores all 4 states to viable V={1,2}: '+str(s['centralized_all_restored'])+'</text>'
b+='<text x="40" y="140" font-size="16" font-family="sans-serif">Distributed 256-world separations: closed-not-repairable '+str(s['distinction_closed_not_repairable'])+', repairable-not-closed '+str(s['repairable_not_distinction_closed'])+'</text>'
svg('centralized_degeneracy.svg','Centralization vs distributed component organization',b)
print('wrote',len(list(OUT.glob('*.svg'))))
