import sys
import random
from math import sqrt, sin, cos, atan2, pi, floor

try:
    IS_COLOR = "TinyCircuits Thumby Color" in sys.implementation._machine
except Exception:
    IS_COLOR = False

# RGB565 colours for Thumby Color
BLACK = 0x0000
WHITE = 0xFFFF
GREY = 0x8410        # planets, rgb(128, 128, 128)
DIM = 0x4208         # highlighted menu button, rgb(66, 66, 66)

# ---- Thumby Color tuning knobs ----------------------------------------------
# How far (in pixels) the character's feet sink into the planet.  Planet and
# character are both white, so the overlap is invisible - it just guarantees
# the character always looks like it is touching the planet.
STAND_SINK = 1.0


# =============================================================================
#  Graphics / input back-ends.
#  Shared by both:  W, H, cw, row, margin, max_planets, is_color
#                   read() -> L, R (held)   pL pR pU pD pA pB (just pressed)
#                   begin(), text(), tw(), end(), load_best(), save_best()
# =============================================================================
class LegacyGfx:
    """Original Thumby: 72x40, 1-bit."""
    is_color = False

    def __init__(self):
        import thumby
        self.t = thumby
        thumby.display.setFPS(30)
        self.W = 72
        self.H = 40
        self.cw = 6        # character width
        self.row = 8       # text row height
        self.margin = 0
        self.max_planets = 6
        self.prev = [False] * 6
        self.L = self.R = False
        self.pL = self.pR = self.pU = self.pD = self.pA = self.pB = False

    def read(self):
        t = self.t
        cur = [t.buttonL.pressed(), t.buttonR.pressed(), t.buttonU.pressed(),
               t.buttonD.pressed(), t.buttonA.pressed(), t.buttonB.pressed()]
        p = self.prev
        self.L = cur[0]
        self.R = cur[1]
        self.pL = cur[0] and not p[0]
        self.pR = cur[1] and not p[1]
        self.pU = cur[2] and not p[2]
        self.pD = cur[3] and not p[3]
        self.pA = cur[4] and not p[4]
        self.pB = cur[5] and not p[5]
        self.prev = cur

    def begin(self):
        self.t.display.fill(0)

    def _put(self, x, y):
        x = int(floor(x + 0.5))
        y = int(floor(y + 0.5))
        if 0 <= x < 72 and 0 <= y < 40:
            self.t.display.setPixel(x, y, 1)

    def circle(self, cx, cy, r):
        r = int(floor(r + 0.5))
        cx = int(floor(cx + 0.5))
        cy = int(floor(cy + 0.5))
        d = self.t.display
        for dy in range(-r, r + 1):
            y = cy + dy
            if y < 0 or y >= 40:
                continue
            dx = int(floor(sqrt(r * r - dy * dy) + 0.5))
            x0 = cx - dx
            x1 = cx + dx
            if x0 < 0:
                x0 = 0
            if x1 > 71:
                x1 = 71
            if x0 <= x1:
                d.drawLine(x0, y, x1, y, 1)

    def line(self, x0, y0, x1, y1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) + 1)
        for i in range(n + 1):
            f = i / n
            self._put(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)

    def head(self, x, y):
        self._put(x, y)

    def tw(self, s):
        return len(s) * 6

    def text(self, s, x, y, bg=False):
        d = self.t.display
        if bg:
            d.drawFilledRectangle(x, y, len(s) * 6 + 1, 8, 0)
        d.drawText(s, int(x), int(y), 1)

    def end(self):
        self.t.display.update()

    def load_best(self):
        try:
            self.t.saveData.setName("Planetoid")
            if self.t.saveData.hasItem("best"):
                return int(self.t.saveData.getItem("best"))
        except Exception:
            pass
        return 0

    def save_best(self, v):
        try:
            self.t.saveData.setItem("best", v)
            self.t.saveData.save()
        except Exception:
            pass


class Pool:
    """A fixed set of engine nodes that are re-used every frame.
    Nodes that are not used in a frame are hidden with opacity 0."""

    def __init__(self, nodes):
        self.nodes = nodes
        self.n = 0
        self.prev = 0

    def take(self):
        i = self.n
        if i >= len(self.nodes):
            return None
        self.n = i + 1
        nd = self.nodes[i]
        if i >= self.prev:
            nd.opacity = 1.0
        return nd

    def finish(self):
        for i in range(self.n, self.prev):
            self.nodes[i].opacity = 0.0
        self.prev = self.n
        self.n = 0


class ColorGfx:
    """Thumby Color: full 128x128 screen through the Color game engine.

    The engine draws a scene of nodes, so we keep pools of Circle2DNode /
    Line2DNode / Text2DNode and re-use them every frame.  The camera sits at the
    origin, so world (0, 0) is the screen centre and game coordinates
    (0..128, top-left origin) become  world = game - 64.

    Layers (low = behind): 0 black background, 1 planets, 2 character and menu
    button outlines, 3 menu button fill, 4 text.  Black background, grey planets,
    white character and text.
    """
    is_color = True
    # If text shows up shifted, flip this (are Text2DNodes centred on position?)
    TEXT_CENTERED = True

    def __init__(self):
        import engine_main
        import engine
        import engine_io
        from engine_nodes import CameraNode, Circle2DNode, Line2DNode, Text2DNode
        from engine_math import Vector2

        self.engine = engine
        self.io = engine_io
        self.V = Vector2
        engine.fps_limit(30)

        self.W = 128
        self.H = 128
        self.hw = 64
        self.hh = 64
        self.margin = 4
        self.max_planets = 12

        V = Vector2
        self.cam = CameraNode()

        # solid black background: one big filled circle that covers the whole
        # square (the corners are 90.5 px from the centre)
        self.bg = Circle2DNode(position=V(0, 0), radius=100, color=BLACK,
                               opacity=1.0, outline=False, layer=0)

        def circles(n, layer, color=WHITE):
            return Pool([Circle2DNode(position=V(0, 0), radius=1, color=color,
                                      opacity=0.0, outline=False, layer=layer)
                         for _ in range(n)])

        def lines(n, layer, color=WHITE):
            return Pool([Line2DNode(start=V(0, 0), end=V(1, 1), thickness=1.5,
                                    color=color, opacity=0.0, outline=False,
                                    layer=layer)
                         for _ in range(n)])

        def texts(n, layer):
            return Pool([Text2DNode(text=" ", position=V(0, 0), color=WHITE,
                                    opacity=0.0, layer=layer)
                         for _ in range(n)])

        self.p_pl = circles(14, 1, GREY)   # planets
        self.c_ch = circles(24, 2)         # character: head + rounded limb ends
        self.l_ch = lines(12, 2)           # character: limbs
        self.bo_c = circles(8, 2)          # menu buttons: outline ends
        self.bo_l = lines(4, 2)            # menu buttons: outline body
        self.bf_c = circles(8, 3)          # menu buttons: fill ends
        self.bf_l = lines(4, 3)            # menu buttons: fill body
        self.t_tx = texts(8, 4)            # text
        self.pools = [self.p_pl, self.c_ch, self.l_ch, self.bo_c, self.bo_l,
                      self.bf_c, self.bf_l, self.t_tx]

        # measure the default font so menus can be laid out
        self.cw = 6
        self.row = 14
        try:
            probe = self.t_tx.nodes[0]
            probe.text = "0000000000"
            w = probe.width
            h = probe.height
            if w and w > 0:
                self.cw = w / 10
            if h and h > 0:
                self.row = int(h) + 6
            probe.text = " "
        except Exception:
            pass

        self.L = self.R = False
        self.pL = self.pR = self.pU = self.pD = self.pA = self.pB = False

        try:
            import engine_save
            self.save = engine_save
            engine_save.set_location("/Saves/Planetoid.data")
        except Exception:
            self.save = None

    def read(self):
        io = self.io
        self.L = io.LEFT.is_pressed
        self.R = io.RIGHT.is_pressed
        self.pL = io.LEFT.is_just_pressed
        self.pR = io.RIGHT.is_just_pressed
        self.pU = io.UP.is_just_pressed
        self.pD = io.DOWN.is_just_pressed
        self.pA = io.A.is_just_pressed
        self.pB = io.B.is_just_pressed

    def begin(self):
        pass

    # -- shapes ---------------------------------------------------------------
    def planet(self, cx, cy, r):
        """A white planet.  cx, cy and r are whole pixels so the circle is
        drawn the same, perfectly round, every frame."""
        n = self.p_pl.take()
        if n is not None:
            n.position = self.V(cx - self.hw, cy - self.hh)
            n.radius = r

    def blob(self, x, y, r):
        """A round dot (head, joints, rounded line ends)."""
        n = self.c_ch.take()
        if n is not None:
            n.position = self.V(x - self.hw, y - self.hh)
            n.radius = r

    def _pill(self, cpool, lpool, cx, cy, w, h, col):
        """A smooth rounded bar: a thick line with a circle on each end."""
        V = self.V
        r = h / 2
        x0 = cx - w / 2 + r
        x1 = cx + w / 2 - r
        n = lpool.take()
        if n is not None:
            n.start = V(x0 - self.hw, cy - self.hh)
            n.end = V(x1 - self.hw, cy - self.hh)
            n.thickness = h
            n.color = col
        for x in (x0, x1):
            c = cpool.take()
            if c is not None:
                c.position = V(x - self.hw, cy - self.hh)
                c.radius = r
                c.color = col

    def button(self, cx, cy, w, h, label, selected):
        """A smooth rounded menu button (white outline) with centred text.
        Use even numbers for cx, cy, w and h so the edges land on whole pixels."""
        self._pill(self.bo_c, self.bo_l, cx, cy, w, h, WHITE)
        self._pill(self.bf_c, self.bf_l, cx, cy, w - 2, h - 2,
                   DIM if selected else BLACK)
        self.text(label, int(cx - self.tw(label) / 2),
                  int(cy - (self.row - 6) / 2))

    def limb(self, pts, thick):
        """A smooth thick polyline with rounded ends and joints."""
        V = self.V
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            n = self.l_ch.take()
            if n is not None:
                n.start = V(x0 - self.hw, y0 - self.hh)
                n.end = V(x1 - self.hw, y1 - self.hh)
                n.thickness = thick
        for p in pts:
            self.blob(p[0], p[1], thick / 2)

    # -- text -----------------------------------------------------------------
    def tw(self, s):
        return len(s) * self.cw

    def text(self, s, x, y, bg=False):
        n = self.t_tx.take()
        if n is None:
            return
        w = len(s) * self.cw
        h = self.row - 6
        n.text = s
        if self.TEXT_CENTERED:
            n.position = self.V(x + w / 2 - self.hw, y + h / 2 - self.hh)
        else:
            n.position = self.V(x - self.hw, y - self.hh)

    def end(self):
        for p in self.pools:
            p.finish()
        # draw the scene and read buttons; returns False until the next frame is due
        while not self.engine.tick():
            pass

    def load_best(self):
        try:
            if self.save is not None:
                return int(self.save.load("best", 0))
        except Exception:
            pass
        return 0

    def save_best(self, v):
        try:
            if self.save is not None:
                self.save.save("best", v)
        except Exception:
            pass


# ---- pick the back-end ------------------------------------------------------
g = None
if IS_COLOR:
    try:
        g = ColorGfx()
    except Exception as e:
        print("Thumby Color mode failed, using 72x40 mode:", e)
        g = None
if g is None:
    g = LegacyGfx()

W = g.W
H = g.H

# ---- everything below scales with the screen --------------------------------
# (all tuned for 72 px wide, then scaled by W/72 so 128x128 plays the same)
K = W / 72
if g.is_color:
    PLAYER_H = W * 0.08          # a little bigger so the character reads well
    START_R = W * 0.125
else:
    PLAYER_H = W / 18
    START_R = W * 0.11
RUN_SPEED = 2.5 * W / 400        # px per frame along a planet surface
LAUNCH_SPEED = 3 * W / 400       # jump speed
SOFT_LAUNCH = 1 * W / 400        # launch when your planet crumbles away
PLANET_G = (W / 400) ** 2 / 4    # planet <-> planet gravity
PLAYER_G = 1.0 / 1000.0          # planet -> player gravity (scale independent)
SUPER_R = min(W, H) * 0.375
DECAY_STEP = 0.2 * W / 400
DECAY_MIN = W / 100
OFF_MARGIN = 25 * W / 400
MAX_PLANETS = g.max_planets

# How a planet is drawn.  On Thumby Color the centre and radius are rounded to
# whole pixels (so every planet is a clean, round circle) and the character
# stands on THAT drawn circle, sunk in by STAND_SINK so it never floats.
# On the original Thumby nothing is rounded here: behaviour is unchanged.
if g.is_color:
    def cx_of(p):
        return floor(p.x + 0.5)

    def cy_of(p):
        return floor(p.y + 0.5)

    def rad_of(p):
        r = floor(p.r + 0.5)
        return r if r > 1 else 1

    SINK = STAND_SINK
    STAND_MIN = 1.0
else:
    def cx_of(p):
        return p.x

    def cy_of(p):
        return p.y

    def rad_of(p):
        return p.r

    SINK = 0
    STAND_MIN = 0.0

# options (menu toggles)
gravity = True
deterioration = False
super_planet = False

best = g.load_best()


def rnd(a, b):
    return a + (b - a) * random.random()


# ------------------------------------------------------------------ planets
class Planet:
    def __init__(self, x, y, vx, vy, r):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.r = r
        self.m = pi * r * r


def overlaps(planets, x, y, r):
    for p in planets:
        dx = p.x - x
        dy = p.y - y
        if sqrt(dx * dx + dy * dy) <= p.r + r:
            return True
    return False


def spawn(planets):
    r = rnd(W / 20, W / 10)
    for _ in range(20):
        vx = rnd(-1, 1)
        vy = rnd(-1, 1)
        mag = sqrt(vx * vx + vy * vy)
        if mag < 0.01:
            vx, vy, mag = 1.0, 0.0, 1.0
        speed = rnd(0.05, 0.2) * K
        vx = vx / mag * speed
        vy = vy / mag * speed
        if vy > abs(vx):
            x, y = rnd(-r, W + r), -r
        elif vx <= -abs(vy):
            x, y = W + r, rnd(-r, H + r)
        elif vy < -abs(vx):
            x, y = rnd(-r, W + r), H + r
        else:
            x, y = -r, rnd(-r, H + r)
        if not overlaps(planets, x, y, r):
            planets.append(Planet(x, y, vx, vy, r))
            return


def update_planets(planets, frame):
    if len(planets) <= 1:
        spawn(planets)
    chance = frame / 100000
    if chance < 0.01:
        chance = 0.01
    if len(planets) < MAX_PLANETS and random.random() < chance:
        spawn(planets)

    for p in planets:
        p.m = pi * p.r * p.r

    # gravity between planets
    if gravity:
        for a in planets:
            for b in planets:
                if a is b:
                    continue
                dx = b.x - a.x
                dy = b.y - a.y
                d = sqrt(dx * dx + dy * dy)
                if d < K:
                    d = K
                acc = PLANET_G * b.m / (d * a.m)
                a.vx += dx / d * acc
                a.vy += dy / d * acc

    # collisions (elastic, with push-apart so they never stick)
    n = len(planets)
    for i in range(n):
        a = planets[i]
        for j in range(i + 1, n):
            b = planets[j]
            dx = b.x - a.x
            dy = b.y - a.y
            d = sqrt(dx * dx + dy * dy)
            rs = a.r + b.r
            if d >= rs:
                continue
            if d < 0.001:
                dx, dy, d = 1.0, 0.0, 1.0
            nx = dx / d
            ny = dy / d
            over = rs - d
            tm = a.m + b.m
            a.x -= nx * over * b.m / tm
            a.y -= ny * over * b.m / tm
            b.x += nx * over * a.m / tm
            b.y += ny * over * a.m / tm
            rel = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny
            if rel > 0:
                imp = 2 * rel / (1 / a.m + 1 / b.m)
                a.vx -= imp / a.m * nx
                a.vy -= imp / a.m * ny
                b.vx += imp / b.m * nx
                b.vy += imp / b.m * ny

    # move + remove planets that left the screen
    i = 0
    while i < len(planets):
        p = planets[i]
        p.x += p.vx
        p.y += p.vy
        m = p.r + PLAYER_H
        if p.x < -m or p.y < -m or p.x > W + m or p.y > H + m:
            planets.pop(i)
        else:
            i += 1


# ------------------------------------------------------------------ player
class Player:
    def __init__(self, planet):
        self.planet = planet
        self.ang = -pi / 2
        stand = rad_of(planet) - SINK
        if stand < STAND_MIN:
            stand = STAND_MIN
        self.x = cx_of(planet)
        self.y = cy_of(planet) - stand
        self.vx = 0.0
        self.vy = 0.0
        self.run = 0
        self.anim = 0          # run-cycle counter (Thumby Color character)
        self.mirror = False    # facing right (Thumby Color character)
        self.moving = False
        self.flying = False
        self.launch = False
        self.dead = False
        self.score = 0


def inside(x, y, p):
    dx = x - p.x
    dy = y - p.y
    return dx * dx + dy * dy <= p.r * p.r


def attach(pl, planet, ang):
    pl.planet = planet
    pl.ang = ang
    pl.flying = False


def update_player(pl, planets, left, right, jump):
    if pl.dead:
        return

    pl.mirror = right and not left

    ux = cos(pl.ang)
    uy = sin(pl.ang)
    hx = pl.x + ux * PLAYER_H
    hy = pl.y + uy * PLAYER_H

    # landing / being crushed
    if pl.planet is not None:
        if pl.planet not in planets:
            pl.dead = True
            return
        for o in planets:
            if o is pl.planet:
                continue
            if inside(pl.x, pl.y, o) or inside(hx, hy, o):
                pl.dead = True
                return
    else:
        for o in planets:
            if inside(pl.x, pl.y, o):
                attach(pl, o, atan2(pl.y - o.y, pl.x - o.x))
                break
            if inside(hx, hy, o):
                attach(pl, o, atan2(hy - o.y, hx - o.x))
                break

    p = pl.planet
    if p is not None:
        if deterioration:
            if p.r > DECAY_MIN:
                p.r -= DECAY_STEP
            else:
                planets.remove(p)
                pl.launch = True

        # distance from the planet's centre to the character's feet
        stand = rad_of(p) - SINK
        if stand < STAND_MIN:
            stand = STAND_MIN

        pl.moving = False
        if left and not right:
            pl.ang -= RUN_SPEED / stand
            pl.moving = True
        elif right and not left:
            pl.ang += RUN_SPEED / stand
            pl.moving = True
        if pl.moving:
            pl.run = (pl.run + 1) % 12
            pl.anim = (pl.anim + 1) % 18
        else:
            pl.run = 0
            pl.anim = 0

        pl.x = cx_of(p) + stand * cos(pl.ang)
        pl.y = cy_of(p) + stand * sin(pl.ang)

        if jump or pl.launch:
            if g.is_color:
                # step back out to the real surface so the jump clears the planet
                rr = rad_of(p)
                if p.r > rr:
                    rr = p.r
                pl.x = cx_of(p) + rr * cos(pl.ang)
                pl.y = cy_of(p) + rr * sin(pl.ang)
            sp = SOFT_LAUNCH if pl.launch else LAUNCH_SPEED
            pl.vx = cos(pl.ang) * sp + p.vx
            pl.vy = sin(pl.ang) * sp + p.vy
            pl.x += pl.vx
            pl.y += pl.vy
            pl.planet = None
            pl.flying = True
            pl.launch = False
    else:
        if gravity:
            mx = pl.x + cos(pl.ang) * PLAYER_H / 2
            my = pl.y + sin(pl.ang) * PLAYER_H / 2
            for o in planets:
                dx = o.x - mx
                dy = o.y - my
                d = sqrt(dx * dx + dy * dy)
                if d < K:
                    d = K
                acc = o.m * PLAYER_G / d
                pl.vx += dx / d * acc
                pl.vy += dy / d * acc
        pl.x += pl.vx
        pl.y += pl.vy
        pl.score += 2
        if left and not right:
            pl.ang -= 0.07
        if right and not left:
            pl.ang += 0.07

    if pl.x < -OFF_MARGIN or pl.y < -OFF_MARGIN or pl.x > W + OFF_MARGIN or pl.y > H + OFF_MARGIN:
        pl.dead = True

    pl.score += 1


# ---- original Thumby character (1-bit, unchanged) ---------------------------
def draw_player_mono(pl):
    h = PLAYER_H
    ux = cos(pl.ang)
    uy = sin(pl.ang)
    tx = -uy
    ty = ux
    x = pl.x
    y = pl.y
    hipx = x + ux * h * 0.375
    hipy = y + uy * h * 0.375
    shx = x + ux * h * 0.75
    shy = y + uy * h * 0.75
    leg = h * 0.25
    arm = h * 0.375

    g.line(hipx, hipy, shx, shy)                         # body
    g.head(x + ux * h * 1.05, y + uy * h * 1.05)         # head

    if pl.flying:
        # arms up, legs out
        g.line(shx, shy, shx + tx * arm + ux * leg, shy + ty * arm + uy * leg)
        g.line(shx, shy, shx - tx * arm + ux * leg, shy - ty * arm + uy * leg)
        g.line(hipx, hipy, x + tx * leg, y + ty * leg)
        g.line(hipx, hipy, x - tx * leg, y - ty * leg)
    elif pl.moving:
        sw = arm if pl.run < 6 else -arm
        g.line(hipx, hipy, x + tx * sw, y + ty * sw)
        g.line(hipx, hipy, x - tx * sw, y - ty * sw)
        g.line(shx, shy, shx - tx * sw * 0.7, shy - ty * sw * 0.7)
    else:
        g.line(hipx, hipy, x + tx * leg, y + ty * leg)
        g.line(hipx, hipy, x - tx * leg, y - ty * leg)


# ---- Thumby Color character: the original stick figure, drawn smooth --------
# Poses are in the original game's 100-unit-tall space: x sideways, y negative
# going up from the feet.  Each limb is a list of points.
_BODY = ((0, -60), (0, -30))
POSE_STAND = (
    _BODY,
    ((0, -60), (-10, -25)), ((0, -60), (10, -25)),
    ((0, -30), (-10, 0)), ((0, -30), (10, 0)),
)
POSE_FLY = (
    _BODY,
    ((0, -60), (-30, -100)), ((0, -60), (30, -100)),
    ((0, -30), (-10, 0)), ((0, -30), (10, 0)),
)
_RUN_A = (
    _BODY,
    ((0, -60), (15, -45), (0, -30)),
    ((0, -60), (-10, -30), (-20, -35)),
    ((0, -30), (6, 0)), ((0, -30), (-6, 0)),
)
_RUN_B = (
    _BODY,
    ((0, -60), (20, -50), (10, -30)),
    ((0, -60), (-15, -35), (-25, -40)),
    ((0, -30), (15, 0)), ((0, -30), (-15, 0)),
)
POSES_RUN = (_RUN_A, _RUN_B, _RUN_A, _RUN_A, _RUN_B, _RUN_A)

LIMB_SPREAD = 1.4   # spread arms/legs sideways a bit so the tiny figure stays readable


def draw_player_color(pl):
    s = PLAYER_H / 100.0
    thick = max(1.2, PLAYER_H * 0.115)
    ux = cos(pl.ang)
    uy = sin(pl.ang)
    tx = -uy
    ty = ux
    m = -1.0 if pl.mirror else 1.0

    def P(pt):
        lx = pt[0] * m * s * LIMB_SPREAD
        up = -pt[1] * s
        return (pl.x + tx * lx + ux * up, pl.y + ty * lx + uy * up)

    if pl.flying:
        pose = POSE_FLY
    elif pl.moving:
        pose = POSES_RUN[pl.anim // 3]
    else:
        pose = POSE_STAND

    for pts in pose:
        g.limb([P(p) for p in pts], thick)

    # smooth round head
    hx, hy = P((0, -80))
    g.blob(hx, hy, 20 * s)


# ------------------------------------------------------------------ screens
def new_game():
    r = SUPER_R if super_planet else START_R
    start = Planet(W / 2, H / 2, 0.0, 0.0, r)
    return [start], Player(start)


def draw_game(planets, pl):
    g.begin()
    if g.is_color:
        for p in planets:
            g.planet(cx_of(p), cy_of(p), rad_of(p))
        if not pl.dead:
            draw_player_color(pl)
        g.text("Score: " + str(pl.score // 30), g.margin, g.margin)
    else:
        for p in planets:
            g.circle(p.x, p.y, p.r)
        if not pl.dead:
            draw_player_mono(pl)
        g.text(str(pl.score // 30), g.margin, g.margin, True)
    g.end()


def center_text(s, y):
    g.text(s, int((W - g.tw(s)) // 2), y)


def draw_dead(score):
    g.begin()
    if g.is_color:
        lines = ["You are dead.", "Score: " + str(score), "Best: " + str(best),
                 "A:Retry B:Menu"]
    else:
        lines = ["YOU DIED", "Score " + str(score), "Best " + str(best),
                 "A:Go B:Menu"]
    step = g.row + 1
    top = (H - 4 * step) // 2
    for i in range(4):
        center_text(lines[i], top + i * step)
    g.end()


def onoff(v):
    return "ON" if v else "OFF"


def draw_menu_color(sel):
    """Thumby Color menu: smooth rounded buttons over a planet."""
    g.begin()
    bh = int(g.row + 2)
    if bh % 2:
        bh += 1
    bw = 104
    gap = 4
    n = 4
    stack = n * bh + (n - 1) * gap
    title_y = 6
    title_bottom = title_y + g.row
    top = title_bottom + ((H - 6) - title_bottom - stack) // 2
    top = int(top)
    if top % 2:
        top += 1
    center_text("PLANETOID", title_y)

    # the planet sits behind the buttons and peeks out between them
    g.planet(W // 2, top + stack // 2, stack // 2)

    items = [
        "Play",
        "Gravity: " + onoff(gravity),
        "Decay: " + onoff(deterioration),
        "Super: " + onoff(super_planet),
    ]
    for i in range(n):
        cy = top + i * (bh + gap) + bh // 2
        g.button(W // 2, cy, bw, bh, items[i], i == sel)
    g.end()


def draw_menu(sel):
    if g.is_color:
        draw_menu_color(sel)
        return
    g.begin()
    row = g.row
    top = (H - (5 * row + 1)) // 2
    if top < 0:
        top = 0
    center_text("PLANETOID", top)
    items = [
        "Play",
        "Grav:" + onoff(gravity),
        "Decay:" + onoff(deterioration),
        "Super:" + onoff(super_planet),
    ]
    x = int((W - g.tw(">Decay:OFF")) // 2)
    for i in range(4):
        pre = ">" if i == sel else " "
        g.text(pre + items[i], x, top + row * (i + 1) + 1)
    g.end()


# ------------------------------------------------------------------ main loop
state = 0  # 0 = menu, 1 = playing, 2 = dead
sel = 0
planets, player = new_game()
frame = 0

while True:
    g.read()

    if state == 0:
        if g.pU:
            sel = (sel - 1) % 4
        if g.pD:
            sel = (sel + 1) % 4
        if g.pA or g.pL or g.pR:
            if sel == 0:
                if g.pA:
                    planets, player = new_game()
                    frame = 0
                    state = 1
            elif sel == 1:
                gravity = not gravity
            elif sel == 2:
                deterioration = not deterioration
            elif sel == 3:
                super_planet = not super_planet
        draw_menu(sel)

    elif state == 1:
        frame += 1
        update_planets(planets, frame)
        update_player(player, planets, g.L, g.R, g.pU or g.pA or g.pB)
        draw_game(planets, player)
        if player.dead:
            final = player.score // 30
            # only default modifiers (gravity only) count for the high score
            if gravity and not deterioration and not super_planet and final > best:
                best = final
                g.save_best(best)
            state = 2

    else:
        draw_dead(player.score // 30)
        if g.pA:
            planets, player = new_game()
            frame = 0
            state = 1
        elif g.pB:
            state = 0
