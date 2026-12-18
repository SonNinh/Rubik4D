"""The puzzle: its pieces, their stickers, and animated turns."""

from time import time

import numpy as np
from vpython import color, quad, vector, vertex

from geometry import AXIS, Projection, rotate_points, rotation_matrix

# Each piece carries one sticker per direction, coloured by the side it faces
# when the puzzle is solved.
STICKER_DIRECTIONS = ("+w", "-w", "+x", "-x", "+y", "-y", "+z", "-z")
STICKER_COLORS = (
    color.red, color.green, color.blue, color.yellow,
    color.cyan, color.magenta, color.orange, color.purple,
)
STICKER_OFFSET = 0.5  # from a piece's centre to the centre of its stickers
STICKER_SIZE = 0.1    # half the edge of a sticker cube
FACES_PER_STICKER = 6
FILL = 0.8            # width of a face's coloured square; the rest is a black edge
EDGE_COLOR = color.black
TURN_SPEED = 180      # degrees per second


def _sticker_corners() -> np.ndarray:
    """Corners of every sticker face around a piece centred at 0, shape (192, 4).

    A sticker is a small 3D cube on one side of the piece. The corners come in
    fours that go round one face, six faces per sticker, and the stickers are
    in STICKER_DIRECTIONS order.
    """
    # The two z faces of a cube, each listed round its edge...
    cube = np.array([
        [1, 1, 1], [1, -1, 1], [-1, -1, 1], [-1, 1, 1],
        [1, 1, -1], [1, -1, -1], [-1, -1, -1], [-1, 1, -1],
    ])
    # ...then cycling the coordinates gives the x and y faces too.
    cube = np.concatenate([np.roll(cube, k, axis=1) for k in range(3)]) * STICKER_SIZE
    # The pair of stickers on the w axis: that cube at w = +offset and w = -offset.
    w_pair = np.concatenate([
        np.column_stack([cube, np.full(len(cube), side * STICKER_OFFSET)])
        for side in (1, -1)
    ])
    # Cycling the four coordinates moves the pair onto the x, y and z axes.
    return np.concatenate([np.roll(w_pair, k, axis=1) for k in range(4)])


STICKER_CORNERS = _sticker_corners()


def _turn_steps(total: float, speed: float = TURN_SPEED):
    """Split a turn of `total` degrees into steps, in radians, paced by the clock.

    The caller draws a frame after each step, so the turn plays at `speed`
    degrees per second however long a frame takes.
    """
    rate = speed if total >= 0 else -speed
    turned = 0.0
    last = time()
    while abs(turned) < abs(total):
        now = time()
        step = (now - last) * rate
        last = now
        if abs(total - turned) <= abs(step):
            step = total - turned
        turned += step
        yield np.radians(step)


def _new_vertex(vertex_color: vector) -> vertex:
    return vertex(pos=vector(0, 0, 0), color=vertex_color)


class Piece:
    """One small piece of the puzzle, drawn as eight sticker cubes.

    Each sticker face is a coloured square in a black frame, so the edges of
    every face stand out.
    """

    # A face's 12 vertices (outer frame, inner frame, coloured square) take their
    # positions from its 8 frame corners (4 outer, then 4 inner).
    _VERTEX_SOURCE = [0, 1, 2, 3, 4, 5, 6, 7, 4, 5, 6, 7]

    def __init__(self, center: np.ndarray, projection: Projection) -> None:
        self.projection = projection
        self.corners = STICKER_CORNERS + center  # world coordinates, (192, 4)
        self.face_vertices = []
        self.sticker_quads = [[] for _ in STICKER_DIRECTIONS]
        for f in range(len(self.corners) // 4):
            outer = [_new_vertex(EDGE_COLOR) for _ in range(4)]
            inner = [_new_vertex(EDGE_COLOR) for _ in range(4)]
            fill = [_new_vertex(STICKER_COLORS[f // FACES_PER_STICKER]) for _ in range(4)]
            self.face_vertices.append(outer + inner + fill)
            frame = [quad(vs=[outer[i], outer[j], inner[j], inner[i]])
                     for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]
            self.sticker_quads[f // FACES_PER_STICKER] += [quad(vs=fill)] + frame
        self.shown = [True] * len(STICKER_DIRECTIONS)
        self.update()

    def rotate(self, plane: str, angle: float) -> None:
        self.corners = rotate_points(self.corners, plane, angle)
        self.update()

    def update(self) -> None:
        """Move the drawn faces to match the corners and the current view."""
        faces = self.corners.reshape(-1, 4, 4)
        middles = faces.mean(axis=1, keepdims=True)
        frames = np.concatenate([faces, middles + (faces - middles) * FILL], axis=1)
        view = self.projection.to_view(frames.reshape(-1, 4))
        points = self.projection.to_3d(view).reshape(len(faces), 8, 3)
        visible = self._visible_stickers()

        for sticker, show in enumerate(visible):
            if show != self.shown[sticker]:
                for q in self.sticker_quads[sticker]:
                    q.visible = bool(show)
                self.shown[sticker] = show
            if not show:
                continue  # hidden: no need to move it
            first = sticker * FACES_PER_STICKER
            for f in range(first, first + FACES_PER_STICKER):
                for v, point in zip(self.face_vertices[f], points[f, self._VERTEX_SOURCE]):
                    v.pos = vector(*point)

    def _visible_stickers(self) -> np.ndarray:
        """True for each sticker to draw, False for each to hide.

        A sticker shows when it is on the outside of the puzzle, unless it
        faces the camera along w: those make up the nearest cell, which would
        cover the whole middle of the picture.
        """
        stickers = self.corners.reshape(len(STICKER_DIRECTIONS), -1, 4).mean(axis=1)
        piece = stickers.mean(axis=0)
        outward = stickers - piece  # world direction each sticker faces
        on_outside = outward @ piece > 1e-9
        # Facing the camera means pointing more towards -w than along any
        # other axis, so during a view turn the swap happens halfway, at 45°.
        towards_camera = self.projection.to_view(outward)[:, 3]
        facing_camera = towards_camera < -np.sqrt(0.5) * np.linalg.norm(outward, axis=1)
        return on_outside & ~facing_camera


class Rubik4D:
    """A size x size x size x size puzzle seen through a Projection."""

    def __init__(self, projection: Projection, size: int = 2, spacing: float = 0.3) -> None:
        self.size = size
        self.projection = projection
        self.centers = self._grid(size, spacing)  # piece centres, (size**4, 4)
        self.pieces = [Piece(center, projection) for center in self.centers]

    @staticmethod
    def _grid(size: int, spacing: float) -> np.ndarray:
        half = (size - 1) / 2
        coords = np.linspace(-half, half, size)
        grid = np.meshgrid(coords, coords, coords, coords)
        return np.stack([g.ravel() for g in grid], axis=-1) * spacing

    def update(self) -> None:
        for piece in self.pieces:
            piece.update()

    def twist(self, layer: str, angle: float = 90) -> None:
        """Turn one layer by `angle` degrees, with animation.

        `layer` such as "+x-y" picks the pieces farthest out towards +x and -y,
        and turns them around the xy plane (z towards w).
        """
        sign = {"+": 1, "-": -1}
        direction = np.zeros(4)
        direction[AXIS[layer[1]]] = sign[layer[0]]
        direction[AXIS[layer[3]]] = sign[layer[2]]
        plane = layer[1] + layer[3]

        reach = self.centers @ direction
        chosen = np.flatnonzero(reach >= 0.9 * reach.max())
        for step in _turn_steps(angle):
            for i in chosen:
                self.pieces[i].rotate(plane, step)
        self.centers[chosen] = rotate_points(self.centers[chosen], plane, np.radians(angle))

    def turn_view(self, plane: str, angle: float = 90) -> None:
        """Turn the camera by `angle` degrees around `plane`, with animation."""
        for step in _turn_steps(angle):
            # The camera turns, so the puzzle appears to turn the other way.
            self.projection.view = rotation_matrix(plane, -step) @ self.projection.view
            self.update()

    def reset_view(self) -> None:
        self.projection.view = np.eye(4)
        self.update()
