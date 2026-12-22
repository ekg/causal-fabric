"""Wang tilings and their exact correspondence with radius-one CA tableaux.

A tile has four colours ``(north, south, east, west)``.  A rectangular grid is
valid on a horizontal cylinder when east/west colours match between horizontal
neighbours (with wraparound) and north/south colours match between vertically
adjacent tiles.

For any q-ary radius-one CA rule ``f`` we construct the Wang tile set

    tile(l,c,h) = (north=f(l,c,h), south=c, east=(c,h), west=(l,c)).

A height-T tiling on a cylinder with fixed south boundary w0 is then in
bijection with the length-T CA trajectory starting at w0; the north colour of
the top row is the output row.  The construction is verified on small
instances in ``checks.py``.  General nondeterministic Wang tile sets can have
several tilings with the same bottom boundary; existence is therefore not a
deterministic prediction problem (an explicit two-tile witness is included).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from . import ca_core as ca


@dataclass(frozen=True)
class WangTile:
    name: str
    north: object
    south: object
    east: object
    west: object


def rule_tile_set(q: int, rule_fn_or_table) -> List[WangTile]:
    """All rule tiles for a q-ary radius-one CA rule (q^3 tiles)."""
    table = rule_fn_or_table if isinstance(rule_fn_or_table, (list, tuple)) else None

    def f(l: int, c: int, h: int) -> int:
        if table is not None:
            return ca.table_output(table, q, l, c, h)
        return int(rule_fn_or_table(l, c, h))

    tiles: List[WangTile] = []
    for l in range(q):
        for c in range(q):
            for h in range(q):
                new = f(l, c, h)
                name = f"T{l}{c}{h}->{new}"
                tiles.append(
                    WangTile(
                        name=name,
                        north=new,
                        south=c,
                        east=(c, h),
                        west=(l, c),
                    )
                )
    return tiles


def tiling_from_ca_trajectory(
    trajectory: Sequence[Sequence[int]], q: int, rule_fn_or_table
) -> List[List[WangTile]]:
    """Build a ``(T) x W`` Wang grid from ``trajectory`` of length T+1.

    ``grid[t][x]`` is the tile for position x at time t.  It has
    south=w_t[x], north=w_{t+1}[x], and horizontal colours consistent with
    the triples (w_t[x-1], w_t[x], w_t[x+1]).
    """
    if len(trajectory) < 2:
        raise ValueError("trajectory needs at least two rows")
    width = len(trajectory[0])
    if width == 0:
        raise ValueError("empty row")
    if any(len(row) != width for row in trajectory):
        raise ValueError("width mismatch")
    table = rule_fn_or_table if isinstance(rule_fn_or_table, (list, tuple)) else None

    def f(l: int, c: int, h: int) -> int:
        if table is not None:
            return ca.table_output(table, q, l, c, h)
        return int(rule_fn_or_table(l, c, h))

    grid: List[List[WangTile]] = []
    for t in range(len(trajectory) - 1):
        row_t = trajectory[t]
        row_next = trajectory[t + 1]
        tiles: List[WangTile] = []
        for x in range(width):
            l = row_t[(x - 1) % width]
            c = row_t[x]
            h = row_t[(x + 1) % width]
            new = f(l, c, h)
            if new != row_next[x]:
                raise ValueError("trajectory does not follow the rule")
            tiles.append(
                WangTile(
                    name=f"T{t}:{x}:{l}{c}{h}->{new}",
                    north=new,
                    south=c,
                    east=(c, h),
                    west=(l, c),
                )
            )
        grid.append(tiles)
    return grid


def check_wang_grid(grid: Sequence[Sequence[WangTile]]) -> bool:
    """Check horizontal cylinder compatibility and vertical adjacency."""
    height = len(grid)
    if height == 0:
        return True
    width = len(grid[0])
    if width == 0:
        return False
    for row in grid:
        if len(row) != width:
            return False
    for t in range(height):
        for x in range(width):
            tile = grid[t][x]
            right = grid[t][(x + 1) % width]
            if tile.east != right.west:
                return False
            if t + 1 < height:
                above = grid[t + 1][x]
                if tile.north != above.south:
                    return False
    return True


def bottom_south_colors(grid: Sequence[Sequence[WangTile]]) -> Tuple[object, ...]:
    return tuple(tile.south for tile in grid[0])


def top_north_colors(grid: Sequence[Sequence[WangTile]]) -> Tuple[object, ...]:
    return tuple(tile.north for tile in grid[-1])


def brute_force_tilings(
    tile_set: Sequence[WangTile],
    bottom_row: Sequence[int],
    width: int,
    height: int,
    cap: int = 64,
) -> List[List[List[WangTile]]]:
    """Enumerate valid tiling grids up to ``cap`` solutions (bounded search).

    Exhaustive for the small declared sizes used in checks.  Tiles are placed
    row by row from bottom to top; horizontal cylinder wrap and vertical
    compatibility are checked as soon as both tiles are present.
    """
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive")
    if len(bottom_row) != width:
        raise ValueError("bottom row length mismatch")
    solutions: List[List[List[WangTile]]] = []
    grid: List[List[Optional[WangTile]]] = [[None] * width for _ in range(height)]

    def compatible(t: int, x: int, tile: WangTile) -> bool:
        # bottom boundary
        if t == 0 and tile.south != bottom_row[x]:
            return False
        # south neighbour
        if t > 0:
            below = grid[t - 1][x]
            assert below is not None
            if below.north != tile.south:
                return False
        # west neighbour (for x>0; for x==0, wrap if width>1 requires east/west later)
        if x > 0:
            left = grid[t][x - 1]
            assert left is not None
            if left.east != tile.west:
                return False
        if x == width - 1 and width > 1:
            first = grid[t][0]
            assert first is not None
            if tile.east != first.west:
                return False
        if width == 1:
            if tile.east != tile.west:
                return False
        return True

    def search(t: int, x: int) -> None:
        if len(solutions) >= cap:
            return
        if t == height:
            solutions.append([list(row) for row in grid])  # type: ignore[arg-type]
            return
        nx = (x + 1) % width
        nt = t + 1 if x == width - 1 else t
        for tile in tile_set:
            if not compatible(t, x, tile):
                continue
            grid[t][x] = tile
            search(nt, nx)
            if len(solutions) >= cap:
                return
        grid[t][x] = None

    search(0, 0)
    return solutions


def nondeterministic_witness_tiles() -> List[WangTile]:
    """Two tiles with identical boundaries but different north colours."""
    return [
        WangTile("A", north=0, south=0, east=0, west=0),
        WangTile("B", north=1, south=0, east=0, west=0),
    ]
