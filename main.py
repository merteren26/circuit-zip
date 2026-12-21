import storage
from performance import Performance, RESULT_MS
from sounds import make_sounds
from pathlib import Path

import pygame as pg

from board import Board, cell_at
from levels import LEVELS
from logic import can_move
from renderer import View, WIDTH, HEIGHT


def viewport(size):
    return pg.Rect(0, 0, WIDTH, HEIGHT).fit(pg.Rect((0, 0), size))


def logical(pos, area):
    x, y = pos
    return ((x - area.x) * WIDTH // max(1, area.w),
            (y - area.y) * HEIGHT // max(1, area.h))


class Game:
    def __init__(self, save_file=None, legacy_paths=None):
        self.save_file = Path(save_file) if save_file else storage.user_save()
        self.save_warning = ""
        self.revision = None
        self.choices = []
        self.choice = 0
        self.pending = None
        if legacy_paths is None:
            legacy_paths = [] if save_file else storage.legacy_files()
        self.done = 0
        self.index = 0
        self.language = "tr"
        self.light = False
        self.sound = True
        self.motion = True
        self.sounds = {}
        self.audio_error = False
        self.board = Board(LEVELS[0])
        self.stats = Performance()
        self.best = {}
        self.focused = True
        self.read_only = False
        try:
            data = storage.read(self.save_file)
            self.revision = data.get("revision")
            imported = not self.save_file.exists() and legacy_paths
            if imported:
                data, self.choices = storage.import_old(self.save_file, legacy_paths)
        except OSError as error:
            print("Cannot open save:", error)
            self.read_only = True
            self.save_warning = "Kayıt açılamadı. İlerleme kaydedilmeyecek."
            data, imported = {}, False
        self.load(data)
        if len(self.choices) < 2:
            self.choices = []
            if imported and data:
                self.save()
        self.last_tick = pg.time.get_ticks()
        self.view = View(self.light)
        self.running = True
        self.screen = self.origin = "migrate" if self.choices else "menu"
        self.transition = self.finish = 0
        self.drag = False
        self.pressed = None

    def load(self, data):
        try:
            done, index = data["done"], data["index"]
            if type(done) != int or type(index) != int:
                return
            if not 0 <= index <= min(done, 9) or not 0 <= done <= 10:
                return
            self.stats = Performance()
            board = Board(LEVELS[index])
            for pair in data["path"]:
                row, column = pair
                if type(row) != int or type(column) != int:
                    break
                if not can_move(board.path, (row, column), board.level):
                    break
                board.step((row, column))
            if board.solved:
                board.reset()
            self.language = "en" if data.get("language") == "en" else "tr"
            self.light = data["light"] is True
            self.sound = data.get("sound", True) is True
            self.motion = data.get("motion", True) is True
            self.done, self.index = done, index
            self.board = board
            records = data.get("best", {})
            if isinstance(records, dict):
                self.best = {k:v for k,v in records.items() if type(v) is int and v>0}
            run = data.get("run", {})
            if isinstance(run, dict) and all(type(run.get(k,0)) is int and run.get(k,0)>=0
                                             for k in ("elapsed","undos","restarts")):
                self.stats = Performance(run)
            if board.path:
                self.stats.started = True
                if not isinstance(run,dict) or type(run.get("elapsed")) is not int or run["elapsed"] < 0:
                    self.stats.eligible = False
        except (OSError, ValueError, TypeError, KeyError):
            pass

    def save(self):
        if self.choices or self.read_only:
            return
        index, path = self.index, self.board.path
        if self.board.solved:
            index, path = min(9, index + 1), []
        run = {} if self.board.solved else self.stats.snapshot()
        data = dict(run=run, best=self.best, done=self.done, index=index, light=self.light, path=path,
                    sound=self.sound, motion=self.motion, language=self.language)
        try:
            old_revision = self.revision
            self.revision = storage.publish(self.save_file, data, self.revision)
            if old_revision == self.revision:
                self.save_warning = "Başka pencere etkin. Yalnızca rekorlar ve ilerleme birleşir."
            else:
                self.save_warning = ""
        except OSError as error:
            self.save_warning = "Kayıt açılamadı. İlerleme kaydedilmeyecek."
            print("Cannot save progress:", error)

    def show(self, screen):
        if screen == self.screen:
            return
        self.origin, self.screen = self.screen, screen
        self.transition = pg.time.get_ticks()
        self.drag = False
        self.pressed = None
        self.view.buttons.clear()

    def start(self, index):
        if 0 <= index <= min(9, self.done):
            self.index = index
            self.stats = Performance()
            self.board = Board(LEVELS[index])
            self.show("game")

    def action(self, key):
        if key not in ("sound", "undo", "quit"):
            self.ping("click")
        if self.choices:
            if key in ("older","newer"):
                self.choice = (self.choice + (1 if key=="older" else -1)) % len(self.choices)
            if key == "choose":
                chosen = self.choices[self.choice]
                self.choices = []
                self.load(dict(chosen, done=self.done, best=self.best, light=self.light,
                               language=self.language, sound=self.sound, motion=self.motion))
                self.show("menu")
                self.save()
            return
        if self.screen == "confirm":
            if key in ("cancel","back"):
                self.show(self.origin)
            elif key == "discard":
                self.start(self.pending)
            self.pending = None
            return
        if key in ("prev","next"):
            key = self.index + (1 if key == "next" else -1)
        if isinstance(key, int):
            if self.board.path and 0 <= key <= min(9,self.done):
                self.pending = key
                self.show("confirm")
            else:
                self.start(key)
        elif key == "quit":
            self.running = False
        elif key == "play":
            self.show("game")
        elif key == "back":
            self.show(self.origin if self.screen=="settings" else "menu")
        elif key == "undo":
            if self.board.path:
                self.ping("undo")
                self.stats.undos += 1
                self.board.path.pop()
                self.board.changed = 0
        elif key in ("tr", "en"):
            self.language = key
            self.save()
        elif key == "sound":
            self.sound = not self.sound
            if self.sound:
                self.audio_error = False
                self.ping()
            self.save()
        elif key == "motion":
            self.motion = not self.motion
            self.save()
        elif key == "advance":
            self.advance()
        elif key == "reset":
            # A legacy partial route has no reliable start time. R starts a timed run.
            if not self.stats.eligible:
                self.stats = Performance()
            self.stats.restarts += 1
            self.show("game")
            self.board.reset()
            self.drag = False
        elif key in ("dark", "light"):
            self.light = key == "light"
            self.view = View(self.light)
            self.save()
        elif key in ("settings", "levels", "menu", "help"):
            self.show(key)

    def ping(self, effect="terminal"):
        if not self.sound or self.audio_error:
            return
        try:
            if not self.sounds or not pg.mixer.get_init():
                self.sounds = make_sounds()
            channel = pg.mixer.find_channel(True)
            channel.play(self.sounds[effect])
            self.audio_error = False
        except pg.error as error:
            if not self.audio_error:
                print("Audio unavailable:", error)
            self.audio_error = True
            self.sounds = {}

    def advance(self):
        if self.index == 9:
            self.stats = Performance()
            self.board.reset()
            self.show("levels")
        else:
            self.start(self.index + 1)

    def tick(self, now):
        if self.focused and self.screen == "game" and self.stats.started and not self.board.solved:
            self.stats.elapsed += max(0, now - self.last_tick)
        self.last_tick = now

    def update(self, now):
        self.tick(now)
        if self.board.solved and now - self.finish >= RESULT_MS:
            self.advance()

    def event(self, e, area):
        self.tick(pg.time.get_ticks())
        if e.type in (pg.WINDOWFOCUSLOST, pg.WINDOWFOCUSGAINED):
            self.focused = e.type == pg.WINDOWFOCUSGAINED
        if e.type == pg.QUIT:
            self.running = False
        if self.board.solved:
            if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                for rect, key in self.view.buttons:
                    if key == "advance" and rect.collidepoint(logical(e.pos, area)):
                        self.advance()
                        break
            return
        if e.type == pg.WINDOWFOCUSLOST:
            self.drag = False
            self.pressed = None
        if e.type == pg.KEYDOWN:
            if e.key == pg.K_r and self.screen == "game":
                self.action("reset")
            if e.key == pg.K_ESCAPE:
                self.action("back")
        if e.type not in (pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP, pg.MOUSEMOTION):
            return
        self.board.removed = 0
        previous_length = len(self.board.path)
        pos = logical(e.pos, area)
        if e.type == pg.MOUSEMOTION:
            if self.drag and e.buttons[0]:
                self.board.move(pos, dragging=True)
        elif e.button == 1:
            hit = None
            for rect, key in self.view.buttons:
                if rect.collidepoint(pos):
                    hit = key
            if e.type == pg.MOUSEBUTTONDOWN:
                self.pressed = hit
                cell = cell_at(pos, self.board.size)
                if self.screen == "menu" and self.board.path and cell is not None:
                    self.show("game")
                    return
                if self.screen == "menu" and cell == self.board.level["terminals"][0] and not self.board.path:
                    self.show("game")
                if self.screen == "game" and cell is not None:
                    self.board.move(pos)
                    self.drag = bool(self.board.path) and self.board.path[-1] == cell_at(pos, self.board.size)
            else:
                self.drag = False
                if hit is not None and hit == self.pressed:
                    self.action(hit)
                self.pressed = None
        self.stats.undos += self.board.removed
        if self.board.solved:
            self.stats.complete(self.best, self.index)
            self.ping("win")
        elif len(self.board.path) > previous_length:
            self.stats.started = True
            added = self.board.path[previous_length:]
            terminal = any(cell in self.board.level["terminals"] for cell in added)
            self.ping("terminal" if terminal else "step")
        elif self.board.removed:
            self.ping("undo")
        if self.board.solved:
            self.finish = pg.time.get_ticks()
            self.done = max(self.done, self.index + 1)
            self.drag = False
            self.save()


def main():
    import sys
    if sys.platform == "win32":
        import ctypes
        try:
            ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
        except AttributeError:
            ctypes.windll.user32.SetProcessDPIAware()
    pg.display.init()
    pg.font.init()
    info = pg.display.Info()
    scale = min(info.current_w*.94/WIDTH, info.current_h*.89/HEIGHT)
    window = pg.display.set_mode((int(WIDTH*scale), int(HEIGHT*scale)), pg.RESIZABLE)
    pg.display.set_caption("Circuit Zip  /  EE103")
    clock = pg.time.Clock()
    game = Game()
    windowed = window.get_size()
    fullscreen = False
    while game.running:
        area = viewport(window.get_size())
        for event in pg.event.get():
            if event.type == pg.KEYDOWN and event.key == pg.K_F11:
                if fullscreen:
                    window = pg.display.set_mode(windowed, pg.RESIZABLE)
                else:
                    windowed = window.get_size()
                    window = pg.display.set_mode((0,0), pg.FULLSCREEN)
                fullscreen = not fullscreen
                area = viewport(window.get_size())
            else:
                game.event(event, area)
        now = pg.time.get_ticks()
        game.update(now)
        if min(area.size)<1:
            clock.tick(20)
            continue
        if game.view.s.get_size() != area.size:
            game.view.resize(area.size)
        frame = game.view.draw(game, logical(pg.mouse.get_pos(), area), now)
        window.fill(game.view.t.bg)
        window.blit(frame, area)
        pg.display.flip()
        clock.tick(60)
    game.save()
    pg.quit()


if __name__ == "__main__":
    main()
