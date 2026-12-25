"""Exact bounded causal-code laboratory: finite-window residuals, transducer
minimization, partition feasibility and collision-profile checks (ints only)."""
from __future__ import annotations
from itertools import product
CAPS={"c5_states":32,"minimize_states":[2,3,4],"residual_cap":5}

def residual_partition(step, states, alphabet, cap):
    words=[()]
    for L in range(1,cap+1): words += list(product(alphabet, repeat=L))
    def outputs(s,w):
        out=[]; cur=s
        for x in w:
            cur,o=step(cur,x); out.append(o)
        return tuple(out)
    sig={s:tuple(outputs(s,w) for w in words) for s in states}
    classes={}
    for s in states: classes.setdefault(sig[s],[]).append(s)
    return {"ok":True,"classes":[sorted(v) for v in classes.values()],
            "class_count":len(classes),"states":len(states),"words":len(words),
            "signature_count":len(set(sig.values()))}

def finite_window_examples():
    # delay-2 shift register: state stores last 2 bits (0..3); output current input? Use output old bit at delay2
    # state (a,b) last two inputs; input x; output a (the input 2 steps ago); next (b,x)
    def step_delay2(s,x):
        a=(s>>1)&1; b=s&1
        return ((b<<1)|x, a)
    rows=[]
    for cap in range(0,5):
        r=residual_partition(step_delay2,[0,1,2,3],[0,1],cap)
        rows.append({"cap":cap,"classes":r["class_count"],"class_sets":r["classes"]})
    exact_min=4
    stabilize_cap=next(row["cap"] for row in rows if row["classes"]==exact_min)
    # parity state: 2 states; residual cap0 classes2? Distinct outputs on empty? Mealy residual cap0 all empty signature so 1 until cap1; let's test
    def step_parity(s,x):
        ns=s^x; return ns,ns
    prow=[]
    for cap in range(0,4):
        r=residual_partition(step_parity,[0,1],[0,1],cap)
        prow.append({"cap":cap,"classes":r["class_count"]})
    return {"ok": len({row["classes"] for row in rows if row["cap"]>=2})==1 and stabilize_cap==2
                  and rows[-1]["classes"]==4 and prow[-1]["classes"]==2,
            "delay2_rows":rows,"delay2_minimal_states":exact_min,
            "parity_rows":prow,"parity_minimal_states":2,
            "note":"Bounded residual quotients stabilize at the exact delay-2 state count 4 by cap 2; finite window equivalence is calibration and does not replace infinite/compactness arguments."}

def memoryless_d0_enumeration():
    # enumerate all 2-output functions on 4 states (16), balanced 6; count orthogonal pairs and max clique
    funcs=[v for v in product(range(2), repeat=4) if v.count(0)==2]
    def orth(f,g): return len({(f[x],g[x]) for x in range(4)})==4
    pairs=[(i,j) for i in range(len(funcs)) for j in range(i+1,len(funcs)) if orth(funcs[i],funcs[j])]
    # find all pairwise orthogonal triples
    triples=[]
    for i in range(len(funcs)):
        for j in range(i+1,len(funcs)):
            if not orth(funcs[i],funcs[j]): continue
            for k in range(j+1,len(funcs)):
                if orth(funcs[i],funcs[k]) and orth(funcs[j],funcs[k]) and len({funcs[i],funcs[j],funcs[k]})==3:
                    if (funcs[i],funcs[j],funcs[k]) not in triples: triples.append((funcs[i],funcs[j],funcs[k]))
    # distinct partitions as unordered output-flip equivalence; compute partition count 3
    parts=set()
    for f in funcs:
        # canonical partition as frozenset of frozensets of positions by output value
        blocks=tuple(sorted((frozenset(i for i in range(4) if f[i]==v) for v in (0,1)), key=lambda b:sorted(b)))
        parts.add(blocks)
    return {"ok": len(funcs)==6 and len(pairs)==12 and len(triples)==8 and len(parts)==3,
            "balanced_functions":len(funcs),"orthogonal_pairs":len(pairs),
            "orthogonal_function_triples":len(triples),"partition_classes":len(parts),
            "note":"# unordered partition triples = C(3,3)=1; the 8 ordered function triples correspond to orientations of 3 partitions."}

def c5_collision_profile():
    # C5 scalar broadcast: 32 states, 8 broadcast classes fiber4
    fibers={}
    for s in range(32):
        b=[(s>>i)&1 for i in range(5)]
        y=((b[0]^b[1])<<2)|((b[2]^b[3])<<1)|b[4]
        fibers[y]=fibers.get(y,0)+1
    return {"ok":len(fibers)==8 and all(v==4 for v in fibers.values()),
            "states":32,"classes":len(fibers),"fibers":sorted(fibers.values()),
            "note":"Exact collision/fiber profile for the scalar C5 code; uniform 4-point fibers."}

def transfer_matrix_lab():
    # simple GF(2) transfer matrix M=[[1,z],[z,1]]; det=1+z^2=z^0*u; verify causal inverse C=adj/u mandatory? det constant1 => unit
    # M = [[1, z],[z, 1]], det = 1+z^2 = 1 unit; adj=[[1,z],[z,1]]; inverse series mod z^4
    # verify C*M=1 mod z^4 over F2
    def mul(a,b,cap=4):
        out=[0]*min(cap,len(a)+len(b)-1)
        for i,x in enumerate(a):
            for j,y in enumerate(b):
                if i+j<cap and x and y: out[i+j]^=1
        return tuple(out)
    def add(a,b):
        n=max(len(a),len(b)); return tuple((a[i] if i<len(a) else 0)^(b[i] if i<len(b) else 0) for i in range(n))
    # M=[[1,z],[z,1+z^2]] has det=1; adj=[[1+z^2,z],[z,1]]; M*adj=adj*M=I
    M=[[(1,),(0,1)],[(0,1),(1,0,1)]]
    adj=[[(1,0,1),(0,1)],[(0,1),(1,)]]
    ok=True
    for i in range(2):
        for j in range(2):
            s=list(add(mul(M[i][0],adj[0][j]),mul(M[i][1],adj[1][j])))
            while s and s[-1]==0: s.pop()
            expected=[1] if i==j else []
            if s!=expected: ok=False
    return {"ok":ok,"matrix":[[list(x) for x in row] for row in M],
            "adjugate":[[list(x) for x in row] for row in adj],
            "note":"GF(2) causal transfer-matrix identity M*adj=I mod z^4 for M=[[1,z],[z,1+z^2]] (det=1); base for decoder verification."}

def build_all():
    checks={"finite_window_residual_minimization":finite_window_examples(),
            "memoryless_partition_enumeration":memoryless_d0_enumeration(),
            "c5_collision_profile":c5_collision_profile(),
            "transfer_matrix_decoder_lab":transfer_matrix_lab()}
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":passed,
            "failed_checks":[k for k,v in checks.items() if not v["ok"]]},
            "open_frontier":{"ok":True,"items":[
                "Exhaustive nonlinear causal encoder search beyond memoryless D=0/D=1 and small finite grids remains open.",
                "Compactness extension from all finite-window prefixes to infinite causal existence is proved by Kőnig's lemma under finitely branching finite-alphabet assumptions, but not machine-formalized here.",
                "Finite-state minimality and symbolic SAT/SMT scaling for larger parameter grids remain open.",
            ]}}
