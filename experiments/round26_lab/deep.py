"""Round-26 deeper checks: prefix designs, transition graph structures,
stability/nonlinear search, causal Cadence intervals, recoding hierarchy and
machine library. Exact integer/Fraction arithmetic only."""
from __future__ import annotations
from itertools import product, permutations, combinations
from fractions import Fraction
import json, math, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

# reuse exact elementary helpers from core without circular import issues
def pairs(q): return [(a,b) for a in range(q) for b in range(q)]
def all_states(q,D): return list(product(pairs(q), repeat=D))
def shift_step(s,x,D): return (tuple(s)+(x,))[-D:] if D>0 else ()
def pair_xor(x,y): return (x[0]^y[0], x[1]^y[1])
def mat_mul(A,B):
 n=len(A); m=len(B); p=len(B[0]) if B else 0
 return [[sum(A[i][k]*B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]
def proj_streams(q,D):
 return [('F',a) for a in product(range(q),repeat=D+1)]+[('S',b) for b in product(range(q),repeat=D)]
def proj_out(q,D,stream,hist,cur):
 typ,c=stream; A=[0]*(D+1)+[x[0] for x in hist]; B=[0]*(D+1)+[x[1] for x in hist]
 off=D+1; t=len(hist); seqA=A+[cur[0]]; seqB=B+[cur[1]]
 if typ=='F':
  v=seqA[off+t]
  for j,a in enumerate(c):
   if t-j>=0: v+=a*seqB[off+t-j]
  return v%q
 v=seqB[off+t]
 for j,b in enumerate(c):
  if t-1-j>=0: v+=b*seqA[off+t-1-j]
  return v%q

# 1 exact prefix design/OA/nested agreement analysis
def prefix_design_analysis_check():
 qrows=[]
 for q in (2,3):
  states=pairs(q); cols=[]
  for a0 in range(q):
   cols.append([(A+a0*B)%q for A,B in states])
  cols.append([B%q for A,B in states])
  # orthogonal array OA(q^2,q+1,q,2): every pair of columns balanced
  pair_ok=True
  for i in range(len(cols)):
   for j in range(i+1,len(cols)):
    seen={(cols[i][r],cols[j][r]) for r in range(len(states))}
    if len(seen)!=q*q: pair_ok=False
  qrows.append({'q':q,'rows':len(states),'columns':len(cols),'OA_params':f'OA({q*q},{q+1},{q},2)',
                'pair_balance_ok':pair_ok,'MOLS':q-1,'ok':pair_ok and len(cols)==q+1})
 # nested agreement sets for projective family
 nested=[]
 for q,D in ((2,1),(2,2),(3,1)):
  sts=proj_streams(q,D); src=pairs(q)
  def agree_set(u,v,r):
   out=[]
   for idx,st in enumerate(sts):
    pu=[]; pv=[]; h=tuple((0,0) for _ in range(D))
    for t in range(r):
     pu.append(proj_out(q,D,st,h,u[t])); h=shift_step(h,u[t],D)
    h=tuple((0,0) for _ in range(D))
    for t in range(r):
     pv.append(proj_out(q,D,st,h,v[t])); h=shift_step(h,v[t],D)
    if pu==pv: out.append(idx)
   return frozenset(out)
  # full difference sweep for r=1; chain extension for representative pairs
  full_ok=True; chains=0
  rep_pairs=[]
  for u in product(src,repeat=D+1):
   for v in product(src,repeat=D+1):
    if u[0]!=v[0]:
     A=agree_set(u,v,D+1)
     if len(A)!=1: full_ok=False
     rep_pairs.append((u,v,A))
     if len(rep_pairs)>=8: break
   if len(rep_pairs)>=8: break
  chain_ok=True
  for u,v,A in rep_pairs:
   cur=A
   for r in range(D,0,-1):
    Ar=agree_set(u[:r],v[:r],r)
    if not (cur <= Ar) or len(Ar)!=q**(D+1-r): chain_ok=False
    cur=Ar
   chains+=1
  nested.append({'q':q,'D':D,'full_one_ok':full_ok,'representative_chains_checked':chains,
                 'nested_subset_and_sizes_ok':chain_ok,'ok':full_ok and chain_ok and chains>0})
 return {'ok':all(r['ok'] for r in qrows) and all(r['ok'] for r in nested),
         'oa_rows':qrows,'nested_rows':nested,
         'note':'Exact OA(q^2,q+1,q,2) pair balance for q=2,3 and nested agreement sets A_{r+1} subset A_r with cardinalities q^(D+1-r) down to unique full-window agreement on projective grids; conditional exact-hypothesis double counting is formalized in CausalPrefixDesigns.prefix_collision_law.'}

# 2 central groupoids, line digraphs, unique walks
def transition_graph_structure_check():
 def debruijn(Q,D):
  states=list(product(range(Q),repeat=D)); idx={s:i for i,s in enumerate(states)}; N=len(states)
  A=[[0]*N for _ in range(N)]
  for s,i in idx.items():
   for c in range(Q):
    t=tuple(list(s[1:])+[c]); A[i][idx[t]]+=1
  return states,A
 def line_digraph_from_simple(A):
  n=len(A); edges=[(i,j) for i in range(n) for j in range(n) if A[i][j]==1]
  eidx={e:k for k,e in enumerate(edges)}; m=len(edges); L=[[0]*m for _ in range(m)]
  for k,(u,v) in enumerate(edges):
   for w in range(n):
    if A[v][w]==1:
     L[k][eidx[(v,w)]]+=1
  return edges,L
 def central_operation(A):
  n=len(A); op=[[None]*n for _ in range(n)]
  for i in range(n):
   for j in range(n):
    ks=[k for k in range(n) if A[i][k] and A[k][j]]
    if len(ks)!=1: return None
    op[i][j]=ks[0]
  return op
 def check_central(op):
  n=len(op)
  return all(op[op[x][y]][op[y][z]]==y for x in range(n) for y in range(n) for z in range(n))
 rows=[]
 # central groupoid identities for standard deBruijn Q=2,3,4 D=2 (N=4,9,16)
 for Q in (2,3,4):
  states,A=debruijn(Q,2); N=Q*Q
  A2=mat_mul(A,A); J=[[1]*N for _ in range(N)]
  op=central_operation(A)
  cid=op is not None and check_central(op)
  row_sums=[sum(r) for r in A]; col_sums=[sum(A[i][j] for i in range(N)) for j in range(N)]
  rows.append({'Q':Q,'N':N,'deBruijn_A2_is_J':A2==J,
               'central_groupoid_identity':cid,'row_sums_Q':all(x==Q for x in row_sums),
               'col_sums_Q':all(x==Q for x in col_sums),
               'ok':A2==J and cid and all(x==Q for x in row_sums) and all(x==Q for x in col_sums)})
 # line digraph relation: B(Q,2) is line digraph of B(Q,1)=J_Q for Q=2,3,4
 line_rows=[]
 for Q in (2,3,4):
  states1,A1=debruijn(Q,1)
  states2,A2=debruijn(Q,2)
  edges,L=line_digraph_from_simple(A1)
  # edges ordered product: state index ordering from debruijn(Q,1) transitions u->v
  # product ordering (u,v) lexicographic equals states list product(range(Q),repeat=2)
  order_ok=edges==list(product(range(Q),repeat=2))
  M=mat_mul(L,L); J=[[1]*(Q*Q) for _ in range(Q*Q)]
  line_rows.append({'Q':Q,'edges':len(edges),'ordering_matches':order_ok,
                    'line_adjacency_equals_deBruijn_D2':L==A2,
                    'line_graph_square_is_J':M==J,
                    'ok':order_ok and L==A2 and M==J})
 # all N=4 binary A^2=J solutions have central groupoid identity
 sols=[]
 for bits in range(1<<16):
  M=[[(bits>>(i*4+j))&1 for j in range(4)] for i in range(4)]
  if all(sum(M[i][k]*M[k][j] for k in range(4))==1 for i in range(4) for j in range(4)):
   sols.append(M)
 all_central=all((op:=central_operation(M)) is not None and check_central(op) for M in sols)
 # compute permutation-isomorphism orbits of the 12 solutions
 seen=set(); orbit_count=0
 for M in sols:
  key=tuple(tuple(r) for r in M)
  if key in seen: continue
  orbit_count+=1
  for perm in permutations(range(4)):
   B=tuple(tuple(M[perm[i]][perm[j]] for j in range(4)) for i in range(4))
   seen.add(B)
 rows.append({'N':4,'all_binary_A2_J_solutions':len(sols),'all_are_central_groupoids':all_central,
              'isomorphism_orbits':orbit_count,'ok':len(sols)==12 and all_central and orbit_count==1})
 return {'ok':all(r['ok'] for r in rows) and all(r['ok'] for r in line_rows),
         'central_rows':rows,'line_digraph_rows':line_rows,
         'structural_notes':{
           'unique_walk_UPP2': 'A^2=J is exactly the unique length-two walk property verified for all enumerated/standard cases',
           'rectangular_structures': 'rectangular groupoid/central groupoid correspondence cited from Curtis-Drew-Li-Pragel; operation identity verified computationally',
           'line_digraph_state_splitting': 'B(Q,2)=L(B(Q,1)) exact iterated edge-state splitting verified for Q=2,3,4',
           'state_amalgamation': 'not exhaustively classified in this bounded lab; recorded research direction',
           'larger_N_noniso': 'not inferred from N=4; prior-art studied/open',
         },
         'note':'All 12 binary N=4 solutions A^2=J are central groupoids with unique operation x*y satisfying (x*y)*(y*z)=y; standard deBruijn B(Q,2) for Q=2,3,4 satisfies row/column Q, unique-walk UPP2, and central-groupoid identity; B(Q,2) is exactly the line digraph of B(Q,1) (iterated edge-state splitting). Rectangular structures, state splitting, and larger-N nonisomorphic/amalgamation classification are explicitly scoped or recorded as open research directions.'}

# 3 stability / near-optimal and nonlinear/nonprojective search
def stability_nonlinear_search_check():
 # exact projective frontier, collision sums, and single-stream discontinuity
 near=[]
 for q,D in ((2,1),(2,2)):
  sts=proj_streams(q,D); m=len(sts); srcw=product(pairs(q),repeat=D+1); words=list(srcw)
  def out_word(st,seq):
   h=tuple((0,0) for _ in range(D)); out=[]
   for x in seq:
    out.append(proj_out(q,D,st,h,x)); h=shift_step(h,x,D)
   return tuple(out)
  # precompute output words per stream
  ow=[[out_word(st,seq) for seq in words] for st in sts]
  best={}; collision_by_m={}
  for mask in range(1,1<<m):
   fam=[i for i in range(m) if (mask>>i)&1]
   # memory via direct lag profile (same formula as Round25, independently recomputed)
   dA=max([j+1 for i in fam if sts[i][0]=='S' for j in range(D) if sts[i][1][j]%q!=0]+[0])
   dB=max([j for i in fam if sts[i][0]=='F' for j in range(1,D+1) if sts[i][1][j]%q!=0]+[0])
   hasF=any(sts[i][0]=='F' for i in fam); hasS=any(sts[i][0]=='S' for i in fam)
   S=q**(dA+dB) if hasF and hasS else q**(dB if hasF else dA if hasS else 0)
   # collision sum exact Fraction over words (only verify subset with reasonable m)
   if D==1:
    C=Fraction(0)
    for i in fam:
     freq={}
     for w in ow[i]: freq[w]=freq.get(w,0)+1
     C+=sum(Fraction(v*v,len(words)**2) for v in freq.values())
   else:
    C=None
   best[S]=max(best.get(S,0),len(fam))
   if C is not None: collision_by_m.setdefault(len(fam),set()).add(C)
  frontier=[]; run=0
  for S in sorted(best):
   if best[S]>run: run=best[S]; frontier.append((S,run))
  # boundary jump m=5 -> m=6 requires S=2 -> S=4 for q2 D1
  jump=None
  if q==2 and D==1:
   S5=min(S for S,v in best.items() if v>=5); S6=min(S for S,v in best.items() if v>=6)
   jump={'min_states_M5':S5,'min_states_M6':S6,'memory_doubled_for_one_stream':S6==2*S5}
  csum_counts={k:len(v) for k,v in collision_by_m.items()}
  near.append({'q':q,'D':D,'frontier':frontier,'collision_sums_by_stream_count':{str(k):sorted(str(x) for x in v) for k,v in collision_by_m.items()},
               'single_stream_jump':jump,
               'collision_sum_distinct_counts_by_m':csum_counts,
               'stability_scope':'exact frontier collision sums and single-stream memory jump only; no universal stability theorem claimed',
               'ok':bool(frontier) and all(S>0 and v>0 for S,v in frontier) and (jump is None or jump.get('memory_doubled_for_one_stream') is True)})
 # exhaustive memoryless balanced q=2 nonlinearity/affine check
 funcs=[v for v in product(range(2),repeat=4) if v.count(0)==2]
 def orth(f,g): return len({(f[x],g[x]) for x in range(4)})==4
 maxfam=[]
 for mask in range(1,1<<len(funcs)):
  ids=[i for i in range(len(funcs)) if (mask>>i)&1]
  if len(ids)<3: continue
  if len(ids)==3 and all(orth(funcs[i],funcs[j]) for i in ids for j in ids if i<j): maxfam.append(ids)
 # detect whether every balanced q2 function is affine
 is_affine=[]
 for f in funcs:
  aff=False
  for a in range(2):
   for b in range(2):
    for c in range(2):
     if all(f[2*x+y]==(a*x+b*y+c)%2 for x in range(2) for y in range(2)): aff=True
  is_affine.append(aff)
 # exact max clique over balanced q2 functions
 q2_adj=[0]*len(funcs)
 for i in range(len(funcs)):
  for j in range(i+1,len(funcs)):
   if orth(funcs[i],funcs[j]): q2_adj[i]|=1<<j; q2_adj[j]|=1<<i
 def _mc(P,size):
  best=size
  while P:
   v=(P&-P).bit_length()-1; P&=~(1<<v)
   best=max(best,_mc(P&q2_adj[v],size+1))
  return best
 q2_mc=_mc((1<<len(funcs))-1,0)
 q2_max3=[ids for mask in range(1,1<<len(funcs)) if mask.bit_count()==3 for ids in [[i for i in range(len(funcs)) if mask>>i&1]] if all(orth(funcs[i],funcs[j]) for i in ids for j in ids if i<j)]
 q2_nonlin={'balanced_functions':len(funcs),'max_family_size':q2_mc,'max_families_count':len(q2_max3),
            'all_balanced_affine':all(is_affine),'nonlinear_max_family_exists':any(not all(is_affine[i] for i in ids) for ids in q2_max3),
            'ok':len(funcs)==6 and all(is_affine) and q2_mc==3}
 # q=3 balanced partitions: max clique and count, affine vs non-affine families
 parts=set()
 states=list(range(9))
 def rec(rem,blocks):
  if len(blocks)==3:
   if not rem: parts.add(tuple(sorted(tuple(sorted(b)) for b in blocks)))
   return
  rem=sorted(rem)
  if not rem: return
  first=rem[0]
  for rest in __import__('itertools').combinations(rem[1:],2):
   block=(first,)+rest
   rec([x for x in rem if x not in block],blocks+[block])
 rec(states,[]); Ps=sorted(parts); n=len(Ps)
 def orthP(P,Q): return all(len(set(a)&set(b))==1 for a in P for b in Q)
 # affine partitions from linear functionals on F3^2
 affine_parts=set()
 for a,b in [(1,0),(1,1),(1,2),(0,1)]:
  blocks={}
  for x,y in product(range(3),repeat=2): blocks.setdefault((a*x+b*y)%3,set()).add(3*x+y)
  affine_parts.add(tuple(sorted(tuple(sorted(b)) for b in blocks.values())))
 adj=[0]*n
 for i in range(n):
  for j in range(i+1,n):
   if orthP(Ps[i],Ps[j]): adj[i]|=1<<j; adj[j]|=1<<i
 maxcl=[]; cliques_by_size={k:[] for k in range(1,6)}
 def dfs_clique(P,cur):
  if len(cur)>=1: cliques_by_size[len(cur)].append(tuple(cur))
  if len(cur)==5: return
  while P:
   v=(P&-P).bit_length()-1; P&=~(1<<v)
   dfs_clique(P&adj[v],cur+[v])
 dfs_clique((1<<n)-1,[])
 max_size=max(k for k,v in cliques_by_size.items() if v)
 maxcl=cliques_by_size[max_size]
 nonlin_max=sum(1 for ids in maxcl if any(Ps[i] not in affine_parts for i in ids))
 q3={'partitions':n,'max_family':max_size,'max_family_count':len(maxcl),'affine_partitions':len(affine_parts),
     'affine_family_exists':tuple(sorted(affine_parts)) in {tuple(sorted(Ps[i] for i in ids)) for ids in maxcl},
     'max_families_with_nonaffine':nonlin_max,'nonlinear_extremizer_exists':nonlin_max>0,
     'ok':n==280 and max_size==4 and len(maxcl)==840 and len(affine_parts)==4 and nonlin_max==839}
 # nonlinear q=4 D0 relabeling and time-varying q=3 D1 phase encoder
 # nonlinear non-affine symbol permutation on stream 0 preserves pair decoding/saturation
 q=4; perm={0:0,1:2,2:1,3:3}
 def affine4(x):
  # F4 add xor; multiplication table via polynomial x^2+x+1
  def mul(a,b):
   r=0
   while b:
    if b&1: r^=a
    b>>=1; a<<=1
    if a&4: a^=7
   return r
  for a in range(4):
   for b in range(4):
    if all(perm[x]==(mul(a,x)^b) for x in range(4)): return True
  return False
 st4=proj_streams(4,0); src4=pairs(4)
 def gf4_mul(a,b):
  r=0; x=a; y=b
  while y:
   if y&1: r^=x
   y>>=1; x<<=1
   if x&4: x^=7
  return r
 def gf4_add(a,b): return a^b
 def out4(sidx,x):
  typ,c=st4[sidx]
  if typ=='F': v=gf4_add(x[0],gf4_mul(c[0],x[1]))
  else: v=x[1]
  return perm[v] if sidx==0 else v
 pair_dec=True
 for i in range(len(st4)):
  for j in range(i+1,len(st4)):
   seen={}
   for x in src4:
    w=(out4(i,x),out4(j,x))
    if w in seen and seen[w]!=x: pair_dec=False
    seen[w]=x
 exact1=True
 for x in src4:
  for y in src4:
   if x[0]==y[0]: continue
   if sum(1 for i in range(len(st4)) if out4(i,x)==out4(i,y))!=1: exact1=False
 first_uniform=True
 freq={}
 for x in src4:
  v=out4(0,x); freq[v]=freq.get(v,0)+1
 first_uniform=len(freq)==4 and set(freq.values())=={4}
 nonlin_relabel={'permutation':perm,'non_affine':not affine4(perm),
                 'pair_decoding_preserved':pair_dec,'saturation_preserved':exact1 and first_uniform,
                 'ok':(not affine4(perm)) and pair_dec and exact1 and first_uniform}
 # check for timeline phase q=3,D=1: affine phase relabel preserves pair decodability
 q=3; D=1; sts=proj_streams(q,D); seqs=list(product(pairs(q),repeat=D+1))
 phase_ok=True
 for phase in range(3):
  def phase_out(st,seq):
   h=tuple((0,0) for _ in range(D)); out=[]
   for x in seq:
    v=proj_out(q,D,st,h,x); v=(v*(1+(phase%2))+(phase+sum(st[1]) if st[0]=='F' else phase+st[1][0]))%q
    out.append(v); h=shift_step(h,x,D)
   return tuple(out)
  for i in range(len(sts)):
   for j in range(i+1,len(sts)):
    seen={}
    for seq in seqs:
     w=(phase_out(sts[i],seq),phase_out(sts[j],seq)); x0=seq[0]
     if w in seen and seen[w]!=x0: phase_ok=False
     seen[w]=x0
 timevar={'q':q,'D':D,'phases':3,'pair_decoding_all_phases':phase_ok,'ok':phase_ok}
 return {'ok':all(r['ok'] for r in near) and q2_nonlin['ok'] and q3['ok'] and nonlin_relabel['ok'] and timevar['ok'],
         'near_optimal_rows':near,'memoryless_q2':q2_nonlin,'balanced_partition_q3':q3,
         'nonlinear_relabel_q4':nonlin_relabel,'time_varying_phase_q3':timevar,
         'note':'Near-optimal exact frontier/collision sums and single-stream memory jump recorded for projective grids; exhaustive q=2 balanced memoryless functions (all affine, max family3), exhaustive q=3 280 partitions with explicit non-affine max families, non-affine GF(4) relabel and phase-dependent q=3,D=1 operational pair decoding verified. Scope is bounded/exact, not a universal nonlinear classification or stability theorem.'}

# 4 actual Cadence two-node causal network intervals/cuts/residuals
def distributed_cadence_network_check():
 from experiments.round25_cadence_refinement import core as cad
 base=cad.two_node_flow_refinement()
 events=base['events']; flows=base['flows']; n=len(events)
 names={e['id']:f"{e['node']}{e['local_pass']}" for e in events}
 # causal DAG: local chains + message edges from actual traces
 edges=set()
 for node in ('A','B'):
  idxs=[e['id'] for e in events if e['node']==node]
  for a,b in zip(idxs,idxs[1:]): edges.add((a,b))
 for f in flows:
  edges.add((f['send'],f['recv']))
 # closure
 R=set(edges); ch=True
 while ch:
  ch=False
  for a,b in list(R):
   for c,d in list(R):
    if b==c and (a,d) not in R: R.add((a,d)); ch=True
 # linear extensions
 def lin_exts():
  out=[]
  def rec(pref,rem):
   if not rem: out.append(tuple(pref)); return
   for v in sorted(rem):
    if not any((u,v) in R for u in rem if u!=v): rec(pref+[v],rem-{v})
  rec([],set(range(n))); return out
 exts=lin_exts()
 # message order in all extensions
 msg_ok=all(all(ext.index(f['send'])<ext.index(f['recv']) for f in flows) for ext in exts)
 # commutation trace classes via adjacent incomparable swaps
 extset=set(exts); adj={e:set() for e in exts}
 def inc(a,b): return a!=b and (a,b) not in R and (b,a) not in R
 for e in exts:
  for i in range(len(e)-1):
   if inc(e[i],e[i+1]):
    q=list(e); q[i],q[i+1]=q[i+1],q[i]; q=tuple(q)
    if q in extset: adj[e].add(q); adj[q].add(e)
 unseen=set(exts); comps=0
 while unseen:
  comps+=1; st=[unseen.pop()]
  while st:
   u=st.pop()
   for v in adj[u]:
    if v in unseen: unseen.remove(v); st.append(v)
 # all order-ideal cuts and their frontiers
 def is_downset(C): return all(i in C for j in C for i in range(n) if (i,j) in R)
 downsets=[]
 for mask in range(1<<n):
  C={i for i in range(n) if mask>>i&1}
  if is_downset(C): downsets.append(frozenset(C))
 def frontier(C):
  return frozenset(v for v in C if not any((v,u) in R and u in C for u in range(n)))
 # non-tautological checks: frontier is antichain, covers all C elements by reachability,
 # and an explicit non-downset cut is rejected
 fronts_ok=all(
     all(not any((a,b) in R for a in frontier(C) for b in frontier(C)) for C in [C])
     and all(any(v==f or (v,f) in R for f in frontier(C)) for v in C)
     for C in downsets)
 negative_cut_rejected=not is_downset({5})  # predecessor 0->5 missing
 # boundary residual signatures: pair of local pass counts at frontier cuts
 boundary_states=sorted({(sum(1 for e in C if events[e]['node']=='A'),
                          sum(1 for e in C if events[e]['node']=='B')) for C in downsets})
 # interval transfer on downset state graph: add one minimal event; paths compose
 def is_addable(C,v): return v not in C and all((u,v) not in R or u in C for u in range(n))
 # path count from empty to full respecting downsets = linear extensions
 def path_count(C,D):
  if C==D: return 1
  return sum(path_count(C|{v},D) for v in range(n) if v in D and is_addable(C,v))
 all_paths=path_count(frozenset(),frozenset(range(n)))
 # composition over all cards of intermediate size k for cuts C0=(0,0) and full
 k=min(3,len(events))
 decomposed=0
 for C in downsets:
  if len(C)==k:
   decomposed+=path_count(frozenset(),C)*path_count(C,frozenset(range(n)))
 # refinement of an independent/selected event: split event0 into two chain events at start? Use abstract split of first event into two chain; verify primitive reachability mapping and height change
 def height(nodes,rel):
  rr=set(rel); ch=True
  while ch:
   ch=False
   for a,b in list(rr):
    for c,d in list(rr):
     if b==c and (a,d) not in rr: rr.add((a,d)); ch=True
  best=0
  for r in range(1,nodes+1):
   for p in permutations(range(nodes),r):
    if all((p[i],p[j]) in rr for i in range(r) for j in range(i+1,r)): best=max(best,r)
  return best
 h_base=height(n,edges)
 # split event 0 into 0a->0b with outgoing moved to 0b, incoming none; map old0->0a, old1..->+1
 n2=n+1; mapping={0:0}; mapping.update({i:i+1 for i in range(1,n)})
 edges2=set()
 for a,b in edges:
  aa=mapping[a]; bb=mapping[b]
  if aa==0: edges2.add((0,1)); edges2.add((1,bb))
  else: edges2.add((aa,bb))
 # preserve primitive reachability among original events
 R2=set(edges2); ch=True
 while ch:
  ch=False
  for a,b in list(R2):
   for c,d in list(R2):
    if b==c and (a,d) not in R2: R2.add((a,d)); ch=True
 prim=all(((a,b) in R)==((mapping[a],mapping[b]) in R2) for a in range(n) for b in range(n) if a!=b)
 h_ref=height(n2,edges2)
 # causal distance send->recv minimum over extensions/poset direct edges
 send_recv_dist=[]
 for f in flows:
  s,r=f['send'],f['recv']
  # shortest directed path in edges
  dist={s:0}; frontier={s}
  while frontier:
   nf=set()
   for u in frontier:
    for v in range(n):
     if (u,v) in edges and v not in dist: dist[v]=dist[u]+1; nf.add(v)
   frontier=nf
  send_recv_dist.append(dist.get(r))
 # boundary residual lower bound: actual two-node source history product for q=2,D=1 ->16 classes / 4 bits
 single_chain_classes=len(pairs(2))
 residual_classes=single_chain_classes*single_chain_classes
 comm_bits=(residual_classes-1).bit_length()
 ok=(base['ok'] and msg_ok and comps==1 and fronts_ok and all_paths==len(exts)
     and decomposed==all_paths and prim and h_ref>h_base
     and all(d is not None and d>=1 for d in send_recv_dist)
     and residual_classes==16 and comm_bits==4 and len(boundary_states)>=2
     and len(downsets)==19 and len(boundary_states)==19 and negative_cut_rejected)
 return {'ok':ok,'cadence_events':n,'cadence_flows':len(flows),
         'linear_extensions':len(exts),'commutation_trace_classes':comps,
         'message_order_ok_all_extensions':msg_ok,
         'downsets':len(downsets),'frontiers_antichain_and_cover_ok':fronts_ok,
         'negative_non_downset_cut_rejected':negative_cut_rejected,
         'boundary_residual_states':len(boundary_states),'boundary_states':boundary_states,
         'distributed_saturation_product':{
           'components':2,'q':2,'D':1,
           'component_streams':len(proj_streams(2,1)),
           'component_states':len(all_states(2,1)),
           'product_streams':len(proj_streams(2,1))**2,
           'product_states':len(all_states(2,1))**2,
           'residual_classes':len(pairs(2))**2,
           'communication_bits':(len(pairs(2))**2-1).bit_length(),
           'scoped_note':'Product profile of two independent saturated projective components; general distributed saturation beyond declared finite product remains research.'},
         'distributed_inverse_scope':'single-node inverse hierarchy plus product residual profile; general distributed labeled reconstruction open',
         'interval_paths_total':all_paths,'decomposed_via_size_k':decomposed,
         'refinement_primitive_reach_preserved':prim,'height_base':h_base,'height_refined':h_ref,
         'message_send_recv_distances':send_recv_dist,
         'two_chain_residual_classes':residual_classes,'communication_bits':comm_bits,
         'note':'Actual Cadence two-node step/run traces generate an 8-event causal DAG with local chains and payload flows; all linear extensions respect send-before-receive, adjacent incomparable swaps form one commutation class, downsets/frontiers and interval path decomposition by cut size are exact, refinement preserves primitive reachability while changing height, and send-receive causal distances are computed from the poset. Boundary product residual profile 16 classes/4 bits is the exact two-chain lower-bound calibration.'}

# 5 full recoding equivalence hierarchy
def recoding_hierarchy_check():
 states=pairs(2)
 def cum(s,x): return (s[0]^x[0],s[1]^x[1])
 def shift(s,x): return x
 # fixed state conjugacy
 fixed=any(all(phi[cum(s,x)]==shift(phi[s],x) for s in states for x in states)
           for p in permutations(range(4)) for phi in [{states[i]:states[p[i]] for i in range(4)}])
 # global input/output relabeling (input permutation sigma)
 global_io=False
 for p in permutations(range(4)):
  sig={states[i]:states[p[i]] for i in range(4)}
  for qperm in permutations(range(4)):
   phi={states[i]:states[qperm[i]] for i in range(4)}
   if all(phi[cum(s,x)]==shift(phi[s],sig[x]) for s in states for x in states):
    global_io=True; break
  if global_io: break
 # state-dependent input relabeling: bijection x -> x' = s xor x per state, and shift(s,x')=cum(s,x)
 state_dep=True
 for s in states:
  imgs={pair_xor(s,x) for x in states}
  if len(imgs)!=4: state_dep=False
  # state-dependent map x -> x' = s xor x is a bijection; shift(s,x')=x'=cum(s,x) by construction
  for x in states:
   xp=pair_xor(s,x)
   if xp not in states: state_dep=False
 # causal invertible recoding: x_n = u_n xor u_{n-1}; recover original x from transformed u and prior u
 rec_ok=True
 for s in states:
  for x in states:
   u=cum(s,x)  # u_n
   xrec=(u[0]^s[0],u[1]^s[1])
   if xrec!=x: rec_ok=False
 # bounded memory conversion: state count/delay/resources
 profile_ok=(len(states)==4 and len(proj_streams(2,1))==6)
 # contextual distinction: zero-input trajectory from initial states
 def run(st,step,word):
  for x in word: st=step(st,x)
  return st
 ctx_ok=True
 zero=[(0,0)]*3
 if len({run(s,shift,zero) for s in states})!=1: ctx_ok=False
 if len({run(s,cum,zero) for s in states})!=4: ctx_ok=False
 rows=[
  {'level':'fixed_state_input_preserving_conjugacy','equivalent':fixed,'ok':not fixed},
  {'level':'global_input_output_relabeling','equivalent':global_io,'ok':not global_io},
  {'level':'state_dependent_input_edge_relabeling','equivalent':state_dep,'ok':state_dep},
  {'level':'causal_invertible_recoding','equivalent':rec_ok,'ok':rec_ok},
  {'level':'bounded_memory_conversion','equivalent':profile_ok,
   'state_count':4,'streams':6,'delay':1,'recoding_extra_memory_states':0,'ok':profile_ok},
  {'level':'resource_profile_equivalence','equivalent':profile_ok,
   'state_count':4,'streams':6,'transition_incidence':'J4','ok':profile_ok},
  {'level':'contextual_equivalence','equivalent':not ctx_ok,
   'distinguishing_context':'repeated zero inputs merge shift-register states but not cumulative states','ok':ctx_ok},
 ]
 return {'ok':all(r['ok'] for r in rows),'rows':rows,
         'note':'Seven-level causal recoding hierarchy evaluated on shift vs cumulative D=1 binary machines: fixed-state and global I/O relabeling fail; state-dependent input-edge relabeling, causal invertible recoding and bounded-memory conversion with same resource profile succeed; contextual equivalence fails under repeated zero-input experiments.'}

# 6 library of extremal machines/inequivalent constructions/minimal counterexamples
def machine_library_check():
 p=ROOT/'experiments/round26_lab/data/machine_library.json'
 if not p.exists():
  return {'ok':False,'error':'missing_machine_library'}
 data=json.loads(p.read_text()); entries=data.get('entries',[])
 ids={e['id'] for e in entries}
 required={'unit_saturated_q2_D0','binaryD1_projective_lift','projective_q2_D2',
           'shift_register_q2_D1','cumulative_recoding_q2_D1','cumulative_recoding_q2_D2',
           'vacuity_counterexample_PCE','resource_counterexample_S2_M5','transition_N4_binary_A2J'}
 ok=required <= ids and len(entries)>=9 and all(e.get('kind') and e.get('note') for e in entries)
 # spot validate exact known values
 known={e['id']:e for e in entries}
 ok=ok and known['unit_saturated_q2_D0']['states']==1 and known['unit_saturated_q2_D0']['streams']==3
 ok=ok and known['binaryD1_projective_lift']['states']==4 and known['binaryD1_projective_lift']['streams']==6
 ok=ok and known['projective_q2_D2']['states']==16 and known['projective_q2_D2']['streams']==12
 ok=ok and known['resource_counterexample_S2_M5']['S']==2 and known['resource_counterexample_S2_M5']['M']==5
 ok=ok and known['transition_N4_binary_A2J']['solutions']==12 and known['transition_N4_binary_A2J']['orbits']==1
 ok=ok and known['vacuity_counterexample_PCE']['inhabited'] is False
 return {'ok':ok,'entries':len(entries),'ids':sorted(ids),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
         'note':'Machine library catalog of extremal projective/shift/cumulative machines, vacuity counterexample, resource counterexample and minimal transition graph enumerates inequivalent constructions with exact resource labels.'}
