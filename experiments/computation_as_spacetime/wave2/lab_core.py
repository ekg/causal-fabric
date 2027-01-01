"""Exact finite causal-fabric core (Python standard library only).

The core represents a finite *possibility fabric*: event occurrence tokens,
local interface labels, a finite rooted family of admissible configurations,
and derived structure (forcing preorder/quotient, conflict, configuration-
local causal order, linear extensions, observer views).

Two closure regimes are supported explicitly:

* ``CausalFabric(..., require_hereditary=True)`` permits only hereditary
  (subset-closed) configuration families, i.e. finite simplicial complexes.
* The default accepts any nonempty rooted configuration family whose events
  all occur in some configuration.  This is needed for standard event-
  structure families (simple causal chains, disjunctive causation), which are
  rooted but not subset-closed.

The distinction matters mathematically: if every event occurs in a
configuration and the family is hereditary, then every singleton ``{e}`` is
admissible, so no distinct event can force another.  On such a family the
derived forcing preorder and configuration-local forcing are identities on
occurring tokens.  See README.md for the exact statement and witnesses.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from itertools import combinations
from types import MappingProxyType

__all__ = [
    "SCHEMA",
    "VIEW_SCHEMA",
    "Event",
    "FinitePoset",
    "Observer",
    "ObserverView",
    "CausalFabric",
    "witness_ternary_conflict",
    "witness_disjunctive_causation",
    "witness_simple_poset",
    "WITNESS_BUILDERS",
    "all_witnesses",
]

SCHEMA = "causal-fabric/1"
VIEW_SCHEMA = "causal-fabric-observer-view/1"


def _config_key(cfg):
    return (len(cfg), tuple(sorted(cfg)))


def _canonical_json(obj, indent=None):
    kwargs = {"sort_keys": True, "ensure_ascii": True}
    if indent is None:
        kwargs["separators"] = (",", ":")
    else:
        kwargs["indent"] = indent
    return json.dumps(obj, **kwargs)


# ---------------------------------------------------------------------------
# Events and interfaces


@dataclass(frozen=True)
class Event:
    """One event occurrence token with a kind and finite local interface labels.

    ``interfaces`` is a canonical sorted tuple of ``(channel, label)`` pairs.
    Channels are unique within one occurrence.  Two occurrence tokens may have
    the same kind and labels; tokens, not kinds, are the event identity.
    """

    token: str
    kind: str = "event"
    interfaces: tuple[tuple[str, str], ...] = ()

    def __post_init__(self):
        if not isinstance(self.token, str) or not self.token:
            raise ValueError("Event.token must be a non-empty string")
        if not isinstance(self.kind, str) or not self.kind:
            raise ValueError("Event.kind must be a non-empty string")
        raw = self.interfaces
        if isinstance(raw, MappingProxyType) or hasattr(raw, "items"):
            raw = tuple(raw.items())
        else:
            raw = tuple(raw)
        norm = []
        seen = set()
        for item in raw:
            if not isinstance(item, (tuple, list)) or len(item) != 2:
                raise ValueError("each interface must be a (channel, label) pair")
            channel, label = item
            if not isinstance(channel, str) or not channel:
                raise ValueError("interface channel must be a non-empty string")
            if not isinstance(label, str) or not label:
                raise ValueError("interface label must be a non-empty string")
            if channel in seen:
                raise ValueError(f"duplicate interface channel {channel!r}")
            seen.add(channel)
            norm.append((channel, label))
        object.__setattr__(self, "interfaces", tuple(sorted(norm)))

    def interface_dict(self):
        return dict(self.interfaces)

    def to_dict(self):
        return {
            "token": self.token,
            "kind": self.kind,
            "interfaces": [[channel, label] for channel, label in self.interfaces],
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("event JSON object must be a dict")
        if set(data) != {"token", "kind", "interfaces"}:
            raise ValueError("event JSON object needs exactly token, kind, interfaces")
        interfaces = data["interfaces"]
        if not isinstance(interfaces, list):
            raise ValueError("event interfaces must be a JSON list")
        return cls(
            token=data["token"],
            kind=data["kind"],
            interfaces=tuple(tuple(pair) for pair in interfaces),
        )


# ---------------------------------------------------------------------------
# Finite strict partial orders and linear extensions


class FinitePoset:
    """Finite strict partial order with exact linear-extension enumeration.

    ``elements`` fixes the canonical tie-breaking order used when enumerating
    linear extensions.  ``strict_order`` is a set of pairs ``(x, y)`` meaning
    ``x < y``; it must be irreflexive and transitive.
    """

    def __init__(self, elements=(), strict_order=()):
        elems = tuple(elements)
        try:
            elemset = set(elems)
        except TypeError as exc:
            raise TypeError("poset elements must be hashable") from exc
        if len(elemset) != len(elems):
            raise ValueError("poset elements must be distinct")
        order = set()
        for pair in strict_order:
            if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                raise ValueError("strict order pairs must have length two")
            x, y = pair
            if x not in elemset or y not in elemset:
                raise ValueError("strict order refers to an unknown element")
            if x == y:
                raise ValueError("strict order must be irreflexive")
            order.add((x, y))
        # Transitivity check over finite strict relation (also rules out cycles).
        for x, y in tuple(order):
            for u, v in tuple(order):
                if y == u and (x, v) not in order:
                    raise ValueError("strict order is not transitive")
        self.elements = elems
        self.strict_order = frozenset(order)

    def lt(self, x, y):
        return (x, y) in self.strict_order

    def leq(self, x, y):
        return x == y or (x, y) in self.strict_order

    def covers(self):
        return frozenset(
            (x, y)
            for x, y in self.strict_order
            if not any((x, z) in self.strict_order and (z, y) in self.strict_order for z in self.elements)
        )

    def is_linear_extension(self, sequence):
        seq = tuple(sequence)
        if len(seq) != len(self.elements) or set(seq) != set(self.elements):
            return False
        pos = {element: i for i, element in enumerate(seq)}
        return all(pos[x] < pos[y] for x, y in self.strict_order)

    def linear_extensions(self):
        """All linear extensions, canonically ordered by ``elements`` order."""
        elems = self.elements
        out = []

        def rec(prefix, remaining):
            if not remaining:
                out.append(tuple(prefix))
                return
            for element in elems:
                if element not in remaining:
                    continue
                blocked = any(
                    x in remaining and (x, element) in self.strict_order
                    for x in remaining
                )
                if not blocked:
                    remaining.remove(element)
                    prefix.append(element)
                    rec(prefix, remaining)
                    prefix.pop()
                    remaining.add(element)

        rec([], set(elems))
        return tuple(out)

    def to_dict(self):
        serializable_elements = [
            list(e) if isinstance(e, tuple) else e for e in self.elements
        ]
        idx = {e: i for i, e in enumerate(self.elements)}
        return {
            "elements": serializable_elements,
            "strict_order": sorted([idx[x], idx[y]] for x, y in self.strict_order),
        }


# ---------------------------------------------------------------------------
# Main fabric


class CausalFabric:
    """Finite rooted configuration family with labelled event occurrences."""

    def __init__(self, events, configurations, *, require_hereditary=False):
        events_by_token = self._coerce_events(events)
        tokens = set(events_by_token)
        configs = self._coerce_configurations(configurations, tokens)
        self._events = events_by_token
        self.events = MappingProxyType(events_by_token)
        self._configs = frozenset(configs)
        self._configs_sorted = tuple(sorted(configs, key=_config_key))
        self._tokens = tuple(sorted(tokens))
        self._is_hereditary = self._compute_hereditary()
        if require_hereditary and not self._is_hereditary:
            violation = self._first_hereditary_violation()
            if violation is None:  # pragma: no cover - defensive
                raise ValueError("configuration family is not hereditary")
            config, missing = violation
            raise ValueError(
                "configuration family is not hereditary: "
                f"{tuple(sorted(config))} is admissible but {tuple(sorted(missing))} is not"
            )

    # -- construction / validation -----------------------------------------

    @staticmethod
    def _coerce_events(events):
        if isinstance(events, MappingProxyType) or hasattr(events, "items"):
            values = []
            for key, event in events.items():
                if not isinstance(event, Event):
                    raise TypeError("mapping values must be Event instances")
                if key != event.token:
                    raise ValueError(f"event mapping key {key!r} does not match token {event.token!r}")
                values.append(event)
        else:
            if isinstance(events, (str, bytes)):
                raise TypeError("events must be an iterable of Event instances, not a string")
            values = list(events)
        by_token = {}
        for event in values:
            if not isinstance(event, Event):
                raise TypeError("events must be Event instances")
            if event.token in by_token:
                raise ValueError(f"duplicate event occurrence token {event.token!r}")
            by_token[event.token] = event
        return {token: by_token[token] for token in sorted(by_token)}

    @staticmethod
    def _coerce_configurations(configurations, tokens):
        if isinstance(configurations, (str, bytes)):
            raise TypeError("configurations must be an iterable of event-token collections")
        configs = set()
        for raw in configurations:
            if isinstance(raw, (str, bytes)):
                raise TypeError("a configuration must be a collection of tokens, not a string")
            items = list(raw)
            for token in items:
                if not isinstance(token, str):
                    raise ValueError("configuration entries must be event-token strings")
                if token not in tokens:
                    raise ValueError(f"configuration contains unknown event token {token!r}")
            if len(set(items)) != len(items):
                raise ValueError("a configuration cannot repeat an event occurrence token")
            configs.add(frozenset(items))
        if not configs:
            raise ValueError("a configuration family must be nonempty")
        if frozenset() not in configs:
            raise ValueError("a configuration family must be rooted: empty configuration missing")
        covered = set().union(*configs) if configs else set()
        uncovered = set(tokens) - covered
        if uncovered:
            raise ValueError(
                "every event token must occur in at least one configuration; "
                f"uncovered: {tuple(sorted(uncovered))}"
            )
        return frozenset(configs)

    def _immediate_missing(self):
        for config in self._configs_sorted:
            for token in sorted(config):
                smaller = frozenset(config - {token})
                if smaller not in self._configs:
                    yield config, smaller

    def _compute_hereditary(self):
        return self._first_hereditary_violation() is None

    def _first_hereditary_violation(self):
        for pair in self._immediate_missing():
            return pair
        return None

    def hereditary_violations(self):
        """All immediate subset-closure failures as ``(config, missing)`` tuples."""
        return tuple(
            (tuple(sorted(config)), tuple(sorted(missing)))
            for config, missing in self._immediate_missing()
        )

    # -- basic accessors ----------------------------------------------------

    @property
    def event_tokens(self):
        return self._tokens

    @property
    def configurations(self):
        return self._configs

    @property
    def is_hereditary(self):
        return self._is_hereditary

    def maximal_configurations(self):
        out = []
        for config in self._configs_sorted:
            if not any(config < other for other in self._configs):
                out.append(tuple(sorted(config)))
        return tuple(out)

    @property
    def is_branching(self):
        return len(self.maximal_configurations()) > 1

    def _require_token(self, token):
        if not isinstance(token, str) or token not in self._events:
            raise ValueError(f"unknown event token {token!r}")

    # -- compatibility and conflict ----------------------------------------

    def compatible(self, subset):
        """Whether ``subset`` is contained in at least one admissible configuration."""
        if isinstance(subset, (str, bytes)):
            raise TypeError("compatible() expects a collection of tokens")
        chosen = frozenset(subset)
        for token in chosen:
            self._require_token(token)
        return any(chosen <= config for config in self._configs)

    def conflict(self, a, b):
        self._require_token(a)
        self._require_token(b)
        if a == b:
            return False
        return not self.compatible((a, b))

    def conflict_pairs(self):
        """Canonical unordered conflict pairs ``((a, b), ...)`` with ``a < b``."""
        return tuple(
            (a, b)
            for a, b in combinations(self._tokens, 2)
            if not self.compatible((a, b))
        )

    def conflict_relation(self):
        """Symmetric irreflexive conflict relation as ordered pairs (both ways)."""
        pairs = self.conflict_pairs()
        return frozenset(item for pair in pairs for item in (pair, (pair[1], pair[0])))

    def minimal_incompatible_sets(self):
        """Inclusion-minimal event sets not contained in any configuration."""
        found = []
        for size in range(1, len(self._tokens) + 1):
            for combo in combinations(self._tokens, size):
                chosen = frozenset(combo)
                if any(existing <= chosen for existing in found):
                    continue
                if not self.compatible(chosen):
                    found.append(chosen)
        return tuple(tuple(sorted(item)) for item in sorted(found, key=_config_key))

    # -- signatures, forcing preorder, quotient ----------------------------

    @staticmethod
    def _signatures(tokens, configs):
        configs = tuple(configs)
        return {
            token: frozenset(i for i, config in enumerate(configs) if token in config)
            for token in tokens
        }

    def _global_signatures(self):
        return self._signatures(self._tokens, self._configs_sorted)

    @staticmethod
    def _quotient_from_signatures(signatures, tokens):
        groups = {}
        for token in tokens:
            groups.setdefault(signatures[token], []).append(token)
        class_for_signature = {}
        for signature, members in groups.items():
            class_for_signature[signature] = tuple(sorted(members))
        classes = tuple(sorted(class_for_signature.values()))
        class_signature = {
            class_for_signature[signature]: signature for signature in groups
        }
        strict = set()
        for first in classes:
            for second in classes:
                if first == second:
                    continue
                # first forces second iff occurrence of second forces first:
                # sig(second) is a proper subset of sig(first).
                if class_signature[second] < class_signature[first]:
                    strict.add((first, second))
        return classes, frozenset(strict)

    def forcing_relation(self):
        """Forcing preorder pairs ``(a, b)``: every config containing b contains a."""
        signatures = self._global_signatures()
        return frozenset(
            (a, b)
            for a in self._tokens
            for b in self._tokens
            if signatures[b] <= signatures[a]
        )

    def strict_forcing_relation(self):
        signatures = self._global_signatures()
        return frozenset(
            (a, b)
            for a in self._tokens
            for b in self._tokens
            if signatures[b] < signatures[a]
        )

    def forces(self, a, b):
        self._require_token(a)
        self._require_token(b)
        signatures = self._global_signatures()
        return signatures[b] <= signatures[a]

    def forcing_classes(self):
        """Equivalence classes of tokens with identical occurrence signatures."""
        signatures = self._global_signatures()
        classes, _ = self._quotient_from_signatures(signatures, self._tokens)
        return classes

    def forcing_quotient(self):
        """Forcing preorder quotiented by mutual forcing, as a finite poset."""
        signatures = self._global_signatures()
        classes, strict = self._quotient_from_signatures(signatures, self._tokens)
        return FinitePoset(classes, strict)

    # -- disjunctive / higher-order necessity clauses ----------------------

    def necessity_clauses(self, event):
        """Minimal sets A such that every config containing ``event`` meets A.

        ``A = {x}`` is ordinary forcing (``x`` is a prerequisite of ``event``).
        A clause of size > 1 is a genuine disjunctive condition: ``event``
        requires at least one event in A.
        """
        self._require_token(event)
        others = tuple(token for token in self._tokens if token != event)
        containing = [config for config in self._configs_sorted if event in config]
        found = []
        for size in range(1, len(others) + 1):
            for combo in combinations(others, size):
                chosen = frozenset(combo)
                if any(existing <= chosen for existing in found):
                    continue
                if all(chosen & config for config in containing):
                    found.append(chosen)
        return tuple(tuple(sorted(item)) for item in sorted(found, key=_config_key))

    # -- configuration-local causal order ----------------------------------

    def configuration_local_preorder(self, configuration):
        """Local forcing preorder ``(d, e)`` inside a configuration C.

        ``d`` locally forces ``e`` iff every admissible subconfiguration
        ``C' <= C`` containing ``e`` also contains ``d``.  This relation is
        computed from the order ideal of configurations below C and need not
        agree with the restriction of the global forcing preorder.
        """
        if isinstance(configuration, (str, bytes)):
            raise TypeError("configuration must be a collection of tokens")
        config = frozenset(configuration)
        for token in config:
            self._require_token(token)
        if config not in self._configs:
            raise ValueError("configuration is not admissible")
        tokens = tuple(sorted(config))
        subconfigs = tuple(c for c in self._configs_sorted if c <= config)
        signatures = self._signatures(tokens, subconfigs)
        return frozenset(
            (d, e)
            for d in tokens
            for e in tokens
            if signatures[e] <= signatures[d]
        )

    def configuration_local_order(self, configuration):
        """Quotient of the configuration-local forcing preorder as a finite poset.

        The poset elements are sorted tuples of locally forced-equivalent
        event tokens present in the configuration.
        """
        config = frozenset(configuration)
        if config not in self._configs:
            raise ValueError("configuration is not admissible")
        tokens = tuple(sorted(config))
        subconfigs = tuple(c for c in self._configs_sorted if c <= config)
        signatures = self._signatures(tokens, subconfigs)
        classes, strict = self._quotient_from_signatures(signatures, tokens)
        return FinitePoset(classes, strict)

    def linear_extensions(self, configuration):
        """All linear extensions of the configuration-local causal order."""
        return self.configuration_local_order(configuration).linear_extensions()

    # -- local interfaces ---------------------------------------------------

    def interface_groups(self):
        """Map each ``(channel, label)`` to the sorted tokens carrying it."""
        groups = {}
        for token in self._tokens:
            for pair in self._events[token].interfaces:
                groups.setdefault(pair, []).append(token)
        return {pair: tuple(sorted(groups[pair])) for pair in sorted(groups)}

    def shared_interfaces(self, a, b):
        """Sorted exact ``(channel, label)`` pairs shared by two occurrences."""
        self._require_token(a)
        self._require_token(b)
        return tuple(sorted(set(self._events[a].interfaces) & set(self._events[b].interfaces)))

    # -- observers ----------------------------------------------------------

    def observer_view(self, observer):
        """Project the fabric to the event occurrences visible to an observer."""
        if not isinstance(observer, Observer):
            raise TypeError("observer_view expects an Observer instance")
        visible_set = frozenset(
            token for token in self._tokens if observer.sees(self._events[token])
        )
        visible = tuple(sorted(visible_set))
        hidden = tuple(token for token in self._tokens if token not in visible_set)
        projected = {frozenset(config & visible_set) for config in self._configs}
        view_events = [self._events[token] for token in visible]
        view_fabric = CausalFabric(view_events, projected)
        source_configurations = tuple(
            tuple(sorted(config)) for config in self._configs_sorted
        )
        counts = {}
        for config in source_configurations:
            observed = tuple(sorted(frozenset(config) & visible_set))
            counts[observed] = counts.get(observed, 0) + 1
        fiber_counts = tuple(sorted(counts.items(), key=lambda item: (len(item[0]), item[0])))
        return ObserverView(
            observer=observer,
            visible_tokens=visible,
            hidden_tokens=hidden,
            fabric=view_fabric,
            fiber_counts=fiber_counts,
            source_configurations=source_configurations,
        )

    # -- canonical serialization -------------------------------------------

    def to_dict(self):
        return {
            "schema": SCHEMA,
            "events": [self._events[token].to_dict() for token in self._tokens],
            "configurations": [list(sorted(config)) for config in self._configs_sorted],
        }

    def to_json(self, indent=None):
        return _canonical_json(self.to_dict(), indent=indent)

    def canonical_json(self):
        return self.to_json(indent=None)

    def canonical_digest(self):
        return hashlib.sha256(self.canonical_json().encode("utf-8")).hexdigest()

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("fabric JSON object must be a dict")
        if data.get("schema") != SCHEMA:
            raise ValueError(f"fabric schema must be {SCHEMA!r}")
        if set(data) != {"schema", "events", "configurations"}:
            raise ValueError("fabric JSON object needs exactly schema, events, configurations")
        if not isinstance(data["events"], list):
            raise ValueError("events must be a JSON list")
        if not isinstance(data["configurations"], list):
            raise ValueError("configurations must be a JSON list")
        events = [Event.from_dict(item) for item in data["events"]]
        configs = []
        for item in data["configurations"]:
            if not isinstance(item, list):
                raise ValueError("each configuration must be a JSON list")
            configs.append(item)
        return cls(events, configs)

    @classmethod
    def from_json(cls, text):
        return cls.from_dict(json.loads(text))

    def __eq__(self, other):
        if not isinstance(other, CausalFabric):
            return NotImplemented
        return self._events == other._events and self._configs == other._configs

    def __repr__(self):
        return (
            "CausalFabric("
            f"tokens={self._tokens!r}, "
            f"configurations={tuple(tuple(sorted(c)) for c in self._configs_sorted)!r}, "
            f"hereditary={self._is_hereditary!r})"
        )


# ---------------------------------------------------------------------------
# Observers and substructure views


@dataclass(frozen=True)
class Observer:
    """A finite observer selector inside the same fabric.

    An event occurrence is visible if any of the following matches: its token
    is in ``visible_tokens``, its kind is in ``visible_kinds``, one of its
    interface channels is in ``visible_channels``, or an exact interface
    ``(channel, label)`` pair is in ``visible_labels``.
    """

    token: str
    visible_tokens: frozenset = frozenset()
    visible_kinds: frozenset = frozenset()
    visible_channels: frozenset = frozenset()
    visible_labels: frozenset = frozenset()

    def __post_init__(self):
        if not isinstance(self.token, str) or not self.token:
            raise ValueError("Observer.token must be a non-empty string")
        visible_tokens = frozenset(self.visible_tokens)
        for item in visible_tokens:
            if not isinstance(item, str) or not item:
                raise ValueError("visible_tokens entries must be non-empty strings")
        visible_kinds = frozenset(self.visible_kinds)
        for item in visible_kinds:
            if not isinstance(item, str) or not item:
                raise ValueError("visible_kinds entries must be non-empty strings")
        visible_channels = frozenset(self.visible_channels)
        for item in visible_channels:
            if not isinstance(item, str) or not item:
                raise ValueError("visible_channels entries must be non-empty strings")
        visible_labels = set()
        for item in self.visible_labels:
            if not isinstance(item, (tuple, list)) or len(item) != 2:
                raise ValueError("visible_labels entries must be (channel, label) pairs")
            channel, label = item
            if not isinstance(channel, str) or not channel:
                raise ValueError("visible label channel must be a non-empty string")
            if not isinstance(label, str) or not label:
                raise ValueError("visible label value must be a non-empty string")
            visible_labels.add((channel, label))
        object.__setattr__(self, "visible_tokens", visible_tokens)
        object.__setattr__(self, "visible_kinds", visible_kinds)
        object.__setattr__(self, "visible_channels", visible_channels)
        object.__setattr__(self, "visible_labels", frozenset(visible_labels))

    def sees(self, event):
        if event.token in self.visible_tokens:
            return True
        if event.kind in self.visible_kinds:
            return True
        for channel, label in event.interfaces:
            if channel in self.visible_channels or (channel, label) in self.visible_labels:
                return True
        return False

    def to_dict(self):
        return {
            "token": self.token,
            "visible_tokens": sorted(self.visible_tokens),
            "visible_kinds": sorted(self.visible_kinds),
            "visible_channels": sorted(self.visible_channels),
            "visible_labels": [list(pair) for pair in sorted(self.visible_labels)],
        }


@dataclass(frozen=True)
class ObserverView:
    """Projected substructure seen through an observer, with hidden fibers.

    ``fabric`` is the projected configuration family on visible events.
    ``source_configurations`` retains every full-fabric configuration, so
    ``realizations`` recovers the hidden occurrences compatible with a view.
    """

    observer: Observer
    visible_tokens: tuple
    hidden_tokens: tuple
    fabric: CausalFabric
    fiber_counts: tuple
    source_configurations: tuple

    def realizations(self, observed_configuration):
        """Full-fabric configurations projecting to the given observer view."""
        if isinstance(observed_configuration, (str, bytes)):
            raise TypeError("observed_configuration must be a collection of tokens")
        observed = frozenset(observed_configuration)
        for token in observed:
            if token not in self.visible_tokens:
                raise ValueError(
                    f"{token!r} is not a visible observer event token; exact view only"
                )
        if observed not in self.fabric.configurations:
            raise ValueError("not an admissible observer configuration")
        visible_set = frozenset(self.visible_tokens)
        return tuple(
            config
            for config in self.source_configurations
            if frozenset(config) & visible_set == observed
        )

    def to_dict(self):
        return {
            "schema": VIEW_SCHEMA,
            "observer": self.observer.to_dict(),
            "visible_tokens": list(self.visible_tokens),
            "hidden_tokens": list(self.hidden_tokens),
            "fabric": self.fabric.to_dict(),
            "fiber_counts": [
                [list(config), count] for config, count in self.fiber_counts
            ],
        }

    def to_json(self, indent=None):
        return _canonical_json(self.to_dict(), indent=indent)


# ---------------------------------------------------------------------------
# Exact small witnesses


def witness_ternary_conflict():
    """All pairs admissible, the triple not admissible (hereditary, branching)."""
    events = [Event("a"), Event("b"), Event("c")]
    configs = [
        frozenset(),
        frozenset({"a"}),
        frozenset({"b"}),
        frozenset({"c"}),
        frozenset({"a", "b"}),
        frozenset({"a", "c"}),
        frozenset({"b", "c"}),
    ]
    return CausalFabric(events, configs, require_hereditary=True)


def witness_disjunctive_causation():
    """Effect ``e`` is enabled by cause ``a`` or cause ``b``; ``a`` and ``b`` conflict."""
    events = [
        Event("a", kind="cause"),
        Event("b", kind="cause"),
        Event("e", kind="effect"),
    ]
    configs = [
        frozenset(),
        frozenset({"a"}),
        frozenset({"b"}),
        frozenset({"a", "e"}),
        frozenset({"b", "e"}),
    ]
    return CausalFabric(events, configs)


def witness_simple_poset():
    """The causal chain ``a < b < c`` as a rooted event-structure family."""
    events = [
        Event("a", kind="stage"),
        Event("b", kind="stage"),
        Event("c", kind="stage"),
    ]
    configs = [
        frozenset(),
        frozenset({"a"}),
        frozenset({"a", "b"}),
        frozenset({"a", "b", "c"}),
    ]
    return CausalFabric(events, configs)


WITNESS_BUILDERS = {
    "ternary_conflict": witness_ternary_conflict,
    "disjunctive_causation": witness_disjunctive_causation,
    "simple_poset": witness_simple_poset,
}


def all_witnesses():
    """Fresh instances of all exact small witnesses, keyed by name."""
    return {name: builder() for name, builder in WITNESS_BUILDERS.items()}
