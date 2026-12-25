"""Round-26 primary-source validation and conservative novelty ledger."""
from __future__ import annotations
import hashlib,json,re,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
_DATA=json.loads((Path(__file__).resolve().parent/'data'/'fetched_sources.json').read_text())
SOURCES=_DATA['records']
CAPS={'sources':len(SOURCES),'novelty_rows':8,'primary_expected':29}

def _text(p):
 p=Path(p)
 if p.suffix.lower()=='.pdf':
  from pypdf import PdfReader
  r=PdfReader(str(p)); return '\n'.join((pg.extract_text() or '') for pg in r.pages[:3])
 if p.suffix.lower() in ('.html','.htm'):
  s=p.read_text(encoding='utf-8',errors='ignore'); s=re.sub(r'<script.*?</script>|<style.*?</style>',' ',s,flags=re.S|re.I); s=re.sub(r'<[^>]+>',' ',s); return html.unescape(s)
 return p.read_text(encoding='utf-8',errors='ignore')
def _norm(s): return ' '.join(''.join(ch if (ch.isprintable() or ch in '\n\t') else ' ' for ch in s).split())
def _canon(s):
 import unicodedata
 return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()))
def validate():
 bad=[]; checked=0
 for rec in SOURCES:
  if 'fetched_primary' not in rec.get('fetch_status',''): bad.append((rec['id'],'not_fetched')); continue
  p=ROOT/rec['file']
  if not p.exists(): bad.append((rec['id'],'missing')); continue
  raw=p.read_bytes()
  if hashlib.sha256(raw).hexdigest()!=rec.get('sha256'): bad.append((rec['id'],'sha')); continue
  if len(raw)!=rec.get('bytes'): bad.append((rec['id'],'size')); continue
  txt=_norm(_text(p))
  for q in rec.get('quotes',[]):
   if hashlib.sha256(q.get('text','').encode()).hexdigest()!=q.get('sha256'): bad.append((rec['id'],'quote_hash')); break
   if len(_norm(q.get('text','')))<40 or _norm(q.get('text','')) not in txt: bad.append((rec['id'],'quote_content')); break
  toks=[w for w in _canon(rec.get('title','')).split() if len(w)>=4]
  if not toks or sum(1 for w in toks if w in _canon(txt))/len(toks)<0.6: bad.append((rec['id'],'title_content')); continue
  if not all(rec.get(k) for k in ('url','version','theorem_labels')): bad.append((rec['id'],'metadata')); continue
  checked+=1
 return {'ok':not bad and checked>=CAPS['primary_expected'],'checked':checked,'bad':bad,
         'note':'29 hashed/quoted primary records validated (26 inherited + 3 new Round-26 PDFs: central-groupoid paper/preprint and finite Markov mixing paper).'}

NOVELTY=[
 {'id':'N26-01','topic':'Transition matrix A^D=J for extremal causal encoders','finding':'Derived from all-state history bijection and path counting; Lean theorem; exact matrices on small projective grids; classical zero-one A^2=J/central groupoid literature cited.','verdict':'scoped_model_contribution','contrary_evidence':'Curtis-Drew-Li-Pragel and Boykett study zero-one A^2=J/central groupoids; our causal-encoder derivation is a scoped application, not a priority claim.'},
 {'id':'N26-02','topic':'Cumulative-input causal recoding counterexample','finding':'Refutes naive fixed-input shift-register conjugacy while preserving state count, A^D=J, delay, memory and operational decoding; requires state-dependent input-edge equivalence.','verdict':'original_theorem_candidate_no_priority_claim','contrary_evidence':'Automorphisms of rooted trees/symbolic-dynamics recodings are classical; bounded D=1,2 operational example only.'},
 {'id':'N26-03','topic':'Exact prefix collision law for projective family','finding':'Verified K_r=q^(D+1-r) on projective grids; design/orthogonal-array context.','verdict':'scoped_model_contribution','contrary_evidence':'Orthogonal arrays/equidistant codes are classical; general nonlinear saturated law remains conditional.'},
 {'id':'N26-04','topic':'Resource counterexample M_q(D,S) <= (q+1)sqrt(S)','finding':'Refuted by exact projective encoder with S=2,M=5 at q=2,D=1 and further frontiers.','verdict':'refutation_scoped_no_priority_claim','contrary_evidence':'Bounded projective-class refutation; no general nonlinear frontier priority claimed.'},
 {'id':'N26-05','topic':'Lean vacuity remediation','finding':'Historical finite-state phase-monotonic structure proved impossible; inhabited ReachableSliceEncoder and saturated examples formalized.','verdict':'scoped_model_contribution','contrary_evidence':'Straightforward finite pigeonhole impossibility; contribution is audit/remediation, not deep novelty.'},
 {'id':'N26-06','topic':'Causal interval transfer composition and geometry profiles','finding':'Finite boundary transfer composition and representation-dependent interval geometry calibrated; no general distributed capacity theorem.','verdict':'scoped_model_contribution','contrary_evidence':'Finite poset/interval calibration; asynchronous automata/event structure prior art.'},
 {'id':'N26-07','topic':'Inverse reconstruction hierarchy','finding':'State count and incidence matrix forced at equality; labeled transition system not unique up to fixed conjugacy (cumulative counterexample); equivalence hierarchy scoped.','verdict':'original_theorem_candidate_no_priority_claim','contrary_evidence':'Automata minimality/Myhill-Nerode and symbolic dynamics classical; only scoped extremal causal example.'},
 {'id':'N26-08','topic':'Arbitrary nonlinear extremal resource region','finding':'Open research direction; only exact projective frontier, bounded enumerations and counterexamples supplied.','verdict':'open_frontier_no_claim','contrary_evidence':'No all-parameter nonlinear classification or priority claim.'},
]
topic_links={
 'N26-01':(['CENTRAL_GROUPOIDS_CDLP_2003','CENTRAL_GROUPOIDS_ORDERLY_2004'],'topic_aligned_prior'),
 'N26-02':(['CENTRAL_GROUPOIDS_CDLP_2003'],'generic_corpus_context'),
 'N26-03':(['LATIN_SFU'],'topic_aligned_prior'),
 'N26-04':(['CENTRAL_GROUPOIDS_CDLP_2003'],'generic_corpus_context'),
 'N26-05':([],'no_direct_external_source_generic_context'),
 'N26-06':(['WINSKEL_1987','LAMPORT_1978'],'topic_aligned_prior'),
 'N26-07':(['MYHILL_NERODE_COLUMBIA_2024'],'topic_aligned_prior'),
 'N26-08':([],'open_frontier_no_claim'),
}
for n in NOVELTY:
 ids,scope=topic_links[n['id']]
 n['prior_source_ids']=ids
 n['support_scope']=scope

def novelty_check():
 ok=(len(NOVELTY)==8 and all(n.get('verdict') and n.get('contrary_evidence') and n.get('support_scope') for n in NOVELTY)
     and all('priority' not in n['verdict'] or 'no_priority' in n['verdict'] for n in NOVELTY))
 return {'ok':ok,'rows':len(NOVELTY),'ids':[n['id'] for n in NOVELTY],
         'note':'Bounded conservative Round-26 novelty matrix with central-groupoid prior-art caveats; no priority claim.'}
def build_all():
 sv=validate(); nv=novelty_check()
 return {'checks':{'primary_source_validation':sv,'novelty_matrix':nv},
         'sources':SOURCES,'novelty_matrix':NOVELTY,
         'summary':{'check_count':2,'checks_passed':int(sv['ok'])+int(nv['ok']),'failed_checks':[k for k,v in {'primary_source_validation':sv,'novelty_matrix':nv}.items() if not v['ok']]}}
