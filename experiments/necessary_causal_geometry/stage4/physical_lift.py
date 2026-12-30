"""Stage-4 physical-lift non-identifiability witness and explicit extra-axiom scope."""
from __future__ import annotations
from fractions import Fraction
from . import general_networks as gn

def _dead_shortcut_world():
    w=gn.copy_chain_network(4); w=dict(w)
    w['id']='dead_shortcut_chain_n4_stage4lift'
    w['supplied_edges']=[list(e) for e in w['supplied_edges']]+[[0,3]]
    w['kind']='dead_shortcut_lift_pair'
    return w

def _proper_time(scale):
    # four chain sites embedded along time axis in 1+1 Minkowski coordinates (t,x)=(scale*i,0)
    coords=[(scale*i,Fraction(0)) for i in range(4)]
    def comparable(i,j):
        dt=coords[j][0]-coords[i][0]; dx=abs(coords[j][1]-coords[i][1])
        return dt>=0 and dx<=dt
    causal=[[comparable(i,j) for j in range(4)] for i in range(4)]
    proper=[[str(abs(coords[j][0]-coords[i][0])) for j in range(4)] for i in range(4)]
    return {'scale':str(scale),'coords':[[str(t),str(x)] for t,x in coords],
      'causal_comparability':causal,'proper_time_matrix':proper,'interval_0_3':str(abs(coords[3][0]-coords[0][0]))}

def build_physical_study():
    clean=gn.copy_chain_network(4); clean=dict(clean); clean['id']='clean_copy_chain_n4_lift'
    dead=_dead_shortcut_world()
    ac=gn.analyze(clean); ad=gn.analyze(dead)
    operational_equal=ac['operational_dist']==ad['operational_dist'] and ac['dependency_dist']==ad['dependency_dist']
    supplied_diff=ac['supplied_dist'][0][3]!=ad['supplied_dist'][0][3]
    pair={'worlds':[clean['id'],dead['id']],
      'operational_dist_equal':operational_equal,'dependency_dist_equal':ac['dependency_dist']==ad['dependency_dist'],
      'supplied_dist_clean_0_3':ac['supplied_dist'][0][3],'supplied_dist_dead_0_3':ad['supplied_dist'][0][3],
      'supplied_diff_pair':supplied_diff,
      'clean_operational_matrix':ac['operational_dist'],'dead_operational_matrix':ad['operational_dist'],
      'clean_supplied_matrix':ac['supplied_dist'],'dead_supplied_matrix':ad['supplied_dist'],
      'all_operational_query_outputs_equal':operational_equal}
    # Two physical lifts of the SAME operational causal order with different metric scale.
    lift1=_proper_time(Fraction(1)); lift2=_proper_time(Fraction(2))
    same_causal=lift1['causal_comparability']==lift2['causal_comparability']
    diff_interval=lift1['interval_0_3']!=lift2['interval_0_3']
    scale_pair={'lift_a':lift1,'lift_b':lift2,'same_operational_causal_order':same_causal,
      'same_operational_distance_matrix':ac['operational_dist']==ad['operational_dist'],
      'same_causal_comparability':same_causal,'different_proper_time_0_3':diff_interval,
      'extra_axiom_required':'metric_scale_and_physical_units'}
    # Physical lift that treats supplied edges as unit physical adjacency:
    # clean and dead-shortcut worlds are operationally identical but get different physical distance(0,3).
    supplied_lift={'lift_rule':'physical_distance := supplied shortest-path distance (declared adjacency as unit physical length)',
      'clean_physical_d_0_3':ac['supplied_dist'][0][3],'dead_physical_d_0_3':ad['supplied_dist'][0][3],
      'operational_observations_identical':operational_equal,
      'physical_distance_differs':supplied_diff,
      'conclusion':'no operational observable or all-query response function can determine this supplied-based physical lift; even supplied adjacency is non-identifiable between clean and dead-shortcut worlds'}
    # Abstract non-identifiability: equal operational signature cannot support an injective physical invariant.
    sig_clean=repr(ac['operational_dist']); sig_dead=repr(ad['operational_dist'])
    no_operational_function=all((sig_clean==sig_dead) and ({'0-3 physical d clean':ac['supplied_dist'][0][3],'dead':ad['supplied_dist'][0][3]}['0-3 physical d clean']!={'0-3 physical d clean':ac['supplied_dist'][0][3],'dead':ad['supplied_dist'][0][3]}['dead']) for _ in [0])
    extra_axioms=[
      'metric_scale_and_physical_units: operational causal order fixes no proper-time/length scale or dimension',
      'physical_substrate_identification: which operational object (supplied graph, dependency graph, operational access, event manifold) is physical adjacency/causal order',
      'lorentzian_casual_structure_and_embedding: Lorentzian signature, causality/cone conditions, local finiteness, manifold/measure embedding axioms',
      'locality_and_composition: mapping sites/events to spacetime regions preserving locality and composition',
      'quantum_amplitude_or_operator_algebra: Hilbert space, tensor/composition rules and amplitude/operator semantics if a quantum lift is attempted',
      'dynamical_gravity_or_metric_equations: diffeomorphism invariance, metric dynamics, matter coupling, background independence if a gravity lift is attempted',
      'observer_scale_and_coordinate_gauge: reference scale/frame/gauge fixing needed to compare physical intervals']
    return {'observational_equivalence_pair':pair,'metric_scale_pair':scale_pair,
      'supplied_physical_lift_nonidentifiability':supplied_lift,
      'no_operational_function_can_separate_physical_invariants':no_operational_function,
      'required_extra_axioms':extra_axioms,
      'disposition':'PHYSICAL_LIFTS_SCOPED_NOT_CLAIMED: no spacetime/Lorentzian/quantum/gravity or agency claim is made; operational causal geometry cannot determine a physical metric or scale without explicit extra axioms; any future physical lift must state and verify them. This is a conditional non-identifiability boundary, not a physical theory.'}
