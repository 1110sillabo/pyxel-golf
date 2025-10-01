"""Launcher for the Neo Turf inspired Pyxel golf demo.

This script initializes Pyxel and starts the Game loop.
"""
import pyxel

from game.engine import Game
from assets.placeholder_images import SPRITE_16_PNG_B64, TILESET_64_PNG_B64
from assets.gen_placeholders import generate
import base64
import os


def main():
    WIDTH = 320
    HEIGHT = 200
    SCALE = 2

    # Initialize Pyxel window; some builds require positional args.
    try:
        pyxel.init(WIDTH, HEIGHT, scale=SCALE)
    except TypeError:
        pyxel.init(WIDTH, HEIGHT)

    pyxel.title = "Neo Turf - Prototype"

    game = Game()

    # Write placeholder images to disk inside this package and load into image banks
    try:
        pkg_root = os.path.dirname(__file__)
        assets_dir = os.path.join(pkg_root, 'assets')
        tmp_dir = os.path.join(assets_dir, 'tmp')
        os.makedirs(tmp_dir, exist_ok=True)
        sprite_path = os.path.join(tmp_dir, 'placeholder_sprite.png')
        tileset_path = os.path.join(tmp_dir, 'placeholder_tileset.png')
        # If generator exists, use it to produce clearer placeholders
        try:
            generate(sprite_path, tileset_path)
            print(f'Generated placeholders to: {sprite_path} and {tileset_path}')
        except Exception:
            # Fallback to the embedded base64 (if generator unavailable)
            try:
                with open(sprite_path, 'wb') as f:
                    f.write(base64.b64decode(SPRITE_16_PNG_B64))
                print(f'Wrote placeholder sprite to: {sprite_path}')
            except Exception as e:
                print(f'Failed to write placeholder sprite: {e}')

            try:
                with open(tileset_path, 'wb') as f:
                    f.write(base64.b64decode(TILESET_64_PNG_B64))
                print(f'Wrote placeholder tileset to: {tileset_path}')
            except Exception as e:
                print(f'Failed to write placeholder tileset: {e}')

        # Load into pyxel images (image bank 0 and 1) using pyxel.images API
        try:
            pyxel.images[0].load(0, 0, sprite_path)
            pyxel.images[1].load(0, 0, tileset_path)
            print('Loaded placeholder images into pyxel.images[0] and [1]')
        except Exception as e:
            # Not fatal: renderer will fall back to shapes
            print(f'Failed to load placeholder images into pyxel.images; renderer will use shapes: {e}')
            pass
    except Exception:
        pass

    pyxel.run(game.update, game.draw)


if __name__ == "__main__":
    main()
