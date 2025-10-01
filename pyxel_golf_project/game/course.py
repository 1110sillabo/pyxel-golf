"""Course data loader using Pyxel tilemaps.

CourseHole loads multiple tilemap layers and offers simple queries.
"""

import pyxel
from typing import Tuple


class CourseHole:
    def __init__(self, hole_number: int):
        self.hole_number = hole_number
        # In a real project we'd load different maps per hole; here we
        # reference the default tilemaps (0..3) that the user should fill.
        self.physics_map = 0
        self.visual_map = 1
        self.objects_map = 2
        self.green_slope_map = 3
        # In some environments it's easier to maintain a small internal
        # physics grid (tile ids) rather than relying solely on pyxel tilemaps.
        # This allows the demo to show a visible green area without requiring
        # users to create tilemaps in the editor.
        self.physics_data = {}

        # Pre-fill a small green patch (tile id 4) near the typical demo
        # center so the ball landing highlight is visible with placeholders.
        # Coordinates chosen to match the demo ball's default world position (160,100).
        center_tx = 160 // 8
        center_ty = 100 // 8
        for dx in range(-4, 5):
            for dy in range(0, 6):
                self.physics_data[(center_tx + dx, center_ty + dy)] = 4

    def set_physics_tile(self, tx: int, ty: int, tile_id: int) -> None:
        """Manually set a physics tile id at tile coordinates (tx,ty)."""
        self.physics_data[(tx, ty)] = int(tile_id)

    def get_tile(self, layer: int, x: int, y: int) -> int:
        # Read a tile index from the tilemap layer in a way that is
        # compatible with multiple pyxel versions. Newer pyxel exposes
        # `pyxel.tilemaps` while older versions use `pyxel.tilemap(index)`.
        # Also normalize possible tuple returns into a single int tile id.
        try:
            # Prefer the new tilemaps accessor when available
            tms = getattr(pyxel, "tilemaps", None)
            if tms is not None:
                val = tms[layer].pget(x, y)
            else:
                val = pyxel.tilemap(layer).pget(x, y)

            # If there's a manual override in physics_data, return that first
            if layer == self.physics_map:
                key = (x, y)
                if key in self.physics_data:
                    return int(self.physics_data[key])

            # Normalize value to int tile id. Some pyxel builds return a
            # tuple (e.g., (img_id, u, v)) or nested tuples; find the first
            # integer in the returned structure.
            if isinstance(val, int):
                return val

            # If it's a tuple/list, attempt to find an integer element
            if isinstance(val, (tuple, list)):
                # flatten nested sequences and pick first int
                def _flatten(seq):
                    for el in seq:
                        if isinstance(el, (tuple, list)):
                            yield from _flatten(el)
                        else:
                            yield el

                for el in _flatten(val):
                    if isinstance(el, int):
                        return el

            # As a last resort, try casting to int
            try:
                return int(val)
            except Exception:
                return 0
        except Exception:
            return 0

    # High-level queries
    def is_on_green(self, x: float, y: float) -> bool:
        tx = int(x) // 8
        ty = int(y) // 8
        tile = self.get_tile(self.physics_map, tx, ty)
        # Let's assume green tile id is 4 for placeholder
        return tile == 4
