"""Transformation Semigroup Foundation (TSF): exact finite core (Round 3 H4).

A world is a finite set of operational states X, a finite alphabet A of
elementary partial transformations (an event is undefined = disabled at a
state), a declared observation, and declared role/viability/damage data.
Words compose left-to-right (postfix): x.(fg) = (x.f).g.  The empty word is
the identity.  No global clock, lattice, metric or spatial geometry is assumed;
word length is an event count, not a clock.

This module is deliberately independent of the Round-2 H1 OCS and H2 CSM
artifacts and of the Round-3 H3 RCR multiset-rewriting artifact.  All results
are exact over finite sets (no floating point, no third-party dependencies).
"""

from __future__ import annotations

from collections import Counter, deque
from itertools import product


# ---------------------------------------------------------------------------
# Partial transformations and words
# ---------------------------------------------------------------------------

def identity(n):
    """Identity partial map on {0,...,n-1}."""
    return tuple(range(n))


def compose(f, g):
    """Postfix composition: first f, then g.  -1 denotes undefined."""
    return tuple(-1 if v == -1 else g[v] for v in f)


def is_partial(f, n):
    return isinstance(f, tuple) and len(f) == n and all(
        v == -1 or 0 <= v < n for v in f
    )


def dom(f):
    return tuple(i for i, v in enumerate(f) if v != -1)


def im(f):
    return tuple(sorted({v for v in f if v != -1}))


def rank(f):
    return len(im(f))


def kernel_partition(f):
    """Partition of dom(f) into fibres of f (tuple of sorted blocks)."""
    fibres = {}
    for i, v in enumerate(f):
        if v != -1:
            fibres.setdefault(v, []).append(i)
    return tuple(sorted(tuple(sorted(vs)) for vs in fibres.values()))


def is_partial_injective(f):
    """True iff no two defined states are merged (rank == |domain|)."""
    return rank(f) == len(dom(f))


def apply_event(fmap, x, letter):
    if x == -1:
        return -1
    return fmap[letter][x]


def apply_word(fmap, x, word):
    for a in word:
        x = fmap[a][x]
        if x == -1:
            break
    return x


def word_element(fmap, n, word):
    """The partial map induced by a word (tuple of event names)."""
    f = identity(n)
    for a in word:
        f = compose(f, fmap[a])
    return f


def generated_monoid(n, fmap, letters=None):
    """All partial maps induced by finite words, with one shortest word each.

    BFS in the finite Cayley graph from the identity (right multiplication by
    generators).  Returns dict {element_tuple: shortest_word_tuple}.  Because
    the monoid is finite, this is exact and terminates.
    """
    if letters is None:
        letters = tuple(fmap.keys())
    ident = identity(n)
    shortest = {ident: ()}
    q = deque([ident])
    gens = [(a, fmap[a]) for a in letters]
    while q:
        f = q.popleft()
        wf = shortest[f]
        for a, g in gens:
            h = compose(f, g)
            if h not in shortest:
                shortest[h] = wf + (a,)
                q.append(h)
    return shortest


def monoid_table(elements):
    """Multiplication table of a finite monoid (elements in given order)."""
    index = {f: i for i, f in enumerate(elements)}
    table = [[index[compose(f, g)] for g in elements] for f in elements]
    return index, table


# ---------------------------------------------------------------------------
# Partitions and Green's relations (intrinsic ideal definitions)
# ---------------------------------------------------------------------------

def partition_from_keys(keys):
    """Group index list by key; return sorted tuple of sorted index tuples."""
    groups = {}
    for i, k in enumerate(keys):
        groups.setdefault(k, []).append(i)
    return tuple(sorted(tuple(sorted(v)) for v in groups.values()))


def green_data(elements):
    """Green's relations on a finite monoid, computed from principal ideals.

    Definitions (Pin 1986, Ch. 3 sec. 1): a R b iff aM^1 = bM^1, a L b iff
    M^1a = M^1b, a J b iff M^1aM^1 = M^1bM^1, H = R cap L, D = join(R,L).
    The monoid contains the identity, so M^1 = M.

    Returns a dict with partitions (as tuples of index tuples) and derived
    matrices.  Does not assume the ambient full transformation semigroup
    characterisations (kernel/image/rank); those are checked separately.
    """
    els = list(elements)
    n = len(els)
    index, tab = monoid_table(els)
    R_ideals = []
    L_ideals = []
    J_ideals = []
    for i in range(n):
        Rset = {i}
        Lset = {i}
        for j in range(n):
            Rset.add(tab[i][j])   # f g : f then g (right multiple of f)
            Lset.add(tab[j][i])   # g f : left multiple
        R_ideals.append(frozenset(Rset))
        L_ideals.append(frozenset(Lset))
        # M f M = union over u in M f of u M
        left = [tab[j][i] for j in range(n)]
        Jset = set()
        for u in left:
            row = tab[u]
            Jset.update(row)
        Jset.add(i)
        J_ideals.append(frozenset(Jset))
    R_part = partition_from_keys(R_ideals)   # R-class: equal right ideal
    L_part = partition_from_keys(L_ideals)
    J_part = partition_from_keys(J_ideals)
    H_part = partition_from_keys(
        [(R_ideals[i], L_ideals[i]) for i in range(n)]
    )
    D_part = partition_from_keys(
        [(R_ideals[i], L_ideals[i]) for i in range(n)]
    )
    # D is the join of R and L; compute via DSU on indices.
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for part in (R_part, L_part):
        for block in part:
            for j in block[1:]:
                union(block[0], j)
    dgroups = {}
    for i in range(n):
        dgroups.setdefault(find(i), []).append(i)
    D_part = tuple(sorted(tuple(sorted(v)) for v in dgroups.values()))
    return {
        "elements": els,
        "table": tab,
        "R_partition": R_part,
        "L_partition": L_part,
        "J_partition": J_part,
        "H_partition": H_part,
        "D_partition": D_part,
        "D_equals_J": D_part == J_part,
        "R_class_of": [next(b for b in R_part if i in b) for i in range(n)],
        "L_class_of": [next(b for b in L_part if i in b) for i in range(n)],
    }


def idempotents(elements, table):
    return [i for i in range(len(elements)) if table[i][i] == i]


def element_periods(elements):
    """(preperiod, period) of the cyclic subsemigroup generated by each element."""
    out = []
    for f in elements:
        seen = {}
        cur = f
        powers = []
        while cur not in seen:
            seen[cur] = len(powers)
            powers.append(cur)
            cur = compose(cur, f)
        mu = seen[cur]
        period = len(powers) - mu
        out.append((mu, period))
    return out


def monoid_summary(elements):
    """Structural summary: ranks, Green sizes, idempotents, subgroups, flags."""
    els = sorted(elements)   # canonical element order for stored partitions
    n = len(els)
    index, tab = monoid_table(els)
    gd = green_data(els)
    # identity element of the monoid (the identity map is always present)
    idmap = identity(len(els[0]))
    ident_i = index[idmap]
    idems = idempotents(els, tab)
    # H-class maximal subgroups: each H-class with an idempotent must be a group.
    H_reg = []
    for block in gd["H_partition"]:
        has = [i for i in block if i in idems]
        if has:
            e = has[0]
            closed = all(tab[i][j] in block for i in block for j in block)
            identity_ok = all(tab[e][i] == i and tab[i][e] == i for i in block)
            inv_ok = all(any(tab[i][j] == e for j in block) for i in block)
            # at most one idempotent per H-class
            uniq = len(has) == 1
            H_reg.append({
                "size": len(block),
                "regular_group": bool(closed and identity_ok and inv_ok and uniq),
                "element_indices": list(block),
            })
    # units (invertible elements) and regularity
    units = []
    for i in range(n):
        if any(tab[i][j] == ident_i and tab[j][i] == ident_i for j in range(n)):
            units.append(i)
    regular_flags = []
    for i in range(n):
        regular_flags.append(any(tab[tab[i][j]][i] == i for j in range(n)))
    # element periods
    pers = element_periods(els)
    aperiodic_direct = all(p == 1 for _, p in pers)
    all_subgroups_trivial = all(h["size"] == 1 for h in H_reg)
    # ranks / minimal ideal
    rank_spec = Counter(rank(f) for f in els)
    rmin = min(rank_spec)
    min_layer = [i for i, f in enumerate(els) if rank(f) == rmin]
    min_layer_ideal = all(
        tab[i][j] in set(min_layer) and tab[j][i] in set(min_layer)
        for i in min_layer for j in range(n)
    )
    min_layer_jclasses = [b for b in gd["J_partition"]
                          if set(b) & set(min_layer)]
    min_layer_single_j = (
        len(min_layer_jclasses) == 1
        and set(min_layer_jclasses[0]) == set(min_layer)
    )
    # Ambient characterisations (exact only for full T(X); one-way in submonoids)
    def r_chk(a, b):
        return kernel_partition(a) == kernel_partition(b)

    def l_chk(a, b):
        return im(a) == im(b)

    def j_chk(a, b):
        return rank(a) == rank(b)

    def partition_matches(part, chk):
        for block in part:
            for i in block:
                for j in block:
                    if not chk(els[i], els[j]):
                        return False
        # all pairs with same chk must be in same block
        for i in range(n):
            for j in range(n):
                if chk(els[i], els[j]):
                    if not any(i in b and j in b for b in part):
                        return False
        return True

    l_part_by_image = partition_from_keys([im(f) for f in els])
    r_part_by_kernel = partition_from_keys([kernel_partition(f) for f in els])
    j_part_by_rank = partition_from_keys([rank(f) for f in els])
    return {
        "num_elements": n,
        "elements": els,
        "rank_spectrum": dict(sorted(rank_spec.items())),
        "num_idempotents": len(idems),
        "idempotent_indices": idems,
        "num_R_classes": len(gd["R_partition"]),
        "num_L_classes": len(gd["L_partition"]),
        "num_J_classes": len(gd["J_partition"]),
        "num_H_classes": len(gd["H_partition"]),
        "num_D_classes": len(gd["D_partition"]),
        "R_class_sizes": sorted(len(b) for b in gd["R_partition"]),
        "L_class_sizes": sorted(len(b) for b in gd["L_partition"]),
        "J_class_sizes": sorted(len(b) for b in gd["J_partition"]),
        "H_class_sizes": sorted(len(b) for b in gd["H_partition"]),
        "D_equals_J": gd["D_equals_J"],
        "green_partitions": {
            "R": gd["R_partition"],
            "L": gd["L_partition"],
            "J": gd["J_partition"],
            "H": gd["H_partition"],
            "D": gd["D_partition"],
        },
        "maximal_subgroup_orders": sorted(h["size"] for h in H_reg),
        "maximal_subgroups_valid": all(h["regular_group"] for h in H_reg),
        "num_units": len(units),
        "is_group": len(units) == n,
        "is_regular": all(regular_flags),
        "element_periods": dict(Counter(p for _, p in pers)),
        "is_aperiodic_direct": aperiodic_direct,
        "is_aperiodic_by_subgroups": all_subgroups_trivial,
        "min_rank": rmin,
        "num_min_rank": len(min_layer),
        "min_rank_layer_is_ideal": bool(min_layer_ideal),
        "min_rank_layer_is_single_J_class": bool(min_layer_single_j),
        "all_partial_injective": all(is_partial_injective(f) for f in els),
        "R_matches_kernel_partition": r_part_by_kernel == gd["R_partition"],
        "L_matches_image_partition": l_part_by_image == gd["L_partition"],
        "J_matches_rank_partition": j_part_by_rank == gd["J_partition"],
        "R_ambient_char_holds": partition_matches(gd["R_partition"], r_chk),
        "L_ambient_char_holds": partition_matches(gd["L_partition"], l_chk),
        "J_ambient_char_holds": partition_matches(gd["J_partition"], j_chk),
    }


# ---------------------------------------------------------------------------
# Collapse / synchronisation / role-relative extinction
# ---------------------------------------------------------------------------

def collapse_elements(elements, S):
    """Elements f in M defined on all of S whose restriction to S has image 1."""
    S = tuple(sorted(S))
    out = []
    for f in elements:
        if all(f[x] != -1 for x in S) and len({f[x] for x in S}) == 1:
            out.append(f)
    return out


def rank1_elements(elements):
    return [f for f in elements if rank(f) == 1]


def forward_closed(fmap, Z):
    """True iff every defined event maps Z into Z."""
    Z = set(Z)
    for f in fmap.values():
        for z in Z:
            y = f[z]
            if y != -1 and y not in Z:
                return False
    return True


def reachable_states(fmap, n, starts, letters=None):
    if letters is None:
        letters = tuple(fmap.keys())
    dist = {}
    q = deque()
    for s in starts:
        dist[s] = 0
        q.append(s)
    while q:
        x = q.popleft()
        for a in letters:
            y = fmap[a][x]
            if y != -1 and y not in dist:
                dist[y] = dist[x] + 1
                q.append(y)
    return dist


def forward_closure(fmap, Z, letters=None):
    if letters is None:
        letters = tuple(fmap.keys())
    Z = set(Z)
    q = deque(sorted(Z))
    out = set(Z)
    while q:
        x = q.popleft()
        for a in letters:
            y = fmap[a][x]
            if y != -1 and y not in out:
                out.add(y)
                q.append(y)
    return out


def expand_under_full_alphabet(elements, S):
    """All states reachable from S under words in M (for diagnostics)."""
    S = set(S)
    for f in elements:
        for x in S:
            y = f[x]
            if y != -1:
                S.add(y)
    return S


def event_cycle(fmap, states=None):
    """Find a 2-event cycle x --a--> y --b--> x (state-graph cycle)."""
    letters = sorted(fmap.keys())
    rng = range(len(next(iter(fmap.values())))) if states is None else states
    rng = list(rng)
    for x in rng:
        for a in letters:
            y = fmap[a][x]
            if y == -1 or y == x:
                continue
            for b in letters:
                if fmap[b][y] == x:
                    return {"x": x, "y": y, "a": a, "b": b}
    return None


def longest_role_chain(fmap, n, start, role_support):
    """Longest chain of states from start with strictly nested role supports.

    Steps may use any word; we use the shortest word between chain states from
    a BFS on the event graph.  Returns the chain, role supports, and words.
    """
    letters = sorted(fmap.keys())
    # all-pairs shortest distances + witness words via BFS from each state
    dist = {}
    words = {}
    for s in range(n):
        d = {s: 0}
        w = {s: ()}
        q = deque([s])
        while q:
            x = q.popleft()
            for a in letters:
                y = fmap[a][x]
                if y != -1 and y not in d:
                    d[y] = d[x] + 1
                    w[y] = w[x] + (a,)
                    q.append(y)
        dist[s] = d
        words[s] = w
    states = sorted(dist[start].keys(), key=lambda s: (len(role_support[s]), s))
    neg = -10**9
    dp_len = {s: neg for s in states}
    dp_cost = {s: neg for s in states}
    dp_len[start] = 0
    dp_cost[start] = 0
    prev = {}
    for x in states:
        if dp_len[x] == neg:
            continue
        R_x = set(role_support[x])
        for y in states:
            if x == y:
                continue
            R_y = set(role_support[y])
            if R_x < R_y and y in dist[x]:
                nl = dp_len[x] + 1
                nc = dp_cost[x] + dist[x][y]
                if nl > dp_len[y] or (nl == dp_len[y] and nc < dp_cost[y]):
                    dp_len[y] = nl
                    dp_cost[y] = nc
                    prev[y] = x
    end = max((s for s in states if dp_len[s] != neg),
              key=lambda s: (dp_len[s], -dp_cost[s], -s))
    chain = [end]
    while chain[-1] in prev:
        chain.append(prev[chain[-1]])
    chain.reverse()
    steps = []
    for u, v in zip(chain, chain[1:]):
        steps.append({
            "from": u, "to": v,
            "word": list(words[u][v]),
            "distance": dist[u][v],
        })
    return {
        "start": start,
        "length_edges": len(chain) - 1,
        "chain": chain,
        "role_supports": [sorted(role_support[s]) for s in chain],
        "steps": steps,
        "reachable_from_start": sorted(dist[start].keys()),
    }


# ---------------------------------------------------------------------------
# Repair language: uniform word vs observation-feedback vs per-state
# ---------------------------------------------------------------------------

def repair_analysis(elements, shortest, fmap, n, V, damage_family, observations):
    """Repair of a declared damage family from role set V.

    damage_family: iterable of words (tuples of event names).
    observations: dict name -> tuple obs values per state.

    Grades:
      uniform: exists one f in M repairing every (x,delta) outcome;
      obs_feedback: exists policy obs_class -> f repairing every outcome in
                    that observation class;
      per_state: for every outcome y exists some f in M with y.f in V.
    """
    V = set(V)
    pairs = []  # (source x, damage label, outcome y)
    for d in damage_family:
        label = " ".join(d)
        for x in sorted(V):
            y = apply_word(fmap, x, d)
            if y != -1:
                pairs.append({"source": x, "damage": label, "outcome": y})
    outcomes = sorted({p["outcome"] for p in pairs})
    # precompute which elements repair each outcome
    repairs_for = {}
    for y in outcomes:
        good = []
        for f, w in shortest.items():
            z = f[y]
            if z != -1 and z in V:
                good.append(w)
        good.sort(key=lambda w: (len(w), w))
        repairs_for[y] = good
    uniform = []
    for f, w in shortest.items():
        if all((lambda z: z != -1 and z in V)(f[y]) for y in outcomes):
            uniform.append(w)
    uniform.sort(key=lambda w: (len(w), w))
    per_state = {y: repairs_for[y] for y in outcomes}
    obs_results = []
    for name, obs in observations.items():
        classes = {}
        for y in outcomes:
            classes.setdefault(obs[y], []).append(y)
        policy = {}
        possible = True
        for o, ys in sorted(classes.items(), key=lambda kv: str(kv[0])):
            cand = []
            for f, w in shortest.items():
                if all((lambda z: z != -1 and z in V)(f[y]) for y in ys):
                    cand.append(w)
            if not cand:
                possible = False
                policy[str(o)] = None
            else:
                cand.sort(key=lambda w: (len(w), w))
                policy[str(o)] = list(cand[0])
        obs_results.append({
            "observation": name,
            "classes": {str(k): v for k, v in classes.items()},
            "possible": possible,
            "policy": policy,
        })
    return {
        "V": sorted(V),
        "damage_family": [list(d) for d in damage_family],
        "damage_pairs": pairs,
        "outcomes": outcomes,
        "repairs_for_outcome": {str(y): [list(w) for w in repairs_for[y][:12]]
                                for y in outcomes},
        "num_repairs_for_outcome": {str(y): len(repairs_for[y]) for y in outcomes},
        "uniform_repairs": [list(w) for w in uniform],
        "uniform_exists": bool(uniform),
        "per_state_repairable": {str(y): bool(repairs_for[y]) for y in outcomes},
        "per_state_exists": all(bool(repairs_for[y]) for y in outcomes),
        "observation_feedback": obs_results,
    }


# ---------------------------------------------------------------------------
# Observation equivalence, minimal DFA, syntactic monoid
# ---------------------------------------------------------------------------

def behavior_classes(n, fmap, obs):
    """Coarsest observation bisimulation / trace equivalence on states.

    Two states are equivalent iff they have the same observation and, for
    every event letter, either both are undefined or both are defined and
    equivalent.  This matches equality of all finite observation traces with a
    terminal disabled marker.
    """
    letters = sorted(fmap.keys())
    part = {}
    groups = {}
    for x in range(n):
        groups.setdefault(obs[x], []).append(x)
    for i, (k, v) in enumerate(sorted(groups.items(), key=lambda kv: str(kv[0]))):
        for x in v:
            part[x] = i
    while True:
        sig = {}
        for x in range(n):
            s = [part[x]]
            for a in letters:
                y = fmap[a][x]
                s.append(None if y == -1 else part[y])
            sig[x] = tuple(s)
        g2 = {}
        for x in range(n):
            g2.setdefault(sig[x], []).append(x)
        newpart = {}
        for i, (k, v) in enumerate(sorted(g2.items(), key=lambda kv: str(kv[0]))):
            for x in v:
                newpart[x] = i
        if all(newpart[x] == part[x] for x in range(n)):
            break
        part = newpart
    classes = {}
    for x in range(n):
        classes.setdefault(part[x], []).append(x)
    return tuple(sorted(tuple(sorted(v)) for v in classes.values()))


def minimal_dfa(n, fmap, start, accept_states):
    """Minimal complete DFA for the language L = {w: start.w defined & in F}.

    Undefined transitions go to a dead sink (which is included only if reachable
    from the start).  Returns canonical BFS-numbered minimal DFA and the size
    and summary of its transition monoid (= syntactic monoid of L).
    """
    letters = sorted(fmap.keys())
    dead = n
    accept_states = set(accept_states)
    # build reachable DFA states from start
    reach = {start}
    q = deque([start])
    while q:
        x = q.popleft()
        for a in letters:
            if x == dead:
                y = dead
            else:
                y = fmap[a][x]
                if y == -1:
                    y = dead
            if y not in reach:
                reach.add(y)
                q.append(y)
    states = sorted(reach)
    def tr(x, a):
        if x == dead:
            return dead
        y = fmap[a][x]
        return dead if y == -1 else y
    acc = {x for x in states if x != dead and x in accept_states}
    # partition refinement
    part = {}
    g0 = {}
    for x in states:
        g0.setdefault(x in acc, []).append(x)
    for i, (k, v) in enumerate(sorted(g0.items(), key=lambda kv: str(kv[0]))):
        for x in v:
            part[x] = i
    while True:
        sig = {}
        for x in states:
            sig[x] = (part[x],) + tuple(part[tr(x, a)] for a in letters)
        g = {}
        for x in states:
            g.setdefault(sig[x], []).append(x)
        newpart = {}
        for i, (k, v) in enumerate(sorted(g.items(), key=lambda kv: str(kv[0]))):
            for x in v:
                newpart[x] = i
        if all(newpart[x] == part[x] for x in states):
            break
        part = newpart
    # canonical BFS renumbering of blocks from start
    start_block = part[start]
    old_to_new = {start_block: 0}
    order = [start_block]
    qb = deque([start_block])
    reps = {}
    for x in states:
        reps.setdefault(part[x], x)
    while qb:
        b = qb.popleft()
        rep = reps[b]
        for a in letters:
            nb = part[tr(rep, a)]
            if nb not in old_to_new:
                old_to_new[nb] = len(order)
                order.append(nb)
                qb.append(nb)
    # transitions and acceptance on new numbering
    new_states = list(range(len(order)))
    transitions = {}
    for b in order:
        nb = old_to_new[b]
        rep = reps[b]
        for a in letters:
            transitions[(nb, a)] = old_to_new[part[tr(rep, a)]]
    accept_new = sorted({old_to_new[part[x]] for x in acc if part[x] in old_to_new})
    # transition monoid of the minimal DFA
    trans_maps = {a: tuple(transitions[(s, a)] for s in new_states) for a in letters}
    ident = tuple(new_states)
    shortest = {ident: ()}
    # BFS over maps
    qm = deque([ident])
    while qm:
        f = qm.popleft()
        for a in letters:
            g = trans_maps[a]
            h = tuple(g[f[s]] for s in new_states)
            if h not in shortest:
                shortest[h] = shortest[f] + (a,)
                qm.append(h)
    mon = monoid_summary(list(shortest.keys()))
    # compact syntactic summary
    syn = {
        "nstates_minimal": len(new_states),
        "start": 0,
        "accept": accept_new,
        "transitions": {f"{s}:{a}": t for (s, a), t in sorted(transitions.items())},
        "monoid_size": mon["num_elements"],
        "rank_spectrum": mon["rank_spectrum"],
        "num_J_classes": mon["num_J_classes"],
        "num_H_classes": mon["num_H_classes"],
        "maximal_subgroup_orders": mon["maximal_subgroup_orders"],
        "is_aperiodic": mon["is_aperiodic_by_subgroups"],
        "is_group": mon["is_group"],
        "is_regular": mon["is_regular"],
    }
    return syn


def trace_equivalence_bruteforce(n_a, fmap_a, obs_a, start_a, n_b, fmap_b, obs_b, start_b,
                                 max_len=6):
    """Compare all observation traces of two worlds up to max_len.

    Both worlds must share the same alphabet; traces record the initial
    observation, per-event observations, and a terminal None on a disabled
    event (retaining earlier observations).
    """
    letters = sorted(fmap_a.keys())
    assert letters == sorted(fmap_b.keys())

    def tr(n, fmap, obs, x, w):
        out = [obs[x]]
        for a in w:
            y = fmap[a][x]
            if y == -1:
                out.append(None)
                return tuple(out)
            x = y
            out.append(obs[x])
        return tuple(out)

    for L in range(max_len + 1):
        for w in product(letters, repeat=L):
            if tr(n_a, fmap_a, obs_a, start_a, w) != tr(n_b, fmap_b, obs_b, start_b, w):
                return {"equivalent": False, "witness": list(w), "bound": max_len}
    return {"equivalent": True, "bound": max_len}
