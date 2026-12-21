# ThimZardly - a tiny first-person dungeon RPG for Thumby (72x40, 1bit)
import thumby
import random
from time import ticks_ms, ticks_us, ticks_diff

D = thumby.display
line = D.drawLine
rect = D.drawFilledRectangle
SAVE = thumby.saveData
SAVE.setName("ThimZardly")
D.setFPS(30)

# ---- tuning ----------------------------------------------------------
MW, MH = 7, 5        # maze size in cells (fits the map screen)
FLOORS = 4           # the dragon waits on the last floor
ENC = (11, 18)       # steps between encounters (min, max)
BAG = 6              # spare equipment slots
MAXLV = 99

DX = (0, 1, 0, -1)   # 0:N 1:E 2:S 3:W
DY = (-1, 0, 1, 0)
ELEM = "NFITPHA"     # none fire ice thunder poison heal all
SPELL = ("FIRE", "ICE", "THUNDER", "POISON", "HEAL")

# maze cell byte: bit0-3 open N/E/S/W, bit4 visited, bit5-7 object
O_WEAPON, O_ARMOR, O_BOOK, O_POTION, O_RANDOM, O_STAIRS, O_BOSS = 1, 2, 3, 4, 5, 6, 7

# SPRITES BEGIN (tools/build_sprites.mjs)
S_SLIME = b"\x00\x00\x00\x00\x00\x00\x00\x80\xc0\xc0\xe0\xe0\xe0\xe0\xc0\xc0\x80\x00\x00\x00\x00\x00\x00\x00\x00\xe0\xf8\x8c\x06\x67\x67\x0f\x9f\xff\xff\xff\xff\xff\xff\x9f\x0f\x67\x67\x06\x8c\xf8\xe0\x00\x3f\x7f\x7f\xff\xfb\xf6\xf6\xf7\xf7\xf7\xf7\xf7\xf7\xf7\xf7\xf7\xf7\xf6\xf6\xfb\xff\x7f\x7f\x3f"
S_SKELETON = b"\x00\x00\x7c\xce\x87\x87\x87\xcf\xff\xff\x3f\x1f\x1f\x3f\xff\xff\xcf\x87\x87\x87\xce\x7c\x00\x00\x00\x00\xc0\x20\x21\xa7\xa5\xaf\xad\xaf\xfd\xf7\xf7\xfd\xaf\xad\xaf\xa5\xa7\x21\x20\xc0\x00\x00\x00\x00\x07\x00\x00\x80\xf2\x1a\x0a\x0a\x0f\x0f\x0f\x0f\x0a\x0a\x1a\xf2\x80\x00\x00\x07\x00\x00"
S_GOBLIN = b"\x0c\x38\x70\xf0\xf8\x8c\x8e\x9f\xbf\xff\xff\xff\xff\xff\xff\xbf\x9f\x8e\x8c\xf8\xf0\x70\x38\x0c\x00\x00\x80\xc1\x87\x9f\x33\xbb\xb2\xbb\xb3\xbb\xbb\xb3\xbb\xb2\xbb\x33\x9f\x87\xc1\x80\x00\x00\x00\x07\x07\x80\xf1\xff\xf7\x17\x37\x37\x37\x07\x07\x37\x37\x37\x17\xf7\xff\xf1\x80\x07\x07\x00"
S_BIRD = b"\xe0\xe0\xc0\x80\x00\x00\x00\x00\x00\x80\xc0\xc0\xc0\xc0\x80\x00\x00\x00\x00\x00\x80\xc0\xe0\xe0\x0f\x1f\x3f\x7f\xdf\xae\xdc\xf8\xff\xfd\xff\xe7\xe7\xff\xfd\xff\xf8\xdc\xae\xdf\x7f\x3f\x1f\x0f\x00\x00\x00\x00\x00\x01\x03\x87\xef\x3f\x9f\xff\xff\x9f\x3f\xef\x87\x03\x01\x00\x00\x00\x00\x00"
S_SNAKE = b"\x00\x00\x80\xc0\xe0\xf0\xfc\xfe\x13\xdf\x1f\xdf\xdf\x1f\xdf\x13\xfe\xfc\xf0\xe0\xc0\x80\x00\x00\x00\x00\x03\x07\x0f\x1f\xbf\xff\x00\xff\x55\x55\x55\x55\xff\x00\xff\xbf\x1f\x0f\x07\x03\x00\x00\x3c\x7e\x6e\xd7\xd3\xdb\xdb\xdf\xd0\xd7\xd5\xd5\xd5\xd5\xd7\xd0\xdf\xdb\xdb\xd3\xd7\x6e\x7e\x3c"
S_DEVIL = b"\xe0\xc0\x87\x0e\xfc\xb8\x18\x1c\xbc\xfc\xfc\xfc\xfc\xfc\xfc\xbc\x1c\x18\xb8\xfc\x0e\x87\xc0\xe0\xff\xff\x7f\x3f\x1e\xfd\xf3\xef\xfb\xfd\xf9\xfd\xfd\xf9\xfd\xfb\xef\xf3\xfd\x1e\x3f\x7f\xff\xff\x01\x00\x00\x80\xc3\xff\xff\xfd\x1c\x0f\x1f\x3f\x3f\x1f\x0f\x1c\xfd\xff\xff\xc3\x80\x00\x00\x01"
S_DRAGON = b"\xf0\xf3\xe6\xcc\x80\x00\x00\xe0\x3e\x3c\x78\xf8\xf8\x78\x3c\x3e\xe0\x00\x00\x80\xcc\xe6\xf3\xf0\x7f\x3f\x1f\x8f\xff\xff\xfc\xe3\x9f\x56\x1f\x5f\x5f\x1f\x56\x9f\xe3\xfc\xff\xff\x8f\x1f\x3f\x7f\x00\xc0\x7e\xff\x3f\xff\x7f\x63\xd5\xd5\xd5\xd5\xd5\xd5\xd5\xd5\x63\x7f\xff\x3f\xff\x7e\xc0\x00"
S_CHEST = b"\xee\xef\xef\xef\xef\x8f\x8f\xef\xef\xef\xef\xee\x03\x03\x03\x03\x03\x03\x03\x03\x03\x03\x03\x03"
S_STAIRS = b"\xff\x01\xfd\xfd\xf1\xf1\xf1\xc1\xc1\xc1\x01\xff\x0f\x08\x0b\x0b\x0b\x0b\x0b\x0b\x0b\x0b\x08\x0f"
# SPRITES END

# name, sprite, HP%, AK%, DF%, MD%, weak, resist, attack element, magic%
KIND = (
    ("SLIME", S_SLIME, 90, 85, 80, 80, 1, 4, 0, 0),
    ("BIRD", S_BIRD, 70, 100, 70, 90, 3, 0, 0, 0),
    ("GOBLIN", S_GOBLIN, 100, 105, 100, 80, 4, 0, 0, 0),
    ("SNAKE", S_SNAKE, 85, 110, 90, 90, 2, 4, 4, 0),
    ("SKELETON", S_SKELETON, 110, 110, 115, 70, 1, 4, 0, 0),
    ("DEVIL", S_DEVIL, 110, 110, 100, 130, 2, 1, 3, 45),
    ("DRAGON", S_DRAGON, 380, 130, 115, 110, 3, 1, 1, 35),
)

# 7x7 icons, used inside text as "\x01 " (sword) and "\x02 " (shield)
ICON = (b"\x44\x28\x18\x3c\x26\x03\x01", b"\x1f\x29\x49\x7f\x49\x29\x1f")
SMALL_N = b"\x1f\x01\x1e"   # a 3x5 "N" that does not look like "M"
ICON_H = b"\x7f\x08\x08\x08\x7f"
ICON_M = b"\x7f\x02\x04\x02\x7f"
TRI = (b"\x10\x1c\x1f\x1c\x10", b"\x1f\x0e\x0e\x04\x04",
       b"\x01\x07\x1f\x07\x01", b"\x04\x04\x0e\x0e\x1f")
FLOOR = bytes([(0x11, 0x00, 0x44, 0x00)[i & 3] for i in range(144)])

st = None            # the whole game state (a dict, saved as JSON)
mark = 0


def font(small=False):
    # 3x5 is only used on the map screen
    if small:
        D.setFont("/lib/font3x5.bin", 3, 5, 1)
    else:
        D.setFont("/lib/font5x7.bin", 5, 7, 1)


font()


# ---- input / sound / text --------------------------------------------
KEYS = ((thumby.buttonA, 'A'), (thumby.buttonB, 'B'), (thumby.buttonU, 'U'),
        (thumby.buttonD, 'D'), (thumby.buttonL, 'L'), (thumby.buttonR, 'R'))


def key():
    r = ''
    for b, k in KEYS:
        if b.justPressed() and not r:
            r = k
    return r


def ask(ks='AB'):
    key()
    while True:
        D.update()
        k = key()
        if k and k in ks:
            return k


def pause(n):
    for _ in range(n):
        D.update()
        if key() == 'A':
            break


def snd(f, ms=60):
    thumby.audio.play(f, ms)


def tune(*notes):
    for f in notes:
        thumby.audio.playBlocking(f, 90)


def txt(s, x, y, c=1):
    D.drawText(s, x, y, c)
    for i in range(len(s)):
        n = ord(s[i])
        if n < 3:
            b = ICON[n - 1]
            if c:
                D.blit(b, x + i * 6, y, 7, 7, 0, 0, 0)
            else:
                D.blit(bytes([v ^ 127 for v in b]), x + i * 6, y, 7, 7, 1, 0, 0)


def small(s, x, y):
    D.drawText(s.replace('N', ' '), x, y, 1)
    for i in range(len(s)):
        if s[i] == 'N':
            D.blit(SMALL_N, x + i * 4, y, 3, 5, 0, 0, 0)


def mid(s, y):
    txt(s, 36 - len(s) * 3, y)


def panel(x, y, w, h):
    rect(x, y, w, h, 0)
    D.drawRectangle(x, y, w, h, 1)


def menu(items, x, y, w, n, s=0, esc=True):
    # returns the chosen index, or -1 when cancelled
    top = 0
    key()
    while True:
        if s < top:
            top = s
        if s >= top + n:
            top = s - n + 1
        panel(x, y, w, n * 9 + 2)
        for i in range(min(n, len(items))):
            yy = y + 2 + i * 9
            sel = top + i == s
            c = 0 if sel else 1
            if sel:
                rect(x + 1, yy - 1, w - 2, 9, 1)
            txt(items[top + i], x + 3, yy, c)
            # little arrows: more items above / below
            a = x + w - 4
            if i == 0 and top:
                line(a, yy + 1, a + 2, yy + 1, c)
                D.setPixel(a + 1, yy, c)
            if i == n - 1 and top + n < len(items):
                line(a, yy + 5, a + 2, yy + 5, c)
                D.setPixel(a + 1, yy + 6, c)
        D.update()
        k = key()
        if k == 'U':
            s = (s - 1) % len(items)
        elif k == 'D':
            s = (s + 1) % len(items)
        elif k == 'A':
            snd(900, 30)
            return s
        elif k == 'B' and esc:
            return -1


def dialog(lines, ks='AB'):
    # up to 3 lines of 11 characters
    h = len(lines) * 9 + 3
    y = (32 - h) // 2
    panel(0, y, 72, h)
    for i in range(len(lines)):
        txt(lines[i], 3, y + 2 + i * 9)
    D.update()
    return ask(ks)


# ---- character --------------------------------------------------------
def val(c):
    return ord(c) - 64


def stat(k):
    # AK / MA / DF / MD including equipment
    g = st['w'] if k in ('ak', 'ma') else st['a']
    return min(255, st[k] + val(g[1 if k in ('ak', 'df') else 2]))


def depth():
    return (st['loop'] - 1) * FLOORS + st['fl']


def need():
    return 10 + 5 * st['lv']


def heal(k, n):
    m = st['mh' if k == 'hp' else 'mm']
    n = min(n, m - st[k])
    st[k] += n
    return n


def regen():
    # armor of the heal / all attribute restores HP little by little
    if st['a'][3] in 'HA':
        heal('hp', 1 + st['mh'] // 50)


def gain(e):
    st['ex'] += e
    while st['lv'] < MAXLV and st['ex'] >= need():
        st['ex'] -= need()
        st['lv'] += 1
        up = {}
        for k, a, b, m in (('mh', 5, 10, 999), ('mm', 3, 9, 999), ('ak', 1, 3, 255),
                           ('ma', 1, 3, 255), ('df', 1, 3, 255), ('md', 1, 3, 255)):
            old = st[k]
            st[k] = min(m, old + random.randint(a, b))
            up[k] = st[k] - old
        heal('hp', up['mh'] + st['mh'] // 4)
        heal('mp', up['mm'] + st['mm'] // 4)
        bar()
        tune(523, 659, 784, 1047)
        dialog(("LEVEL UP!", "LV %d" % st['lv']), 'A')
        dialog(("HP+%d MP+%d" % (up['mh'], up['mm']), "AK+%d MA+%d" % (up['ak'], up['ma']),
                "DF+%d MD+%d" % (up['df'], up['md'])), 'A')


def new_game():
    global st
    st = {'lv': 1, 'ex': 0, 'hp': 40, 'mh': 40, 'mp': 12, 'mm': 12,
          'ak': 6, 'ma': 6, 'df': 5, 'md': 5, 'w': "\x01AAN", 'a': "\x02AAN",
          'bag': [], 'po': 2, 'pm': 1, 'mg': [0, 0, 0, 0, 0],
          'loop': 1, 'fl': 1, 'x': 0, 'y': 0, 'dr': 0, 'en': 6, 'tm': 0, 'g': None}
    new_floor()


def save():
    global mark
    t = ticks_ms()
    st['tm'] += ticks_diff(t, mark)
    mark = t
    SAVE.setItem("s", st)
    SAVE.save()


# ---- maze -------------------------------------------------------------
def opened(x, y, d):
    return st['g'][y * MW + x] >> d & 1


def walled(x, y, d):
    return 0 <= x < MW and 0 <= y < MH and not st['g'][y * MW + x] >> d & 1


def obj(x, y):
    return st['g'][y * MW + x] >> 5


def set_obj(x, y, o):
    i = y * MW + x
    st['g'][i] = st['g'][i] & 31 | o << 5


def new_floor():
    g = [0] * (MW * MH)
    st['g'] = g

    def carve(x, y, d):
        g[y * MW + x] |= 1 << d
        g[(y + DY[d]) * MW + x + DX[d]] |= 1 << (d + 2 & 3)

    sx, sy = random.randint(0, MW - 1), random.randint(0, MH - 1)
    stack = [(sx, sy)]
    while stack:
        x, y = stack[-1]
        c = [d for d in range(4) if 0 <= x + DX[d] < MW and 0 <= y + DY[d] < MH
             and not g[(y + DY[d]) * MW + x + DX[d]]]
        if c:
            d = random.choice(c)
            carve(x, y, d)
            stack.append((x + DX[d], y + DY[d]))
        else:
            stack.pop()
    dead = [i for i in range(MW * MH) if g[i] in (1, 2, 4, 8)]
    # a few extra openings make loops
    for _ in range(6):
        carve(random.randint(0, MW - 2), random.randint(0, MH - 2), random.choice((1, 2)))
    # breadth first search: the goal is the farthest cell
    order = [sy * MW + sx]
    for i in order:
        for d in range(4):
            if g[i] >> d & 1:
                j = i + DX[d] + DY[d] * MW
                if j not in order:
                    order.append(j)
    g[order[-1]] |= (O_BOSS if st['fl'] == FLOORS else O_STAIRS) << 5
    # treasures prefer dead ends
    spots = [i for i in order[2:-1] if i in dead]
    rest = [i for i in order[4:-1] if i not in dead]
    for o in (O_BOOK, O_WEAPON, O_ARMOR, O_POTION, O_RANDOM):
        src = spots or rest
        i = src.pop(random.randint(0, len(src) - 1))
        g[i] |= o << 5
    st['x'], st['y'] = sx, sy
    st['dr'] = random.choice([d for d in range(4) if g[order[0]] >> d & 1])
    g[order[0]] |= 16
    st['en'] = random.randint(*ENC)


# ---- 3D view (y 0-31) and gauges (y 32-39) ------------------------------
def front(o, z):
    x0 = int(36 + (o - .5) * 73 / z)
    x1 = int(36 + (o + .5) * 73 / z)
    if x1 < 0 or x0 > 71:
        return
    h = int(16 / z)
    y0 = 15 - h
    hh = h * 2 + 1
    rect(x0, y0, x1 - x0 + 1, hh + 1, 0)
    D.drawRectangle(x0, y0, x1 - x0 + 1, hh + 1, 1)
    if h < 3:
        return
    n = 4 if h > 5 else 3
    for i in range(n):
        ya = y0 + hh * i // n
        yb = y0 + hh * (i + 1) // n
        if i:
            line(x0, ya, x1, ya, 1)
        if h > 5:
            js = (1, 3, 5) if i & 1 else (2, 4)
        else:
            js = (3,) if i & 1 else (1, 5)
        for j in js:
            x = x0 + (x1 - x0) * j // 6
            line(x, ya, x, yb, 1)


def side(lat, z0, d):
    z1 = z0 + 1
    zn = max(z0, .2)
    xa = int(36 + lat * 73 / zn)
    xb = int(36 + lat * 73 / z1)
    if xb < 0 or xb > 71 or xa == xb:
        return
    ha = int(16 / zn)
    hb = int(16 / z1)
    for x in range(max(0, min(xa, xb)), min(71, max(xa, xb)) + 1):
        h = min(16, ha + (hb - ha) * (x - xa) // (xb - xa))
        line(x, 15 - h, x, 16 + h, 0)
    n = 4 if d < 2 else 1
    for i in range(n + 1):
        line(xa, 15 - ha + (ha * 2 + 1) * i // n, xb, 15 - hb + (hb * 2 + 1) * i // n, 1)
    line(xb, 15 - hb, xb, 16 + hb, 1)
    line(xa, 15 - ha, xa, 16 + ha, 1)
    if n == 4:
        for i in range(4):
            for f in ((.5,) if i & 1 else (.25, .75)):
                z = z0 + f
                if z > .2:
                    x = int(36 + lat * 73 / z)
                    h = int(16 / z)
                    line(x, 15 - h + (h * 2 + 1) * i // 4, x, 15 - h + (h * 2 + 1) * (i + 1) // 4, 1)


def scaled(b, w, h, z, size):
    # opaque sprite standing on the floor at distance z
    s = size / z
    dw, dh = int(w * s), int(h * s)
    x0 = 36 - dw // 2
    y0 = 16 + int(16 / z) - dh
    for y in range(dh):
        v = int(y / s)
        for x in range(dw):
            D.setPixel(x0 + x, y0 + y, b[(v >> 3) * w + int(x / s)] >> (v & 7) & 1)


def view(t=0.0):
    # t: walking animation, 0..1 cells ahead
    px, py, dr = st['x'], st['y'], st['dr']
    rect(0, 0, 72, 32, 0)
    D.blit(FLOOR, 0, 16, 72, 16, 0, 0, 0)
    R = dr + 1 & 3
    L = dr + 3 & 3
    fx, fy, rx, ry = DX[dr], DY[dr], DX[R], DY[R]
    for d in range(4, -1, -1):
        z = d + .4 - t
        cx, cy = px + fx * d, py + fy * d
        for o in (-2, 2, -1, 1, 0):
            if walled(cx + rx * o, cy + ry * o, dr):
                front(o, z + 1)
        for o in (2, 1, 0):
            if walled(cx + rx * o, cy + ry * o, R):
                side(o + .5, z, d)
            if walled(cx - rx * o, cy - ry * o, L):
                side(-o - .5, z, d)
        if d and 0 <= cx < MW and 0 <= cy < MH:
            o = obj(cx, cy)
            z += .5
            if o == O_BOSS:
                scaled(S_DRAGON, 24, 24, z, 1.8)
            elif o == O_STAIRS:
                scaled(S_STAIRS, 12, 12, z, 2.4)
            elif o:
                scaled(S_CHEST, 12, 10, z, 2.2)


def gauge(x, v, m):
    D.drawRectangle(x, 33, 27, 7, 1)
    if v > 0:
        rect(x + 2, 35, max(1, 23 * v // m), 3, 1)


def bar():
    rect(0, 32, 72, 8, 0)
    D.blit(ICON_H, 2, 33, 5, 7, 0, 0, 0)
    gauge(8, st['hp'], st['mh'])
    D.blit(ICON_M, 37, 33, 5, 7, 0, 0, 0)
    gauge(43, st['mp'], st['mm'])


def look():
    view()
    bar()


def turn(n):
    buf = D.display.buffer
    old = bytes(buf[:288])
    st['dr'] = st['dr'] + n & 3
    view()
    new = bytes(buf[:288])
    for s in (24, 48):
        for p in range(0, 288, 72):
            if n == 1:
                buf[p:p + 72] = old[p + s:p + 72] + new[p:p + s]
            else:
                buf[p:p + 72] = new[p + 72 - s:p + 72] + old[p:p + 72 - s]
        D.update()
    buf[:288] = new


def step(n):
    # n: 1 forward, -1 backward. False when a wall blocks the way
    d = st['dr'] if n == 1 else st['dr'] + 2 & 3
    if not opened(st['x'], st['y'], d):
        snd(120, 50)
        return False
    snd(200, 15)
    if n == 1:
        ts = (.33, .67)
    else:
        st['x'] += DX[d]
        st['y'] += DY[d]
        ts = (.67, .33)
    for t in ts:
        view(t)
        D.update()
    if n == 1:
        st['x'] += DX[d]
        st['y'] += DY[d]
    st['g'][st['y'] * MW + st['x']] |= 16
    return True


# ---- screens ------------------------------------------------------------
def show_map():
    x0, y0 = 1, 1
    f = 0
    font(True)
    key()
    while True:
        D.fill(0)
        for y in range(MH):
            for x in range(MW):
                c = st['g'][y * MW + x]
                if not c & 16:
                    continue
                a, b = x0 + x * 6, y0 + y * 6
                if not c & 1:
                    line(a, b, a + 6, b, 1)
                if not c & 2:
                    line(a + 6, b, a + 6, b + 6, 1)
                if not c & 4:
                    line(a, b + 6, a + 6, b + 6, 1)
                if not c & 8:
                    line(a, b, a, b + 6, 1)
                here = x == st['x'] and y == st['y']
                if c >> 5 == O_STAIRS and not here:
                    for i in (1, 3, 5):
                        line(a + 1, b + i, a + 5, b + i, 1)
                if here and f % 20 < 14:
                    D.blit(TRI[st['dr']], a + 1, b + 1, 5, 5, 0, 0, 0)
        small("B%dF" % st['fl'], 53, 2)
        small("DIR", 53, 12)
        small("NESW"[st['dr']], 67, 12)
        if st['loop'] > 1:
            small("LP%d" % st['loop'], 53, 22)
        small("LV%d" % st['lv'], 53, 33)
        D.update()
        f += 1
        if key() in ('A', 'B'):
            font()
            return


def gear(s):
    return s[0] + ' ' + s[1:]


def show_status():
    # A: next page, B: close
    pages = [("LV %d" % st['lv'],
              "NEXT %s" % (need() - st['ex'] if st['lv'] < MAXLV else '-'),
              "HP %d/%d" % (st['hp'], st['mh']), "MP %d/%d" % (st['mp'], st['mm'])),
             ("AK%d" % stat('ak'), "DF%d" % stat('df'), gear(st['w']), gear(st['a']))]
    if any(st['mg']):
        pages.append(["%-7s +%d" % (SPELL[i], st['mg'][i]) for i in range(5) if st['mg'][i]])
    for p in range(len(pages)):
        D.fill(0)
        ls = pages[p]
        for i in range(len(ls)):
            txt(ls[i], 1, i * 8 if len(ls) > 4 else 1 + i * 10)
        if p == 1:
            txt("MA%d" % stat('ma'), 37, 1)
            txt("MD%d" % stat('md'), 37, 11)
        D.update()
        if ask() == 'B':
            return


def equip(i):
    # swap bag item i with the worn one
    g = st['bag'][i]
    k = 'w' if g[0] == "\x01" else 'a'
    st['bag'][i], st[k] = st[k], g


def use_potion(k):
    n = 'po' if k == 'hp' else 'pm'
    if not st[n] or st[k] >= st['mh' if k == 'hp' else 'mm']:
        snd(120, 80)
        return 0
    st[n] -= 1
    tune(660, 880)
    return heal(k, st['mh'] // 2 + 10 if k == 'hp' else st['mm'] // 2 + 5)


def item_menu(fight=False):
    # returns a message when a turn was spent
    s = 0
    while True:
        ls = ["POTION  x%d" % st['po'], "MPOTION x%d" % st['pm'],
              gear(st['w']) + " EQUIP", gear(st['a']) + " EQUIP"]
        ls += [gear(g) for g in st['bag']]
        s = menu(ls, 0, 0, 72, 3, s)
        if s < 0:
            return ''
        if s < 2:
            k = ('hp', 'mp')[s]
            n = use_potion(k)
            bar()
            if n and fight:
                return "%s+%d" % (k.upper(), n)
        elif s > 3:
            equip(s - 4)
            snd(700, 60)
            if fight:
                return "EQUIPPED!"


def cost(i):
    return 3 + st['mg'][i]


def heal_power():
    return int((10 + stat('ma')) * (1 + .25 * st['mg'][4]))


def magic_menu(fight=False):
    # returns spell index, or -1. Outside battle only HEAL works
    s = 0
    while True:
        ids = [i for i in range(5) if st['mg'][i]]
        if not ids:
            dialog(("NO MAGIC!", "FIND A BOOK"))
            return -1
        s = menu(["%-7s%2dMP" % (SPELL[i], cost(i)) for i in ids], 0, 0, 72, 3, s)
        if s < 0:
            return -1
        i = ids[s]
        if st['mp'] < cost(i) or (i == 4 and st['hp'] >= st['mh']) or (i < 4 and not fight):
            snd(120, 80)
            continue
        st['mp'] -= cost(i)
        if fight:
            return i
        heal('hp', heal_power())
        tune(660, 880)
        bar()


def command():
    # True when the player leaves to the title
    s = 0
    while True:
        look()
        s = menu(("ITEM", "MAGIC", "STATUS", "EXIT"), 30, 0, 42, 3, s)
        if s < 0:
            return False
        if s == 0:
            item_menu()
        elif s == 1:
            magic_menu()
        elif s == 2:
            show_status()
        else:
            return True


# ---- treasure -------------------------------------------------------------
def letter():
    return chr(64 + max(1, min(26, depth() * 2 + random.randint(-2, 2))))


def treasure(o):
    tune(784, 1047)
    if o == O_RANDOM:
        o = random.choice((O_WEAPON, O_ARMOR, O_BOOK, O_POTION))
    if o == O_BOOK:
        i = random.randint(0, 4)
        st['mg'][i] = min(99, st['mg'][i] + 1)
        dialog(("MAGIC BOOK!", "%s +%d" % (SPELL[i], st['mg'][i])), 'A')
    elif o == O_POTION:
        st['po'] = min(99, st['po'] + 1)
        st['pm'] = min(99, st['pm'] + 1)
        dialog(("POTION +1", "MPOTION +1"), 'A')
    else:
        r = random.randint(0, 99)
        wp = o == O_WEAPON
        e = 'N' if r < 35 else 'A' if r > 94 else random.choice("FITP" if wp else "FITPH")
        g = ("\x01" if wp else "\x02") + letter() + letter() + e
        k = dialog(("FOUND " + gear(g), "NOW   " + gear(st['w' if wp else 'a']),
                    "A:USE B:BAG"))
        st['bag'].append(g)
        if k == 'A':
            equip(len(st['bag']) - 1)
        if len(st['bag']) > BAG:
            dialog(("BAG IS FULL", "DROP ONE"), 'A')
            st['bag'].pop(menu([gear(g) for g in st['bag']], 16, 0, 40, 3, 0, False))


# ---- battle ---------------------------------------------------------------
# height of a jumping number, frame by frame
POP = (18, 12, 8, 5, 4, 4, 5, 7, 9, 8, 8, 9)


def damage(a, d, m=1.0):
    return max(1, int(a * a / (a + d) * m * random.uniform(.85, 1.15)))


def battle(kd):
    # returns 'win', 'run' or 'dead'
    name, spr, h, a, df, md, weak, res, el, mag = KIND[kd]
    boss = kd == 6
    d = depth()
    eh = em = (10 + 14 * d) * h // 100
    ea = (1 + 6.5 * d) * a / 100
    ed = (4 + 3 * d) * df / 100
    er = (4 + 3 * d) * md / 100
    poison = pd = 0

    def scene(dx=0, show=True):
        D.fill(0)
        if show:
            D.blit(spr, 5 + dx, 0, 24, 24, 0, 0, 0)
        if eh > 0:
            line(5, 25, 5 + 23 * eh // em, 25, 1)
        bar()

    def say(s, n=18):
        rect(0, 24, 72, 8, 0)
        txt(s, 0, 25)
        pause(n)

    def pop(s, me=False, tag='', hit=False):
        # a number jumps out of the enemy and lands beside it (black background),
        # or rises on the right side for the player
        x = (53 if me else 17) - len(s) * 3
        for i in range(18):
            dx = 0
            show = True
            if hit and i < 4:
                if me:
                    dx = 2 if i & 1 else -2
                else:
                    show = i & 1
            scene(dx, show)
            if tag:
                txt(tag, 72 - len(tag) * 6, 1)
            y = POP[min(i, len(POP) - 1)] + (6 if me else 4)
            if not me and i:
                x = min(32, x + 4)
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    if ox or oy:
                        D.drawText(s, x + ox, y + oy, 0)
            D.drawText(s, x, y, 1)
            D.update()
            if i > 5 and key() == 'A':
                break
        scene()

    def hurt(n, tag=''):
        nonlocal eh
        eh = max(0, eh - n)
        snd(300, 60)
        pop("%d" % n, False, tag, True)

    def power(e):
        if e == weak or e == 6:
            return 1.5
        return .5 if e and e == res else 1.0

    for i in range(6):           # encounter flash
        D.fill(i & 1)
        snd(200 + i * 80, 40)
        D.update()
    scene()
    key()
    say(name + "!", 26)
    s = 0
    while True:
        scene()
        s = menu(("ATTACK", "MAGIC", "ITEM", "RUN"), 30, 0, 42, 3, max(s, 0))
        if s < 0:
            continue
        if s == 0:
            scene()
            if random.randint(0, 99) < (18 if kd == 1 else 6):
                pop("MISS")
            else:
                m = power(ELEM.index(st['w'][3]))
                crit = random.randint(0, 11) == 0
                n = damage(stat('ak'), ed, m * (2 if crit else 1))
                hurt(n, "CRIT!" if crit else "WEAK!" if m > 1 else "")
        elif s == 1:
            i = magic_menu(True)
            if i < 0:
                continue
            scene()
            if i == 4:
                n = heal('hp', heal_power())
                scene()
                tune(660, 880)
                pop("HP+%d" % n, True)
            else:
                m = power(i + 1)
                n = damage(stat('ma') * (1.2 + .25 * st['mg'][i]), er, m)
                if i == 3:       # poison: weaker hit, then lingering damage
                    n = max(1, n * 7 // 10)
                    poison, pd = 3, max(1, n // 2)
                for f in (900, 700, 1100):
                    snd(f, 50)
                    rect(0, 0, 32, 25, 1)
                    D.update()
                    scene()
                    D.update()
                hurt(n, "WEAK!" if m > 1 else "")
        elif s == 2:
            m = item_menu(True)
            if not m:
                continue
            scene()
            if '+' in m:
                pop(m, True)
            else:
                say(m)
        else:
            scene()
            if not boss and random.randint(0, 99) < 65:
                say("YOU RAN AWAY")
                return 'run'
            say("CAN'T RUN!")
        if poison and eh > 0:
            poison -= 1
            hurt(pd, "POISON")
        if eh <= 0:
            break
        # enemy turn
        guard = st['a'][3]
        magic = random.randint(0, 99) < mag
        e = el
        if magic and kd == 5:
            e = random.choice((1, 3))
        elif kd > 4 and not magic:
            e = 0
        m = .5 if e and (guard == 'A' or guard == ELEM[e]) else 1.0
        if magic:
            n = damage(ea * 1.25, stat('md'), m)
        else:
            n = damage(ea, stat('df'), m)
        tag = ("BREATH" if boss else SPELL[e - 1]) if magic else ''
        for dx in (3, 6, 3):
            scene(dx)
            D.update()
        if not magic and random.randint(0, 99) < 8:
            pop("DODGE!", True)
        else:
            st['hp'] = max(0, st['hp'] - n)
            snd(150, 100)
            pop("HP-%d" % n, True, tag, True)
        if st['hp'] <= 0:
            return 'dead'
        regen()
    scene(0, False)
    tune(659, 784, 1047)
    e = int((5 + 5.5 * d) * (5 if boss else h / 100))
    say("WIN EXP+%d" % e, 26)
    gain(e)
    r = random.randint(0, 99)
    if r < 18:
        k = 'po' if r < 12 else 'pm'
        st[k] = min(99, st[k] + 1)
        scene(0, False)
        say("GOT POTION" if r < 12 else "GOT MPOTION")
    return 'win'


# ---- game flow --------------------------------------------------------------
def fight(kd):
    # True when this run is over (dead or cleared)
    r = battle(kd)
    if r == 'dead':
        SAVE.delItem("s")        # the hero is gone for good
        SAVE.save()
        for f in (400, 300, 200, 100):
            thumby.audio.playBlocking(f, 150)
        D.fill(0)
        mid("GAME OVER", 8)
        mid("LV%d B%dF" % (st['lv'], st['fl']), 22)
        D.update()
        ask('A')
        return True
    if kd == 6:
        ending()
        return True
    return False


def ending():
    t = (st['tm'] + ticks_diff(ticks_ms(), mark)) // 1000
    # the hero may challenge a harder dungeon next time
    st['loop'] += 1
    st['fl'] = 1
    st['hp'] = st['mh']
    st['mp'] = st['mm']
    new_floor()
    save()
    st['tm'] = 0
    SAVE.save()
    D.fill(0)
    D.drawRectangle(0, 0, 72, 40, 1)
    mid("CONGRATS!", 3)
    mid("DRAGON DOWN", 12)
    mid("LV %d" % st['lv'], 21)
    mid("TIME %d:%02d" % (t // 60, t % 60), 30)
    D.update()
    tune(523, 523, 523, 698, 880, 698, 880, 1047)
    ask('A')


def arrive():
    # events on the new cell. True when the game ends
    x, y = st['x'], st['y']
    o = obj(x, y)
    regen()
    if random.randint(0, 3) == 0:
        heal('mp', 1)
    look()
    if o == O_BOSS:
        D.update()
        return fight(6)
    if o == O_STAIRS:
        if dialog(("STAIRS!", "A:GO B:STAY")) == 'A':
            tune(400, 300, 200)
            st['fl'] += 1
            heal('hp', st['mh'] // 4)
            heal('mp', st['mm'] // 4)
            new_floor()
            floor_title()
            save()
        look()
        return False
    if o:
        set_obj(x, y, 0)
        treasure(o)
        save()
        look()
        return False
    st['en'] -= 1
    if st['en'] <= 0:
        st['en'] = random.randint(*ENC)
        D.update()
        f = st['fl']
        if fight(random.randint(f - 1, min(5, f + 1))):
            return True
        save()
        look()
    return False


def floor_title():
    D.fill(0)
    if st['fl'] == FLOORS:
        mid("B%dF" % st['fl'], 4)
        mid("DRAGON'S", 18)
        mid("LAIR", 27)
    else:
        mid("B%dF" % st['fl'], 16)
    D.update()
    key()
    pause(30)


def play():
    global mark
    mark = ticks_ms()
    floor_title()
    save()
    look()
    n = 0
    while True:
        D.update()
        k = key()
        if not k:                # hold up / down to keep walking
            if thumby.buttonU.pressed():
                n += 1
                k = 'U' if n > 4 else ''
            elif thumby.buttonD.pressed():
                n += 1
                k = 'D' if n > 4 else ''
            else:
                n = 0
        elif k in 'UD':
            n = 0
        if k == 'L' or k == 'R':
            turn(1 if k == 'R' else -1)
        elif k == 'U' or k == 'D':
            if step(1 if k == 'U' else -1):
                if arrive():
                    return
            else:
                n = -8
        elif k == 'B':
            show_map()
            look()
        elif k == 'A':
            if command():
                save()
                return
            save()
            look()


def title():
    global st
    st = SAVE.getItem("s")
    D.fill(0)
    D.drawText("ThimZardly", 7, 3, 1)
    line(0, 0, 71, 0, 1)
    line(0, 12, 71, 12, 1)
    D.blit(S_DRAGON, 0, 15, 24, 24, 0, 0, 0)
    if st:
        s = "LV%d B%dF" % (st['lv'], st['fl'])
        txt(s, min(28, 73 - len(s) * 6), 15)
    txt("A:START", 28, 24)
    txt("B:QUIT", 28, 33)
    D.update()
    if ask() == 'B':
        return False
    random.seed(ticks_us())
    snd(900, 60)
    if not st:
        new_game()
    play()
    return True


while title():
    pass
thumby.reset()
