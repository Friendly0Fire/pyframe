"""Main PyFrame file."""

import locale
import os
import random
import logging
from logging.handlers import RotatingFileHandler

import pyglet
from tendo import singleton
from display import Display
from config import load_config
from picture import Picture

logging.basicConfig(
    handlers=[RotatingFileHandler('./frame.log', maxBytes=100_000, backupCount=10)],
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s [%(name)s.%(funcName)s:%(lineno)d] %(message)s",
    datefmt='%Y-%m-%dT%H:%M:%S'
)
logger = logging.getLogger()
config = load_config(logger)
me = singleton.SingleInstance()
display = Display(config, logger)

class State:
    """Global state for the frame."""

    current_picture: Picture | None = None
    image_paths: list[str] = []

    def load_image_paths(self):
        """Reloads image paths from disk."""
        self.image_paths = []
        for (_, _, filenames) in os.walk(config.base_path):
            self.image_paths.extend(filenames)
            break

        if len(self.image_paths) == 0:
            logger.error("No images found.")
            return

        logger.info("Shuffling %u images...", len(self.image_paths))
        random.shuffle(self.image_paths)

if __name__ == '__main__':
    logger.info("Launching new instance of PyFrame...")

    logger.info("CEC is %s", "available" if display.is_cec_available() else "unavailable.")
    if config.locale is not None:
        locale.setlocale(locale.LC_ALL, config.locale)
        logger.info("Setting locale to %s", config.locale)
        
    state = State()

    window = pyglet.window.Window(fullscreen=True, vsync=True)
    window.set_mouse_visible(False)
    window_dim = window.get_size()

    @window.event
    def on_draw():
        """Drawing the picture."""
        if state.current_picture is not None and state.current_picture.drawn is False:
            window.clear()
            state.current_picture.draw()

    @window.event
    def on_key_press(symbol, modifiers):
        """Support for ESC key to exit."""
        if symbol == pyglet.window.key.ESCAPE:
            print("ESC detected, exiting...")
            window.clear()
            window.flip()
            display.set_state(False)
            window.close()

    def update(dt):
        """Picture and display update."""

        display_is_on = display.set_state(config.is_active())
        if display_is_on:
            while len(state.image_paths) > 0:
                try:
                    state.current_picture = Picture(config.base_path + os.path.sep + state.image_paths.pop(), window_dim)
                    break
                except Exception as ex:
                    logger.error("Picture '%s' could not be loaded: %s", state.current_picture.filename, ex)
            if len(state.image_paths) == 0:
                state.load_image_paths()

    logger.info("Detected screen resolution: %u x %u", window_dim[0], window_dim[1])

    pyglet.clock.schedule_interval_soft(update, 5)
    pyglet.app.run()
