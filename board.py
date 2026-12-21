import pygame as pg
from logic import can_move, is_solved

GRID = pg.Rect(480, 148, 640, 640)


def cell_at(pos, size):
    if not GRID.collidepoint(pos):
        return None
    x, y = pos
    return (y - GRID.top) * size // GRID.h, (x - GRID.left) * size // GRID.w


def center(cell, size):
    row, column = cell
    step = GRID.w / size
    return round(GRID.x + (column + .5) * step), round(GRID.y + (row + .5) * step)


class Board:
    def __init__(self, level):
        self.level = level
        self.size = level["size"]
        self.reset()

    def reset(self):
        self.removed = 0
        self.path = []
        self.solved = False
        self.changed = 0

    def move(self, pos, dragging=False):
        self.removed = 0
        cell = cell_at(pos, self.size)
        if cell is None or self.solved:
            return
        # Fill skipped pixels only along a straight drag.
        if dragging and self.path:
            r, c = self.path[-1]
            dr, dc = cell[0] - r, cell[1] - c
            if dr and dc:
                return
            distance = abs(dr) + abs(dc)
            for i in range(1, distance + 1):
                if not self.step((r + dr * i // distance, c + dc * i // distance)):
                    break
        else:
            self.step(cell)

    def step(self, cell):
        if len(self.path) >= 2 and cell == self.path[-2]:
            self.path.pop()
            self.removed += 1
            self.changed = 0
        elif can_move(self.path, cell, self.level):
            self.path.append(cell)
            self.changed = pg.time.get_ticks()
            self.solved = is_solved(self.path, self.level)
        else:
            return False
        return True
