"""4D math: rotations in a plane and the perspective projection from 4D to 3D."""

import numpy as np

AXIS = {"x": 0, "y": 1, "z": 2, "w": 3}

# In 4D a rotation turns two axes and leaves the plane of the other two still.
# Rotations here are named by that still plane, so "xy" turns z towards w.
# Each entry is the turning pair, (from, to).
_TURNING_AXES = {
    "xy": ("z", "w"),
    "yz": ("x", "w"),
    "zw": ("x", "y"),
    "wx": ("y", "z"),
    "zx": ("y", "w"),
    "yw": ("z", "x"),
}
PLANES = tuple(_TURNING_AXES)


def rotation_matrix(plane: str, angle: float) -> np.ndarray:
    """4x4 matrix turning by `angle` radians around `plane`, e.g. "xy"."""
    if plane not in _TURNING_AXES:
        raise ValueError(f"plane must be one of {PLANES}, got {plane!r}")
    a, b = (AXIS[axis] for axis in _TURNING_AXES[plane])
    cos, sin = np.cos(angle), np.sin(angle)
    matrix = np.eye(4)
    matrix[a, a] = matrix[b, b] = cos
    matrix[a, b] = -sin
    matrix[b, a] = sin
    return matrix


def rotate_points(points: np.ndarray, plane: str, angle: float) -> np.ndarray:
    """Rotate an (N, 4) array of points by `angle` radians around `plane`."""
    return points @ rotation_matrix(plane, angle).T


class Projection:
    """A pinhole camera looking along the w axis.

    Points are turned by `view` (the user's view rotation), pushed `distance`
    along w, then divided by w: nearer points (small w) come out bigger.
    """

    def __init__(self, distance: float, focal_length: float = 1.0) -> None:
        self.distance = distance
        self.focal_length = focal_length
        self.view = np.eye(4)

    def to_view(self, points: np.ndarray) -> np.ndarray:
        """Apply the view rotation to (N, 4) points."""
        return points @ self.view.T

    def to_3d(self, view_points: np.ndarray) -> np.ndarray:
        """Project (N, 4) points that are already in view space to (N, 3)."""
        w = view_points[:, 3:] + self.distance
        return view_points[:, :3] / w * self.focal_length
