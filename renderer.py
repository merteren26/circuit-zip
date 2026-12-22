"""Pygame artwork based on the 1600 × 900 Circuit Zip design study."""
from functools import lru_cache
from math import pi, cos, sin
from random import Random
import pygame as pg
from language import translate
from board import GRID, center, cell_at
from performance import clock_text
from themes import IVORY_CELL, IVORY_RIM, IVORY_LINKED, IVORY_HOVER
from themes import ARC, FLARE, DARK, IVORY, CAP, GLINT, MARK, WHITE, BLACK

WIDTH, HEIGHT = 1600, 900


@lru_cache(maxsize=70)
def font(size, bold, mono, italic):
    name = "consolas,dejavusansmono" if mono else "arial,liberationsans,dejavusans"
    return pg.font.SysFont(name, size, bold, italic)


def rounded(points, radius):
    """Trim the two legs of each bend and connect them with a quadratic curve."""
    result = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        before, after = a-b, c-b
        if not before.cross(after):
            continue
        d = min(radius, before.length()/2, after.length()/2)
        start = b + before.normalize()*d
        end = b + after.normalize()*d
        for i in range(9):
            t = i / 8
            result.append(start*(1-t)**2 + b*(2*t*(1-t)) + end*t*t)
    result.append(points[-1])
    return result


class View:
    def __init__(self, light):
        self.t = IVORY if light else DARK
        self.language = "tr"
        self.buttons = []
        self.resize((WIDTH, HEIGHT))

    def resize(self, size):
        self.scale = size[0]/WIDTH
        self.s = pg.Surface(size)
        self.background()
        self.base = self.s.copy()

    def px(self, value):
        return round(value*self.scale)

    def bounds(self, rect):
        x,y,w,h = rect
        return pg.Rect(self.px(x),self.px(y),self.px(x+w)-self.px(x),self.px(y+h)-self.px(y))

    def label(self, text, x, y, size, color=None, mono=False, left=False, bold=True):
        x,y = self.px(x),self.px(y)
        text = translate(text,self.language)
        image = font(max(12,self.px(size)), bold, mono, False).render(text, True, color or self.t.ink)
        rect = image.get_rect(center=(x,y))
        if left:
            rect.left = x
        self.s.blit(image, rect)

    def box(self, rect, fill, radius=18, border=None, width=2, shadow=False):
        rect = self.bounds(rect)
        radius = self.px(radius)
        width = max(1,self.px(width))
        if shadow:
            pg.draw.rect(self.s, self.t.bg.lerp(BLACK,.13), rect.move(0,self.px(5)), border_radius=radius)
        if fill:
            pg.draw.rect(self.s, fill, rect, border_radius=radius)
        if border:
            pg.draw.rect(self.s, border, rect, width, border_radius=radius)

    def dot(self, x, y, radius, color, width=0):
        pg.draw.circle(self.s, color, (self.px(x),self.px(y)), max(1,self.px(radius)), max(1,self.px(width)) if width else 0)

    def line(self, points, color, width=3):
        pixels = [(self.px(x),self.px(y)) for x,y in points]
        pg.draw.lines(self.s, color, False, pixels, max(1,self.px(width)))
        if width > 2:
            for x,y in points:
                self.dot(x,y,width//2,color)

    def background(self):
        t = self.t
        self.s.fill(t.bg)
        for r in range(940,0,-10):
            self.dot(800,380,r,t.bg.lerp(t.glow,(1-r/950)*(.38 if t==IVORY else .2)))
        rng = Random(88)
        for i in range(23000):
            x,y = rng.randrange(self.s.get_width()),rng.randrange(self.s.get_height())
            tint = WHITE if i%2 else BLACK
            self.s.set_at((x,y), self.s.get_at((x,y)).lerp(tint,.035))

        def wire(points, alpha=.62):
            color = t.bg.lerp(t.wire,alpha)
            self.line(points,color)
            x,y = points[-1]
            self.dot(x,y,6,color)
            self.dot(x,y,3,t.bg)

        for i in range(3):
            wire([(135+i*23,0),(135+i*23,58+i*10),(30+i*23,163+i*10),
                  (30+i*23,282+i*17),(0,312+i*40)])
            wire([(1600,340+i*23),(1435+i*12,340+i*23),
                  (1340+i*12,435+i*23),(1340+i*12,481+i*23)])
            wire([(1600,710+i*23),(1460+i*12,710+i*23),
                  (1280+i*12,890+i*23),(1280+i*12,915)])
        wire([(0,615),(65,680),(65,772)])
        wire([(0,650),(43,693),(43,743)],.5)
        wire([(113,700),(190,777),(268,777),(345,854),(500,854)])
        wire([(125,730),(194,799),(258,799),(335,876),(445,876)],.5)
        wire([(175,900),(175,846)])
        wire([(197,900),(197,861)])
        wire([(1600,169),(1540,109),(1245,109),(1201,65),(1055,65)],.75)
        wire([(1500,0),(1418,82),(1260,82),(1217,39),(1086,39)])
        wire([(287,89),(363,89),(408,44),(535,44)],.72)
        wire([(353,113),(381,113),(425,69),(504,69)],.55)
        wire([(1600,497),(1502,595),(1440,595)])
        wire([(1600,530),(1518,612),(1440,612)],.5)
        wire([(1600,629),(1450,629)])
        wire([(1370,595),(1300,595),(1262,633),(1262,736)],.5)
        wire([(1370,612),(1312,612),(1283,641),(1283,708)])
        wire([(1160,900),(1217,843),(1217,766)],.4)
        wire([(0,468),(34,434),(34,385)],.45)
        for x,y in [(1361,37),(304,754),(1515,441)]:
            self.box((x-31,y-11,62,22),t.resistor,4,shadow=True)
            for dx in (-31,19):
                self.box((x+dx,y-11,12,22),CAP,3)
                self.line([(x+dx+3,y-8),(x+dx+9,y-8)],GLINT,2)
        for k in range(-34,35,17):
            for d in (-72,49):
                self.box((1434+k,612+d,8,23),t.cu,2)
                self.box((1438+d,608+k,23,8),t.cu,2)
        self.box((1384,558,108,108),t.chip,9,t.rim,shadow=True)
        self.box((1392,566,92,92),None,5,t.chip.lerp(WHITE,.09))
        self.dot(1405,579,4,MARK)
        self.label("CZ",1438,609,23,MARK,True)
        self.label("04",1438,632,13,MARK,True)
        for x in (40,1560):
            for y in (39,861):
                for r,color in [(19,t.cu),(15,t.deep),(11,t.drill),(9,t.hole)]:
                    self.dot(x,y,r,color)
        face = font(self.px(78),True,False,True)
        first = face.render("Circuit",True,t.ink)
        second = face.render("Zip",True,t.cu)
        x = (self.s.get_width()-first.get_width()-second.get_width()-self.px(16))//2
        self.s.blit(first,(x,self.px(66)-first.get_height()//2))
        self.s.blit(second,(x+first.get_width()+self.px(16),self.px(66)-second.get_height()//2))

    def puzzle(self, game, now):
        t = self.t
        b = game.board
        n = b.size
        step = GRID.w/n
        path = b.path
        spark = None
        terminals = b.level["terminals"]
        side = round(step*.932)
        light = t == IVORY
        empty = IVORY_CELL if light else t.tile
        linked = IVORY_LINKED if light else t.paper
        edge = IVORY_RIM if light else t.edge
        if light:
            self.box(GRID.inflate(20,20), t.deep, round(step*.15)+12, edge, 2, True)
        hovered = cell_at(self.mouse,n) if not b.solved else None
        if game.screen=="menu" and not path and hovered!=terminals[0]:
            hovered = None
        for r in range(n):
            for c in range(n):
                cell = (r,c)
                x,y = center(cell,n)
                used = cell in path
                rect = pg.Rect(0,0,side,side)
                rect.center = (x,y)
                rim = t.active if used or hovered == cell else edge
                fill = linked if used else empty
                if light and hovered == cell and not used:
                    fill = IVORY_HOVER
                self.box(rect, fill, round(step*.15), rim, 3 if light else 2, not light)
                if not used and cell not in terminals:
                    self.dot(x,y,max(3,step*.027),edge)

        points = [pg.Vector2(center(p,n)) for p in path]
        if len(points)>1:
            if game.motion and b.changed and not b.solved:
                points[-1] = points[-2].lerp(points[-1],min(1,max(0,now-b.changed)/65))
            curve = rounded(points,step*.17)
            for scale,color in [(.17,t.trace),(.12,t.cu),(.02,t.highlight)]:
                self.line(curve,color,max(2,round(step*scale)))
            if b.solved:
                spark = self.activate(curve, now-game.finish, step, game.motion)
        target = sum(cell in path for cell in terminals)
        for i,cell in enumerate(terminals):
            x,y = center(cell,n)
            used = cell in path
            if i==target and game.screen=="game":
                wave = sin(now/310) if game.motion else 0
                self.dot(x,y,step*.34+wave*2,t.tile.lerp(t.active,.36))
            if spark is not None and spark.distance_to((x,y)) < step*.41:
                self.dot(x,y,step*.375,FLARE)
                self.dot(x,y,step*.345,WHITE)
            self.dot(x,y,step*.318,t.cu)
            self.dot(x,y,step*.286,t.tile)
            self.dot(x,y,step*.25,t.active if used else t.edge)
            self.dot(x,y,step*.24,t.active if used else t.panel)
            self.label(str(i+1),x,y+1,round(step*.27),t.on if used else t.ink)
        if path and path[-1] not in terminals:
            self.dot(*points[-1],step*.112,t.cu)
            self.dot(*points[-1],step*.05,t.paper)

    def activate(self, curve, elapsed, step, motion):
        # Use distance along the curved copper trace, not the number of vertices.
        length = sum(a.distance_to(b) for a,b in zip(curve,curve[1:]))
        duration = round(1300 + length*.37)
        progress = min(1, max(0,elapsed)/duration) if motion else 1
        remaining = length * progress
        lit = [curve[0]]
        for a,b in zip(curve,curve[1:]):
            distance = a.distance_to(b)
            if distance > remaining:
                lit.append(a.lerp(b,remaining/distance))
                break
            lit.append(b)
            remaining -= distance

        self.line(lit, self.t.active, max(6,round(step*.115)))
        self.line(lit, ARC, max(2,round(step*.034)))
        if progress == 1:
            self.dot(1405,579,8,self.t.active)
            self.dot(1405,579,4,ARC)
            return

        tip = lit[-1]
        rng = Random(elapsed//32)
        # The short, jagged discharge trails the contact point around bends.
        for a,b in zip(reversed(lit), reversed(lit[:-1])):
            if tip.distance_to(a)>65:
                break
            delta = b-a
            if delta.length()>64:
                delta.scale_to_length(64)
            arc = [a]
            for j in range(1,8):
                arc.append(a+delta*(j/8)+pg.Vector2(rng.uniform(-4,4),rng.uniform(-4,4)))
            arc.append(a+delta)
            self.line(arc,WHITE,2)

        radius = max(1,self.px(52))
        halo = pg.Surface((2*radius,2*radius),pg.SRCALPHA)
        for i in range(12,0,-1):
            pg.draw.circle(halo, (*FLARE[:3],int(150*(1-i/13)**2)),
                           (radius,radius),max(1,radius*i//12))
        self.s.blit(halo,(self.px(tip.x)-radius,self.px(tip.y)-radius))
        for i in range(13):
            direction = pg.Vector2(1,0).rotate(rng.randrange(360))
            reach = rng.uniform(.15,.39)*step
            bend = tip+direction.rotate(rng.uniform(-25,25))*reach*.48
            end = tip+direction*reach
            self.line([tip,bend,end],FLARE,3)
            self.line([tip,bend, bend.lerp(end,.5)],WHITE,1)
            if i%3==0:
                self.dot(*end,2,ARC)
        self.dot(*tip,10,FLARE)
        self.dot(*tip,6,WHITE)
        return tip

    def report(self, game):
        t = self.t
        stats = game.stats
        self.box((1134,137,442,385),t.panel,26,t.edge,shadow=True)
        self.dot(1194,184,19,t.active)
        self.icon("check",1194,184,t.on,.56)
        self.label("Solved!",1228,183,29,t.ink,left=True)
        self.label(f"SEVİYE {game.index+1:02}",1484,184,17,t.sub,True)
        self.label("Devre performansı",1355,239,26)
        rows = [("Tamamlama süresi",clock_text(stats.elapsed if stats.eligible else None)),
                ("Geri alma sayısı",str(stats.undos)),
                ("Yeniden başlatma",str(stats.restarts)),
                ("Önceki en iyi",clock_text(stats.previous))]
        for i,(title,value) in enumerate(rows):
            y = 289+42*i
            self.label(title,1152,y,20,t.sub,left=True)
            width = font(max(12,self.px(21)),True,True,False).size(value)[0]
            self.label(value,1557-width/(2*self.scale),y,21,t.ink,True)
        self.line([(1179,438),(1530,438)],t.edge,1)
        if stats.record:
            self.box((1243,455,224,46),t.active,22)
            self.label("YENİ REKOR",1355,478,21,t.on)
        else:
            self.label("Devre tamamlandı" if stats.eligible else "Süre bilinmiyor",1355,478,21,t.ink)

    def icon(self, key, x, y, color, scale=1):
        def point(dx,dy):
            return (round(x+dx*scale), round(y+dy*scale))

        def stroke(coords):
            self.line([point(a,b) for a,b in coords],color,max(2,round(3*scale)))

        if key=="levels":
            for i in (-17,3):
                for j in (-17,3):
                    self.box((x+i,y+j,14,14),None,3,color,3)
        elif key=="settings":
            teeth = []
            for i in range(33):
                angle = i*pi/16
                r = (16,20,20,16)[i%4]
                teeth.append((r*cos(angle),r*sin(angle)))
            stroke(teeth)
            self.dot(x,y,7,color,3)
        elif key=="reset":
            pg.draw.arc(self.s,color,self.bounds((x-17,y-17,34,34)),-2.45,2.65,max(1,self.px(3)))
            stroke([(-15,-19),(-15,-7),(-4,-7)])
        elif key=="undo":
            stroke([(-5,-13),(-16,-2),(-5,9)])
            stroke([(-16,-2),(5,-2),(14,4),(14,15)])
        elif key=="menu":
            stroke([(-18,0),(0,-16),(18,0)])
            stroke([(-14,-3),(-14,16),(-4,16),(-4,5),(4,5),(4,16),(14,16),(14,-3)])
        elif key=="play":
            pg.draw.polygon(self.s,color,[(self.px(a),self.px(b)) for a,b in (point(-9,-14),point(14,0),point(-9,14))])
        elif key=="check":
            stroke([(-14,0),(-4,10),(15,-11)])
        elif key in ("prev","next"):
            dx = 6 if key=="prev" else -6
            stroke([(dx,-12),(-dx,0),(dx,12)])
        elif key=="sun":
            self.dot(x,y,8,color,3)
            for i in range(8):
                a = i*pi/4
                stroke([(13*cos(a),13*sin(a)),(18*cos(a),18*sin(a))])
        elif key=="moon":
            self.dot(x,y,16,color)
            self.dot(x+7,y-6,15,DARK.bg)
        elif key=="lock":
            self.dot(x,y-3,7,color,2)
            self.box((x-9,y-3,18,14),color,3)

    def hit(self,key,rect):
        rect = pg.Rect(rect)
        self.buttons.append((rect,key))
        return rect.collidepoint(self.mouse)

    def action(self,key,text,x,y,w,icon):
        t = self.t
        rect = pg.Rect(x,y,w,65)
        hover = self.hit(key,rect)
        if hover and pg.mouse.get_pressed()[0]:
            rect.y += 3
        self.box(rect,t.active.lerp(t.ink,.14) if hover else t.active,18,shadow=True)
        self.label(text,rect.centerx-14,rect.centery,23,t.on)
        self.icon(icon,rect.right-39,rect.centery,t.on,.68)

    def rail(self,game):
        t = self.t
        keys = ["menu","levels","settings"]
        if game.screen=="menu":
            keys = ["levels","reset","settings"]
        elif game.screen=="game":
            keys = ["levels","undo","reset","settings"]
        h = len(keys)*122+20
        top = (HEIGHT-h)//2
        self.box((146,top,124,h),t.panel,32,t.edge,shadow=True)
        tips = {"menu":"Ana menü","levels":"Seviye seç","settings":"Ayarlar",
                "undo":"Geri al","reset":"Baştan başla  ·  R"}
        for i,key in enumerate(keys):
            y = top+71+122*i
            if i:
                self.line([(171,y-61),(245,y-61)],t.edge,1)
            hover = self.hit(key,(146,y-57,124,114))
            selected = game.screen==key
            if selected or hover:
                self.box((163,y-44,90,88),t.active if selected else t.paper,22)
            if hover:
                self.box((96,y-56,224,36),t.tile,10,t.edge,1)
                self.label(tips[key],208,y-38,18,t.ink)
            self.icon(key,208,y+int(hover and pg.mouse.get_pressed()[0])*3,t.on if selected else t.ink)
        if game.screen=="menu":
            for key,title,x in [("help","Nasıl oynanır?",530),("quit","Çıkış",1050)]:
                hover = self.hit(key,(x-90,812,180,56))
                self.box((x-84,819,168,44),t.panel if hover else t.bg,12)
                self.label(title,x,841,20,t.ink if hover else t.sub)

    def pager(self,game):
        t = self.t
        self.label("SEVİYE",1370,164,18,t.sub,True)
        self.box((1238,190,264,76),t.panel,38,t.edge,shadow=True)
        for key,x,enabled in [("prev",1277,game.index>0),("next",1463,game.index<min(9,game.done))]:
            if enabled and self.hit(key,(x-39,190,78,76)):
                self.dot(x,228,28,t.paper)
            self.icon(key,x,228,t.ink if enabled else t.edge,.8)
        self.label(f"{game.index+1:02}",1370,230,33)
        for i in range(10):
            color = t.cu if i==game.index else t.active if i<game.done else t.edge
            self.dot(1280+20*i,292,5 if i==game.index else 4,color)

    def levels(self,game):
        t = self.t
        self.label("Seviye seç",800,176,42)
        self.label(f"{game.board.size} × {game.board.size}",800,225,19,t.sub,True)
        for i in range(10):
            x = 473+(i%4)*170+(170 if i>=8 else 0)
            y = 267+(i//4)*161
            selected = i==game.index
            locked = i>game.done
            rect = pg.Rect(x,y,145,137)
            hover = not locked and self.hit(i,rect)
            rim = t.active if selected or hover else t.edge
            self.box(rect,t.active if selected else t.paper if hover else t.tile,23,rim,2,True)
            color = t.on if selected else t.sub if locked else t.ink
            self.label(f"{i+1:02}",x+72,y+62,40,color)
            size = 4+i//2
            self.label(f"{size} × {size}",x+72,y+100,16,t.on if selected else t.sub,True)
            if i<game.done:
                self.icon("check",x+117,y+24,t.on if selected else t.active,.6)
            elif locked:
                self.icon("lock",x+117,y+24,t.sub)
            else:
                self.dot(x+117,y+24,5,color)
        self.label(f"{game.done} / 10 TAMAMLANDI",800,784,18,t.sub,True)
        self.action("play","Devam et",657,809,286,"play")

    def settings(self,game):
        t = self.t
        self.box((452,130,696,697),t.tile,34,t.edge,shadow=True)
        self.label("Ayarlar",514,186,41,left=True)
        self.line([(514,229),(1086,229)],t.edge,1)
        self.label("GÖRÜNÜM",514,265,18,t.sub,True,True)
        for key,x,q,title in [("light",514,IVORY,"Aydınlık"),("dark",810,DARK,"Karanlık")]:
            rect = (x,296,276,128)
            hover = self.hit(key,rect)
            self.box(rect,q.bg,19,t.cu if t==q or hover else t.edge,3 if t==q else 2)
            self.icon("sun" if q==IVORY else "moon",x+43,340,q.ink)
            self.label(title,x+25,390,23,q.ink,left=True)
            if t==q:
                self.dot(x+240,329,14,q.active)
                self.icon("check",x+240,329,q.on,.46)
        self.label("Dil / Language",514,485,23,left=True)
        for key,title,x in [("tr","Türkçe",774),("en","English",934)]:
            rect = (x,456,152,58)
            selected = game.language == key
            hover = self.hit(key,rect)
            fill = t.active if selected else t.paper if hover else t.panel
            self.box(rect,fill,14,t.active if selected else t.edge)
            self.label(title,x+76,485,21,t.on if selected else t.ink)
        self.line([(514,539),(1086,539)],t.edge,1)
        if game.sound and game.audio_error:
            self.label("Ses aygıtı açılamadı",800,627,18,t.ink)
        for key,title,y,on in [("sound","Ses efektleri",586,game.sound),
                              ("motion","Geçiş animasyonları",664,game.motion)]:
            self.label(title,514,y,25,left=True)
            hover = self.hit(key,(514,y-30,580,60))
            self.box((1004,y-21,80,42),t.active if on else t.edge,22)
            self.dot(1063 if on else 1025,y,17 if hover else 16,t.on if on else t.tile)
        self.action("back","Tamam",657,733,286,"check")

    def dialog(self,game):
        t = self.t
        self.box((396,235,808,430),t.panel,24,t.edge,shadow=True)
        if game.screen == "confirm":
            self.label("Seviye değiştirilsin mi?",800,325,36)
            self.label(f"SEVİYE {game.pending+1:02}",800,392,24,t.sub,True)
            self.label("Mevcut yol ve sayaçlar sıfırlanacak.",800,464,25)
            self.action("cancel","Vazgeç",505,545,268,"prev")
            self.action("discard","Baştan başlat",827,545,268,"next")
        else:
            current = game.choices[game.choice]
            self.label("Kayıt seç",800,302,36)
            self.label(f"{game.choice+1} / {len(game.choices)}",800,363,25,t.sub,True)
            self.label(f"SEVİYE {current['index']+1:02}   ·   {len(current['path'])} HÜCRE",800,418,28)
            self.label("Yedekler korunacak.",800,476,23,t.sub)
            self.action("newer","Daha yeni",440,545,220,"prev")
            self.action("choose","Seç",690,545,220,"check")
            self.action("older","Daha eski",940,545,220,"next")

    def draw(self,game,mouse,now):
        self.language = game.language
        self.s.blit(self.base,(0,0))
        self.mouse = mouse
        self.buttons.clear()
        t = self.t
        b = game.board
        if game.screen in ("confirm","migrate"):
            self.dialog(game)
            return self.s
        if game.screen!="menu" and not b.solved:
            self.hit("menu",(560,14,480,100))
        if not b.solved:
            self.rail(game)
        if game.screen=="levels":
            self.levels(game)
        elif game.screen=="settings":
            self.settings(game)
        elif game.screen=="help":
            self.box((420,165,760,590),t.tile,34,t.edge,shadow=True)
            self.label("Nasıl oynanır?",800,243,41)
            for i,text in enumerate(["1’den başla. Karelere tıkla veya fareyi sürükle.",
                                     "Yalnızca yatay ve dikey komşulara ilerle.",
                                     "Numaraları sırayla bağla. Her kareyi bir kez kullan.",
                                     "Son numaraya yalnızca tüm kareler dolunca gir.",
                                     "Geri almak için bir önceki kareye dön.",
                                     "R ile yeniden başla. Logoya tıklayarak menüye dön."]):
                self.label(text,800,307+49*i,24,bold=False)
            self.label("F11  ·  Tam ekran",800,602,20,t.sub)
            self.action("menu","Tamam",657,648,286,"check")
        else:
            self.puzzle(game,now)
            total = b.size**2
            if not b.solved:
                self.pager(game)
            if game.screen=="menu":
                self.action("play","Devam et" if game.done or b.path else "Başla",635,809,330,"play")
            elif b.solved:
                self.buttons.clear()
                self.report(game)
                self.action("advance","Sonraki seviye" if game.index<9 else "Seviye seç",620,809,360,"next")
            else:
                self.label(f"{len(b.path)} / {total} HÜCRE",800,828,20,t.sub,True)
                self.box((640,851,320,5),t.edge,3)
                if b.path:
                    self.box((640,851,320*len(b.path)//total,5),t.active,3)
        if game.screen=="menu" and game.save_warning:
            self.box((406,102,788,42),t.panel,12)
            self.label(game.save_warning,800,123,19,t.ink)
        if game.motion and 0<=now-game.transition<160:
            veil = pg.Surface(self.s.get_size())
            veil.fill(t.bg)
            veil.set_alpha(round(55*(1-(now-game.transition)/160)))
            self.s.blit(veil,(0,0))
        return self.s
