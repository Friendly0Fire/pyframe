import datetime
import locale
import os
import xml.etree.ElementTree as ET
import random
import logging
from logging.handlers import RotatingFileHandler
import sys

from requests import post as http_post, get as http_get
import pyglet
from pyglet.image.codecs.pil import PILImageDecoder
import exifread
from tendo import singleton

from config import load_config
from utils import is_subset
from display_utils import display

logging.basicConfig(
    handlers=[RotatingFileHandler('./frame.log', maxBytes=100_000, backupCount=10)],
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s [%(name)s.%(funcName)s:%(lineno)d] %(message)s",
    datefmt='%Y-%m-%dT%H:%M:%S'
)
logger = logging.getLogger()
config = load_config()
me = singleton.SingleInstance()

logger.info("Launching new instance of PyFrame...")

def images_load():
    image_paths = []
    for (_, _, filenames) in os.walk(config.basePath):
        image_paths.extend(filenames)
        break

    if len(image_paths) == 0:
        logger.error("No images found.")
        return image_paths

    logger.info("Shuffling %u images...", len(image_paths))
    random.shuffle(image_paths)

    return image_paths

if __name__ == '__main__':
    logger.info("CEC is %s", "available" if display.is_cec_available() else "unavailable.")
    if hasattr(config, "locale") and config.locale != "":
        locale.setlocale(locale.LC_ALL, config.locale)
        logger.info("Setting locale to %s", config.locale)

    image_paths = images_load()

window = pyglet.window.Window(fullscreen=True, vsync=True)
window.set_mouse_visible(False)
window_dim = window.get_size()

print("Detected screen resolution:", window_dim[0], "x", window_dim[1])


class pic(object):
    def __init__(self, filename):
        self.filename = filename
        self.drawn = False

        fstream = open(self.filename, 'rb')

        try:
            self.image = pyglet.image.load(self.filename, file=fstream, decoder=PILImageDecoder())
        except Exception as ex:
            print("Could not parse image" + self.filename + ":" + repr(ex))
            self.image = None
            return

        self.image.anchor_x = self.image.width // 2
        self.image.anchor_y = self.image.height // 2

        fstream.seek(0, 0)
        self.tags = exifread.process_file(fstream)

        fstream.seek(0, 0)
        data = fstream.read().decode('utf-8', 'ignore')
        fstream.close()
        xmp_start = data.find('<x:xmpmeta')
        xmp_end = data.find('</x:xmpmeta')
        xmp_str = data[xmp_start:xmp_end + 12]

        namesp = {
            'x': 'adobe:ns:meta/',
            'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
            'photoshop': 'http://ns.adobe.com/photoshop/1.0/',
            'dc': 'http://purl.org/dc/elements/1.1/'
        }

        xmp_tree = ET.fromstring(xmp_str)
        xmp_desc = xmp_tree.find('rdf:RDF', namesp).find('rdf:Description', namesp)

        try:
            self.title = xmp_desc.find('dc:title', namesp).find('rdf:Alt', namesp).find('{http://www.w3.org/1999/02/22-rdf-syntax-ns#}li').text.strip()
        except Exception:
            self.title = None

        if self.title is not None:
            self.fullname = self.title
        else:
            self.city = xmp_desc.get('{http://ns.adobe.com/photoshop/1.0/}City')
            self.state = xmp_desc.get('{http://ns.adobe.com/photoshop/1.0/}State')
            self.country = xmp_desc.get('{http://ns.adobe.com/photoshop/1.0/}Country')

            self.fullname = ', '.join(filter(None, [self.city, self.state, self.country]))

        if 'EXIF DateTimeOriginal' in self.tags:
            t = str(self.tags['EXIF DateTimeOriginal'])
            self.shot_time = datetime.datetime.strptime(t, "%Y:%m:%d %H:%M:%S")
        else:
            self.shot_time = None

        if self.shot_time is not None:
            self.fullname += self.shot_time.strftime(" (%d %B %Y)")

        self.label = pyglet.text.Label(self.fullname,
                                       font_name='Droid Sans Bold',
                                       font_size=36,
                                       x=10, y=10,
                                       anchor_x='left', anchor_y='bottom')

        self.back_label = pyglet.text.Label(self.fullname,
                                            font_name='Droid Sans Bold',
                                            font_size=36,
                                            x=12, y=8,
                                            color=(0, 0, 0, 255),
                                            anchor_x='left', anchor_y='bottom')

    def draw(self):
        if self.image is None:
            return

        self.image.blit(window_dim[0] // 2, window_dim[1] // 2)
        self.back_label.draw()
        self.label.draw()
        self.drawn = True

    def valid(self):
        return self.image is not None


image_at = 0
current_picture = None

def call_rest(key):
    headers = {}
    if "headers" in config.restEndpoint:
        headers = config.restEndpoint["headers"]

    if "post_data" in config.restEndpoint[key]:
        response = http_post(config.restEndpoint[key]["url"],
                             json=config.restEndpoint[key]["post_data"],
                             headers=headers,
                             timeout=10)
    else:
        response = http_get(config.restEndpoint[key]["url"],
                            headers=headers,
                            timeout=10)

    response.raise_for_status()

    if "return_like" in config.restEndpoint[key]:
        return_val = response.json()
        return_like = config.restEndpoint[key]["return_like"]

        return is_subset(return_like, return_val)
    else:
        return True

def picture_update(dt):
    global image_at
    global current_picture

    while image_at < len(images):
        current_picture = pic(config.basePath + config.pathSeparator + images[image_at])
        if not current_picture.valid():
            image_at += 1
        else:
            break

    now = datetime.datetime.now().time()
    startt = datetime.time(hour=config.startTime["hour"], minute=config.startTime["minute"])
    endt = datetime.time(hour=config.stopTime["hour"], minute=config.stopTime["minute"])
    set_display_state(startt <= now and endt >= now)

    if displayOn:
        image_at += 1
        if image_at >= len(images):
            images_load()
            image_at = 0

@window.event
def on_draw():
    if current_picture is not None and current_picture.drawn is False:
        window.clear()
        current_picture.draw()


@window.event
def on_key_press(symbol, modifiers):
    if symbol == pyglet.window.key.ESCAPE:
        print("ESC detected, exiting...")
        window.clear()
        window.flip()
        set_display_state(False)
        window.close()


pyglet.clock.schedule_interval_soft(picture_update, 5)
pyglet.app.run()
