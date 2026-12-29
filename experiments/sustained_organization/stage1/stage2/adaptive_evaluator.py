"""Evaluator/oracle for Stage-2 adaptive intervention protocol."""
from __future__ import annotations
import json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
POOL=set(''.join(map(str,w)) for w in __import__('itertools').product((0,1),repeat=3))

def run_observer(public_path,hidden,mode,budget):
    with tempfile.TemporaryDirectory() as td:
        sb=Path(td); pub=sb/'adaptive_public.json'; pub.write_bytes(Path(public_path).read_bytes())
        cmd=[sys.executable,str(HERE/'adaptive_observer.py'),'--public',str(pub),'--mode',mode,'--budget',str(budget)]
        pr=subprocess.Popen(cmd,cwd=str(sb),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        used_counts={}; predictions=None; transcript=[]
        while True:
            line=pr.stdout.readline()
            if not line: break
            msg=json.loads(line)
            if msg.get('type')=='query':
                cid=msg['case_id']; w=msg['word']
                if cid not in hidden['cases'] or w not in POOL:
                    raise RuntimeError('invalid query')
                used_counts[cid]=used_counts.get(cid,0)+1
                if used_counts[cid]>budget: raise RuntimeError('query budget exceeded')
                tr=hidden['cases'][cid]['full_traces_up_to_4'][w]
                transcript.append({'case_id':cid,'word':w})
                pr.stdin.write(json.dumps({'trace':tr})+'\n'); pr.stdin.flush()
            elif msg.get('type')=='predictions':
                predictions=msg['predictions']; break
        pr.stdin.close(); rc=pr.wait(timeout=120)
        if rc!=0 or predictions is None: raise RuntimeError('observer failed rc=%s'%rc)
        return predictions,transcript

def evaluate(public,hidden,preds,transcript,mode,budget):
    cases={}; comp_model_counts={}
    cell_unique=cell_compat=cell_abstain=wrong_cells=0
    unique_cases=ambig_cases=abstain_cases=wrong_cases=0
    in_class_wrong=0
    for rec in public['cases']:
        cid=rec['case_id']; truth=hidden['cases'][cid]; pr=preds.get(cid,{})
        qpreds=pr.get('query_predictions',{}); comp_model_counts[cid]=pr.get('compatible_models')
        u=c=a=w=0; failed=False
        for q in rec.get('queries_used',[]):
            if q in rec['queries']: raise RuntimeError('query overlaps scored target cell')
        for q in rec['queries']:
            val=qpreds.get(q,{'status':'abstain','values':[]})
            st=val.get('status','abstain')
            if st=='unique':
                cell_unique+=1
                if val.get('values',[None])[0]==truth['query_outputs'][q]: u+=1
                else: w+=1; failed=True
            elif st=='compatible_set':
                cell_compat+=1
                if truth['query_outputs'][q] in val.get('values',[]): c+=1
                else: w+=1; failed=True
            else:
                cell_abstain+=1; a+=1
        wrong_cells+=w
        if failed:
            wrong_cases+=1; case_status='wrong'
            if truth['n_states']<=3: in_class_wrong+=w
        elif a>0:
            abstain_cases+=1; case_status='abstention'
        elif c>0:
            ambig_cases+=1; case_status='compatible_set_ambiguity'
        else:
            unique_cases+=1; case_status='unique_recovery'
        cases[cid]={'status':case_status,'unique_cells':u,'compatible_cells':c,'abstain_cells':a,'wrong_cells':w,
                    'compatible_models':comp_model_counts[cid],'queries_used':pr.get('queries_used',[]),
                    'in_class':truth['n_states']<=3}
    return {'mode':mode,'budget':budget,'cases':cases,'summary':{
        'total_cases':len(public['cases']),'unique_recovery_cases':unique_cases,
        'compatible_set_ambiguity_cases':ambig_cases,'abstention_cases':abstain_cases,'wrong_cases':wrong_cases,
        'in_class_wrong_cells':in_class_wrong,'cell_unique':cell_unique,'cell_compatible_set':cell_compat,
        'cell_abstain':cell_abstain,'wrong_cells':wrong_cells,
        'total_queries_used':len(transcript),'compatible_model_counts':comp_model_counts}}
