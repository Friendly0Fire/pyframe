"""Picture information."""

from datetime import datetime
import xml.etree.ElementTree as ET

import exifread
import pyglet
from pyglet.image.codecs.pil import PILImageDecoder

class Picture(object):
    """Picture container for the displayed bitmap as well as metadata like the label."""
    
    image: pyglet.image.AbstractImage
    filename: str
    drawn: bool
    window_dim: tuple[int, int]
    
    fullname: str

    tags: dict[str, any]
    title: str | None
    city: str | None
    state: str | None
    country: str | None
    shot_time: datetime | None

    label: pyglet.text.Label
    back_label: pyglet.text.Label

    def __init__(self, filename, window_dim: tuple[int, int]):
        self.filename = filename
        self.drawn = False
        self.window_dim = window_dim

        with open(self.filename, 'rb') as fstream:
            self.image = pyglet.image.load(self.filename, file=fstream, decoder=PILImageDecoder())
            fstream.seek(0, 0)
            self.tags = exifread.process_file(fstream)
            fstream.seek(0, 0)
            data = fstream.read().decode('utf-8', 'ignore')

        self.image.anchor_x = self.image.width // 2
        self.image.anchor_y = self.image.height // 2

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
            self.shot_time = datetime.strptime(t, "%Y:%m:%d %H:%M:%S")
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
        """Draw the image."""

        self.image.blit(self.window_dim[0] // 2, self.window_dim[1] // 2)
        self.back_label.draw()
        self.label.draw()
        self.drawn = True