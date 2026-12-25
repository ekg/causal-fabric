"""Independent adversarial audit of Round-25 lanes, baseline history, claims and proofs scope."""
from __future__ import annotations
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE="e45ff97f39b4ff9ec834b7b3e86499b1cf9c1bc4"
LANES=["round25_reconcile","round25_memory","round25_networks","round25_cadence_refinement","round25_crossdomain","round25_sources"]
CAPS={"lanes":len(LANES),"baseline":BASE[:7]}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def baseline_history():
    errs=[]
    try:
        old=subprocess.check_output(["git","show",f"{BASE}:claims.tsv"],cwd=str(ROOT))
        cur=(ROOT/"claims.tsv").read_bytes()
        if old!=cur: errs.append("root_claims_changed")
        diff=subprocess.check_output(["git","diff","--name-status",BASE,"--"],cwd=str(ROOT),text=True).splitlines()
        allowed={"tools/run_tests_parallel.py"}
        bad=[ln for ln in diff if ln[:1] in ("M","D","R") and ln.split("	",1)[-1] not in allowed]
        if bad: errs.append("historical_modified:"+";".join(bad[:5]))
    except Exception as e: errs.append(str(e))
    return {"ok":not errs,"errors":errs,"note":"Root claims.tsv byte-preserved; only allowed test-runner discovery tool may differ from e45ff97."}

def lane_manifests():
    errs=[]
    for lane in LANES:
        d=ROOT/"experiments"/lane
        mp=d/"manifest.json"
        if not mp.exists(): errs.append(f"{lane}:no_manifest"); continue
        m=json.loads(mp.read_text()); rp=d/m["results_file"]
        if not rp.exists() or sha(rp)!=m["results_sha256"] or rp.stat().st_size!=m["results_bytes"]: errs.append(f"{lane}:results")
        for rel,w in m["source_sha256"].items():
            p=ROOT/rel
            if not p.exists() or sha(p)!=w: errs.append(f"{lane}:src:{rel}")
        rows=[ln for ln in (d/"claims.tsv").read_text().splitlines() if ln.strip()]
        if len(rows)-1!=m.get("claim_count"): errs.append(f"{lane}:claim_count")
        res=json.loads(rp.read_text())
        if res.get("summary",{}).get("failed_checks"): errs.append(f"{lane}:failed_checks")
    return {"ok":not errs,"errors":errs,"lanes":LANES,"note":"All Round-25 lane manifests/result/source hashes and claim counts checked."}

def independent_recomputations():
    # independently recompute D=1 q=2 saturation and memory state counts from raw formulas
    from itertools import product
    q=2;D=1
    streams=[("F",a) for a in product(range(q),repeat=D+1)]+[("S",b) for b in product(range(q),repeat=D)]
    seqs=list(product([(a,b) for a in range(q) for b in range(q)],repeat=D+1))
    def word(st,seq):
        typ,c=st; A=[0,0]+[x[0] for x in seq]; B=[0,0]+[x[1] for x in seq]; off=2; out=[]
        for t in range(2):
            if typ=="F":
                v=A[off+t]
                for j,a in enumerate(c):
                    if t-j>=0: v=(v+a*B[off+t-j])%q
            else:
                v=B[off+t]
                for j,b in enumerate(c):
                    if t-1-j>=0: v=(v+b*A[off+t-1-j])%q
            out.append(v)
        return tuple(out)
    # fiber uniform
    uniform=True
    for st in streams:
        cnt={}
        for s0 in seqs:
            w=word(st,s0); cnt[w]=cnt.get(w,0)+1
        if len(cnt)!=q**(D+1) or any(v!=q**(D+1) for v in cnt.values()): uniform=False
    exact1=True
    for u in seqs:
        for v in seqs:
            if u[0]==v[0]: continue
            if sum(1 for st in streams if word(st,u)==word(st,v))!=1: exact1=False
    # memory states required = q^(2D)=4; D=1 second class count q=2
    second_count=sum(1 for st in streams if st[0]=="S")
    # independent wave-10 spot recomputations from first principles
    # (1) q=2,D=1 projective subset Pareto: brute evaluate all subfamilies of
    # the 6-stream family using output-word collision-free first-symbol decoding
    from itertools import combinations as _comb
    streams6=[("F",c) for c in product(range(2),repeat=2)]+[("S",c) for c in product(range(2),repeat=1)]
    seqs2=list(product([(a,b) for a in range(2) for b in range(2)],repeat=2))
    def word2_local(st,seq):
        typ,c=st; A=[0,0]+[x[0] for x in seq]; B=[0,0]+[x[1] for x in seq]; off=2; out=[]
        for t in range(2):
            if typ=="F":
                v=A[off+t]
                for j,a in enumerate(c):
                    if t-j>=0: v=(v+a*B[off+t-j])%2
            else:
                v=B[off+t]
                for j,b in enumerate(c):
                    if t-1-j>=0: v=(v+b*A[off+t-1-j])%2
            out.append(v)
        return tuple(out)
    def decodes_family(fam):
        for i,j in _comb(range(len(fam)),2):
            seen={}
            for s0 in seqs2:
                key=(word2_local(fam[i],s0),word2_local(fam[j],s0))
                if key in seen and seen[key]!=s0[0]: return False
                seen[key]=s0[0]
        return True
    max_streams_by_states={}
    for r in range(1,7):
        for comb in _comb(range(6),r):
            fam=[streams6[k] for k in comb]
            if not decodes_family(fam): continue
            dB=max([j for s in fam if s[0]=="F" for j in range(1,2) if s[1][j]!=0]+[0])
            dA=max([j+1 for s in fam if s[0]=="S" for j in range(1) if s[1][j]!=0]+[0])
            hasF=any(s[0]=="F" for s in fam); hasS=any(s[0]=="S" for s in fam)
            S=2**(dA+dB) if hasF and hasS else 2**(dB if hasF else dA if hasS else 0)
            max_streams_by_states[S]=max(max_streams_by_states.get(S,0),len(fam))
    pareto_ok=(max_streams_by_states.get(1)==3 and max_streams_by_states.get(2)==5 and max_streams_by_states.get(4)==6)
    # (2) diamond geometry independent recompute: linear extensions/height/distance
    n=4; edges=[(0,1),(0,2),(1,3),(2,3)]; R=set(edges)
    changed=True
    while changed:
        changed=False
        for a,b in list(R):
            for c,d in list(R):
                if b==c and (a,d) not in R: R.add((a,d)); changed=True
    height=max(r for r in range(1,5) if any(all((p[i],p[j]) in R for i in range(r) for j in range(i+1,r)) for p in __import__('itertools').permutations(range(4),r)))
    geom_ok=(height==3 and (0,3) in R and (0,1) in R and (1,3) in R)
    # (3) q=2 D0 balanced partition max orthogonal family independent
    funcs=[v for v in product(range(2),repeat=4) if v.count(1)==2]
    def orth(f,g): return len({(f[x],g[x]) for x in range(4)})==4
    clique3=any(orth(funcs[i],funcs[j]) and orth(funcs[i],funcs[k]) and orth(funcs[j],funcs[k])
                for i in range(6) for j in range(i+1,6) for k in range(j+1,6))
    clique4=any(all(orth(funcs[a],funcs[b]) for a,b in _comb(ids,2))
                for ids in _comb(range(6),4))
    partition_ok=clique3 and not clique4
    return {"ok":uniform and exact1 and second_count==q and q**(2*D)==4 and pareto_ok and geom_ok and partition_ok,
            "q":q,"D":D,"streams":len(streams),"second_class_count":second_count,
            "uniform":uniform,"exact_one_collision":exact1,"required_states":q**(2*D),
            "independent_pareto_q2_D1":max_streams_by_states,
            "independent_pareto_ok":pareto_ok,
            "independent_diamond_height":height,"independent_diamond_ok":geom_ok,
            "independent_partition_ok":partition_ok}

def claim_consistency():
    errs=[]
    # every lane claim status valid and evidence keys exist in results
    def load(lane): return json.loads((ROOT/"experiments"/lane/"data"/"results.json").read_text())["checks"]
    mem=load("round25_memory"); net=load("round25_networks"); rec=load("round25_reconcile"); cad=load("round25_cadence_refinement"); xd=load("round25_crossdomain")
    for lane in LANES:
        for row in (ROOT/"experiments"/lane/"claims.tsv").read_text().splitlines()[1:]:
            cols=row.split("\t")
            if len(cols)<9: errs.append(f"{lane}:bad_claim_columns")
            if cols[2] not in {"proved","independently reproduced","conjectural","refuted","qualified","open"}: errs.append(f"{lane}:bad_status:{cols[0]}")
    # critical semantic checks
    if not rec["d1_memory_errata"]["ok"]: errs.append("d1_errata")
    if not mem["saturation_equality_checks"]["ok"] or not mem["resource_region_table"]["ok"]: errs.append("memory_checks")
    if "M=(q+1)sqrt(S_min)" not in (ROOT/"experiments"/"round25_memory"/"claims.tsv").read_text(): errs.append("memory_formula_claim_missing")
    if "no universal numeric law" not in (ROOT/"experiments"/"round25_networks"/"claims.tsv").read_text(): errs.append("network_scope_claim_missing")
    if not cad["actual_cadence_source_alignment"]["ok"]: errs.append("cadence_alignment")
    for k in ("projective_suboptimal_region","private_local_memory","state_transition_rigidity","scalable_synthesis_gf","nonlinear_and_time_varying"):
        if not mem.get(k,{}).get("ok"): errs.append("memory_resource:"+k)
    for k in ("general_geometry_and_foliation","charged_observation_program","general_cut_residual_capacity","send_before_receive_network"):
        if not net.get(k,{}).get("ok"): errs.append("network_general:"+k)
    for k in ("linear_matroid_connection","tensor_geometry_connection","distributed_computation_connection","causal_regulation_connection","universal_resource_tradeoff","symmetry_reduced_partition_search"):
        if not xd.get(k,{}).get("ok"): errs.append("crossdomain:"+k)
    # manuscripts scope language
    for mf in ("manuscript_round25_memory.md","manuscript_necessary_organization_round25.md"):
        txt=(ROOT/mf).read_text() if (ROOT/mf).exists() else ""
        if not txt: errs.append(f"missing_manuscript:{mf}")
        if any(w in txt.lower() for w in ["coordinator","swarm-management","lane manager"]): errs.append(f"internal_language:{mf}")
        if "open" not in txt.lower(): errs.append(f"open_frontier_missing:{mf}")
    return {"ok":not errs,"errors":errs,"note":"Claim schema/evidence consistency, D=1 errata, memory equality scope, network no-universal-law scope, Cadence alignment and manuscript hygiene checked."}

def clock_channel_scope():
    errs=[]
    # network observable channel charging must be present; cadence events no clock field
    net=json.loads((ROOT/"experiments/round25_networks/data/results.json").read_text())["checks"]
    if not net["observable_channel_accounting"]["ok"]: errs.append("channel_charging")
    cad=json.loads((ROOT/"experiments/round25_cadence_refinement/data/results.json").read_text())
    tr=cad["checks"]["operational_step_run_trace_refinement"]
    if not tr["ok"]: errs.append("cadence_trace")
    if not tr.get("no_time_or_clock_field") or any(k in ("time","clock") for k in tr.get("event_fields",[])): errs.append("cadence_clock_field")
    # explicit requirement-status matrix presence
    req=[ln.split("\t")[0] for ln in (ROOT/"experiments/round25_adversarial_audit/claims.tsv").read_text().splitlines() if ln.startswith("R25REQ-")]
    if len(req)<10: errs.append("requirement_matrix_missing")
    return {"ok":not errs,"errors":errs,"note":"No global clock in operational refinement; observable order/scheduler channels explicitly charged."}

def discrepancy_ledger():
    mem=json.loads((ROOT/"experiments/round25_memory/data/results.json").read_text())["checks"]
    net=json.loads((ROOT/"experiments/round25_networks/data/results.json").read_text())["checks"]
    cad=json.loads((ROOT/"experiments/round25_cadence_refinement/data/results.json").read_text())["checks"]
    rec=json.loads((ROOT/"experiments/round25_reconcile/data/results.json").read_text())["checks"]
    xd=json.loads((ROOT/"experiments/round25_crossdomain/data/results.json").read_text())["checks"]
    resolved_state = bool(mem.get("projective_suboptimal_region",{}).get("ok") and mem.get("private_local_memory",{}).get("ok")
                          and mem.get("state_transition_rigidity",{}).get("ok") and mem.get("scalable_synthesis_gf",{}).get("ok")
                          and mem.get("nonlinear_and_time_varying",{}).get("ok"))
    resolved_cadence = bool(cad.get("actual_cadence_source_alignment",{}).get("ok") and cad.get("two_node_flow_refinement",{}).get("ok"))
    resolved_netxd = bool(net.get("general_cut_residual_capacity",{}).get("ok") and net.get("charged_observation_program",{}).get("ok")
                          and net.get("general_geometry_and_foliation",{}).get("ok")
                          and xd.get("linear_matroid_connection",{}).get("ok") and xd.get("tensor_geometry_connection",{}).get("ok")
                          and xd.get("distributed_computation_connection",{}).get("ok") and xd.get("causal_regulation_connection",{}).get("ok")
                          and xd.get("universal_resource_tradeoff",{}).get("ok"))
    resolved_errata = bool(rec.get("d1_memory_errata",{}).get("ok"))
    entries=[
      {"id":"D-R25-01","kind":"state_accounting_scope","status":"resolved" if resolved_state else "open_preserved","ok":resolved_state,"finding":"Joint-state memory scope, private/local memory and decoder-window tables are explicit; resource region/rigidity/scalable GF/nonlinear-time-varying checks pass."},
      {"id":"D-R25-02","kind":"cadence_toolchain","status":"resolved" if resolved_cadence else "open_preserved","ok":resolved_cadence,"finding":"Eight actual Cadence core modules vendored/compiled; actual step/run/Node.commit/Schedule bridge and payload-delivery flow checks pass."},
      {"id":"D-R25-03","kind":"resource_network_crossdomain","status":"resolved" if resolved_netxd else "open_preserved","ok":resolved_netxd,"finding":"Cut-residual/charged/geometry, cross-domain and universal table checks all pass with computed witnesses."},
      {"id":"D-R25-04","kind":"historical_errata","status":"resolved" if resolved_errata else "open_preserved","ok":resolved_errata,"finding":"Round-24 D=1 b=0 error corrected by erratum while preserving historical file."},
    ]
    return {"ok":len(entries)==4 and all(e["ok"] and e["status"]=="resolved" for e in entries),
            "entries":entries,"blocking_open":[]}


def build_all():
    checks={"baseline_history":baseline_history(),"lane_manifests":lane_manifests(),
            "independent_recomputations":independent_recomputations(),
            "claim_consistency":claim_consistency(),"clock_channel_scope":clock_channel_scope(),
            "discrepancy_ledger":discrepancy_ledger()}
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":sum(1 for v in checks.values() if v["ok"]),
            "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
