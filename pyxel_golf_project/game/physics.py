"""Ball physics for arcade-style trajectory calculations."""

import math
from typing import Tuple


class Ball:
    def __init__(self):
        # World coordinates
        self.x = 160.0
        self.y = 100.0
        self.z = 0.0

        # Velocity
        self.vx = 0.0
        self.vy = 0.0
        self.vz = 0.0

        self.landed = True

    def launch(self, power: float, direction_deg: float, wind: float = 0.0) -> None:
        # Convert polar to velocity; power is 0..100
        rad = math.radians(direction_deg)
        speed = max(1.0, power / 2.0)
        self.vx = math.cos(rad) * speed + wind * 0.1
        self.vy = math.sin(rad) * speed
        self.vz = power / 10.0
        self.landed = False

    def update(self) -> None:
        if self.landed:
            return

        # Integrate position
        self.x += self.vx
        self.y += self.vy
        self.z += self.vz

        # Gravity
        self.vz -= 0.5

        # Simple ground collision
        if self.z <= 0:
            self.z = 0
            self.vz = 0
            # Reduce horizontal speed with bounce/friction
            self.vx *= 0.5
            self.vy *= 0.5
            # If slow enough, mark as landed
            if abs(self.vx) + abs(self.vy) < 0.5:
                self.landed = True
