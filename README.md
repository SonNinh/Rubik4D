# Rubik4D

A 2×2×2×2 Rubik's cube in four dimensions, drawn with [VPython](https://vpython.org).
The 4D puzzle is projected to 3D by a perspective camera looking along the w axis.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

The puzzle opens in a browser tab; close the tab to quit.

## Controls

- **Rotate view**: turns the 4D camera 90° around a plane. `xy` keeps x and y still and turns z towards w.
- **Twist a layer**: `+x-y` turns the pieces at the +x, −y edge 90° around the xy plane.
- **Reset view**: back to the starting camera.
- Right-drag spins the 3D picture; scroll zooms.

## Code

| File | What it holds |
| --- | --- |
| `geometry.py` | 4D rotation matrices and the 4D → 3D projection |
| `rubik.py` | Pieces, sticker geometry and colours, animated twists and view turns |
| `main.py` | The VPython scene, buttons and legend |
