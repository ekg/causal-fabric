"""Independent audit of the Round-23 Shannon-surviving separation.

Fresh implementation (no sibling imports).  Re-derives the exact 11-message
instance, verifies a 12-variable Shannon polymatroid witness, verifies the
Zhang-Yeung conditional linear-combination certificate to 11H(Y)>=28,
re-verifies the 3-bit clique code over all 2048 states, and checks the strict
gap 28/11 > 5/2.
"""
from __future__ import annotations
from fractions import Fraction

N = 11
ALL = (1 << N) - 1
Y = 1 << N

INTF = {
    1: {4, 5}, 2: {5}, 3: set(), 4: set(), 5: {2}, 6: {2, 3},
    7: {1, 3}, 8: {2, 4}, 9: {3, 4}, 10: {3, 5}, 11: {4, 6},
}
SIDE = {i: set(range(1, 12)) - ({i} | INTF[i]) for i in range(1, 12)}
PAIRS = {(1,3),(2,3),(2,4),(3,4),(3,5),(4,5),(4,6)}
TRIPLES = {(1,2,3),(1,3,5),(1,3,4),(2,3,4),(3,4,5),(2,3,5),(2,4,5),(3,4,6),(2,4,6),(4,5,6)}
CLIQUES = ({6,7,8,9,10}, {1,2,9,10,11}, {3,4,5})

def mask(*xs): return sum(1 << (x-1) for x in xs)

def Tval(E):
    xs=tuple(i+1 for i in range(N) if E>>i & 1); k=len(xs)
    if k==0: return Fraction(0)
    if k==1: return Fraction(2,5)
    if k==2: return Fraction(3,5) if xs in PAIRS else Fraction(4,5)
    if k==3: return Fraction(4,5) if xs in TRIPLES else Fraction(1)
    if k==4: return Fraction(4,5) if xs==(2,3,4,5) else Fraction(1)
    return Fraction(1)

def hval(mask12):
    m=mask12&ALL
    if mask12&Y: return 10*m.bit_count()+int(25*Tval(ALL^m))
    return 10*m.bit_count()

def verify_shannon_and_T():
    # T monotonic + all-pair submodularity
    T=[Tval(e) for e in range(1<<N)]
    t_ok=True
    for E in range(1<<N):
        for i in range(N):
            if (E>>i)&1 and T[E] < T[E^(1<<i)]: t_ok=False
    for A in range(1<<N):
        for B in range(A+1,1<<N):
            if T[A]+T[B] < T[A|B]+T[A&B]: t_ok=False; break
        if not t_ok: break
    # decoder T differences
    dec_ok=True
    for i in range(1,12):
        I=sum(1<<(j-1) for j in INTF[i]); bit=1<<(i-1)
        if T[I|bit]-T[I] != Fraction(2,5): dec_ok=False
    # h monotonic (one-bit) + all pair submodularity over 4096 masks
    h=[hval(m) for m in range(1<<(N+1))]
    mono=all(h[A]>=h[A^(1<<i)] for A in range(1<<(N+1)) for i in range(N+1) if (A>>i)&1)
    sub=True; checks=0
    for A in range(1<<(N+1)):
        for B in range(A+1,1<<(N+1)):
            checks+=1
            if h[A]+h[B] < h[A|B]+h[A&B]: sub=False; break
        if not sub: break
    dec_h=True
    for i in range(1,12):
        side=sum(1<<(j-1) for j in SIDE[i]); base=Y|side
        if h[base|(1<<(i-1))]!=h[base]: dec_h=False
    return {"ok":t_ok and dec_ok and mono and sub and dec_h and h[Y]==25 and h[1]==10 and h[Y|ALL]==h[ALL]==110,
            "T_submod":t_ok,"decoder_profile":dec_ok,"h_mono":mono,"h_submod":sub,
            "h_submod_checks":checks,"h_decoder":dec_h,"H_Y_scaled":h[Y],"H_msg_scaled":h[1]}

class Expr:
    def __init__(self): self.d={}; self.c=Fraction(0)
    @staticmethod
    def T(E):
        e=Expr()
        if E: e.d[E]=Fraction(1)
        return e
    @staticmethod
    def const(x):
        e=Expr(); e.c=Fraction(x); return e
    def add(self,o,coef=Fraction(1)):
        coef=Fraction(coef)
        for k,v in o.d.items(): self.d[k]=self.d.get(k,Fraction(0))+coef*v
        self.d={k:v for k,v in self.d.items() if v}
        self.c+=coef*o.c
        return self

def expr_add(*terms):
    e=Expr()
    for x,c in terms: e.add(x,c)
    return e

def expr_eq(a,b): return a.d==b.d and a.c==b.c

def audit_zy_certificate():
    # Atomic inequalities/equalities represented as (expr,kind)
    ineqs={}; eqs={}
    def add_ineq(name,e): ineqs[name]=e; return (name,e,'ineq')
    def add_eq(name,e): eqs[name]=e; return (name,e,'eq')
    def submod(A,B):
        return add_ineq(f"submod({A},{B})",expr_add((Expr.T(A),1),(Expr.T(B),1),(Expr.T(A|B),-1),(Expr.T(A&B),-1)))
    def mono(A,B):
        assert A&~B==0
        return add_ineq(f"mono({A},{B})",expr_add((Expr.T(B),1),(Expr.T(A),-1)))
    def dec(k,E):
        bit=1<<(k-1)
        assert not (E&bit)
        for j in INTF[k]:
            assert (E>>(j-1))&1
        return add_eq(f"dec({k},{E})",expr_add((Expr.T(E|bit),1),(Expr.T(E),-1),(Expr.const(-1),1)))
    def inf_edge(dest,i,j):
        pair=mask(i,j); bit=1<<(dest-1)
        assert i in INTF[dest] and j in INTF[dest]
        # T(pair|dest)-T(pair)-1=0 plus H-T(pair|dest)>=0
        return (f"inf_edge({dest},{i},{j})",expr_add((Expr.T(ALL),1),(Expr.T(pair),-1),(Expr.const(-1),1)),"derived")
    # Build proof as linear combinations of inequality/equality names; flatten after.
    def combo(name,items,kind='ineq'):
        # items list (proof,name,mult)
        e=Expr(); ineqc={}; eqc={}
        for p,m in items:
            m=Fraction(m)
            if p[2]=='ineq' and m<0: raise ValueError('negative ineq')
            e.add(p[1],m)
            if p[2]=='ineq': ineqc[p[0]]=ineqc.get(p[0],Fraction(0))+m
            elif p[2]=='eq': eqc[p[0]]=eqc.get(p[0],Fraction(0))+m
            else:
                # flatten derived tuple (name, expr, dicts)
                pass
        return (name,e,kind,ineqc,eqc)
    # Simpler: explicit derived proofs as flat maps to base names
    base_ineq={}; base_eq={}; proofs_eq={}; proofs_ineq={}
    def baseI(name,e): base_ineq[name]=e; return (name,'I',{name:Fraction(1)},{})
    def baseE(name,e): base_eq[name]=e; return (name,'E',{},{name:Fraction(1)})
    def comb(tag,terms,kind='I'):
        e=Expr(); ic={}; ec={}
        for term,m in terms:
            p=term; m=Fraction(m)
            if p[1]=='I' and m<0: raise ValueError('negative')
            e.add(expr_of(p),m)
            for k,v in p[2].items(): ic[k]=ic.get(k,Fraction(0))+m*v
            for k,v in p[3].items(): ec[k]=ec.get(k,Fraction(0))+m*v
        ic={k:v for k,v in ic.items() if v}; ec={k:v for k,v in ec.items() if v}
        if kind=='I': proofs_ineq[tag]=(e,ic,ec)
        else: proofs_eq[tag]=(e,ic,ec)
        return (tag,kind,ic,ec)
    # attach expr in tuple by dict lookup
    expr_lookup={}
    def expr_of(p):
        if p[1]=='I' and p[0] in base_ineq: return base_ineq[p[0]]
        if p[1]=='E' and p[0] in base_eq: return base_eq[p[0]]
        if p[1]=='I': return proofs_ineq[p[0]][0]
        return proofs_eq[p[0]][0]
    def BI(tag,e): expr_lookup[tag]=e; return baseI(tag,e)
    def BE(tag,e): expr_lookup[tag]=e; return baseE(tag,e)
    # But expr_of checks base dict; store as built
    def submod(name,A,B):
        e=expr_add((Expr.T(A),1),(Expr.T(B),1),(Expr.T(A|B),-1),(Expr.T(A&B),-1))
        base_ineq[name]=e; return (name,'I',{name:Fraction(1)},{})
    def mono(name,A,B):
        assert A&~B==0
        e=expr_add((Expr.T(B),1),(Expr.T(A),-1)); base_ineq[name]=e; return (name,'I',{name:Fraction(1)},{})
    def dec(name,k,E):
        bit=1<<(k-1); assert not (E&bit)
        for j in range(1,12):
            if (E>>(j-1))&1:
                assert j in INTF[k], (k,E,j)
        e=expr_add((Expr.T(E|bit),1),(Expr.T(E),-1),(Expr.const(-1),1))
        base_eq[name]=e; return (name,'E',{},{name:Fraction(1)})
    def inf(name,dest,i,j):
        pair=mask(i,j); bit=1<<(dest-1)
        assert i in INTF[dest] and j in INTF[dest]
        D=dec(name+"_D",dest,pair); M=mono(name+"_M",pair|bit,ALL)
        # M: H - T(pair|dest); D: T(pair|dest)-T(pair)-1
        e=expr_add((Expr.T(ALL),1),(Expr.T(pair),-1),(Expr.const(-1),1))
        proofs_ineq[name]=(e,{name+"_M":Fraction(1)},{name+"_D":Fraction(1)})
        return (name,'I',{name+"_M":Fraction(1)},{name+"_D":Fraction(1)})
    # Wait base names vs flat dict: inf proof uses base M/D names; okay.
    def zy(name,EA,EB,EC,ED):
        def h_expr(m):
            mm=m&ALL; e=Expr()
            if m&Y:
                A=ALL^mm; e.add(Expr.T(A),1); e.c+=Fraction(mm.bit_count())
            else:
                e.c+=Fraction(mm.bit_count())
            return e
        g=lambda E: Y|(ALL^E)
        A,B,C,D=g(EA),g(EB),g(EC),g(ED)
        e=Expr()
        for m,c in [(A|C,3),(A|D,3),(C|D,3),(B|C,1),(B|D,1),(C,-2),(D,-2),(A|B,-1),(A,-1),(B|C|D,-1),(A|C|D,-4)]:
            e.add(h_expr(m),c)
        base_ineq[name]=e; return (name,'I',{name:Fraction(1)},{})
    # We need derived flatten combine for inf/dec etc; rewrite combine using expr_of resolving derived recursively.
    def flat(p):
        # return expr,ic,ec with all keys base
        tag,kind,ic,ec=p
        if tag in base_ineq: return base_ineq[tag],{tag:Fraction(1)},{}
        if tag in base_eq: return base_eq[tag],{},{tag:Fraction(1)}
        e2=Expr(); nic={}; nec={}
        # keys in ic/ec are base or derived names; recurse
        for k,v in ic.items():
            pp=(k,'I',{k:v},{}) if k in base_ineq else None
            if k in base_ineq:
                e2.add(base_ineq[k],v); nic[k]=nic.get(k,Fraction(0))+v
            elif k in proofs_ineq:
                ee,ii,qq=proofs_ineq[k]; e2.add(ee,v)
                for kk,vv in ii.items(): nic[kk]=nic.get(kk,Fraction(0))+v*vv
                for kk,vv in qq.items(): nec[kk]=nec.get(kk,Fraction(0))+v*vv
            else: raise KeyError(k)
        for k,v in ec.items():
            if k in base_eq:
                e2.add(base_eq[k],v); nec[k]=nec.get(k,Fraction(0))+v
            elif k in proofs_eq:
                ee,ii,qq=proofs_eq[k]; e2.add(ee,v)
                for kk,vv in ii.items(): nic[kk]=nic.get(kk,Fraction(0))+v*vv
                for kk,vv in qq.items(): nec[kk]=nec.get(kk,Fraction(0))+v*vv
            else: raise KeyError(k)
        nic={k:v for k,v in nic.items() if v}; nec={k:v for k,v in nec.items() if v}
        return e2,nic,nec
    def comb(tag,terms):
        e=Expr(); ic={}; ec={}
        for p,m in terms:
            m=Fraction(m)
            if p[1]!='E' and m<0: raise ValueError('neg')
            ee,ii,qq=flat(p)
            e.add(ee,m)
            for k,v in ii.items(): ic[k]=ic.get(k,Fraction(0))+m*v
            for k,v in qq.items(): ec[k]=ec.get(k,Fraction(0))+m*v
        ic={k:v for k,v in ic.items() if v}; ec={k:v for k,v in ec.items() if v}
        if any(v<0 for v in ic.values()): raise ValueError('neg final')
        proofs_ineq[tag]=(e,ic,ec)
        return (tag,'I',ic,ec)
    # Build atoms
    zy1=zy('zy1',mask(2,4,5),mask(2,3,5),mask(2,3,4),mask(3,4,5))
    zy2=zy('zy2',mask(2,3,5),mask(2,4,5),mask(2,3,4),mask(3,4,5))
    P1=comb('P1',[
        (submod('s13_345',mask(1,3),mask(3,4,5)),1),
        (mono('m145',mask(1,4,5),mask(1,3,4,5)),1),
        (dec('d1_45',1,mask(4,5)),1),
        (dec('d3_0',3,0),1),
        (inf('inf13_7',7,1,3),1),
    ])
    P2=comb('P2',[
        (submod('s46_234',mask(4,6),mask(2,3,4)),1),
        (mono('m236',mask(2,3,6),mask(2,3,4,6)),1),
        (dec('d6_23',6,mask(2,3)),1),
        (dec('d4_0',4,0),1),
        (inf('inf46_11',11,4,6),1),
    ])
    P22=comb('P22',[(P1,1),(P2,1)])
    # eq25 = d5_2 + d2_0; eq3=d3_0; eq4=d4_0
    def comb_eq(tag,terms):
        e=Expr(); ic={}; ec={}
        for p,m in terms:
            m=Fraction(m); ee,ii,qq=flat(p); e.add(ee,m)
            for k,v in ii.items(): ic[k]=ic.get(k,Fraction(0))+m*v
            for k,v in qq.items(): ec[k]=ec.get(k,Fraction(0))+m*v
        ic={k:v for k,v in ic.items() if v}; ec={k:v for k,v in ec.items() if v}
        proofs_eq[tag]=(e,ic,ec); return (tag,'E',ic,ec)
    E25=comb_eq('E25f',[(dec('d5_2',5,mask(2)),1),(dec('d2_0',2,0),1)])
    E3=comb_eq('E3f',[(dec('d3_0',3,0),1)])
    E4=comb_eq('E4f',[(dec('d4_0',4,0),1)])
    P29=comb('P29',[
        (zy1,1),(inf('i8_24',8,2,4),3),(inf('i9_34',9,3,4),3),(inf('i10_35',10,3,5),1),
        (mono('m25_245',mask(2,5),mask(2,4,5)),1),(E25,2),(E3,1),(E4,4),
    ])
    P30=comb('P30',[
        (zy2,1),(inf('i10_35',10,3,5),3),(inf('i9_34',9,3,4),3),(inf('i8_24',8,2,4),1),
        (mono('m25_235',mask(2,5),mask(2,3,5)),1),(E25,2),(E3,4),(E4,1),
    ])
    P31=comb('P31',[(P29,Fraction(1,2)),(P30,Fraction(1,2))])
    final=comb('final',[(P31,1),(P22,2)])
    e,ic,ec=flat(final)
    target=expr_add((Expr.T(ALL),11),(Expr.const(-28),1))
    ok=expr_eq(e,target) and all(v>=0 for v in ic.values())
    return {"ok":ok,"final":({"T":{str(k):str(v) for k,v in e.d.items()},"const":str(e.c)}),
            "target":({"T":{str(k):str(v) for k,v in target.d.items()},"const":str(target.c)}),
            "ineq_atoms":len(base_ineq),"eq_atoms":len(base_eq),
            "final_ineq_weights":{k:str(v) for k,v in sorted(ic.items())},
            "final_eq_weights":{k:str(v) for k,v in sorted(ec.items())}}

def verify_operational():
    classes={}; ok=True
    for s in range(1<<N):
        bits=[(s>>i)&1 for i in range(N)]
        y=0
        for ci,clique in enumerate(CLIQUES):
            v=0
            for m in clique: v^=bits[m-1]
            y|=v<<ci
        classes[y]=classes.get(y,0)+1
        for i in range(1,12):
            cidx=next(ci for ci,c in enumerate(CLIQUES) if i in c)
            val=(y>>cidx)&1
            for j in CLIQUES[cidx]:
                if j!=i:
                    if j not in SIDE[i]: ok=False
                    val^=bits[j-1]
            if val!=bits[i-1]: ok=False
    return {"ok":ok and len(classes)==8 and all(v==256 for v in classes.values()),
            "states":1<<N,"classes":len(classes),"fibers":sorted(set(classes.values())),
            "gap":str(Fraction(28,11)-Fraction(5,2))}

def audit_all():
    sh=verify_shannon_and_T(); zy=audit_zy_certificate(); op=verify_operational()
    return {"ok":sh["ok"] and zy["ok"] and op["ok"],
            "shannon":sh,"zy_certificate":zy,"operational":op}
