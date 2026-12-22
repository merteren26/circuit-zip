"""Run without a desktop. No changes to the player's save file."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame as pg
from performance import RESULT_MS, Performance, clock_text
from themes import DARK
from board import GRID, center, cell_at
from levels import SOLUTIONS
from main import Game, viewport, logical, WIDTH, HEIGHT


def render():
    g.view.draw(g, (-10, -10), pg.time.get_ticks()+200)


def send(kind, pos):
    event = pg.event.Event(kind, pos=pos, button=1, buttons=(1,0,0))
    g.event(event, area)


def click(pos):
    send(pg.MOUSEBUTTONDOWN, pos)
    send(pg.MOUSEBUTTONUP, pos)


def button(key):
    render()
    for rect, action in g.view.buttons:
        if action == key:
            click(rect.center)
            return
    raise AssertionError(key)


pg.init()
pg.display.set_mode((WIDTH,HEIGHT))
area = viewport((WIDTH,HEIGHT))
assert cell_at((479,148),4) is None
assert cell_at((1120,787),4) is None
assert cell_at((1119,787),4) == (3,3)
for size in range(4,9):
    for window in [(960,540),(1024,768),(1536,720)]:
        box = viewport(window)
        for r in range(size):
            for c in range(size):
                x,y = center((r,c),size)
                pos = box.x+x*box.w//WIDTH, box.y+y*box.h//HEIGHT
                assert cell_at(logical(pos,box),size) == (r,c)

with TemporaryDirectory() as tmp:
    save = Path(tmp)/"save.json"
    save.write_text("{")
    g = Game(save)
    button("play")
    assert g.screen=="game"
    button("menu")
    click(center((0,1),4))
    assert g.screen=="game" and len(g.board.path)==1
    button("reset")
    assert not g.board.path
    button("menu")
    button("help")
    button("menu")
    button("levels")
    render()
    assert 1 not in [key for rect,key in g.view.buttons]
    button(0)
    assert g.screen == "game"
    click(center((0,1),4))
    click(center((1,0),4))
    assert len(g.board.path)==1
    click(center((0,0),4))
    send(pg.MOUSEBUTTONDOWN,center((0,0),4))
    send(pg.MOUSEMOTION,center((3,0),4))
    send(pg.MOUSEBUTTONUP,center((3,0),4))
    assert len(g.board.path)==5
    click(center((2,0),4))
    assert len(g.board.path)==4
    assert g.stats.undos == 1
    button("settings")
    button("en")
    assert Game(save).language=="en"
    button("tr")
    assert Game(save).language=="tr"
    # The forest-green palette is fixed; settings must not expose theme switches.
    render()
    assert not {"light", "dark"}.intersection(key for _, key in g.view.buttons)
    assert not g.light and g.view.t == DARK
    g.save()
    reopened = Game(save)
    assert not reopened.light and reopened.view.t == DARK
    assert reopened.board.path == g.board.path
    button("motion")
    button("sound")
    saved = Game(save)
    assert not saved.motion and not saved.sound
    button("sound")
    assert len(g.sounds)==5 and 0.18 < g.sounds["terminal"].get_length() < 0.20
    button("motion")
    button("back")
    assert g.screen=="game"
    button("undo")
    assert len(g.board.path)==3 and g.stats.undos==2
    g.event(pg.event.Event(pg.KEYDOWN,key=pg.K_r),area)
    assert g.board.path==[]
    assert g.stats.restarts==1
    for i,solution in enumerate(SOLUTIONS):
        assert g.index==i and g.screen=="game"
        render()
        if i%2:
            send(pg.MOUSEBUTTONDOWN,center(solution[0],g.board.size))
            for p in solution[1:]:
                send(pg.MOUSEMOTION,center(p,g.board.size))
            send(pg.MOUSEBUTTONUP,center(solution[-1],g.board.size))
        else:
            for p in solution:
                click(center(p,g.board.size))
        assert g.board.solved and g.done==i+1
        assert g.stats.record and g.stats.previous is None
        g.view.draw(g,(0,0),g.finish+780)
        g.update(g.finish+RESULT_MS-1)
        assert g.board.solved
        g.update(g.finish+RESULT_MS)
        assert not g.board.solved
    assert g.screen=="levels" and Game(save).done==10
    assert Game(save).best==g.best and len(g.best)==10
    button(0)
    for cell in SOLUTIONS[0]:
        click(center(cell,4))
    button("advance")
    assert g.index==1
    button("levels")
    button(8)
    button("next")
    assert g.index==9
    button("prev")
    assert g.index==8
    button("settings")
    render()
    assert not {"light", "dark"}.intersection(key for _, key in g.view.buttons)
    assert not g.light and g.view.t == DARK
    button("menu")
    button("quit")
    # Controlled clock: exclude time spent in menus and out of focus.
    g = Game(save)
    g.start(0)
    g.stats.started = True
    g.last_tick = 100
    g.tick(600)
    g.show("menu")
    g.tick(1600)
    g.show("game")
    g.focused = False
    g.tick(3000)
    g.focused = True
    g.tick(3500)
    assert g.stats.elapsed == 1000
    g.action("reset")
    g.save()
    loaded = Game(save)
    assert loaded.stats.elapsed == 1000 and loaded.stats.restarts == 1
    g.motion = False
    g.board.path = SOLUTIONS[0].copy()
    g.board.solved = True
    g.view.draw(g, (0,0), 500)
    g.action("quit")
    assert not g.running
best = {}
for ms, previous, record in [(20500,None,True),(21000,20500,False),(20500,20500,False),(18000,20500,True)]:
    stats = Performance()
    stats.elapsed = ms
    stats.complete(best,0)
    assert stats.previous == previous and stats.record == record
assert clock_text(61234)=="01:01.234"
# Regression checks use disposable saves and never the personal profile.
from unittest.mock import patch
import json

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    first, second = root/"old1.json", root/"old2.json"
    save = root/"user"/"save.json"
    first.write_text(json.dumps(dict(index=0, done=2, path=SOLUTIONS[0][:-1],
                                     light=False, best={"2":41000})))
    second.write_text(json.dumps(dict(index=1, done=3, path=SOLUTIONS[1][:6],
                                      light=True, best={"2":44000,"3":52000})))
    g = Game(save, legacy_paths=[first,second])
    assert not g.light and g.view.t == DARK
    assert g.screen=="migrate" and g.done==3 and len(g.choices)==2
    assert {p.read_bytes() for p in (save.parent/"backups").glob("*.json")} == {
        first.read_bytes(), second.read_bytes()}
    g.save()
    assert not save.exists()
    if g.choices[g.choice]["index"] != 0:
        button("older")
    button("choose")
    assert Game(save).best=={"2":41000,"3":52000}
    g = Game(save)
    assert not g.stats.eligible
    button("play")
    click(center(SOLUTIONS[0][-1],4))
    assert g.board.solved and not g.stats.record and "1" not in g.best
    render()
    assert [key for _,key in g.view.buttons] == ["advance"]
    resumed = root/"retry.json"
    resumed.write_bytes(first.read_bytes())
    g = Game(resumed)
    button("play")
    assert not g.stats.eligible
    g.event(pg.event.Event(pg.KEYDOWN,key=pg.K_r),area)
    assert g.stats.eligible and g.stats.elapsed == 0 and not g.stats.started
    assert g.stats.restarts==1
    for cell in SOLUTIONS[0]:
        click(center(cell,4))
    assert g.stats.record and Game(resumed).best["1"] > 0
    a,b = Game(save),Game(save)
    a.done=10
    a.best["10"] = 93000
    a.save()
    b.best["3"] = 46000
    b.save()
    g = Game(save)
    assert g.done==10 and g.best=={"2":41000,"3":46000,"10":93000}

    for targets in [[(2,3)],[(2,2),(2,3)]]:
        g.start(0)
        g.board.path = SOLUTIONS[0][:9]
        send(pg.MOUSEBUTTONDOWN,center((2,1),4))
        for target in targets:
            send(pg.MOUSEMOTION,center(target,4))
        send(pg.MOUSEBUTTONUP,center(target,4))
        assert g.stats.undos==1 and g.board.path==SOLUTIONS[0][:8]+[(2,3)]

    g.start(9)
    g.board.path = SOLUTIONS[9][:24]
    g.stats.elapsed = 12543
    button("menu")
    button("prev")
    assert g.screen=="confirm"
    button("cancel")
    assert g.screen=="menu" and g.stats.elapsed==12543
    click(center(SOLUTIONS[9][0],8))
    assert g.screen=="game" and g.board.path==SOLUTIONS[9][:24]
    button("prev")
    button("discard")
    assert g.index==8 and not g.board.path
    g.sounds = {}
    with patch("main.make_sounds",side_effect=pg.error("simulated offline")) as init:
        for _ in range(4):
            g.ping()
        assert g.audio_error and init.call_count==1
    g.action("sound")
    g.action("sound")
    assert not g.audio_error and g.sounds
    with patch("storage.read",side_effect=PermissionError("simulated denied")):
        unable = Game(save)
    assert unable.read_only
    original = save.read_bytes()
    unable.save()
    assert original == save.read_bytes()

pg.quit()
print("UI events, saves, resizing and 10 level transitions passed.")
