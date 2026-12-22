"""Small NumPy helpers for animation in a common Euclidean frame. No Blender mutations."""
import math

import numpy as np


def _point(x):
    p = np.asarray(x, dtype=float)
    if p.shape != (3,) or not np.isfinite(p).all():
        raise ValueError("Expected three finite coordinates")
    return p


def pin_delta(position, anchor, weight, normal=None):
    """Translation for a contact marker. Supply support normal to correct tangential drift only."""
    if not 0 <= weight <= 1:
        raise ValueError("Expected weight in [0, 1]")
    delta = _point(anchor) - _point(position)
    if normal is not None:
        n = _point(normal)
        if n @ n < 1e-16:
            raise ValueError("Zero normal")
        delta -= n * ((n @ delta) / (n @ n))
    return delta * weight


def two_bone(root, target, pole, lengths, previous=None):
    """Return middle joint, reachable endpoint and residual vector. Pole and previous are points."""
    a, goal, hint = map(_point, (root, target, pole))
    upper, lower = map(float, lengths)
    if not (min(upper, lower) > 0 and math.isfinite(upper + lower)):
        raise ValueError("Invalid segment lengths")
    delta = goal - a
    distance = np.linalg.norm(delta)
    eps = (upper + lower) * 1e-8
    if distance <= eps:
        raise ValueError("Target at root: choose an explicit folding direction")
    axis = delta / distance
    r = np.clip(distance, abs(upper - lower), upper + lower)
    end = a + axis * r
    reach = (upper**2 - lower**2 + r*r) / (2*r)
    height = math.sqrt(max(0., upper**2 - reach**2))
    centre = a + axis * reach
    if height <= eps:
        return centre, end, goal - end
    for point in (hint, previous):
        if point is None:
            continue
        diff = _point(point) - a
        side = diff - (diff @ axis) * axis
        n = np.linalg.norm(side)
        if n > eps:
            return centre + side * (height / n), end, goal - end
    raise ValueError("Ambiguous bend: give a pole off the axis or the previous joint")
