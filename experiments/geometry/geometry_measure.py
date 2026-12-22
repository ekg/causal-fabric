"""Numerical support check of the Euclidean normalized-mean-width formula.

For a finite set of party points in the plane, the Euclidean chart price of a
diagonal shared label is the normalized mean width of their convex hull:
    w(P) = (1/2) * integral_0^pi (max_i p_i.u(theta) - min_i p_i.u(theta)) dtheta
         = half the perimeter of the convex hull in the plane (Cauchy).
For two points this is their distance; for three non-collinear points it is
(d_AB + d_BC + d_CA)/2.  The integral check below is numerical with a
tolerance sweep and is labelled numerically supported, not a certificate.
"""

import math
from typing import List, Sequence, Tuple

Point = Tuple[float, float]


def width(points: Sequence[Point], theta: float) -> float:
    c, s = math.cos(theta), math.sin(theta)
    vals = [x * c + y * s for x, y in points]
    return max(vals) - min(vals)


def normalized_mean_width_midpoint(points: Sequence[Point], n: int) -> float:
    """Midpoint quadrature of (1/2) integral_0^pi width(theta) dtheta."""
    total = 0.0
    for k in range(n):
        theta = (k + 0.5) * math.pi / n
        total += width(points, theta)
    return 0.5 * total * (math.pi / n)


def half_perimeter(points: Sequence[Point]) -> float:
    """Half perimeter of the convex hull (or 2*length of segment for 2 points)."""
    if len(points) == 2:
        (x1, y1), (x2, y2) = points
        return math.hypot(x2 - x1, y2 - y1)
    # For 3 points, the convex hull perimeter is the sum of all pairwise distances.
    s = 0.0
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            s += math.hypot(points[i][0] - points[j][0], points[i][1] - points[j][1])
    return s / 2.0


def convergence_check(points: Sequence[Point], expected: float, ns=(500, 1000, 2000, 4000, 8000)):
    rows = []
    prev_err = None
    for n in ns:
        val = normalized_mean_width_midpoint(points, n)
        err = abs(val - expected)
        ratio = None if prev_err is None else (prev_err / err if err else float("inf"))
        rows.append({"n": n, "value": val, "expected": expected, "abs_error": err,
                     "error_ratio": ratio})
        prev_err = err
    return rows
