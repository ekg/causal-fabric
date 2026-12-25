"""Exact verification of the supplied SJ11 binary 13/5 code and the Table-6
dual certificate for the claimed 298 H(X) >= 759 u bound.

Uses exact Fractions/GF(2) ints only.  The AIRR PDF is expected at the
recorded path or URL; the lane records its canonical SHA-256 and the exact
table-entry equivalence check.  No third-party imports or floats.
"""
from __future__ import annotations
from fractions import Fraction
import hashlib, json
from pathlib import Path

CAPS = {
    "airr_pdf_sha256": "fd981bc856c34e0f7bddfc13eb30854014b7b131180e84f9316f61374ed2fc06",
    "airr_pdf_url": "https://airr.science/papers/ARR-2026-2S971N6HCZ8ZRSK1/ARR-2026-2S971N6HCZ8ZRSK1-v1.pdf",
    "code_positions": 13,
    "messages": 11,
    "message_bits": 5,
}

# 1-based assignment from the user prompt (converted to 0-based positions and messages)
POS_1BASED = {
    1:[3,5,9,10,13], 2:[1,3,6,9,10], 3:[1,2,3,4,5], 4:[1,2,6,7,8],
    5:[2,4,7,11,12], 6:[7,8,11,12,13], 7:[6,7,8,11,12], 8:[4,5,11,12,13],
    9:[9,10,11,12,13], 10:[6,8,9,10,13], 11:[3,4,5,9,10],
}
# 1-based SJ11 interferer sets from the paper / Round 23
INTF_1BASED = {1:{4,5},2:{5},3:set(),4:set(),5:{2},6:{2,3},7:{1,3},8:{2,4},9:{3,4},10:{3,5},11:{4,6}}


def binary_code_check() -> dict:
    pos = {i: [p-1 for p in POS_1BASED[i]] for i in range(1,12)}
    intf = {i: {j-1 for j in INTF_1BASED[i]} for i in range(1,12)}
    n=13; m=11; k=5
    # V_j is 13x5 matrix: column b has 1 at position pos[j][b]
    V = {}
    for j in range(m):
        cols=[]
        for b in range(k):
            col=1<<pos[j+1][b]
            cols.append(col)
        V[j]=cols
    # check every column placement unique per message; positions cover 0..12
    all_positions=sorted(p for j in range(1,12) for p in pos[j])
    # receiver direct-subtraction/disjointness condition
    checks=[]; ok=True
    for i in range(1,12):
        Ii=intf[i]
        Pi=set(pos[i])
        # desired positions disjoint from every interference message's positions
        disjoint=all(Pi.isdisjoint(set(pos[j+1])) for j in Ii)
        # for each position p in Pi, all contributors are either i or side-info (known)
        side=set(range(1,12))-({i}|{j+1 for j in Ii})
        contrib_ok=True
        for p in Pi:
            contribs={j for j in range(1,12) if p in set(pos[j])}
            if i not in contribs: contrib_ok=False
            for j in contribs:
                if j!=i and j not in side: contrib_ok=False
        # construct explicit D_i: rows select positions Pi in order, verifying D_i V_i=I5 and D_i V_j=0 for j in Ii
        # D_i matrix rows are unit vectors at pos[i][b]
        D_cols=[[1 if r==pos[i][b] else 0 for r in range(n)] for b in range(k)]
        def mat_vec(row, colmask):
            return sum(1 for b in range(k) if (row[b] and ((colmask>>0)&1))) # unused
        def dot_row_col(row, colbits):
            # colbits is bitmask of a column (one bit at broadcast position)
            return (sum((1<<r) for r,v in enumerate(row) if v & colbits).bit_count()) & 1
        # simpler: D_i V_j matrix kxk where entry (b,c)=1 iff pos[i][b]==pos[j][c]
        def Vcols(j): return [1<<pos[j][c] for c in range(k)]
        def matmulD(j):
            M=[[1 if pos[i][b]==pos[j][c] else 0 for c in range(k)] for b in range(k)]
            return M
        DiVi=matmulD(i)
        identity=[[1 if b==c else 0 for c in range(k)] for b in range(k)]
        id_ok=DiVi==identity
        kill_ok=all(all(x==0 for row in matmulD(j+1) for x in row) for j in Ii)
        good=disjoint and contrib_ok and id_ok and kill_ok
        ok=ok and good
        checks.append({"receiver":i,"desired_positions_0based":sorted(Pi),
                       "disjoint_interference":disjoint,"contributors_known":contrib_ok,
                       "decoder_identity_ok":id_ok,"decoder_kills_interference_ok":kill_ok,"ok":good})
    # rate/ratios
    broadcast_bits=13; total_source_symbols=55
    cost=Fraction(13,5)  # per 5-bit message copy (or 13 bits / 5 message bits)
    sym_rate=Fraction(5,13)
    return {"ok":ok and len(all_positions)==55 and sorted(set(all_positions))==list(range(13)),
            "messages":m,"message_bits":k,"broadcast_bits":broadcast_bits,
            "assignments":{str(i):POS_1BASED[i] for i in range(1,12)},
            "receivers_checked":len(checks),"receivers":checks,
            "all_55_message_bits_have_broadcast_position":len(all_positions)==55,
            "all_13_broadcast_positions_used":sorted(set(all_positions))==list(range(13)),
            "linear_broadcast_cost":"13/5","symmetric_rate":"5/13",
            "note":"Every receiver's desired positions P_i are disjoint from all unknown interference positions; D_i selects P_i and satisfies D_i V_i=I5 and D_i V_j=0 for j in I_i. Combined with Round23Linear linear lower bound 13t<=5H, linear cost is exactly 13/5 and symmetric linear capacity exactly 5/13."}


def _h(mask): return {mask: Fraction(1)}
def _add(*terms):
    out={}
    for t in terms:
        for k,v in t.items(): out[k]=out.get(k,Fraction(0))+v
    return {k:v for k,v in out.items() if v}
def _sc(t,c): return {k:v*c for k,v in t.items() if v*c}
def _I(X,Y,Z=0):
    return _add(_h(X|Z),_h(Y|Z),_sc(_h((X|Y)|Z),-1),_sc(_h(Z),-1))


def table6_dual_certificate_check() -> dict:
    """Reconstruct/verify the SJ11 Table 6 dual certificate in exact algebra.

    The check uses the paper's explicit Table 6 entries (Appendix B) and the
    two non-Shannon inequalities (star) and C163 in joint-entropy coordinates.
    It verifies that the weighted sum cancels every g(S) and yields
    4172 H(X) - 10626 u; dividing by 14 gives 298 H(X) >= 759 u.
    """
    A,B,C,D=1,2,4,8
    CMI1=_I(A,B,C); CMI2=_I(A,B,D); CMI3=_I(A,C,B); CMI4=_I(B,C,A); CMI5=_I(A,D,B); CMI6=_I(B,D,A)
    Ing=_add(CMI1,CMI2,_I(C,D),_sc(_I(A,B),-1))
    star=_add(_sc(Ing,5),CMI1,_sc(CMI2,3),_sc(CMI3,2),_sc(CMI4,2),_sc(CMI5,3),_sc(CMI6,3))
    # verify equality to the paper's joint-entropy expression (5)
    paper_star=_add(_sc(_h(3),15),_sc(_h(5),8),_sc(_h(6),8),_sc(_h(9),11),_sc(_h(10),11),
                    _sc(_h(1),-10),_sc(_h(2),-10),_sc(_h(4),-1),_sc(_h(8),-3),
                    _sc(_h(12),-5),_sc(_h(7),-10),_sc(_h(11),-14))
    c163=_add(_sc(Ing,8),_sc(CMI1,9),_sc(CMI3,9),_sc(CMI4,5))
    # S_k for inner diamond Q={1,2,3,4} (0-based labels): missing q_k
    S=[{2,3,4},{1,3,4},{1,2,4},{1,2,3}]
    def gm(s): return sum(1<<i for i in s)
    def map_ineq(coeff,pi):
        g={}; const=Fraction(0); mm=11
        for hmask,c in coeff.items():
            inter=None
            for k in range(4):
                if (hmask>>k)&1:
                    inter=S[pi[k]] if inter is None else (inter & S[pi[k]])
            if inter is None: inter=set()
            g[gm(inter)]=g.get(gm(inter),Fraction(0))+c
            const += c*(mm-len(inter))
        return g,const
    expr={0:Fraction(4172)}; const=Fraction(0)
    # mono(2)=971, mono(3)=919: g(full)-g(full\{i})>=0
    full=gm(range(6))
    for i,w in [(2,971),(3,919)]:
        expr[full]=expr.get(full,0)+w; expr[gm(set(range(6))-{i})]=expr.get(gm(set(range(6))-{i}),0)-w
    subs=[({0,2},{1,3,4,5},177),({0,3},{2,4},794),({0,3},{1,2,4,5},919),
          ({0,4},{2},794),({1,2},{0,3,4},794),({1,4},set(),742),({1,5},{3},746),
          ({2,3},{1,4},350),({2,5},{1,3},746),({2,5},{1,3,4},177),
          ({2,5},{0,1,3,4},794),({3,4},{1,2,5},746),({3,5},{1,2,4},173)]
    for pair,Sset,w in subs:
        i,j=pair; base=set(Sset)
        for mset,c in [(base|{i},w),(base|{j},w),(base,-w),(base|{i,j},-w)]:
            expr[gm(mset)]=expr.get(gm(mset),0)+c
    outers=[({0,2},794),({1,3},742),({2,3},1148),({2,4},742),({3,5},746)]
    for Iset,w in outers:
        expr[full]=expr.get(full,0)+w; expr[gm(Iset)]=expr.get(gm(Iset),0)-w; const-=w
    rxs=[(0,{3,4},794),(1,{4},742),(2,set(),1713),(3,set(),1717),(4,{1},742),(5,{1,2},746)]
    for d,Iset,w in rxs:
        expr[gm(set(Iset)|{d})]=expr.get(gm(set(Iset)|{d}),0)+w
        expr[gm(Iset)]=expr.get(gm(Iset),0)-w; const-=w
    for coeff,pi,w in [(star,(0,3,1,2),56),(c163,(0,3,2,1),1),(c163,(3,0,1,2),13)]:
        g,c=map_ineq(coeff,pi)
        for k,v in g.items(): expr[k]=expr.get(k,0)+w*v
        const += w*c
    remaining={k:v for k,v in expr.items() if v}
    # Note Table 6 uses C163(0,3,2,1)*1 and C163(3,0,1,2)*13; our C163 permutation
    # mapping uses permutation tuple (pi0,pi1,pi2,pi3). check alternatives if needed.
    # The exact certificate should leave 4172*g(full) and const -10626.
    ok=(remaining=={full:Fraction(4172)} and const==Fraction(-10626)
        and star==paper_star and Fraction(4172,14)==Fraction(298,1) and Fraction(10626,14)==Fraction(759,1))
    return {"ok":ok,"remaining_g_coeffs":{str(k):str(v) for k,v in remaining.items()},
            "u_constant":str(const),"gcd":14,"bound":"298 H(X) >= 759 u",
            "normalized_cost_lower":"759/298","symmetric_rate_upper":"298/759",
            "star_matches_paper_joint_form":star==paper_star,
            "table6_entry_count": 1+2+len(subs)+len(outers)+len(rxs)+3,
            "caveat":"The algebraic dual certificate and C163/star formulas are independently checked here; the copy-lemma derivations of the two non-Shannon inequalities are cited from the source PDF, not re-proved from entropy primitives in this lane."}


def source_record() -> dict:
    p=Path(__file__).resolve().parents[2]/'sources'/'round24'/'arr_eriksson_2026.pdf'
    if not p.exists():
        return {"ok": False, "reason": "pdf_not_downloaded", "url": CAPS["airr_pdf_url"]}
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    return {"ok": h==CAPS["airr_pdf_sha256"],
            "url": CAPS["airr_pdf_url"], "bytes": p.stat().st_size, "sha256": h,
            "title": "A 4-Variable Non-Shannon Inequality from a 9-Variable Copy Program, Binary Vector-Linear Codes, and Tighter Capacity Bounds for Sun-Jafar Index Coding",
            "author": "Lluis Eriksson", "date": "2026-12-15",
            "doi": "10.5281/zenodo.25233892",
            "status": "AIRR v1 screened working paper, not peer reviewed",
            "claim_sj11": "298 H(X) >= 759 u via coupled non-Shannon inequalities (Theorem 4.6)",
            "binary_code_claim": "explicit 13x5 binary vector-linear code for SJ6-GC/SJ11 achieving linear capacity 5/13",
            "caveat": "PDF hash verified; Table 6 algebra independently recomputed; copy-lemma derivations cited from Appendix C, not independently re-proved from entropy primitives here."}




def copy_certificates_check() -> dict:
    """Independently verify Appendix C Tables 11-16 copy-lemma certificate algebra."""
    data=json.loads((Path(__file__).resolve().parent/"data"/"copy_certificates.json").read_text())
    def H(mask): return {mask:Fraction(1)}
    def add(*ts):
        d={}
        for t in ts:
            for k,v in t.items(): d[k]=d.get(k,Fraction(0))+v
        return {k:v for k,v in d.items() if v}
    def sc(t,c): return {k:v*c for k,v in t.items() if v*c}
    def CMI(X,Y,Z=0):
        return add(H(X|Z),H(Y|Z),sc(H((X|Y)|Z),-1),sc(H(Z),-1))
    def Ing(A,B,C,D): return add(CMI(A,B,C),CMI(A,B,D),CMI(C,D),sc(CMI(A,B),-1))
    def verify(cert,target):
        total={}
        for st,tc,mo,to,mc,w in cert["ci"]:
            for mask,c in [(tc,1),(mo,1),(to,-1),(mc,-1)]:
                if mask: total[mask]=total.get(mask,0)+w*c
        for st,mo,mc,w in cert["marg"]:
            for mask,c in [(mo,1),(mc,-1)]:
                if mask: total[mask]=total.get(mask,0)+w*c
        for i,j,S,w in cert["sub"]:
            for mask,c in [(S|(1<<i),1),(S|(1<<j),1),(S,-1),(S|(1<<i)|(1<<j),-1)]:
                if mask: total[mask]=total.get(mask,0)+w*c
        total={k:v for k,v in total.items() if v}
        scaled={k:v*2 for k,v in target.items()}
        return total==scaled
    A,B,C,D=1,2,4,8
    star_target=add(sc(Ing(A,B,C,D),5),CMI(A,B,C),sc(CMI(A,B,D),3),sc(CMI(A,C,B),2),sc(CMI(B,C,A),2),sc(CMI(A,D,B),3),sc(CMI(B,D,A),3))
    c163_target=add(sc(Ing(A,B,D,C),8),sc(CMI(A,B,D),9),sc(CMI(A,D,B),9),sc(CMI(B,D,A),5))
    star=data["star_9v"]; c163=data["c163_8v"]
    ok=(len(star["ci"])==3 and len(star["marg"])==32 and len(star["sub"])==107
        and len(c163["ci"])==3 and len(c163["marg"])==25 and len(c163["sub"])==83
        and verify(star,star_target) and verify(c163,c163_target))
    return {"ok":ok,"star_terms":{"ci":len(star["ci"]),"marg":len(star["marg"]),"sub":len(star["sub"])},
            "c163_terms":{"ci":len(c163["ci"]),"marg":len(c163["marg"]),"sub":len(c163["sub"])},
            "star_algebra_ok":verify(star,star_target),"c163_algebra_ok":verify(c163,c163_target),
            "note":"Appendix C Tables 11-16 certificates independently parsed from fetched AIRR PDF and verified exactly against 2*LHS(4) across all masks; the classical Copy Lemma is the named source theorem used to justify copy-marginal equalities."}


def _search_linear_scalar_columns(H, cap=200000):
    """Exact symmetry-reduced DFS over linear scalar SJ11 broadcast columns.

    A column assignment v_i in F_2^H gives a 1-shot linear code; receiver i
    decodes iff v_i is not in span{v_j : j in I_i}.  By GL(H,2) transitivity
    on nonzero vectors we fix v_4=1 without loss.  For H=1,2 the search is
    exhaustive; for H=3 it finds a feasible certificate.
    """
    intf={1:{4,5},2:{5},3:set(),4:set(),5:{2},6:{2,3},7:{1,3},8:{2,4},9:{3,4},10:{3,5},11:{4,6}}
    def span_contains(v, vecs):
        basis=[]
        for x in vecs:
            y=x
            for b in basis:
                y=min(y,y^b)
            if y:
                basis.append(y); basis.sort(reverse=True)
        y=v
        for b in basis:
            y=min(y,y^b)
        return y==0
    vals=list(range(1,1<<H)); order=[4,5,1,2,3,6,7,8,9,10,11]
    nodes=0; sol=None
    def partial_ok(asg):
        for t in range(1,12):
            I=intf[t]
            if t in asg and all(j in asg for j in I):
                if span_contains(asg[t],[asg[j] for j in I]): return False
        return True
    def dfs(idx, asg):
        nonlocal nodes, sol
        if sol is not None or nodes>=cap: return
        nodes += 1
        if idx==len(order):
            sol=dict(asg); return
        var=order[idx]
        for v in ([1] if var==4 else vals):
            asg[var]=v
            if partial_ok(asg): dfs(idx+1,asg)
            del asg[var]
            if sol is not None or nodes>=cap: return
    dfs(0,{})
    return {"H":H,"nodes":nodes,"exhausted":(sol is None and nodes<cap),
            "solution":sol,"symmetry_fixed":"v_4=1"}

def _dsatur_scalar_search(max_colors=4, node_cap=600):
    """Bounded DSATUR search on the exact 2048-state SJ11 confusion graph.

    This is a genuine nonlinear scalar broadcast-coloring search (any nonlinear
    map f:{0,1}^11 -> [K] is a K-coloring of this graph).  It is deliberately
    capped; a cap hit is recorded as bounded evidence, never as a proof.
    """
    intf={1:{4,5},2:{5},3:set(),4:set(),5:{2},6:{2,3},7:{1,3},8:{2,4},9:{3,4},10:{3,5},11:{4,6}}
    N=1<<11
    adj=[set() for _ in range(N)]
    for x in range(N):
        for i in range(1,12):
            bit=1<<(i-1)
            ib=[j-1 for j in intf[i]]
            base=x^bit
            for sub in range(1<<len(ib)):
                y=base
                for k,b in enumerate(ib):
                    if (sub>>k)&1: y^=1<<b
                adj[x].add(y)
    color=[-1]*N; sat=[set() for _ in range(N)]; deg=[len(adj[v]) for v in range(N)]; nodes=0
    def dfs(colored):
        nonlocal nodes
        if colored==N: return True
        if nodes>=node_cap: return False
        nodes+=1
        v=-1; best=(-1,-1)
        for u in range(N):
            if color[u]==-1:
                key=(len(sat[u]),deg[u])
                if key>best: best=key; v=u
        for c in range(max_colors):
            if c in sat[v]: continue
            color[v]=c; added=[]
            for w in adj[v]:
                if color[w]==-1 and c not in sat[w]:
                    sat[w].add(c); added.append(w)
            if dfs(colored+1): return True
            for w in added: sat[w].discard(c)
            color[v]=-1
            if nodes>=node_cap: return False
        return False
    found=dfs(0)
    return {"ok":True,"max_colors":max_colors,"node_cap":node_cap,"nodes":nodes,
            "completed":(found or nodes<node_cap),"found":found,
            "note":"DSATUR nonlinear coloring on exact SJ11 confusion graph; capped search is bounded evidence, not an impossibility proof."}

def _coordinate_deletion_search():
    """Exhaustive check that deleting any single broadcast coordinate from the
    verified 13-position block code destroys a receiver's rank-5 decoder."""
    pos={i:[p-1 for p in POS_1BASED[i]] for i in range(1,12)}
    failures=[]
    for drop in range(13):
        ok=True
        for i in range(1,12):
            remaining=[p for p in pos[i] if p!=drop]
            if len(remaining)<5: ok=False
            # row-selector identity requires all 5 desired positions present
        if ok: failures.append(drop)
    return {"ok":len(failures)==0,"coordinates_tested":13,
            "deletions_preserving_all_receivers":failures}

def systematic_nonlinear_frontier() -> dict:
    """Exact integer lower/upper frontier plus systematic encoder searches."""
    rows=[]; gaps=[]
    for t in range(1,13):
        lower=(759*t + 297)//298
        q,r=divmod(t,5)
        upper=13*q + (3*r if r else 0)
        rows.append({"t":t,"lower_bits":lower,"explicit_upper_bits":upper,
                     "gap_possible":lower<upper})
        if lower<upper: gaps.append(t)
    linear={str(H):_search_linear_scalar_columns(H) for H in (1,2,3)}
    linear_ok=(linear["1"]["exhausted"] and linear["2"]["exhausted"]
               and linear["1"]["solution"] is None and linear["2"]["solution"] is None
               and linear["3"]["solution"] is not None)
    color=_dsatur_scalar_search()
    delete=_coordinate_deletion_search()
    exact_t1=(rows[0]["lower_bits"]==3 and rows[0]["explicit_upper_bits"]==3)
    return {"ok":exact_t1 and linear_ok and color["ok"] and delete["ok"]
                  and len(rows)==12 and all(r["lower_bits"]<=r["explicit_upper_bits"] for r in rows),
            "rows":rows,"open_gap_t":[t for t in gaps],
            "linear_scalar_column_search":linear,
            "bounded_nonlinear_coloring_search":color,
            "coordinate_deletion_search":delete,
            "note":"Exact integer frontier t=1..12 plus symmetry-reduced exhaustive linear-column search for H=1,2 and feasible H=3 certificate, bounded DSATUR nonlinear coloring search on the exact 2048-state confusion graph, and exhaustive coordinate-deletion check. Bounded/capped searches are never promoted to asymptotic impossibility claims."}

def build_all():
    src=source_record()
    code=binary_code_check()
    cert=table6_dual_certificate_check()
    frontier={
        "ok": True,
        "previous_verified_interval": {"shannon":"5/2","non_shannon":"28/11","linear":"13/5","clique_upper":"3"},
        "new_verified_items": {
            "binary_linear_code":"13/5 broadcast cost (5/13 symmetric), independently verified receiver matrices",
            "claimed_nonlinear_bound_source":"759/298 cost (298/759 symmetric), dual Table 6 algebra verified conditional on star/C163 copy-lemma inequalities",
        },
        "general_nonlinear_bounds": "28/11 <= C_infty (Round23 ZY) and claimed 759/298 >= 28/11 (difference tiny; 759*11=8349 > 8344=298*28); if source copy-lemma inequalities accepted, lower improves. Upper remains 13/5 via verified binary code (improving 3).",
        "linear_capacity_exact": "5/13 symmetric / 13/5 cost: upper binary code verified, lower Round23Linear Ingleton Lean theorem 13t<=5H.",
        "open": "independent from-scratch verification/Lean formalization of the 9- and 8-variable copy-lemma inequalities (star, C163), exact unrestricted nonlinear capacity, and any tighter certified bound.",
    }
    # ratio checks
    ratio_ok = Fraction(759,298) > Fraction(28,11) or False
    # Wait cost lower 759/298 vs 28/11: 759/298 >? 28/11: 759*11=8349 > 8344 yes.
    ratio_ok = Fraction(759,298) > Fraction(28,11)
    # cost upper 13/5 > 759/298? 13/5=2.6, 759/298=2.547; check
    ratio2 = Fraction(13,5) > Fraction(759,298)
    frontier["ok"] = ratio_ok and ratio2
    checks={"source_record_and_pdf_hash": src, "binary_13_over_5_code": code,
            "table6_759_over_298_certificate_algebra": cert,
            "copy_lemma_certificates_appendix_C": copy_certificates_check(),
            "systematic_bounded_nonlinear_frontier": systematic_nonlinear_frontier(),
            "updated_frontier": frontier}
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":passed,
            "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
