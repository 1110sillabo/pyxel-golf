"""Renderer for the pseudo-3D course illusion.

This renderer implements two modes:
- Top-down blit of the visual tilemap
- Slice-based perspective view that samples the course tilemap to
  determine ground colors and projects objects by depth.

It is intentionally lightweight and data-driven: tile ids from the
CourseHole are mapped to colors. Replace color mapping with real
art assets and pyxel.blt calls when sprites/tiles are available.
"""

import math
import pyxel
from typing import Tuple


class Renderer:
    # Simple mapping of placeholder tile ids -> pyxel color index
    TILE_COLOR_MAP = {
        0: 12,  # empty / sky fallback
        1: 3,   # fairway
        2: 2,   # rough
        3: 9,   # bunker (sand)
        4: 10,  # green
        5: 1,   # water
    }

    def __init__(self, course):
        self.course = course
        # Debug overlay toggle
        self.debug = False

    def draw_top_down_view(self, camera_x: float, camera_y: float) -> None:
        """Quick visual tilemap blit fallback.

        When real tile art is present in tilemap bank 1, this will blt the
        tilemap image bank. As a fallback (or headless environments), a
        plain fill is used.
        """
        # Tile dimensions (world pixels per tile)
        tile_w = 8
        tile_h = 8

        # Compute center tile based on camera
        cx = int(camera_x) // tile_w
        cy = int(camera_y) // tile_h

        # Number of tiles to cover the screen
        tiles_x = (pyxel.width // tile_w) + 2
        tiles_y = (pyxel.height // tile_h) + 2

        # Attempt per-tile blit from image bank 1. If anything fails, fall back
        # to a simple color fill per tile using TILE_COLOR_MAP.
        try:
            img = pyxel.image(1)
            # Determine tiles per row in the tileset image
            tileset_w = img.width // tile_w if hasattr(img, 'width') else 8
            tiles_per_row = max(1, tileset_w)

            start_tx = cx - tiles_x // 2
            start_ty = cy - tiles_y // 2

            for ty in range(start_ty, start_ty + tiles_y):
                for tx in range(start_tx, start_tx + tiles_x):
                    tid = self.course.get_tile(self.course.visual_map, tx, ty)
                    if not tid:
                        color = self.TILE_COLOR_MAP.get(0, 12)
                        sx = (tx - start_tx) * tile_w
                        sy = (ty - start_ty) * tile_h
                        pyxel.rect(sx, sy, tile_w, tile_h, color)
                        continue

                    # Compute tile uv in tileset
                    try:
                        tid_int = int(tid)
                        u = (tid_int % tiles_per_row) * tile_w
                        v = (tid_int // tiles_per_row) * tile_h
                        sx = (tx - start_tx) * tile_w
                        sy = (ty - start_ty) * tile_h
                        pyxel.blt(sx, sy, 1, u, v, tile_w, tile_h)
                    except Exception:
                        # fallback to color fill per tile
                        color = self.TILE_COLOR_MAP.get(tid if isinstance(tid, int) else 1, 3)
                        sx = (tx - start_tx) * tile_w
                        sy = (ty - start_ty) * tile_h
                        pyxel.rect(sx, sy, tile_w, tile_h, color)
        except Exception:
            # On any failure, do a simple full-screen fill using fairway color
            pyxel.cls(self.TILE_COLOR_MAP.get(1, 3))

    def _sample_ground_tile_color(self, tx: int, ty: int) -> int:
        """Return a pyxel color index for a tile coordinate from visual_map."""
        try:
            tile_id = self.course.get_tile(self.course.visual_map, tx, ty)
        except Exception:
            tile_id = 0
        return self.TILE_COLOR_MAP.get(tile_id, 12)

    def draw_perspective_view(self, game, camera: Tuple[float, float]) -> None:
        """Draw a simple behind-the-player perspective view using horizontal
        slices. Each slice samples the visual tilemap at an increasing
        distance from the player to determine color, creating a faux-depth.

        Objects (from the objects_map) are projected using a simple distance
        scale and drawn as small rectangles. This is a conceptual demo
        implementation; replace with sprite blits for production.
        """
        w = pyxel.width
        h = pyxel.height
        mid = h // 2

        # Sky gradient
        for y in range(0, mid):
            # interpolate between two blue tones
            t = y / max(1, mid - 1)
            color = 12 if t < 0.6 else 13
            pyxel.line(0, y, w, y, color)

        # Perspective slices
        slices = 48
        max_distance = 200.0  # world units
        px = game.player_x
        py = game.player_y

        # For each slice, sample a row of tiles at increasing distance ahead
        for i in range(slices):
            # normalized depth 0..1 (near..far)
            nd = i / float(slices)
            # map to world distance (closer slices have smaller distances)
            distance = 1.0 + nd * max_distance

            # Determine a sample tile coordinate ahead of the player.
            # Assume player faces upward (decreasing world Y). Adjust as needed.
            sample_y = int((py - distance) // 8)
            sample_x = int(px // 8)

            color = self._sample_ground_tile_color(sample_x, sample_y)

            # Compute screen Y for this slice to create perspective (non-linear)
            slice_y = mid + int((nd ** 0.6) * (h - mid))

            # slice thickness (1..3 pixels) to smooth the banding
            thickness = 1 if nd < 0.8 else 2
            pyxel.rect(0, slice_y, w, thickness, color)

        # Render objects by scanning a small region in front of the player
        self._draw_objects_in_front(px, py, max_distance)

    def _draw_objects_in_front(self, px: float, py: float, max_distance: float) -> None:
        """Scan the objects tilemap near the player and draw simple projections."""
        # Convert to tile coords
        ptx = int(px) // 8
        pty = int(py) // 8

        scan_radius = 32  # tiles
        center_x = pyxel.width // 2
        mid_y = pyxel.height // 2

        for ty in range(pty - 1, pty - scan_radius, -1):
            for tx in range(ptx - scan_radius // 4, ptx + scan_radius // 4):
                try:
                    tid = self.course.get_tile(self.course.objects_map, tx, ty)
                except Exception:
                    tid = 0
                if not tid:
                    continue

                # distance in tiles ahead of player (positive if in front)
                dist_tiles = pty - ty
                if dist_tiles <= 0:
                    continue

                # rough depth factor 0..1
                depth = min(1.0, dist_tiles / float(scan_radius))

                # Screen position: x offset scaled by lateral position, y by depth
                lateral = (tx - ptx)
                # lateral scaling: objects closer appear wider in screen space
                sx = center_x + int(lateral * (pyxel.width / 40) / (0.5 + depth * 5))
                sy = mid_y + int((depth ** 0.6) * (pyxel.height - mid_y))

                # scale object size by depth (near -> larger)
                size = max(2, int((1.0 - depth) * 12))

                # ensure tid is an int (some pyxel builds return tuples)
                try:
                    if not isinstance(tid, int):
                        # if it's a tuple like (img, sx, sy), try to extract first int
                        if isinstance(tid, (tuple, list)):
                            for part in tid:
                                if isinstance(part, int):
                                    tid = part
                                    break
                        else:
                            tid = int(tid)
                except Exception:
                    tid = 0

                # color placeholder for object (use same mapping or fixed color)
                color = 8 if (tid % 2 == 0) else 7

                # If there is a sprite in image bank 0, blit it; otherwise draw a rect
                try:
                    img = pyxel.image(0)
                    # Use a small sprite at 0,0 (placeholder)
                    pyxel.blt(sx - size // 2, sy - size, 0, 0, 0, size, size)
                except Exception:
                    pyxel.rect(sx - size // 2, sy - size, size, size, color)
                # Optional: draw small id for debug
                # pyxel.text(sx - 4, sy - size - 6, str(tid), 7)

    def draw_player(self, px: float, py: float) -> None:
        cx = int(px) if px else (pyxel.width // 2)
        cy = (pyxel.height - 40)
        # simple player marker (circle + stick)
        pyxel.circ(cx, cy, 4, 7)
        pyxel.line(cx, cy + 4, cx, cy + 12, 7)

    def draw_ball(self, game, ball) -> None:
        # Shadow: dark ellipse on ground at ball.x, ball.y
        sx = int(ball.x)
        sy = int(ball.y)
        # shadow radius reduces as ball rises; clamp to avoid huge values
        shadow_r = max(1, min(12, int(4 - ball.z / 10)))
        # If the underlying physics tile is green, draw a brighter green
        # highlight so landings on the green are visible even with placeholder art.
        try:
            phys_tile = self.course.get_tile(self.course.physics_map, int(ball.x) // 8, int(ball.y) // 8)
        except Exception:
            phys_tile = 0

        if phys_tile == 4:
            # green highlight under shadow
            green_color = self.TILE_COLOR_MAP.get(4, 10)
            pyxel.circ(sx, sy, shadow_r + 3, green_color)

        # Draw a dark but non-zero shadow color (avoid full-screen black)
        shadow_color = 8
        # Only draw if coordinates are on-screen
        if 0 <= sx < pyxel.width and 0 <= sy < pyxel.height:
            pyxel.circ(sx, sy, shadow_r, shadow_color)

        # Ball: screen y offset by altitude
        by = int(ball.y - ball.z)
        # Choose color/size based on z for illusion and clamp
        if ball.z > 30:
            r = 4
        elif ball.z > 10:
            r = 3
        else:
            r = 2

        # Only draw ball if on-screen; otherwise skip to avoid strange blits
        bx = int(ball.x)
        if 0 <= bx < pyxel.width and 0 <= by < pyxel.height:
            # Prefer a simple filled circle for the ball so it's always visible
            pyxel.circ(bx, by, r, 7)
        else:
            # Off-screen: do nothing
            pass

        # Toggle debug overlay with D key
        try:
            if pyxel.btnp(pyxel.KEY_D):
                self.debug = not self.debug
        except Exception:
            # If KEY_D unavailable in this pyxel build, ignore
            pass

        # Debug overlay: show tile id under ball and coordinates
        if self.debug:
            try:
                tx = int(ball.x) // 8
                ty = int(ball.y) // 8
                phys = self.course.get_tile(self.course.physics_map, tx, ty)
                vis = self.course.get_tile(self.course.visual_map, tx, ty)
                obj = self.course.get_tile(self.course.objects_map, tx, ty)
                pyxel.text(8, 28, f"Ball: ({ball.x:.1f},{ball.y:.1f},{ball.z:.1f})", 7)
                pyxel.text(8, 38, f"Tile: t=({tx},{ty}) phys={phys} vis={vis} obj={obj}", 7)
            except Exception:
                pyxel.text(8, 28, "Debug: failed to sample tiles", 8)

    # Note: placeholder sprites are tiny generic images used so the renderer
    # can exercise blitting paths. They do not contain full tileset art. The
    # real visuals (fairway textures, trees, ball sprites at multiple sizes)
    # should be provided in image bank 1 / tilemaps for full effect. The
    # green highlight above makes it immediately clear when the ball lands
    # on a green tile even with simple placeholders.
