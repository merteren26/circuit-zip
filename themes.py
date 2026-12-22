from collections import namedtuple
from pygame import Color

Palette = namedtuple("Palette", "bg panel cu active ink tile edge sub deep paper wire chip on "
                                "trace highlight resistor rim drill hole glow")


def palette(colors):
    return Palette(*(Color("#" + code) for code in colors.split()))


DARK = palette("071E19 10352B E6A565 98D9B0 FFF3D9 153D32 56816A BFD1BD "
               "041812 235C48 99764F 0B1716 09281E 552F20 FFDB9D 634936 "
               "75735D 173027 020D0A 195D43")

# Older callers still import this name. The renderer has a single palette.
IVORY = DARK
GOLD = Color("#EBC483")
BRONZE = Color("#94623A")
CONTACT = Color("#F7CD89")
CAP = Color("#BD905B")
GLINT = Color("#FFE1A3")
MARK = Color("#BAAA86")
BLACK, WHITE = Color("black"), Color("white")

FLARE = Color("#FFAD39")
ARC = Color("#FFF7BD")
