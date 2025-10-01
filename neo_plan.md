
**Persona:**
Act as an expert Python game developer with a deep passion for 16-bit era arcade games. You have a strong understanding of creating compelling gameplay through simple mechanics and clever 2D graphical illusions.

**Primary Goal:**
Create a foundational boilerplate in Python using the Pyxel library for a retro arcade golf game heavily inspired by SNK's *Neo Turf Masters*. The framework must implement the core mechanics (swing meter, ball physics) and, most importantly, the foundational logic for rendering a pseudo-3D course using 2D tilemaps.

**Core Architectural Principles:**

1.  **State-Driven Gameplay:** The game must be built around a finite state machine that manages the different phases of play (aiming, swinging, ball in flight, etc.).
2.  **Data-Driven Course Design:** All information about a golf hole (layout, hazards, green slopes) must be stored in Pyxel's tilemaps, separating the course data from the game logic.
3.  **Illusion over Simulation:** The rendering engine's goal is not to create a true 3D space, but to craft a convincing and aesthetically pleasing *illusion* of perspective using classic 2D techniques.
4.  **Separation of Concerns:** Logic for physics, rendering, UI, and game state should be separated into different modules for clarity and maintainability.

-----

**1. Project Directory Structure:**
Generate the following file and folder structure, providing the Python code for each file.

```
pyxel_golf_project/
├── main.py
│
├── game/
│   ├── __init__.py
│   ├── engine.py          # Main game class and state machine
│   ├── course.py          # Class for loading and holding course data
│   ├── renderer.py        # All complex drawing logic (the pseudo-3D magic)
│   ├── physics.py         # The Ball class and flight calculations
│   └── ui.py              # Manages the swing meter, HUD, etc.
│
└── assets/
    └── # Instruct the user to create this folder for their tilemaps and sprites
```

-----

**2. Detailed Feature & Component Specifications:**

**A. Game State Machine (`engine.py`):**
The core `Game` class must manage the following states:

  * `'COURSE_OVERVIEW'`: Showing a top-down map of the hole.
  * `'AIMING'`: The player adjusts their shot direction and club.
  * `'SWINGING'`: The three-click swing meter is active.
  * `'BALL_IN_FLIGHT'`: The ball is moving; the camera follows it.
  * `'PUTTING'`: A simplified state for on-the-green play.
  * `'SCORECARD'`: Displaying scores after a hole is complete.

**B. The Course Data Model (`course.py` & Tilemaps):**

  * A `CourseHole` class that is initialized with a hole number.
  * This class loads and holds data from **multiple tilemap layers**:
      * **Tilemap 0 (Physics Layer):** The source of truth for game logic. Use distinct tile IDs for fairway, rough, green, bunker, water, and out-of-bounds.
      * **Tilemap 1 (Visuals Layer):** The pretty ground textures that are drawn.
      * **Tilemap 2 (Objects Layer):** Defines the placement of trees, rocks, etc. Each object tile ID should correspond to a sprite on an image bank.
      * **Tilemap 3 (Green Slope Layer):** A data layer defining the slope direction and magnitude for every tile on the green.

**C. The Rendering Engine (`renderer.py`):**
This is the most critical component. The `Renderer` class should have methods to draw the game in its different states.

  * **`draw_top_down_view(camera_x, camera_y)`:** A simple renderer that uses `pyxel.blt` to draw a portion of the visual tilemap (Tilemap 1) to the screen.
  * **`draw_perspective_view(player, camera)`:** Implements the "behind the golfer" illusion. This method should be built with a layered approach, drawing from back to front:
    1.  **Sky:** A simple background or gradient.
    2.  **Ground:** The core of the illusion. Implement a conceptual loop that renders the ground in horizontal slices. Slices closer to the bottom of the screen should appear wider to simulate perspective. This creates a trapezoidal view of the course ahead.
    3.  **Objects:** Draw the objects from the Objects Layer (Tilemap 2). Their screen position and scale should be calculated based on their distance from the player to create a sense of depth.
    4.  **Player:** Draw the main golfer sprite on top.

**D. Ball Physics & Visuals (`physics.py` & `renderer.py`):**

  * A `Ball` class in `physics.py` that tracks its state.
  * The ball's position must be stored in 3D world coordinates: `(self.x, self.y, self.z)`, where `z` is altitude.
  * Physics logic should calculate the ball's trajectory based on power, accuracy (hook/slice), club, and wind. It should be a simple, predictable arcade-style parabola.
  * The renderer must implement the **ball and shadow illusion**:
    1.  The **shadow** is drawn on the ground at the ball's `(x, y)` coordinate.
    2.  The **ball sprite** is drawn at the shadow's screen position but offset vertically by `-self.z`.
    3.  The ball sprite's visual size should change based on `self.z` to enhance the illusion of height. Have it select from 3-4 pre-drawn ball sprites of different sizes.

**E. The UI (`ui.py`):**

  * Implement the **three-click swing meter**. The `update` method will track the state and input, while the `draw` method will render the bar and indicator.
  * Draw the rest of the HUD: wind indicator, club selection, distance to pin, etc. This module should read data from the main `engine` class to display.

-----

**3. Placeholder Asset Instructions:**
Include comments in the generated code or a separate markdown file instructing the user on the placeholder assets they need to create to run the boilerplate:

  * **Image Bank 0 (Sprites):**
      * A multi-frame golfer swing animation.
      * Several tree sprites.
      * Ball sprites at 3 different sizes (small, medium, large).
      * A shadow sprite (a simple dark oval).
      * UI elements (e.g., a wind arrow).
  * **Image Bank 1 (Tileset):**
      * The tiles for the course: different grass textures, sand, water, etc.
  * **Tilemaps:**
      * Instructions to create a simple, straight Par 3 hole using the Pyxel editor across Tilemaps 0, 1, and 2 to test the system.

-----

**Final Deliverable:**
The final output should be a set of commented Python files that form a runnable, foundational framework for an arcade golf game. The code should successfully demonstrate the state machine, the data-driven course structure, and the core concepts of the pseudo-3D rendering illusion.