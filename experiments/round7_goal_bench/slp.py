"""Hash-consed 1D binary-concatenation SLP with exact query/encoding counters.

Declared model
--------------
Nodes are terminals ``bit(0)``/``bit(1)`` or ordered binary concatenations
``cat(left, right)`` created in topological order and hash-consed by exact
payload.  ``node_count`` and ``grammar_bits`` count only nodes reachable from
the queried root, so dead builder nodes never enter an accounting total.

Declared bit encoding (matches the Round-6 query-bounds convention):

* terminal: 2-bit opcode + 1 value bit = 3 bits;
* cat: 2-bit opcode + two child references of ``r`` bits = ``2 + 2*r`` bits;
* metadata: ``ceil_log2(N+1)`` length-header bits + ``r`` root-reference bits;
* ``r = max(1, ceil_log2(reachable_node_count))``.

All counters are exact integers.  In a point query each visited node
(including the terminal leaf) counts as one node inspection.  Expanding the
root emits ``N`` terminal bits and visits ``N-1`` concatenation occurrences,
so the exact declared expansion operation count is ``2*N - 1`` (the unfolded
binary tree has ``2*N - 1`` node occurrences for every binary-concatenation
SLP, independently of DAG sharing).
"""

from __future__ import annotations


def ceil_log2(n: int) -> int:
    """Smallest k >= 0 with 2**k >= n; returns 0 for n <= 1."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


class SLP:
    """Mutable hash-consed straight-line grammar; references are node integers."""

    def __init__(self) -> None:
        self.op: list[str] = []
        self.value: list[int] = []
        self.left: list[int] = []
        self.right: list[int] = []
        self.length: list[int] = []
        self._intern: dict[tuple, int] = {}

    def bit(self, value: int) -> int:
        value = int(value)
        if value not in (0, 1):
            raise ValueError("terminal value must be 0 or 1")
        key = ("bit", value)
        if key in self._intern:
            return self._intern[key]
        idx = len(self.op)
        self.op.append("bit")
        self.value.append(value)
        self.left.append(-1)
        self.right.append(-1)
        self.length.append(1)
        self._intern[key] = idx
        return idx

    def cat(self, left: int, right: int) -> int:
        key = ("cat", left, right)
        if key in self._intern:
            return self._intern[key]
        idx = len(self.op)
        self.op.append("cat")
        self.value.append(-1)
        self.left.append(left)
        self.right.append(right)
        self.length.append(self.length[left] + self.length[right])
        self._intern[key] = idx
        return idx

    def repeat(self, block: int, count: int) -> int:
        """Concatenate ``count >= 1`` copies of ``block`` in O(log count) new nodes."""
        if count < 1:
            raise ValueError("repeat count must be >= 1")
        if count == 1:
            return block
        if count % 2 == 0:
            half = self.repeat(block, count // 2)
            return self.cat(half, half)
        return self.cat(block, self.repeat(block, count - 1))

    def concat_all(self, parts: list[int]) -> int:
        """Left-associated concatenation of a non-empty list of roots."""
        if not parts:
            raise ValueError("concat_all requires at least one part")
        root = parts[0]
        for part in parts[1:]:
            root = self.cat(root, part)
        return root

    def length_of(self, node: int) -> int:
        return self.length[node]

    def expand(self, root: int) -> list[int]:
        """Expand a root to its bit list (bounded by caller for large N)."""
        out: list[int] = []

        def walk(node: int) -> None:
            if self.op[node] == "bit":
                out.append(self.value[node])
                return
            walk(self.left[node])
            walk(self.right[node])

        walk(root)
        return out

    def reachable_nodes(self, root: int) -> list[int]:
        """Reachable node ids in ascending/topological order."""
        seen: set[int] = set()
        stack = [root]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            if self.op[node] == "cat":
                stack.append(self.left[node])
                stack.append(self.right[node])
        return sorted(seen)

    def node_count(self, root: int) -> int:
        return len(self.reachable_nodes(root))

    def point_query(self, root: int, pos: int) -> tuple[int, int]:
        """Return ``(bit, visited_nodes)`` for position ``pos`` in the expansion."""
        total = self.length[root]
        if pos < 0 or pos >= total:
            raise IndexError(f"position {pos} outside [0,{total})")
        node = root
        visits = 0
        while True:
            visits += 1
            if self.op[node] == "bit":
                return self.value[node], visits
            left = self.left[node]
            if pos < self.length[left]:
                node = left
            else:
                pos -= self.length[left]
                node = self.right[node]

    def grammar_bits(self, root: int) -> dict:
        """Declared serialization size of the reachable grammar rooted at ``root``."""
        nodes = self.reachable_nodes(root)
        g = len(nodes)
        n = self.length[root]
        ref_bits = max(1, ceil_log2(g))
        length_bits = ceil_log2(n + 1)
        terminal_nodes = 0
        cat_nodes = 0
        for node in nodes:
            if self.op[node] == "bit":
                terminal_nodes += 1
            else:
                cat_nodes += 1
        node_bits = terminal_nodes * 3 + cat_nodes * (2 + 2 * ref_bits)
        total_bits = length_bits + ref_bits + node_bits
        return {
            "node_count": g,
            "length": n,
            "ref_bits": ref_bits,
            "length_bits": length_bits,
            "terminal_nodes": terminal_nodes,
            "cat_nodes": cat_nodes,
            "node_bits": node_bits,
            "total_bits": total_bits,
        }

    def all_one_metadata(self, root: int) -> dict:
        """Bottom-up metadata ``(length, all_one)`` for reachable nodes.

        Returns the flags, preprocessing visit count ``g`` and declared storage
        ``g * (ceil_log2(N+1) + 1)`` bits.
        """
        nodes = self.reachable_nodes(root)
        n = self.length[root]
        length_bits = ceil_log2(n + 1)
        all_one: dict[int, bool] = {}
        for node in nodes:
            if self.op[node] == "bit":
                all_one[node] = self.value[node] == 1
            else:
                all_one[node] = all_one[self.left[node]] and all_one[self.right[node]]
        g = len(nodes)
        return {
            "all_one": all_one,
            "prep_ops": g,
            "metadata_bits": g * (length_bits + 1),
            "length_bits": length_bits,
            "node_count": g,
        }

    def range_all_ones_linear(
        self,
        root: int,
        meta: dict,
        start: int,
        end: int,
    ) -> dict:
        """Check whether every bit in half-open ``[start, end)`` is 1.

        Iterative stack traversal; a fully covered node answers from precomputed
        ``all_one`` metadata without descending.  Counts popped node
        occurrences, peak stack length and whether the answer is true.
        """
        total = self.length[root]
        if not (0 <= start <= end <= total):
            raise ValueError("invalid linear range")
        if start == end:
            return {"all_one": True, "visits": 0, "peak_stack": 0}
        stack: list[tuple[int, int, int]] = [(root, 0, total)]
        visits = 0
        peak_stack = 1
        all_one = meta["all_one"]
        while stack:
            peak_stack = max(peak_stack, len(stack))
            node, lo, hi = stack.pop()
            visits += 1
            if hi <= start or end <= lo:
                continue
            if start <= lo and hi <= end:
                if not all_one[node]:
                    return {"all_one": False, "visits": visits, "peak_stack": peak_stack}
                continue
            if self.op[node] == "bit":
                if not all_one[node]:
                    return {"all_one": False, "visits": visits, "peak_stack": peak_stack}
                continue
            left = self.left[node]
            mid = lo + self.length[left]
            if end > mid:
                stack.append((self.right[node], mid, hi))
            if start < mid:
                stack.append((left, lo, mid))
        return {"all_one": True, "visits": visits, "peak_stack": peak_stack}

    def range_all_ones_cyclic(
        self,
        root: int,
        meta: dict,
        start: int,
        length: int,
    ) -> dict:
        """Check a cyclic interval ``[start, start+length) mod N`` of ``length <= N``."""
        total = self.length[root]
        if length < 0 or length > total:
            raise ValueError("cyclic range length must be within [0,N]")
        if length == 0:
            return {"all_one": True, "visits": 0, "peak_stack": 0, "range_parts": 0}
        if length == total:
            # Whole row: answer directly from root metadata.
            return {
                "all_one": bool(meta["all_one"][root]),
                "visits": 0,
                "peak_stack": 0,
                "range_parts": 0,
            }
        start %= total
        if start + length <= total:
            one = self.range_all_ones_linear(root, meta, start, start + length)
            return {
                "all_one": one["all_one"],
                "visits": one["visits"],
                "peak_stack": one["peak_stack"],
                "range_parts": 1,
            }
        first = self.range_all_ones_linear(root, meta, start, total)
        second = self.range_all_ones_linear(root, meta, 0, start + length - total)
        return {
            "all_one": bool(first["all_one"] and second["all_one"]),
            "visits": first["visits"] + second["visits"],
            "peak_stack": max(first["peak_stack"], second["peak_stack"]),
            "range_parts": 2,
        }


def expansion_ops(n: int) -> int:
    """Exact node-occurrence count to expand a binary-concat SLP of length N."""
    if n < 1:
        raise ValueError("N must be >= 1")
    return 2 * n - 1
