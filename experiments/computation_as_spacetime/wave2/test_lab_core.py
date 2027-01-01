"""Independent tests for the exact finite causal-fabric core."""

from itertools import combinations, permutations

import pytest

from lab_core import (
    CausalFabric,
    Event,
    FinitePoset,
    Observer,
    ObserverView,
    SCHEMA,
    VIEW_SCHEMA,
    all_witnesses,
    witness_disjunctive_causation,
    witness_simple_poset,
    witness_ternary_conflict,
)


def brute_linear_extensions(elements, strict_order):
    """Enumerate all permutations respecting strict_order, independently."""
    elements = tuple(elements)
    order = set(strict_order)
    out = []
    for perm in permutations(elements):
        pos = {x: i for i, x in enumerate(perm)}
        if all(pos[x] < pos[y] for x, y in order):
            out.append(perm)
    return set(out)


def brute_hereditary(configs):
    """Independent subset-closure check over every subset."""
    configs = {frozenset(c) for c in configs}
    for config in configs:
        for size in range(len(config) + 1):
            for subset in combinations(sorted(config), size):
                if frozenset(subset) not in configs:
                    return False
    return True


# ---------------------------------------------------------------------------
# Events, interfaces, validation


def test_event_tokens_and_interface_normalization():
    e1 = Event("e1", "copy", (("out_b", "y"), ("in_a", "x")))
    e2 = Event("e2", "copy", (("in", "x"),))
    assert e1.token != e2.token and e1.kind == e2.kind
    assert e1.interfaces == (("in_a", "x"), ("out_b", "y"))
    assert e1.interface_dict() == {"in_a": "x", "out_b": "y"}
    assert Event.from_dict(e1.to_dict()) == e1
    assert Event("e3", interfaces={"ch": "lab"}).interfaces == (("ch", "lab"),)

    with pytest.raises(ValueError):
        Event("e", "k", (("ch", "1"), ("ch", "2")))
    with pytest.raises(ValueError):
        Event("", "k")
    with pytest.raises(ValueError):
        Event("e", "k", (("ch", ""),))
    with pytest.raises(ValueError):
        Event("e", "k", (("ch",),))


def test_fabric_validation_rooted_covered_and_tokens():
    a, b = Event("a"), Event("b")

    with pytest.raises(ValueError, match="rooted"):
        CausalFabric([a, b], [{"a"}, {"a", "b"}])
    with pytest.raises(ValueError, match="unknown"):
        CausalFabric([a], [set(), {"z"}])
    with pytest.raises(ValueError, match="uncovered"):
        CausalFabric([a, b], [set(), {"a"}])
    with pytest.raises(ValueError, match="repeat"):
        CausalFabric([a], [[], ["a", "a"]])
    with pytest.raises(ValueError, match="nonempty"):
        CausalFabric([], [])
    with pytest.raises(ValueError, match="duplicate"):
        CausalFabric([a, Event("a")], [set(), {"a"}])
    with pytest.raises(ValueError, match="does not match"):
        CausalFabric({"x": a}, [set(), {"a"}])

    empty = CausalFabric([], [set()])
    assert empty.event_tokens == ()
    assert empty.configurations == {frozenset()}
    assert empty.is_hereditary
    assert not empty.is_branching
    assert empty.forcing_relation() == frozenset()
    assert empty.forcing_quotient().linear_extensions() == ((),)
    assert empty.linear_extensions(()) == ((),)


def test_hereditary_recognition_and_required_flag():
    ternary = witness_ternary_conflict()
    assert ternary.is_hereditary
    assert brute_hereditary(ternary.configurations)
    assert ternary.hereditary_violations() == ()

    chain = witness_simple_poset()
    assert not chain.is_hereditary
    assert chain.hereditary_violations() == (
        (("a", "b"), ("b",)),
        (("a", "b", "c"), ("b", "c")),
        (("a", "b", "c"), ("a", "c")),
    )
    with pytest.raises(ValueError, match="not hereditary"):
        CausalFabric(chain.events.values(), chain.configurations, require_hereditary=True)

    disj = witness_disjunctive_causation()
    assert not disj.is_hereditary
    assert disj.hereditary_violations() == ((("a", "e"), ("e",)), (("b", "e"), ("e",)))


# ---------------------------------------------------------------------------
# Exact small witnesses


def test_ternary_conflict_witness():
    f = witness_ternary_conflict()
    expected = {
        frozenset(),
        frozenset({"a"}),
        frozenset({"b"}),
        frozenset({"c"}),
        frozenset({"a", "b"}),
        frozenset({"a", "c"}),
        frozenset({"b", "c"}),
    }
    assert f.configurations == expected
    assert f.is_hereditary and f.is_branching
    assert f.maximal_configurations() == (("a", "b"), ("a", "c"), ("b", "c"))

    # Empty binary conflict, yet the triple is missing.
    assert f.conflict_pairs() == ()
    assert f.conflict_relation() == frozenset()
    for pair in combinations(("a", "b", "c"), 2):
        assert f.compatible(pair)
    assert not f.compatible(("a", "b", "c"))
    assert f.minimal_incompatible_sets() == (("a", "b", "c"),)

    # Heredity forces singleton configurations, hence trivial global forcing.
    assert f.forcing_relation() == frozenset({("a", "a"), ("b", "b"), ("c", "c")})
    assert f.strict_forcing_relation() == frozenset()
    assert f.forcing_classes() == (("a",), ("b",), ("c",))
    assert f.forcing_quotient().strict_order == frozenset()
    assert f.necessity_clauses("a") == ()

    # Local order on each admissible pair is discrete; both interleavings exist.
    assert f.configuration_local_order(("a", "b")).strict_order == frozenset()
    assert f.linear_extensions(("a", "b")) == (
        (("a",), ("b",)),
        (("b",), ("a",)),
    )


def test_disjunctive_causation_witness():
    f = witness_disjunctive_causation()
    assert f.configurations == {
        frozenset(),
        frozenset({"a"}),
        frozenset({"b"}),
        frozenset({"a", "e"}),
        frozenset({"b", "e"}),
    }
    assert not f.is_hereditary and f.is_branching
    assert f.maximal_configurations() == (("a", "e"), ("b", "e"))

    # Alternative causes conflict; effect is jointly compatible with either.
    assert f.conflict_pairs() == (("a", "b"),)
    assert f.conflict_relation() == frozenset({("a", "b"), ("b", "a")})
    assert f.compatible(("a", "e")) and f.compatible(("b", "e"))
    assert not f.compatible(("a", "b")) and not f.compatible(("a", "b", "e"))
    assert f.minimal_incompatible_sets() == (("a", "b"),)

    # No global forcing predecessor; global quotient is an antichain.
    assert f.forcing_relation() == frozenset({("a", "a"), ("b", "b"), ("e", "e")})
    assert f.strict_forcing_relation() == frozenset()
    assert f.forcing_classes() == (("a",), ("b",), ("e",))
    assert f.forcing_quotient().strict_order == frozenset()
    assert not f.forces("a", "e") and not f.forces("b", "e")

    # Disjunctive necessity is a genuine two-element clause.
    assert f.necessity_clauses("e") == (("a", "b"),)
    assert f.necessity_clauses("a") == ()
    assert f.necessity_clauses("b") == ()

    # Configuration-local orders are branch-specific: a < e in {a,e}, b < e in {b,e}.
    assert f.configuration_local_preorder(("a", "e")) == frozenset(
        {("a", "a"), ("a", "e"), ("e", "e")}
    )
    local_a = f.configuration_local_order(("a", "e"))
    assert local_a.elements == (("a",), ("e",))
    assert local_a.strict_order == frozenset({(("a",), ("e",))})
    assert f.linear_extensions(("a", "e")) == ((("a",), ("e",)),)

    local_b = f.configuration_local_order(("b", "e"))
    assert local_b.strict_order == frozenset({(("b",), ("e",))})
    assert f.configuration_local_order(("a",)).strict_order == frozenset()
    assert f.configuration_local_order(("b",)).strict_order == frozenset()
    assert f.configuration_local_order(()).linear_extensions() == ((),)

    # Local orders are not restrictions of one global poset.
    assert not f.forces("a", "e") and not f.forces("b", "e")
    assert f.configuration_local_preorder(("a", "e")) >= {("a", "e")}
    assert f.configuration_local_preorder(("b", "e")) >= {("b", "e")}


def test_simple_poset_witness():
    f = witness_simple_poset()
    assert f.configurations == {
        frozenset(),
        frozenset({"a"}),
        frozenset({"a", "b"}),
        frozenset({"a", "b", "c"}),
    }
    assert not f.is_hereditary and not f.is_branching
    assert f.maximal_configurations() == (("a", "b", "c"),)

    # Conflict is empty even though the family is not subset-closed; the order
    # is carried by which non-singleton configurations exist.
    assert f.conflict_pairs() == ()
    assert f.minimal_incompatible_sets() == ()
    assert f.compatible(("a", "c"))

    assert f.forcing_relation() == frozenset(
        {
            ("a", "a"),
            ("a", "b"),
            ("a", "c"),
            ("b", "b"),
            ("b", "c"),
            ("c", "c"),
        }
    )
    assert f.strict_forcing_relation() == frozenset(
        {("a", "b"), ("a", "c"), ("b", "c")}
    )
    assert f.forcing_classes() == (("a",), ("b",), ("c",))
    quotient = f.forcing_quotient()
    assert quotient.elements == (("a",), ("b",), ("c",))
    assert quotient.strict_order == frozenset(
        {(("a",), ("b",)), (("a",), ("c",)), (("b",), ("c",))}
    )
    assert quotient.covers() == frozenset(
        {(("a",), ("b",)), (("b",), ("c",))}
    )
    assert quotient.linear_extensions() == ((("a",), ("b",), ("c",)),)
    assert f.linear_extensions(("a", "b", "c")) == ((("a",), ("b",), ("c",)),)
    assert f.linear_extensions(("a", "b")) == ((("a",), ("b",)),)
    assert f.linear_extensions(("a",)) == ((("a",),),)
    assert f.linear_extensions(()) == ((),)

    # Config-local orders agree with the chain on admissible configurations.
    assert f.configuration_local_preorder(("a", "b", "c")) == f.forcing_relation()
    assert f.configuration_local_order(("a", "b")).strict_order == frozenset(
        {(("a",), ("b",))}
    )
    assert f.necessity_clauses("b") == (("a",),)
    assert f.necessity_clauses("c") == (("a",), ("b",))
    assert f.necessity_clauses("a") == ()


def test_coincidence_quotient_merges_always_co_occurring_tokens():
    # a and b always appear together; c requires them both (not hereditary).
    f = CausalFabric(
        [Event("a"), Event("b"), Event("c")],
        [set(), {"a", "b"}, {"a", "b", "c"}],
    )
    assert not f.is_hereditary
    assert f.forcing_classes() == (("a", "b"), ("c",))
    quotient = f.forcing_quotient()
    assert quotient.elements == (("a", "b"), ("c",))
    assert quotient.strict_order == frozenset({(("a", "b"), ("c",))})
    assert f.linear_extensions(("a", "b", "c")) == ((("a", "b"), ("c",)),)
    # Inside {a,b}, local order collapses a and b into one block.
    local = f.configuration_local_order(("a", "b"))
    assert local.elements == (("a", "b"),)
    assert local.strict_order == frozenset()
    assert f.linear_extensions(("a", "b")) == ((("a", "b"),),)
    assert f.conflict_pairs() == ()
    assert f.minimal_incompatible_sets() == ()
    # Every subset of the maximal configuration is compatible.
    assert f.compatible(("b", "c"))


# ---------------------------------------------------------------------------
# Independent order / linear-extension checks


def test_linear_extensions_match_independent_permutation_enumeration():
    # Conjunctive causes: a and b both precede e; a,b concurrent.
    f = CausalFabric(
        [Event("a"), Event("b"), Event("e")],
        [set(), {"a"}, {"b"}, {"a", "b"}, {"a", "b", "e"}],
    )
    assert f.forcing_quotient().strict_order == frozenset(
        {(("a",), ("e",)), (("b",), ("e",))}
    )
    expected = brute_linear_extensions(
        f.forcing_quotient().elements, f.forcing_quotient().strict_order
    )
    actual = set(f.forcing_quotient().linear_extensions())
    assert actual == expected
    assert actual == {
        (("a",), ("b",), ("e",)),
        (("b",), ("a",), ("e",)),
    }
    for extension in f.linear_extensions(("a", "b", "e")):
        assert f.configuration_local_order(("a", "b", "e")).is_linear_extension(extension)


def test_finite_poset_validation_and_helpers():
    p = FinitePoset(("x", "y", "z"), {(("x"), ("y")), (("y"), ("z")), (("x"), ("z"))})
    assert p.leq("x", "x") and p.leq("x", "z")
    assert p.lt("x", "y") and not p.lt("y", "x")
    assert p.covers() == frozenset({("x", "y"), ("y", "z")})
    assert p.is_linear_extension(("x", "y", "z"))
    assert not p.is_linear_extension(("y", "x", "z"))
    assert not p.is_linear_extension(("x", "y"))
    assert set(p.linear_extensions()) == {("x", "y", "z")}

    antichain = FinitePoset(("b", "a"), frozenset())
    assert set(antichain.linear_extensions()) == {("a", "b"), ("b", "a")}

    with pytest.raises(ValueError, match="irreflexive"):
        FinitePoset(("a",), {("a", "a")})
    with pytest.raises(ValueError, match="transitive"):
        FinitePoset(("a", "b", "c"), {("a", "b"), ("b", "c")})
    with pytest.raises(ValueError, match="unknown element"):
        FinitePoset(("a",), {("a", "b")})
    with pytest.raises(ValueError, match="distinct"):
        FinitePoset(("a", "a"), frozenset())


# ---------------------------------------------------------------------------
# Observer substructure views


def test_observer_views_projection_fibers_and_interfaces():
    f = CausalFabric(
        [
            Event("a", "cause", (("out", "x"),)),
            Event("b", "cause", (("out", "y"),)),
            Event("e", "effect", (("in_x", "x"), ("in_y", "y"))),
        ],
        [set(), {"a"}, {"b"}, {"a", "e"}, {"b", "e"}],
    )
    assert f.interface_groups() == {
        ("in_x", "x"): ("e",),
        ("in_y", "y"): ("e",),
        ("out", "x"): ("a",),
        ("out", "y"): ("b",),
    }
    assert f.shared_interfaces("a", "e") == ()
    f2 = CausalFabric(
        [Event("a", interfaces=(("out", "x"),)), Event("c", interfaces=(("out", "x"),))],
        [set(), {"a"}, {"c"}, {"a", "c"}],
    )
    assert f2.shared_interfaces("a", "c") == (("out", "x"),)

    # Channel visibility: see both causes, not the effect.
    causes = f.observer_view(Observer("cause-watcher", visible_channels={"out"}))
    assert causes.visible_tokens == ("a", "b")
    assert causes.hidden_tokens == ("e",)
    assert causes.fabric.configurations == {
        frozenset(),
        frozenset({"a"}),
        frozenset({"b"}),
    }
    assert causes.fiber_counts == (((), 1), (("a",), 2), (("b",), 2))
    assert causes.realizations(("a",)) == (("a",), ("a", "e"))
    assert causes.realizations(()) == ((),)

    # Exact interface-label visibility sees only b.
    only_b = f.observer_view(Observer("b-watcher", visible_labels={("out", "y")}))
    assert only_b.visible_tokens == ("b",)
    assert only_b.fabric.configurations == {frozenset(), frozenset({"b"})}
    assert only_b.fiber_counts == (((), 3), (("b",), 2))
    assert only_b.realizations(("b",)) == (("b",), ("b", "e"))

    # Kind visibility: the effect appears spontaneous because causes are hidden.
    effect = f.observer_view(Observer("effect-watcher", visible_kinds={"effect"}))
    assert effect.visible_tokens == ("e",)
    assert effect.fabric.configurations == {frozenset(), frozenset({"e"})}
    assert effect.fabric.is_hereditary
    assert effect.fiber_counts == (((), 3), (("e",), 2))
    assert effect.realizations(("e",)) == (("a", "e"), ("b", "e"))

    # Token selection a,e kills the disjunctive enabling in projection:
    # {e} becomes admissible, although globally it never occurs alone.
    ae = f.observer_view(Observer("ae", visible_tokens={"a", "e"}))
    assert ae.visible_tokens == ("a", "e")
    assert ae.fabric.configurations == {
        frozenset(),
        frozenset({"a"}),
        frozenset({"e"}),
        frozenset({"a", "e"}),
    }
    assert ae.fabric.is_hereditary
    assert ae.fiber_counts == (((), 2), (("a",), 1), (("e",), 1), (("a", "e"), 1))
    assert ae.realizations(("e",)) == (("b", "e"),)
    assert ae.realizations(("a",)) == (("a",),)
    assert ae.realizations(()) == ((), ("b",))
    with pytest.raises(ValueError, match="not a visible"):
        ae.realizations(("b",))
    with pytest.raises(ValueError, match="admissible"):
        causes.realizations(("a", "b"))

    # Empty observer sees nothing; all five configurations lie in one fiber.
    blind = f.observer_view(Observer("blind"))
    assert blind.visible_tokens == ()
    assert blind.hidden_tokens == ("a", "b", "e")
    assert blind.fabric.configurations == {frozenset()}
    assert blind.fiber_counts == (((), 5),)
    assert blind.realizations(()) == (
        (),
        ("a",),
        ("b",),
        ("a", "e"),
        ("b", "e"),
    )
    with pytest.raises(TypeError):
        f.observer_view("not an observer")


def test_observer_view_serialization_is_canonical():
    f = witness_disjunctive_causation()
    view = f.observer_view(Observer("v", visible_tokens={"a"}))
    data = view.to_dict()
    assert data["schema"] == VIEW_SCHEMA
    assert data["observer"]["token"] == "v"
    assert data["visible_tokens"] == ["a"]
    assert data["hidden_tokens"] == ["b", "e"]
    assert data["fabric"]["configurations"] == [[], ["a"]]
    assert data["fiber_counts"] == [[[], 3], [["a"], 2]]
    assert view.to_json() == view.to_json()
    assert "hidden_tokens" in view.to_json()


# ---------------------------------------------------------------------------
# Canonical serialization / JSON


def test_canonical_serialization_roundtrip_and_order_independence():
    f1 = CausalFabric(
        [Event("b", "k", (("y", "2"), ("x", "1"))), Event("a", "k")],
        [["a", "b"], ["b"], [], ["a"]],
    )
    f2 = CausalFabric(
        [Event("a", "k"), Event("b", "k", (("x", "1"), ("y", "2")))],
        [set(), {"a"}, {"a", "b"}, {"b"}],
    )
    assert f1 == f2
    assert f1.to_dict() == f2.to_dict()
    assert f1.to_json() == f2.to_json()
    assert f1.canonical_json() == f2.canonical_json()
    assert f1.canonical_digest() == f2.canonical_digest()

    data = f1.to_dict()
    assert data["schema"] == SCHEMA
    assert data["events"] == [
        {"token": "a", "kind": "k", "interfaces": []},
        {"token": "b", "kind": "k", "interfaces": [["x", "1"], ["y", "2"]]},
    ]
    assert data["configurations"] == [[], ["a"], ["b"], ["a", "b"]]
    # Compact canonical JSON has sorted keys and no whitespace.
    assert f1.to_json() == (
        '{"configurations":[[],["a"],["b"],["a","b"]],'
        '"events":[{"interfaces":[],"kind":"k","token":"a"},'
        '{"interfaces":[["x","1"],["y","2"]],"kind":"k","token":"b"}],'
        '"schema":"causal-fabric/1"}'
    )
    assert CausalFabric.from_json(f1.to_json()) == f1
    assert CausalFabric.from_json(f1.to_json()).to_json() == f1.to_json()
    pretty = f1.to_json(indent=2)
    assert CausalFabric.from_json(pretty) == f1

    for name, witness in all_witnesses().items():
        assert CausalFabric.from_json(witness.to_json()) == witness, name
        assert CausalFabric.from_dict(witness.to_dict()).canonical_digest() == (
            witness.canonical_digest()
        )

    with pytest.raises(ValueError, match="schema"):
        CausalFabric.from_dict({"schema": "wrong", "events": [], "configurations": [[]]})
    with pytest.raises(ValueError, match="exactly"):
        CausalFabric.from_dict(
            {"schema": SCHEMA, "events": [], "configurations": [[]], "extra": 1}
        )
    with pytest.raises(ValueError):
        CausalFabric.from_json("{not json")


# ---------------------------------------------------------------------------
# Exhaustive checks over all rooted, covered configuration families on 3 tokens


def _all_three_token_families():
    tokens = ("a", "b", "c")
    subsets = [frozenset(s) for size in range(4) for s in combinations(tokens, size)]
    for mask in range(1 << len(subsets)):
        if not (mask & 1):  # must be rooted: subsets[0] is empty
            continue
        configs = [subsets[i] for i in range(len(subsets)) if mask & (1 << i)]
        covered = set().union(*configs)
        if covered != set(tokens):
            continue
        yield configs


def test_exhaustive_invariants_over_all_rooted_covered_three_token_families():
    count = 0
    hereditary_count = 0
    for configs in _all_three_token_families():
        count += 1
        f = CausalFabric([Event(t) for t in ("a", "b", "c")], configs)
        tokens = f.event_tokens
        config_set = set(f.configurations)

        # Independent heredity check.
        assert f.is_hereditary == brute_hereditary(config_set)
        if f.is_hereditary:
            hereditary_count += 1

        # Forcing preorder reflexive/transitive; strict part exact.
        rel = f.forcing_relation()
        assert all((t, t) in rel for t in tokens)
        for a, b in rel:
            for b2, c in rel:
                if b == b2:
                    assert (a, c) in rel
        strict = f.strict_forcing_relation()
        assert strict == frozenset(
            (a, b) for (a, b) in rel if a != b and (b, a) not in rel
        )

        # Quotient classes partition tokens; quotient is a valid finite poset.
        classes = f.forcing_classes()
        assert sorted(t for cls in classes for t in cls) == list(tokens)
        quotient = f.forcing_quotient()
        assert set(quotient.elements) == set(classes)
        extensions = quotient.linear_extensions()
        assert extensions
        assert all(quotient.is_linear_extension(ext) for ext in extensions)
        assert set(extensions) == brute_linear_extensions(
            quotient.elements, quotient.strict_order
        )

        # Conflict is symmetric, irreflexive and matches pairwise compatibility.
        conflict_pairs = f.conflict_pairs()
        assert all(a < b for a, b in conflict_pairs)
        assert all({a, b} not in config_set for a, b in conflict_pairs)
        assert f.conflict_relation() == frozenset(
            item for a, b in conflict_pairs for item in ((a, b), (b, a))
        )
        for a, b in combinations(tokens, 2):
            assert f.conflict(a, b) == (not f.compatible((a, b)))

        # Minimal incompatible sets: all incompatible sets contain one, and
        # each listed set is inclusion-minimal incompatible.
        minimal = [frozenset(s) for s in f.minimal_incompatible_sets()]
        for item in minimal:
            assert not f.compatible(item)
            for size in range(len(item)):
                for proper in combinations(sorted(item), size):
                    assert f.compatible(proper)
        incompatible_sets = [
            frozenset(s)
            for size in range(4)
            for s in combinations(tokens, size)
            if not f.compatible(s)
        ]
        for bad in incompatible_sets:
            assert any(item <= bad for item in minimal)

        # Necessity clauses are minimal hitting sets and cover all hitting sets.
        for event in tokens:
            clauses = [frozenset(c) for c in f.necessity_clauses(event)]
            containing = [c for c in f.configurations if event in c]
            for clause in clauses:
                assert all(clause & c for c in containing)
                for token in clause:
                    reduced = clause - {token}
                    assert not all(reduced & c for c in containing)
            others = [t for t in tokens if t != event]
            for size in range(1, len(others) + 1):
                for combo in combinations(others, size):
                    hitting = frozenset(combo)
                    if all(hitting & c for c in containing):
                        assert any(clause <= hitting for clause in clauses)

        # Local order on every configuration: classes partition the config;
        # its linear extensions are valid and complete independently.
        for config in f.configurations:
            pre = f.configuration_local_preorder(config)
            assert all((t, t) in pre for t in config)
            local = f.configuration_local_order(config)
            assert sorted(t for cls in local.elements for t in cls) == sorted(config)
            local_exts = f.linear_extensions(config)
            assert local_exts == local.linear_extensions()
            assert local_exts
            assert all(local.is_linear_extension(ext) for ext in local_exts)
            assert set(local_exts) == brute_linear_extensions(
                local.elements, local.strict_order
            )

        # Exact JSON roundtrip for every family.
        assert CausalFabric.from_json(f.to_json()) == f

    assert count == 109  # 128 rooted families minus 19 with uncovered events
    assert hereditary_count == 9


def test_hereditary_degeneracy_theorem_exhaustively():
    """On hereditary rooted families with all events occurring, forcing is identity.

    Every singleton {e} is admissible, so for distinct e,f the configuration
    {f} contains f but not e; hence e does not force f.  The same argument on
    subconfigurations of C makes every configuration-local preorder identity.
    """
    seen = 0
    for configs in _all_three_token_families():
        f = CausalFabric([Event(t) for t in ("a", "b", "c")], configs)
        if not f.is_hereditary:
            continue
        seen += 1
        identity = frozenset((t, t) for t in f.event_tokens)
        assert f.forcing_relation() == identity
        assert f.strict_forcing_relation() == frozenset()
        assert f.forcing_quotient().strict_order == frozenset()
        assert all(cls == (t,) for cls, t in zip(f.forcing_classes(), f.event_tokens))
        # Binary conflict is exactly the absence of the pair configuration.
        expected_conflicts = tuple(
            (a, b)
            for a, b in combinations(f.event_tokens, 2)
            if frozenset({a, b}) not in f.configurations
        )
        assert f.conflict_pairs() == expected_conflicts
        for config in f.configurations:
            assert f.configuration_local_preorder(config) == frozenset(
                (t, t) for t in config
            )
            local = f.configuration_local_order(config)
            assert local.strict_order == frozenset()
            assert len(f.linear_extensions(config)) == len(
                list(permutations(sorted(config)))
            )
    assert seen == 9
