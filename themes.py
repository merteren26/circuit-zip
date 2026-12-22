from collections import namedtuple
from pygame import Color

Palette = namedtuple("Palette", "bg panel cu active ink tile edge sub deep paper wire chip on "
                                "trace highlight resistor rim drill hole glow")


def palette(colors):
    return Palette(*(Color("#" + code) for code in colors.split()))


DARK = palette("0D241C 17392C C58D54 78B99A E6EBDD 143326 365C49 9EB5A6 "
               "091F17 214533 BE8B57 101E19 0D241C 0A2119 EAC294 745A40 "
               "53614B 081810 07110D 24503C")
IVORY = palette("F2E7D5 E4D5BF B87345 59664B 302E28 F8EFDF B9A98F 584E40 "
                "D5C3A8 FFF6E6 A76A43 53594A FFF8E9 E9D8BF D79B70 8E7354 "
                "8B856B B39B7D 9E876D FFF8EB")

# Higher contrast only on the light puzzle board, independent of the menus.
IVORY_CELL = Color("#FFF9EC")
IVORY_RIM = Color("#897861")
IVORY_LINKED = Color("#D9E3C9")
IVORY_HOVER = Color("#F5E0BA")

CAP = Color("#C79A67")
GLINT = Color("#E1BD8B")
MARK = Color("#A5AC91")
BLACK, WHITE = Color("black"), Color("white")

FLARE = Color("#FFAD39")
ARC = Color("#FFF7BD")
