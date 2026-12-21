from array import array
from math import sin, pi

import pygame as pg


def make_sounds():
    """Generate short PCM clips once, matching the actual SDL output format."""
    if not pg.mixer.get_init():
        pg.mixer.init(44100, -16, 2, 512)
    rate, bits, channels = pg.mixer.get_init()
    if bits != -16:
        raise pg.error("Expected signed 16-bit audio")

    def clip(notes, duration, amplitude):
        samples = array("h")
        length = int(rate * duration)
        for hz in notes:
            for i in range(length):
                t = i / rate
                envelope = min(1, t/.004) * (1-i/length)**1.5
                wave = sin(2*pi*hz*t) + .18*sin(4*pi*hz*t)
                samples.extend([int(amplitude * envelope * wave)] * channels)
        return pg.mixer.Sound(buffer=samples)

    return {
        "step": clip([523], .075, 8300),
        "undo": clip([330], .095, 9500),
        "terminal": clip([784], .19, 15500),
        "win": clip([523,659,784,1047], .14, 14000),
        "click": clip([660], .085, 9500),
    }
