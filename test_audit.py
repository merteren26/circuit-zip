"""Regression cases for the audit. Run with python test_audit.py."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame as pg
from board import center
from levels import SOLUTIONS
from main import Game, WIDTH, HEIGHT
from performance import RESULT_MS
from renderer import View
from themes import ARC, FLARE

AREA = pg.Rect(0, 0, WIDTH, HEIGHT)


def mouse(g, kind, pos):
    event = pg.event.Event(kind, pos=pos, button=1, buttons=(1, 0, 0))
    g.event(event, AREA)


def click(g, pos):
    mouse(g, pg.MOUSEBUTTONDOWN, pos)
    mouse(g, pg.MOUSEBUTTONUP, pos)


def button(g, key):
    g.view.draw(g, (-1, -1), pg.time.get_ticks() + 300)
    choices = {action: rect.center for rect, action in g.view.buttons}
    assert key in choices, (key, choices)
    click(g, choices[key])


def legacy(folder):
    # A resumed untimed path can unlock the next board but cannot set a record.
    for old in ({}, {"1": 5000}):
        save = folder / f"old{len(old)}.json"
        data = dict(done=0, index=0, light=False, sound=False,
                    best=old, path=SOLUTIONS[0][:-1])
        save.write_text(json.dumps(data), encoding="utf8")
        g = Game(save)
        g.save()
        g = Game(save)
        g.action("play")
        g.stats.elapsed = 37
        click(g, center(SOLUTIONS[0][-1], 4))
        assert g.board.solved and g.done == 1
        assert g.best == old and not g.stats.record
        g.advance()
        g.start(0)
        for cell in SOLUTIONS[0]:
            g.stats.elapsed = 1000
            click(g, center(cell, 4))
        assert g.stats.record and g.best["1"] < 5000

    restart = folder / "restart.json"
    restart.write_text(json.dumps(data), encoding="utf8")
    g = Game(restart)
    g.action("play")
    assert not g.stats.eligible
    g.event(pg.event.Event(pg.KEYDOWN, key=pg.K_r), AREA)
    assert g.stats.eligible and g.stats.restarts == 1 and not g.board.path
    for cell in SOLUTIONS[0]:
        g.stats.elapsed = 1500
        click(g, center(cell, 4))
    assert g.stats.record and g.best["1"] < 5000


def drag(folder):
    results = []
    for moves in [[(2, 3)], [(2, 2), (2, 3)]]:
        g = Game(folder / "drag.json")
        g.sound = False
        g.start(0)
        for cell in SOLUTIONS[0][:9]:
            click(g, center(cell, 4))
        mouse(g, pg.MOUSEBUTTONDOWN, center((2, 1), 4))
        for cell in moves:
            mouse(g, pg.MOUSEMOTION, center(cell, 4))
        mouse(g, pg.MOUSEBUTTONUP, center(moves[-1], 4))
        assert g.stats.undos == 1
        results.append(g.board.path)
    assert results[0] == results[1] == SOLUTIONS[0][:8] + [(2, 3)]


def audio(folder):
    g = Game(folder / "audio.json")
    with patch("main.make_sounds", side_effect=pg.error("mock offline")) as attempt:
        for _ in range(4):
            g.ping("step")
        assert attempt.call_count == 1 and g.audio_error
        g.action("sound")
    g.action("sound")
    assert g.sound and not g.audio_error and g.sounds


def win_screen(folder):
    for index in (0, 9):
        for manual in (False, True):
            g = Game(folder / f"win{index}{manual}.json")
            g.done = index
            g.sound = False
            g.start(index)
            for cell in SOLUTIONS[index]:
                click(g, center(cell, g.board.size))
            for t in (0, 1100, RESULT_MS - 1):
                now = g.finish + t
                g.update(now)
                assert g.board.solved
                draw = g.view.draw
                panel = pg.Rect(100, 180, 350, 550)
                base = draw(g, (-1, -1), now).subsurface(panel).copy()
                for y in (267, 389, 511, 633):
                    hover = draw(g, (208, y), now).subsurface(panel)
                    assert pg.image.tobytes(hover, "RGB") == pg.image.tobytes(base, "RGB")
                assert [key for _, key in g.view.buttons] == ["advance"]
            if manual:
                button(g, "advance")
            else:
                g.update(g.finish + RESULT_MS)
            assert not g.board.solved
            assert (g.screen, g.index) == (("levels", 9) if index == 9 else ("game", 1))


def resume(folder):
    save = folder / "partial.json"
    data = dict(index=9, done=9, sound=False, light=False, path=SOLUTIONS[9][:24],
                run=dict(elapsed=32456, undos=4, restarts=1, started=True))
    save.write_text(json.dumps(data), encoding="utf8")
    with patch("pygame.time.get_ticks", return_value=500):
        g = Game(save)
        stats = g.stats.snapshot()
        # The highlight is drawn through the midpoint of the first segment.
        a, b = [pg.Vector2(center(p, 8)) for p in SOLUTIONS[9][:2]]
        mid = a.lerp(b, .5)
        preview = g.view.draw(g, (-1, -1), 800)
        assert preview.get_at((int(mid.x), int(mid.y))) == g.view.t.highlight
        click(g, tuple(a))
        assert g.screen == "game"
        g.show("menu")
        button(g, "prev")
        button(g, "cancel")
        button(g, "play")
        assert g.screen == "game" and g.index == 9
        assert g.board.path == SOLUTIONS[9][:24] and g.stats.snapshot() == stats

def concurrent(folder):
    for stale_last in (False, True):
        save = folder / f"windows{stale_last}.json"
        current, stale = Game(save), Game(save)
        current.done = 10
        current.start(9)
        current.board.path = SOLUTIONS[9][:10]
        current.best = {"1": 8800, "10": 41000}
        stale.done = 1
        stale.best = {"1": 7700}
        for g in ((current, stale) if stale_last else (stale, current)):
            g.save()
        loaded = Game(save)
        assert loaded.done == 10 and loaded.best == {"1": 7700, "10": 41000}
        if stale_last:
            assert loaded.index == 9 and loaded.board.path == SOLUTIONS[9][:10]


def migrate(folder):
    files = [folder / "a.json", folder / "b.json"]
    for i, path in enumerate(files):
        data = dict(done=i+1, index=i, light=True, sound=False,
                    best={"1": 5000+i, str(i+1): 5000+i}, path=SOLUTIONS[i][:4])
        path.write_text(json.dumps(data), encoding="utf8")
    originals = [p.read_bytes() for p in files]
    destination = folder / "merged.json"
    g = Game(destination, legacy_paths=files)
    assert g.screen == "migrate"
    button(g, "older")
    button(g, "choose")
    g.save()
    loaded = Game(destination, legacy_paths=files)
    assert loaded.done == 2 and loaded.best == {"1": 5000, "2": 5001}
    assert loaded.screen != "migrate"
    assert loaded.index == g.index and loaded.board.path == SOLUTIONS[g.index][:4]
    assert [p.read_bytes() for p in files] == originals

    backups = (destination.parent / "backups").glob("*.json")
    assert sorted(p.read_bytes() for p in backups) == sorted(originals)
    # Both installations must use the same location even with different legacy files.
    with patch.dict(os.environ, {"LOCALAPPDATA": str(folder.resolve())}):
        import storage
        assert storage.user_save() == folder.resolve() / "CircuitZip" / "save.json"
        first = Game(legacy_paths=[files[0]])
        assert first.save_file == folder.resolve() / "CircuitZip" / "save.json"
        first.language = "en"
        first.save()
        second = Game(legacy_paths=[files[1]])
        assert second.save_file == first.save_file
        assert (second.language, second.board.path) == ("en", first.board.path)

def relative_luminance(rgb):
    values = [v/255 for v in rgb[:3]]
    linear = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(a*b for a,b in zip(linear, (.2126, .7152, .0722)))


def small_screen(folder):
    import renderer
    g = Game(folder / "layout.json")
    g.audio_error = True
    g.stats.elapsed = 7212345
    g.stats.previous = 7444444
    for light in (False, True):
        g.view = View(light)
        g.view.resize((800, 450))
        t = g.view.t
        for language in ("en", "tr"):
            g.language = language
            for screen in ("menu","help","levels","settings","game","win"):
                g.screen = "game" if screen=="win" else screen
                g.board.solved = screen=="win"
                g.board.path = SOLUTIONS[0] if g.board.solved else []
                with patch("renderer.font", wraps=renderer.font) as fonts:
                    g.view.draw(g, (208, 389), 500)
                    assert min(c.args[0] for c in fonts.call_args_list) >= 12
        a,b = sorted(relative_luminance(c) for c in (t.panel, t.sub))
        assert (b+.05)/(a+.05) >= 4.5


def activation(folder):
    g = Game(folder / "spark.json")
    g.done = 10
    for i in (0, 9):
        g.start(i)
        g.board.path = SOLUTIONS[i].copy()
        g.board.solved = True
        g.motion = True
        g.finish = 1000
        x,y = center(SOLUTIONS[i][0], g.board.size)
        ring = (x + round(640/g.board.size*.36), y)
        assert g.view.draw(g, (-1,-1), 1000).get_at(ring) == FLARE
        with patch.object(g.view, "line", wraps=g.view.line) as lines:
            g.view.draw(g, (-1, -1), 1645)
            arcs = [c.args[0] for c in lines.call_args_list if c.args[1] == FLARE]
            assert arcs and max(pg.Vector2(a[0]).distance_to(a[-1]) for a in arcs) < 320/g.board.size
        g.motion = False
        image = g.view.draw(g, (-1, -1), 1000)
        assert image.get_at((1405, 579)) == ARC and image.get_at(ring) != FLARE


if __name__ == "__main__":
    pg.init()
    pg.display.set_mode(AREA.size)
    root = Path("work/auditcheck")
    root.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=root) as temp:
        for case in (concurrent, legacy, migrate, drag, audio, win_screen, small_screen, resume, activation):
            case(Path(temp))
            print(case.__name__, "OK")
    pg.quit()
