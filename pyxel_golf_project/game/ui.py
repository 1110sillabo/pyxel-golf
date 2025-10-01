"""UI module for the Neo Turf prototype.

Includes a simple three-click swing meter and HUD drawing helpers.
"""

import pyxel
from typing import Tuple


class UI:
    def __init__(self, game):
        self.game = game
        # Swing meter state
        self.swing_phase = 0
        self.swing_power = 0.0
        self.swing_direction = 0.0

        self.request_swing = False
        self.swing_complete = False

        # Putting
        self.putt_done = False

    def update(self):
        # Swing input example: space starts swing, space during swing advances phase
        if pyxel.btnp(pyxel.KEY_SPACE):
            if self.swing_phase == 0:
                self.swing_phase = 1
                self.swing_power = 0.0
                self.request_swing = True
            elif self.swing_phase == 1:
                self.swing_phase = 2
            elif self.swing_phase == 2:
                # finalize
                self.swing_complete = True
                self.swing_phase = 0

        # Placeholder: set swing_direction using left/right
        if pyxel.btn(pyxel.KEY_LEFT):
            self.swing_direction -= 1
        if pyxel.btn(pyxel.KEY_RIGHT):
            self.swing_direction += 1

    def get_swing_result(self) -> Tuple[float, float]:
        # Return power and direction
        power = 50.0 if self.swing_complete else 20.0
        dir_deg = max(-45, min(45, self.swing_direction))
        # Reset flags
        self.request_swing = False
        self.swing_complete = False
        return power, dir_deg

    def draw(self):
        # HUD: wind, club, state
        pyxel.text(8, 8, f"Wind: {self.game.wind:.1f}", 7)
        pyxel.text(8, 18, f"Club: {self.game.club}", 7)

        # Swing meter
        meter_x = 8
        meter_y = pyxel.height - 24
        meter_w = 100
        meter_h = 8
        pyxel.rect(meter_x, meter_y, meter_w, meter_h, 3)
        # Indicator based on swing_phase
        if self.swing_phase == 1:
            # growing power
            self.swing_power = min(100, self.swing_power + 2)
        indicator_x = meter_x + int((self.swing_power / 100.0) * meter_w)
        pyxel.line(indicator_x, meter_y, indicator_x, meter_y + meter_h, 8)
