"""Rubik 4D viewer. Run `python main.py`: the puzzle opens in a browser tab."""

from queue import Empty, Queue

from vpython import arrow, button, color, label, rate, scene, vector

from geometry import PLANES, Projection
from rubik import STICKER_COLORS, STICKER_DIRECTIONS, STICKER_OFFSET, Rubik4D

SIZE = 2            # pieces along each edge
SPACING = 0.3       # distance between neighbouring piece centres
FOCAL_LENGTH = 1.0  # camera sits this far beyond the outermost sticker

VIEW_COLOR = vector(0.80, 0.88, 1.00)
TWIST_COLOR = vector(1.00, 0.86, 0.70)
RESET_COLOR = vector(0.75, 0.95, 0.75)
GAP = "&emsp;"

# VPython runs each button click on its own thread, so a click during a turn
# would move pieces while they are still turning. Clicks only queue their
# action here; the main loop plays the actions one at a time, in order.
actions: Queue = Queue()


def setup_scene() -> None:
    scene.width, scene.height = 1000, 800
    scene.background = color.black
    scene.title = f"<b>Rubik 4D</b> · {SIZE}×{SIZE}×{SIZE}×{SIZE}\n"
    scene.autoscale = False
    scene.range = 1.1


def draw_axes(origin=vector(-1.05, -0.85, 0), length=0.3) -> None:
    """Small x, y, z arrows in a corner, to show which way the 3D view faces."""
    for name, direction, axis_color in (
        ("x", vector(1, 0, 0), color.red),
        ("y", vector(0, 1, 0), color.blue),
        ("z", vector(0, 0, 1), color.green),
    ):
        arrow(pos=origin, axis=direction * length, round=True, shaftwidth=0.015, color=axis_color)
        label(pos=origin + direction * (length + 0.06), text=name, color=axis_color,
              box=False, line=False, opacity=0, height=14)


def add_button(text: str, action, background: vector) -> None:
    button(text=text, bind=lambda _button: actions.put(action), background=background)


def pretty(name: str) -> str:
    """Use a real minus sign in labels."""
    return name.replace("-", "−")


def build_controls(puzzle: Rubik4D) -> None:
    caption = scene.append_to_caption

    caption("\n<b>Rotate view</b> — <i>xy</i> keeps x and y still and turns z towards w\n")
    for plane in PLANES:
        caption(f"{GAP}{plane} ")
        add_button("−90°", lambda p=plane: puzzle.turn_view(p, -90), VIEW_COLOR)
        add_button("+90°", lambda p=plane: puzzle.turn_view(p, 90), VIEW_COLOR)
    caption(GAP * 2)
    add_button("Reset view", puzzle.reset_view, RESET_COLOR)

    caption("\n\n<b>Twist a layer</b> — <i>+x−y</i> turns the pieces at the +x, −y edge"
            " around the xy plane\n")
    for n, (a, b) in enumerate(PLANES):
        if n == len(PLANES) // 2:
            caption("\n")
        caption(f"{GAP}{a}{b}: ")
        for sign_a in "+-":
            for sign_b in "+-":
                layer = f"{sign_a}{a}{sign_b}{b}"
                add_button(pretty(layer), lambda l=layer: puzzle.twist(l), TWIST_COLOR)

    caption("\n\n<b>Sticker colours</b> — the side each sticker faces when solved\n")
    for direction, c in zip(STICKER_DIRECTIONS, STICKER_COLORS):
        css = f"rgb({c.x * 255:.0f}, {c.y * 255:.0f}, {c.z * 255:.0f})"
        caption(f'{GAP}<span style="color:{css}; font-size:1.4em">■</span> {pretty(direction)}')

    caption("\n\n<i>Right-drag to spin the 3D picture, scroll to zoom.</i>\n")


def main() -> None:
    setup_scene()
    reach = (SIZE - 1) * SPACING / 2 + STICKER_OFFSET  # centre to outermost sticker
    puzzle = Rubik4D(Projection(reach + FOCAL_LENGTH, FOCAL_LENGTH), SIZE, SPACING)
    draw_axes()
    build_controls(puzzle)
    print(f"Rubik 4D {SIZE}x{SIZE}x{SIZE}x{SIZE}: {len(puzzle.pieces)} pieces. Close the browser tab to quit.")
    while True:
        rate(30)
        try:
            action = actions.get_nowait()
        except Empty:
            continue
        action()


if __name__ == "__main__":
    main()
