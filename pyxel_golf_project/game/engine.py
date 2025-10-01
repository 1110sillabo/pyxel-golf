"""Main game engine and state machine for the Neo Turf prototype."""

from typing import Tuple
import pyxel

from .course import CourseHole
from .renderer import Renderer
from .physics import Ball
from .ui import UI


class GameState:
    COURSE_OVERVIEW = "COURSE_OVERVIEW"
    AIMING = "AIMING"
    SWINGING = "SWINGING"
    BALL_IN_FLIGHT = "BALL_IN_FLIGHT"
    PUTTING = "PUTTING"
    SCORECARD = "SCORECARD"


class Game:
    def __init__(self):
        self.state = GameState.COURSE_OVERVIEW
        self.hole = CourseHole(1)
        self.renderer = Renderer(self.hole)
        self.ball = Ball()
        self.ui = UI(self)

        # Camera/player info
        self.player_x = 0.0
        self.player_y = 0.0
        self.camera_x = 0.0
        self.camera_y = 0.0

        # Example wind and club
        self.wind = 0.0
        self.club = "7I"

    def update(self):
        # Input and state transitions
        if self.state == GameState.COURSE_OVERVIEW:
            if pyxel.btnp(pyxel.KEY_SPACE):
                self.state = GameState.AIMING

        elif self.state == GameState.AIMING:
            self.ui.update()
            if self.ui.request_swing:
                self.state = GameState.SWINGING

        elif self.state == GameState.SWINGING:
            self.ui.update()
            if self.ui.swing_complete:
                # Use swing data to launch ball
                power, direction = self.ui.get_swing_result()
                self.ball.launch(power, direction, self.wind)
                self.state = GameState.BALL_IN_FLIGHT

        elif self.state == GameState.BALL_IN_FLIGHT:
            self.ball.update()
            if self.ball.landed:
                # Simplified: if on green -> putting else back to aiming
                if self.hole.is_on_green(self.ball.x, self.ball.y):
                    self.state = GameState.PUTTING
                else:
                    self.state = GameState.AIMING

        elif self.state == GameState.PUTTING:
            self.ui.update()
            if self.ui.putt_done:
                self.state = GameState.SCORECARD

        # Always update UI for HUD elements
        self.ui.update()

    def draw(self):
        pyxel.cls(0)

        # Draw based on state
        if self.state in (GameState.COURSE_OVERVIEW, GameState.AIMING):
            self.renderer.draw_top_down_view(self.camera_x, self.camera_y)
            self.renderer.draw_player(self.player_x, self.player_y)

        elif self.state in (GameState.SWINGING, GameState.BALL_IN_FLIGHT, GameState.PUTTING):
            self.renderer.draw_perspective_view(self, (self.camera_x, self.camera_y))

        # Draw ball and UI on top (pass self so renderer can project world -> screen)
        self.renderer.draw_ball(self, self.ball)
        self.ui.draw()
