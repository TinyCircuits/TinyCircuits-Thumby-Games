# HEART POPPER
# Save on the Thumby as /Games/HeartPopper/HeartPopper.py
#
# A = pop a wheelie, and hop
# Left / Right = balance. A tap is a guess, a long press leans further and further
# Let it sink for the low hearts. The higher the wheel, the faster they go

import gc
import math
import os
import random
import time
from machine import freq
from ubinascii import a2b_base64
import thumby

freq(125000000)

# ---------- SETTINGS: change these to change how the wheelie feels ----------
GOOD = 34            # the steady spot, in degrees: this is where they go fastest
TOO_LOW = 27         # below this is a bit low
TOO_HIGH = 45        # above this they rock back and shake: any side brings it down
TIPPED = 54
TAP = (3, 21)        # a tap moves the wheel this many degrees: anywhere from hardly to way too much
RAMP = (0.25, 0.6)   # a long press starts out this fast (never quite the same)...
FASTER = 1.07        # ...and gets this much faster every frame, all the way over
# These six are the four rides of level 1 (each a bit harder), then levels 2 and 3
PULL = (0.20, 0.23, 0.26, 0.29, 0.30, 0.32)     # how fast the front wheel wants to come down
SLIP_TIME = ((85, 150), (85, 150), (85, 150), (75, 140), (60, 115), (80, 145))
SLIPPERY = (0.05, 0.05, 0.05, 0.05, 0.08, 0.055)      # and how fast it slides back, once it's past the top
LAND = (7, 8, 9, 10, 12, 13)     # how hard the nose drops after a rough landing
ON_A_ROLL = 160      # three good ones in a row: this many frames of easy balance
SHAKES = (85, 80, 74, 68, 56, 70)     # frames up too high before they go over
SHAKE_FIRST = 15     # it rattles this long before the game says to fix it
HIGH = 24            # lower than this is an easy wheelie, and doesn't count
SLIDE = (0, 1, 2, 2, 3, 3, 4, 4, 4, 4, 4, 3, 3, 2, 1)     # and how far it slides back
BOUNCE = 1.35        # how high a bump throws him
HOP = 1.75           # how high Up makes him hop
SPEED = 1.05          # how fast the street goes by
UP_TIME = 80         # how much of each ride the wheel must be up, in percent
NEED = 2             # hearts he has to win in level 1 before she'll ride with him
TRIES = 5            # tries at each ride before he loses her
PASSES = (300, 360, 420, 480)      # how long each ride is, in frames

# Level 2: two on the bike. The weight is behind the back wheel, so each tap
# does more, everything moves slower, and it tips over sooner
SPEED2 = 1.1
HIGH_Y = (19, 18, 17)  # how high the high hearts float in each part: smaller = higher
HOP2 = 1.95           # how hard they push off
RISE2 = 0.2         # two on the bike: they slow down going up...
FALL2 = 0.3         # ...and drop fast, so time your jumps

WIND_UP = 15         # frames of WOOF before the dog lunges

# Level 3: the ride home, with her brother after them
HIGH3 = 16           # a lower wheelie than this slows them down
SPEED3 = 1.3         # how fast the road goes by: quicker than levels 1 and 2...
SURGE = 1.2          # ...and in random bursts, quicker still
CATCH_UP = 0.11      # how fast her brother gains on them when the wheel is down

display = thumby.display
A, B = thumby.buttonA, thumby.buttonB
U, D, R, L = thumby.buttonU, thumby.buttonD, thumby.buttonR, thumby.buttonL


# ---------- ART ----------
# The pictures live in comments at the very end of this file. Each level reads
# in only the ones it needs, which keeps the Thumby's memory free.
def find_me():
    # Where is this file saved?
    places = [globals().get("__file__", "")]
    folders = ["/Games/HeartPopper", "", "/Games"]
    try:
        folders += ["/Games/" + d for d in os.listdir("/Games")]
    except OSError:
        pass
    for d in folders:
        try:
            places += [d + "/" + f for f in os.listdir(d or "/") if f[-3:] == ".py"]
        except OSError:
            pass
    for p in places:
        try:
            with open(p, "rb") as f:
                if f.readline().startswith(b"# HEART POPPER"):
                    return p
        except OSError:
            pass
    raise OSError("Save HeartPopper.py on the Thumby first")


def find_art():
    # Remember where each group of pictures begins. Reads a little at a time,
    # because some lines in this file are too long to swallow whole
    with open(ME, "rb") as f:
        fresh = True
        while True:
            at = f.tell()
            bit = f.readline(24)
            if not bit:
                break
            if fresh and bit.startswith(b"#:"):
                name = bit[2:bit.find(b" ")].decode()
                if name not in WHERE:
                    WHERE[name] = at
            fresh = bit.endswith(b"\n")


def load(group):
    # Yields (picture, width, height, dx, dy, name) for one group of pictures
    if not WHERE:
        find_art()
    tag = b"#:" + group.encode() + b" "
    with open(ME, "rb") as f:
        f.seek(WHERE[group])
        while True:
            line = f.readline()
            if not line.startswith(tag):
                break
            p = line.split()
            line = None
            yield (a2b_base64(p[6]), int(p[2]), int(p[3]), int(p[4]), int(p[5]), p[1].decode())


def pictures(group):
    gc.collect()
    return [p[:5] for p in load(group)]


# ---------- THE GAME ----------
# The rest of the game is at the end of this file, on lines that start with
# #| or #>. The Thumby can't take it all in at once, so it reads one piece at
# a time: first the big functions, then the art, then the small bits.
def read_game(mark):
    with open(ME) as f:
        piece = []
        while True:
            line = f.readline()
            if not line or line.startswith("#:"):
                break
            if line.startswith(mark):
                piece.append(line[2:])
            elif piece and line.startswith("#="):
                text = "".join(piece)
                piece = []
                gc.collect()
                exec(text, globals())
                text = None
                gc.collect()


WHERE = {}
ME = find_me()
# Make room for every name in the game now, while there is plenty of space
for one in range(320):
    globals()[one] = 0
for one in range(320):
    del globals()[one]
with open(ME) as f:
    # and for every word in it
    for one in f:
        if one.startswith("#@"):
            for one in one.split():
                getattr(gc, one, 0)
        elif one.startswith("#|"):
            break
gc.collect()
read_game("#|")
for one in load("S"):
    globals()[one[5]] = one[:3]
gc.collect()
last_bits()


# ---------- START ----------
random.seed(time.ticks_us())
display.setFPS(30)
thumby.saveData.setName("HeartPopper")
best = thumby.saveData.getItem("best") or 0
tests = True
while True:
    tally = 0
    go = title(tests)
    tests = False
    hints[:] = 0, 0, 0
    if go == 1:
        intro()
        pop_it()
        tally = level_one()
    if go < 3:
        tally = level_two(tally)
    tally = level_three(tally)
    if tally > best:
        best = tally
        thumby.saveData.setItem("best", best)
        thumby.saveData.save()
    ending(tally)
    finish(tally)


# ---------- THE GAME, in small pieces so it fits in the Thumby. Please keep the # marks ----------
#@ CAP_AT DUO_CAP HUB_Y queue hints A_HINT B_HINT HOP_HINT floats breeze poses bare None def put spr x y display blit int put_masked mask blitWithMask outlined pic edge d w h m edges get if is len clear
#@ col for i in range v k bytes BLACK wide text n c else WIDE LETTERS index return say TALL giant j drawFilledRectangle number str DIGITS AG_WIDE IN_WIDE GET_WIDE again t BIG_A ST RT AG IN sound notes
#@ append show thumby audio play pop update road scroll global drawLine part while q things HOLE and break ride hub angle pedal hop ANGLES p ride_bare hat min CAPBACK max hint which button letter BIG_B
#@ warn_a RIGHT LEFT say_hop shout A_SMALL POP_BIG IT_BIG pop_it_now burst cx cy r setPixel SPARK ARROW WHEELS WHEEL0 WHEEL1 WHEEL2 WHEEL3 WALK WALK0 WALK0_M WALK1 WALK1_M WALK2 WALK2_M WALK3 WALK3_M
#@ SEAT SEAT0 SEAT1 SEAT2 SEAT3 SEAT4 WAVE TUMBLE pictures title tests logo A justPressed True fill elif WHEELBIG O_SMALL O_BIG beat O_HEART R D B reset street MAILBOX intro cap front gc collect z load
#@ PARK pop_it hold meter full H_FULL H_SMALL H_EMPTY b girl mood box g G_SHRUG G_COVER G_LOOK1 G_LOOK0 G_HIP G_STAND G_WOW G_CLAP1 G_CLAP0 G_JUMP G_LOW wipe BUMP BALL SKATE DOG CAT FLAT HEART LOWH JUMPH
#@ CHASE STORM BURST ALL_HEARTS PAIR cat BALLS BALL0 BALL1 BALL2 BALL3 SKATES SKATE0 SKATE1 DOGS DOGP0 DOGP1 CATS CATP0 CATP1 ball_height draw_things real kind side step put_flip bee BEE1 BEE0 cat_moves
#@ thing goal crash gx hearts tally forward False earned_hearts lift boy SAT HAT superman bike left pics or GOOD falls over hop_speed RISE2 FALL2 not_reached plan f insert all_done boing too_soon hide
#@ throwing storm busy later ROCKS secret film flipbook ON_A_ROLL wow count_up not score one_pass earned length PASSES slack UP_TIME new_bike slide rolled trick hat_t SPEED need high low sag rest higher
#@ sign speed hop_show prank kid rock next_thing random randint holes balance L ride_speed press jump pop_up HOP took_off any on_bump tip wreck hit brat old continue BOUNCE nod HIGH eye_roll back SLIDE
#@ lurch dust trembles lean_hint sparkle gone new NEED up walks_away GW1 GW0 her_poses here globals G_WAVE0 G_WAVE1 G_WAVE2 level_one misses good heart_pops TRIES pair HAIRTOP pair_left crowd px ox oy
#@ KIDS KIDPUSH KID1 KID2 KID3 HOPS board first seats scene KIDYELL KID0 away crash_two word SAT_G size far walk_home H_CRACK ROLL TRIP way meets ahead down heart_at HIGH_Y mixed kinds bag list level
#@ choice behind U aim LAND TOO_HIGH other pressed TAP RAMP want FASTER TIPPED SLIPPERY PULL SLIP_TIME TOO_LOW good_one now SHAKE_FIRST SHAKES usual road_thing ride_plan parts a things_are_low pop_hearts
#@ caught lean fx math cos sin fy popped sum win_row mid draw_hearts sad tall many dog_runs dog safe do pass WIND_UP draw_dog DOGSIT DOGLEAP send after wait heart_next drop_wheel roll_in shop SHOP
#@ ride_two course free SPEED2 bounced slip warn HOP2 remove woof shake ice_cream eat ups cam level_two start done looks_back chaser wind fly SCOOT KIDFLY1 KIDFLY0 KIDWIND tells_mom rock_storm way_home
#@ guest boss he_follows gap run easy CATCH_UP rocks_fly rocks abs draw_rocks fast ROCK bumps_come what send_left he_sinks hole look_out cry close_by fresh_start stormy ride_three shown SPEED3 quiet
#@ surge tilt bob lunge extra dip SURGE HIGH3 met sunk bump arm why her_house level_three screen buffer long row at split ending reel finish

#|def ride_three(tally):
#| misses = 0
#| plan = way_home()
#| things.clear()
#| floats.clear()
#| later = []
#| caught = []
#| part = full = hold = sad = 0
#| again = 2
#| first = True
#| free = False
#| hub = 33
#| gap = 9.0
#| shown = 56.0
#| run = 0
#| hide = 0
#| bike = new_bike(5)
#| speed = SPEED3
#| quiet = 0
#| surge = 200
#| angle = pedal = hop = hop_speed = scroll = 0.0
#| t = safe = 0
#| rolled = False
#| over = False
#| trick = False
#| wait = 90
#| wind = 0
#| tilt = 0
#| fly = 0
#| bob = 0
#| lunge = 0.0
#| extra = 0
#| slide = 0
#| rocks = []
#| storm = []
#| fast = 1.9
#| stormy = 0
#| dip = 0
#| warn = False
#| cat[:] = 2, 0, -40.0
#| gc.collect()
#| while True:
#|  t += 1
#|  angle = balance(bike, angle, hop, L, R)
#|  surge -= 1
#|  if surge < -70:
#|   surge = random.randint(70, 170) if part > 1 else random.randint(150, 330)
#|  usual = SPEED3 * (1.3 if stormy else 1 + part * 0.1)
#|  speed = ride_speed(speed, angle, usual * (SURGE if surge < 0 else 1))
#|  if tilt and hop == 0:
#|   tilt -= 1
#|   angle += 1.5
#|  press = jump(bike) and hop == 0
#|  if press:
#|   bike[5] = 0
#|  if press and not bike[1]:
#|   pop_up(bike)
#|  elif press:
#|   hop_speed = HOP2
#|   rolled = False
#|   hop = 0.1
#|   took_off(bike)
#|   over = not trick and any(hub - 4 < q[0] < hub + 36 for q in rocks)
#|  if hop > 0:
#|   hop += hop_speed
#|   hop_speed = falls(bike, over, hop_speed)
#|   if over and bike[18] > 1:
#|    over = False
#|    trick = rolled = True
#|    hop, hop_speed, angle = secret("FLY", bike)
#|    rocks.clear()
#|    later.clear()
#|    wind = wind and 24
#|   if hop <= 0:
#|    hop = 0
#|    slide = 0 if rolled else on_bump(hub, -1)
#|    if slide:
#|     tip(bike)
#|  elif bike[1]:
#|   pedal += 0.2
#|  scroll += speed
#|  easy = angle < HIGH3 and hop == 0 and not fly and not safe and t > 90
#|  gap = he_follows(gap, run, hide, speed * 1.15 / usual, easy)
#|  if easy:
#|   hide = 0
#|  elif storm or stormy and rocks:
#|   gap += (7 - gap) * 0.08
#|  if run:
#|   run -= 1
#|   if run == 70 and not things:
#|    send_left(random.choice((HOLE, BUMP)), part, 0)
#|   if run == 0:
#|    wait = 40
#|    if BURST in plan and random.randint(0, 2):
#|     hide = random.randint(45, 80)
#|  elif hide:
#|   hide -= 1
#|   if hide == 0 and random.randint(0, 1) and plan and plan[0] != ROCKS:
#|    plan.insert(0, ROCKS)
#|    wait = 1
#|  lunge += ((1 if wind and gap < 14 else 0) - lunge) * 0.25
#|  kid = 47 + gap - lunge * max(0, gap - 3)
#|  shown += max(-5, min(5, (52 if fly else kid) - shown))
#|  quiet += 1
#|  if things or floats or wind or rocks or fly or extra or run or safe or stormy or hold or sad:
#|   quiet = 0
#|  elif quiet > 24 and plan:
#|   quiet = 0
#|   if wait > 12 and random.randint(0, 2):
#|    send_left(random.choice((HOLE, BUMP, BUMP)), part, 0)
#|    wait = max(wait, 40)
#|   else:
#|    wait = 1
#|  busy = wind or rocks or fly or extra or storm
#|  if plan and not run:
#|   wait -= speed / 1.15
#|   if wait <= 0:
#|    kind = plan[0]
#|    if too_soon(kind, part, hide, hop, wind or rocks or extra, storm, busy, later) or kind == STORM and hold:
#|     wait = 6
#|    elif BALL <= kind <= CAT and not warn:
#|     warn = True
#|     wait = 24
#|    else:
#|     warn = False
#|     plan.pop(0)
#|     if kind in ALL_HEARTS or BUMP <= kind <= CAT:
#|      wait = send_left(kind, part, plan[0] if plan else 0)
#|     elif kind == BURST:
#|      run = random.randint(90, 115)
#|      gap = min(gap, 9)
#|      sound(400, 500, 600, 700)
#|     elif kind == STORM:
#|      storm[:] = rock_storm(stormy)
#|      stormy = stormy or len(storm)
#|      gap = min(gap, 11)
#|      sound(300, 400, 500, 600, 800, 1000)
#|     else:
#|      wind = 24
#|      wait = 66
#|  elif not (plan or things or floats or later or busy or sad or run):
#|   break
#|  if extra:
#|   extra -= 1
#|   if extra == 0:
#|    wind = 24
#|  if storm and not wind and not fly and gap < 9:
#|   wind, fast = storm.pop(0)
#|   stormy = max(3, stormy - 1)
#|  if wind:
#|   if wind == 24:
#|    tilt = 8
#|    sound(300, 340, 380, 420)
#|   wind -= 1
#|   if wind == 0:
#|    rocks.append([min(74, kid + 6), 0, 1.6])
#|    sound(900, 700, 500)
#|  if fly:
#|   fly -= 1
#|  if bob:
#|   bob -= 1
#|  word = "OUCH!"
#|  wreck = False
#|  if rocks_fly(rocks, hub) and hop < 3 and not safe:
#|   wreck = True
#|  met = bumps_come(speed, hub, hop, safe, angle)
#|  if met == 3:
#|   wreck = True
#|   word = cry()
#|  elif met:
#|   later.append([hub - 5, met == 1])
#|   if met == 2 and not slide:
#|    rolled = True
#|    hop = 0.1
#|    hop_speed = BOUNCE
#|    nod(bike)
#|    sound(420, 640)
#|    hide = 0
#|    gap = min(gap, 12) - 1.5
#|  sunk = he_sinks(min(kid, 60))
#|  if dip and not sunk and not fly:
#|   fly = boing(200)
#|   shown = min(shown, 72)
#|   wind = 0
#|  dip = sunk
#|  for bump in later:
#|   bump[0] += speed
#|  if later and later[0][0] > min(kid, 60) + 9:
#|   if later.pop(0)[1]:
#|    fly = boing(500)
#|    shown = min(shown, 72)
#|    wind = 0
#|   else:
#|    bob = 8
#|    if not (wind or rocks):
#|     extra = 10
#|     wait = max(wait, 84)
#|  if pop_hearts(angle, hop, hub, -1, 0.83 * speed, caught):
#|   if not (hold and full == 4):
#|    full = sum(caught)
#|   good_one(bike)
#|  if again and caught and caught[-1] == 0:
#|   again -= 1
#|   bike[13] = 0
#|   caught.pop()
#|   plan.insert(0, HEART)
#|  if len(caught) == 4 and not floats:
#|   again = 2
#|   if full > 1:
#|    hold = 66 if full == 4 else 48
#|    tally += full == 4
#|    first = True
#|    part = all_done(part)
#|    caught.clear()
#|   else:
#|    sad = 50
#|    sound(400, 300, 200)
#|    free = first
#|    first = not first
#|    if free:
#|     caught[:] = [1] * full
#|     for i in range(4 - full):
#|      plan.insert(0, HEART)
#|    else:
#|     part = min(2, part + 1)
#|     caught.clear()
#|  if hold:
#|   hold -= 1
#|   if hold == 0:
#|    full = sum(caught)
#|  display.fill(0)
#|  road(-scroll)
#|  draw_things()
#|  draw_hearts(None if stormy else full, hold, sad, tally)
#|  arm = 0 if wind > 24 or rocks and (rocks[-1][1] < 4 or wind > 12) else wind
#|  chaser(shown, t * 2 if run else t, arm, fly, -dip if dip else 2 if bob > 2 else 0)
#|  if not warn:
#|   lean_hint(t, bike, angle, -1, 1)
#|  if safe:
#|   safe -= 1
#|  if not safe or t % 4 < 2:
#|   x = hub + SLIDE[slide] - lurch(bike) + trembles(t, angle, hop)
#|   pair_left(x, angle, pedal, hop, close_by(hub, rocks))
#|   if wind or rocks and rocks[-1][1] < 8:
#|    looks_back(x, angle, hop)
#|  draw_rocks(rocks)
#|  if warn:
#|   look_out(int(wait))
#|  if slide:
#|   slide -= 1
#|   dust(hub - 9, 13, 4, 6)
#|  sparkle(bike, hub, -1, t)
#|  if full == 4 and 28 < hold < 38 and not stormy:
#|   score(38 - hold, tally)
#|  show()
#|  why = 0
#|  if gone(bike) or wreck:
#|   why = 1
#|   crash_two(hub, full, -scroll, word)
#|  elif gap <= 0:
#|   why = 2
#|   tells_mom()
#|  elif sad:
#|   sad -= 1
#|   if sad == 0:
#|    why = 3
#|    eye_roll()
#|  if why:
#|   misses += not (why == 3 and free)
#|   if misses == TRIES:
#|    if why < 3:
#|     eye_roll()
#|    walks_away(True)
#|    return False, tally, misses
#|   if hold or why == 3:
#|    hold = 0
#|    full = sum(caught)
#|   fresh_start(plan, later, rocks, storm, stormy, wind, run)
#|   dip = 0
#|   warn = False
#|   wind = tilt = fly = extra = bob = run = hide = 0
#|   gap = 9.0
#|   shown = 72.0
#|   speed = SPEED3
#|   if why < 3:
#|    angle = hop = hop_speed = 0.0
#|    bike = new_bike(5)
#|   safe = 60
#|   wait = max(wait, 80)
#|   t = max(t, 100)
#|   gc.collect()
#| return True, tally, misses
#=
#|def one_pass(n, hearts, tally, earned):
#| length = PASSES[n]
#| slack = length * (100 - UP_TIME) // 100
#| hub = 23.0
#| angle = 0.0
#| bike = new_bike(n, n == 0 and not earned)
#| slide = 0
#| rolled = False
#| over = False
#| trick = 0
#| hat_t = 0
#| pedal = 0.0
#| hop = 0.0
#| hop_speed = 0.0
#| left = length * SPEED
#| need = length * 0.8
#| scroll = 0.0
#| high = 0
#| low = 0
#| sag = 0
#| rest = 60 if n else 90
#| higher = 0
#| sign = 0
#| speed = SPEED
#| hop_show = False
#| prank = 0
#| kid = -22.0
#| rock = None
#| things.clear()
#| next_thing = random.randint(50, 80)
#| holes = 0
#| t = 0
#| gc.collect()
#| while True:
#|  t += 1
#|  angle = balance(bike, angle, hop, R, L)
#|  speed = ride_speed(speed, angle, SPEED)
#|  press = jump(bike) and hop == 0
#|  if press:
#|   bike[5] = 0
#|  if press and not bike[1]:
#|   pop_up(bike)
#|  elif press:
#|   hop_speed = HOP
#|   rolled = False
#|   hop = 0.1
#|   took_off(bike)
#|   over = n == 3 and not trick and any(q[1] == HOLE and -14 < q[0] - hub < 26 for q in things)
#|  if hop > 0:
#|   hop += hop_speed
#|   hop_speed -= 0.12 if over and bike[18] else 0.2
#|   if trick == 1:
#|    bike[0] = GOOD
#|    bike[3] = bike[10] = 0
#|   if over and bike[18] > 1:
#|    over = False
#|    trick = 1
#|    scroll, left = superman(bike, hub, hop, scroll, left, tally, n)
#|    hop = 6.0
#|    hop_speed = 0.0
#|    angle = 10.0
#|   if hop <= 0:
#|    hop = 0
#|    slide = 0 if rolled else on_bump(hub)
#|    if slide:
#|     tip(bike)
#|    if trick == 1:
#|     trick = 2
#|     slide = 0
#|     wow()
#|     bike[0] = GOOD
#|     bike[12] = ON_A_ROLL
#|  elif bike[1]:
#|   pedal += 0.25
#|  scroll += speed
#|  left -= speed
#|  left = max(left, 90) if high < need else min(left, 60)
#|  gx = 50 + left
#|  clear = n == 3 and prank < 200 and (prank or holes > 1 and left < 380)
#|  if n > 0 and left > 86 and not clear:
#|   next_thing -= 1
#|   if next_thing <= 0:
#|    next_thing = random.randint(52, 80) if n == 3 else random.randint(75, 120)
#|    kind = BUMP
#|    if n > 1 and (holes == 0 or random.randint(0, 2)):
#|     kind = HOLE
#|     holes += 1
#|     hop_show = hint(HOP_HINT)
#|    things.append([92.0 if kind == HOLE else 76.0, kind])
#|  wreck = hit = False
#|  if n == 3:
#|   if prank == 0 and clear and bike[1] and hop == 0 and not any(q[0] > -16 for q in things):
#|    prank = 1
#|    brat = pictures("BRAT")
#|   if prank:
#|    hub += ((36 if prank < 96 else 23) - hub) * 0.08
#|  if 0 < prank < 200:
#|   if prank != 33 or bike[1] and hop == 0:
#|    prank += 1
#|   if prank == 34:
#|    sound(300, 340, 380, 420)
#|   elif prank == 58:
#|    rock = [kid + 16, 0]
#|    sound(900, 700, 500)
#|   kid += max(-1.1, min(1.4, (2 if prank < 72 else -24) - kid))
#|   if rock:
#|    rock[0] += 1.9
#|    rock[1] += 1
#|    hit = hub - 3 <= rock[0] <= hub + 1 and hop < 3
#|    if rock[0] > 73:
#|     rock = None
#|   elif prank > 80 and kid < -20:
#|    prank = 200
#|    brat = None
#|  for thing in things:
#|   old = thing[0]
#|   thing[0] = old - speed
#|   if hop > 0 or slide:
#|    continue
#|   if thing[1] == BUMP:
#|    if old - 5 >= hub > thing[0] - 5:
#|     hop = 0.1
#|     hop_speed = BOUNCE
#|     rolled = True
#|     nod(bike)
#|     hat_t = 19
#|     rest = t + 45
#|     sound(420, 640)
#|   elif old + 4 <= hub <= old + 11:
#|    wreck = True
#|   elif angle < 5 and old + 4 <= hub + 17 <= old + 11:
#|    wreck = True
#|  if things and things[0][0] < -30:
#|   things.pop(0)
#|  if angle >= HIGH:
#|   high += 0.5 + (angle - HIGH) * 0.055
#|   sag = 0
#|   if low > 0 and t % 4 == 0:
#|    low -= 1
#|  elif t > rest:
#|   low += 1
#|   sag += 1
#|   if low > slack and sag > 40 or low > slack * 2:
#|    eye_roll()
#|    return False, tally, True
#|  display.fill(0)
#|  road(scroll)
#|  earned_hearts(tally, 0 if earned else min(5, int(high * 6 / need)))
#|  girl(n, gx, t)
#|  draw_things()
#|  if 0 < prank < 200:
#|   if 33 < prank < 62:
#|    put(brat[4], int(kid) - 4, 14)
#|   else:
#|    put(brat[(t // 3) % 4], int(kid), 14)
#|   if rock:
#|    k = rock[1]
#|    put(brat[5], int(rock[0]) - 2, 12 + k * k * 19 // 81 if k < 9 else 31 - (0, 2, 3, 3, 2, 0)[k % 6])
#|  back = int(hub) - SLIDE[slide] + lurch(bike)
#|  if slide:
#|   slide -= 1
#|   dust(back - 4, 13, 4, 6)
#|  if hat_t:
#|   hat_t -= 1
#|   ride_bare(back, angle, pedal, hop, 7 * hat_t * (19 - hat_t) // 90)
#|  else:
#|   ride(back + trembles(t, angle, hop), angle, pedal, hop)
#|  if angle > 5 and hop == 0 and t % 2:
#|   for i in range(3):
#|    display.setPixel(int(hub) - 7 - random.randint(0, 6), 34 - random.randint(0, 5), 1)
#|  if not bike[1] and hop == 0:
#|   higher = 14
#|  if higher:
#|   higher -= 1
#|   if not sign:
#|    sign = 1 if hint(A_HINT) else 2
#|  else:
#|   sign = 0
#|  if hop_show and hop == 0 and things and things[-1][1] == HOLE and 76 > things[-1][0] > hub:
#|   say_hop()
#|  elif 33 < prank < 58:
#|   display.drawFilledRectangle(62, 9, 3, 11, 1)
#|   display.drawFilledRectangle(62, 22, 3, 3, 1)
#|  elif sign and gx > 78:
#|   if sign == 1:
#|    warn_a(t)
#|   else:
#|    pop_it_now()
#|  else:
#|   lean_hint(t, bike, angle, 1, 62)
#|  sparkle(bike, hub, 1, t)
#|  show()
#|  if wreck:
#|   sound(160, 120, 100)
#|   for i in range(5):
#|    display.fill(0)
#|    road(scroll)
#|    draw_things()
#|    earned_hearts(tally)
#|    girl(n, gx, t)
#|    ride(int(hub), max(0, angle - i * 6), pedal, -2 if i else -1)
#|    show()
#|   crash(n, int(hub), gx, hearts, tally, scroll, True)
#|   return False, tally, False
#|  if gone(bike) or hit:
#|   crash(n, int(hub), gx, hearts, tally, scroll)
#|   return False, tally, False
#|  if gx <= hub + 27:
#|   break
#| sound(1200, 1500)
#| if not earned:
#|  tally += 1
#| for t in range((66, 72, 82, 124)[n]):
#|  angle = max(0, angle - 3)
#|  hop = max(0, hop - 2)
#|  display.fill(0)
#|  road(scroll)
#|  draw_things()
#|  new = not earned and t < 4
#|  if n < 3 or t < 34:
#|   earned_hearts(tally - new, 4 * new)
#|  girl(n, gx, t, 0 if n == 0 and t < 10 else 1 if n < 3 or tally >= NEED else 2 if t > 60 else 0)
#|  up = min(5, (t - 24) // 2, (62 - t) // 2) if n == 2 else 0
#|  if up > 0:
#|   x = int(hub)
#|   ride_bare(x, 0, pedal, 0, up)
#|   display.drawLine(x + 3, 17, x + 8, 15 - up // 2, 1)
#|   display.drawLine(x + 8, 15 - up // 2, x + 5, 9 - up, 1)
#|  else:
#|   ride(int(hub), angle, pedal, hop)
#|  for i in range(0 if n == 3 and 58 < t < 99 else n + 1):
#|   y = 10 - ((t + i * 7) % 18) // 4
#|   put(H_SMALL, int(gx) - 1 + i * 6 - 4, y)
#|  if n == 3 and t > 33:
#|   count_up(t - 34, tally)
#|  if not earned and 3 < t < 11:
#|   burst(35 + tally * 8, 4, t - 4)
#|   if t == 4:
#|    sound(1500, 2000)
#|  show()
#| wipe()
#| return True, tally, True
#=
#|def ride_two(tally):
#| misses = 0
#| course = ride_plan()
#| things.clear()
#| floats.clear()
#| cat[0] = 0
#| caught = []
#| part = 0
#| full = 0
#| free = False
#| again = 2
#| first = True
#| hold = 0
#| sad = 0
#| bike = new_bike(4, True)
#| speed = SPEED2
#| dog = [None, 0, 0, 0, 0, False, 0, 0]
#| over = False
#| bounced = False
#| slide = 0
#| slip = False
#| hop_show = False
#| hub = 32.0
#| angle = pedal = hop = hop_speed = scroll = 0.0
#| hat_t = t = 0
#| warn = 0
#| wait = 95
#| safe = 0
#| shop = None
#| gc.collect()
#| while True:
#|  t += 1
#|  angle = balance(bike, angle, hop, R, L)
#|  speed = ride_speed(speed, angle, SPEED2)
#|  press = jump(bike) and hop == 0
#|  if press:
#|   bike[5] = 0
#|  if press and not bike[1]:
#|   pop_up(bike)
#|  elif press:
#|   hop_speed = HOP2
#|   hop = 0.1
#|   slip = any(q[1] == HOLE and -14 < q[0] - hub < 30 for q in things)
#|   bounced = False
#|   took_off(bike)
#|   over = dog[0] is not None and 0 < dog[7] < 3
#|  if hop > 0:
#|   hop += hop_speed
#|   hop_speed = falls(bike, over, hop_speed)
#|   if over and bike[18] > 1:
#|    over = slip = False
#|    hop, hop_speed, angle = secret("FETCH", bike)
#|    bounced = True
#|    dog[:] = 2.0, 0, 9, 0, 300, False, 0, 4
#|    while CHASE in course:
#|     course.remove(CHASE)
#|   if hop <= 0:
#|    hop = 0
#|    slide = 0 if bounced else on_bump(hub)
#|    if slide:
#|     tip(bike)
#|    if slip:
#|     slip = False
#|  elif bike[1]:
#|   pedal += 0.2
#|  scroll += speed
#|  wreck = False
#|  if course and dog[0] is None:
#|   wait -= speed / SPEED2
#|   if wait <= 0:
#|    kind = course[0]
#|    if kind == CHASE and (things or floats or hop):
#|     wait = 6
#|    elif kind in (BALL, SKATE) and warn == 0:
#|     warn = 26
#|     hop_show = hint(HOP_HINT)
#|    elif warn > 1:
#|     warn -= 1
#|    else:
#|     warn = 0
#|     course.pop(0)
#|     wait = send(kind, part, course[0] if course else 0, dog)
#|     if kind in (HOLE, PAIR):
#|      hop_show = hint(HOP_HINT)
#|  elif not course and not things and not floats and shop is None and not sad and not hold and dog[0] is None:
#|   shop = 90.0
#|  if shop is not None:
#|   shop -= speed
#|  word = "OUCH!"
#|  hub += ((42 if dog[0] is not None else 32) - hub) * 0.06
#|  woof = dog_runs(dog, speed, hub, safe or not course and dog[0] is None, hop)
#|  if woof == 1:
#|   wreck = True
#|   word = "WOOF!"
#|  elif woof:
#|   course.insert(0, CHASE)
#|  for thing in things:
#|   old = thing[0]
#|   kind = thing[1]
#|   if kind == CAT:
#|    cat_moves(thing)
#|   else:
#|    thing[0] = old - speed - ROLL[kind]
#|   x = thing[0]
#|   if kind >= BALL:
#|    a, b, tall = TRIP[kind]
#|    if kind == BALL:
#|     tall += ball_height(x) / 3
#|    if x + a <= hub + 1 and x + b >= hub - 1 and hop < tall and not safe:
#|     wreck = True
#|     word = {DOG: "WOOF!", CAT: "MEOW!"}.get(kind, word)
#|   elif hop > 0 or safe:
#|    continue
#|   elif kind == BUMP:
#|    if not slide and old - 5 >= hub > x - 5:
#|     hop = 0.1
#|     hop_speed = BOUNCE
#|     bounced = True
#|     nod(bike)
#|     hat_t = 19
#|     sound(420, 640)
#|   elif old + 3 <= hub <= old + 12:
#|    wreck = True
#|   elif angle < 5 and old + 3 <= hub + 17 <= old + 12:
#|    wreck = True
#|  if things and things[0][0] < -34:
#|   things.pop(0)
#|  if pop_hearts(angle, hop, hub, 1, speed, caught):
#|   if not (hold and full == 4):
#|    full = sum(caught)
#|   good_one(bike)
#|  if again and caught and caught[-1] == 0:
#|   again -= 1
#|   bike[13] = 0
#|   caught.pop()
#|   course.insert(1 if course and course[0] == DOG else 0, HEART)
#|  if len(caught) == 4 and not floats:
#|   again = 2
#|   if full > 1:
#|    hold = 66 if full == 4 else 48
#|    tally += full == 4
#|    first = True
#|    part = all_done(part)
#|    caught.clear()
#|   else:
#|    sad = 50
#|    sound(400, 300, 200)
#|    free = first
#|    first = False
#|    if free:
#|     caught[:] = [1] * full
#|     for i in range(4 - full):
#|      course.insert(0, HEART)
#|    else:
#|     first = True
#|     part = min(2, part + 1)
#|     caught.clear()
#|  if sad > 1:
#|   sad -= 1
#|  elif sad and hop == 0 and not wreck:
#|   sad = 0
#|   eye_roll()
#|   misses += not free
#|   if misses == TRIES:
#|    walk_home()
#|    return False, tally
#|   hold = 0
#|   full = sum(caught)
#|   safe = 45
#|  if hold:
#|   hold -= 1
#|   if hold == 0:
#|    full = sum(caught)
#|  display.fill(0)
#|  road(scroll)
#|  draw_things()
#|  draw_hearts(full if shop is None or shop > 74 else None, hold, sad, tally)
#|  if shop is not None:
#|   put(SHOP, shop, 0)
#|  if dog[0] is not None:
#|   draw_dog(dog, hub, t)
#|  if hat_t:
#|   hat_t -= 1
#|  if safe:
#|   safe -= 1
#|  if not safe or t % 4 < 2:
#|   shake = trembles(t, angle, hop)
#|   back = int(hub) - SLIDE[slide] + lurch(bike)
#|   pair(back + shake, angle, pedal, hop, 7 * hat_t * (19 - hat_t) // 90 - int(hop) + 4 if 0 < hat_t < 16 else 0)
#|  if slide:
#|   slide -= 1
#|   dust(int(hub) - 4, 13, 4, 6)
#|  elif angle > 5 and hop == 0 and t % 2:
#|   dust(int(hub) - 14, 6, 5, 3)
#|  ahead = things and things[-1][1] != CAT and things[-1][0] > hub + 20
#|  if hop_show and (warn or ahead and things[-1][1] != BUMP and hop == 0):
#|   say_hop()
#|  elif warn:
#|   y = 9 + max(0, 2 * warn - 46)
#|   display.drawFilledRectangle(62, y, 3, 11, 1)
#|   display.drawFilledRectangle(62, y + 13, 3, 3, 1)
#|  else:
#|   lean_hint(t, bike, angle, 1, 62)
#|  sparkle(bike, hub, 1, t)
#|  show()
#|  if gone(bike) or wreck:
#|   not_reached(course)
#|   misses += 1
#|   if hold:
#|    hold = 0
#|    full = sum(caught)
#|   if wreck and things_are_low(things, hub):
#|    drop_wheel(hub, full, scroll, angle, pedal)
#|   crash_two(int(hub), full, scroll, word)
#|   if misses == TRIES:
#|    walk_home()
#|    return False, tally
#|   things.clear()
#|   angle = hop = hop_speed = 0.0
#|   bike = new_bike(4)
#|   warn = 0
#|   hat_t = 0
#|   slip = False
#|   if dog[0] is not None and dog[7] == 0 and dog[6] > 1 and dog[2] < 3:
#|    course.insert(0, CHASE)
#|   dog[0] = None
#|   dog[4] = 300
#|   speed = SPEED2
#|   hub = 32.0
#|   safe = 45
#|   wait = max(wait, 80)
#|   t = max(t, 100)
#|   gc.collect()
#|  if shop is not None and shop <= hub + 23:
#|   break
#| roll_in(shop, hub, scroll, angle, pedal, hop)
#| return True, tally
#|for one in load('BIG'):
#| globals()[one[5]] = one[:3]
#=
#|CAP_AT = ((-5, -24), (-5, -24), (-5, -24), (-6, -25))
#|DUO_CAP = ((-10, -23), (-11, -23), (-11, -22), (-12, -21), (-13, -21), (-15, -20), (-17, -18), (-19, -17), (-20, -15))
#|HUB_Y = 30
#|queue = []
#|hints = [0, 0, 0]
#|A_HINT, B_HINT, HOP_HINT = 0, 1, 2
#|floats = []
#|breeze = 0
#|poses = bare = None
#|edges = {}
#|AG_WIDE = (b'\xfe\xffcccc\xff\xfe\x00\x00\xfe\xff\x03\x03cc\xe7\xe6\x07\x07\x00\x00\x00\x00\x07\x07\x00\x00\x03\x07\x06\x06\x06\x06\x07\x03', 18, 11)
#|IN_WIDE = (b'\x03\xff\xff\x03\x00\x00\xff\xff\x1e8\xe0\xc0\xff\xff\x06\x07\x07\x06\x00\x00\x07\x07\x00\x00\x00\x03\x07\x07', 14, 11)
#=
#|GET_WIDE = (b'\xfe\xff\x03\x03cc\xe7\xe6\x00\xff\xffcccc\x03\x00\x03\x03\x03\xff\xff\x03\x03\x03\x03\x07\x06\x06\x06\x06\x07\x03\x00\x07\x07\x06\x06\x06\x06\x06\x00\x00\x00\x00\x07\x07\x00\x00\x00', 25, 11)
#|BLACK = bytes(180)
#|LETTERS = "ABCDEFGHIKLMNOPRSTUWY0123456789!/"
#|WIDE = b'\x06\x06\x06\x06\x06\x06\x06\x06\x04\x06\x06\x07\x06\x06\x06\x06\x06\x06\x06\x07\x06\x06\x04\x06\x06\x06\x06\x06\x06\x06\x06\x02\x06'
#|DIGITS = b">AAA>\x00B\x7f@\x00BaQIF!AEK1\x18\x14\x12\x7f\x10'EEE9<JII0\x01q\t\x05\x036III6\x06II)\x1e"
#=
#|ST, RT, AG, IN = (b'FOIIy1\x00\x00\x01\x01\x7f\x7f\x01\x01', 14, 7), (b'\x7f\x7f\x199oF\x00\x00\x01\x01\x7f\x7f\x01\x01', 14, 7), (b'~\x7f\x11\x11\x7f~\x00\x00>\x7fAQs2', 14, 7), (b'A\x7f\x7fA\x00\x00\x7f\x7f\x0c\x18\x7f\x7f', 12, 7)
#|RIGHT = (b'\xff\xfe\xfc\xf8\xf0\xe0\xc0\x80\x7f?\x1f\x0f\x07\x03\x01\x00', 8, 15)
#|LEFT = (b'\x80\xc0\xe0\xf0\xf8\xfc\xfe\xff\x00\x01\x03\x07\x0f\x1f?\x7f', 8, 15)
#|POP_BIG = (b'\xff\xff\xc3\xc3\xc3\xff~\x00\xfe\xff\x03\x03\x03\xff\xfe\x00\xff\xff\xc3\xc3\xc3\xff~\x0f\x0f\x00\x00\x00\x00\x00\x00\x07\x0f\x0c\x0c\x0c\x0f\x07\x00\x0f\x0f\x00\x00\x00\x00\x00', 23, 12)
#=
#|IT_BIG = (b'\x03\x03\xff\xff\x03\x03\x00\x03\x03\x03\xff\xff\x03\x03\x03\x0c\x0c\x0f\x0f\x0c\x0c\x00\x00\x00\x00\x0f\x0f\x00\x00\x00', 15, 12)
#|ARROW = (bytes((4, 6, 127, 6, 4)), 5, 7)
#|SPARK = ((10, 0), (9, 5), (5, 9), (0, 10), (-5, 9), (-9, 5),
#|  (-10, 0), (-9, -5), (-5, -9), (0, -10), (5, -9), (9, -5))
#|ANGLES = (0, 8, 16, 24, 32, 40, 48, 56, 64, 74)
#|WAVE = None
#|TUMBLE = pictures("TUMBLE")
#|things = []
#|BUMP, HOLE, BALL, SKATE, DOG, CAT = range(6)
#|FLAT = (b'>cAIq\xe3>\x00\x00\x00\xc0 \x10\x08\x08\x08|\x92\x11\x11\x11a\x81\x82|\x00\x00\x00\x00\x00\x00\x00\x03\x1c\x16\x05\x04\x08\x08\x08\x18\x18\x10\x10\x11\x11\x19\x19\x19\x19\x1e\x18', 26, 13)
#=
#|A_SMALL = (b'\xfc\xfegccg\xfe\xfc\x07\x07\x00\x00\x00\x00\x07\x07', 8, 11)
#|HEART = -1
#|LOWH = -3
#|JUMPH = -4
#|CHASE = -5
#|STORM = -7
#|BURST = -6
#|ALL_HEARTS = (HEART, LOWH, JUMPH)
#|PAIR = -2
#|cat = [0, 0, 0.0]
#|HOPS = (0, 2, 3, 3, 2, 0, 0, 0)
#|ROLL = (0, 0, 0.7, 0.9, 0.7, 0.8)
#|TRIP = ((0, 0, 0), (0, 0, 0), (-2, 2, 4), (2, 11, 3), (2, 10, 4), (2, 11, 4))
#|ROCKS = 9
#=
#|def balance(bike, angle, hop, ahead, behind):
#| bike[6] = 14 if hop else max(0, bike[6] - 1)
#| f = ahead.justPressed()
#| b = behind.justPressed()
#| up = U.justPressed()
#| b = up or b
#| d = D.justPressed()
#| if bike[2]:
#|  bike[2] -= 1
#|  if bike[2] > 14:
#|   return max(0, angle - 1)
#|  return angle + (bike[0] - angle) * 0.25
#| if not bike[1]:
#|  return max(0, angle - 2)
#| aim = bike[0]
#| bike[8] = max(0, bike[8] - 1)
#| if hop == 0 < bike[17]:
#|  if bike[16] == 1:
#|   aim -= LAND[bike[7]]
#|  elif bike[16] == 2:
#|   tip(bike)
#|   aim = 48
#|  bike[16] = 0
#| elif 0 < hop < bike[17] and bike[16]:
#|  aim += -0.8 if bike[16] == 1 else 0.8
#|  if b if bike[16] == 1 else f:
#|   bike[16] = 0
#|   bike[8] = 9
#|   aim += 5 if aim < GOOD else -5
#| bike[17] = hop
#| if hop and (f or b or d):
#|  bike[18] += up
#|  if bike[18] > 1:
#|   bike[9] = 1 if b else -1
#|   f = b = d = False
#| if f or b or d:
#|  way = 1 if b and aim <= TOO_HIGH else -1
#|  other = (ahead.pressed() or D.pressed()) if way > 0 else (behind.pressed() or U.pressed())
#|  if bike[8] < 6 or way != bike[9] and not other:
#|   bike[8] = 9
#|   aim += way * random.randint(*TAP) * (1.2 if bike[7] > 3 else 1)
#|   bike[9] = way
#|   bike[10] = 0
#|   bike[11] = RAMP[0] + random.random() * (RAMP[1] - RAMP[0])
#| if ahead.pressed() or behind.pressed() or U.pressed() or D.pressed():
#|  bike[10] += 1
#|  want = 1 if (behind.pressed() or U.pressed()) and not (ahead.pressed() or D.pressed()) else -1
#|  if bike[10] > 6 and not (hop and bike[18] > 1) and (want == bike[9] or aim > 40):
#|   aim += bike[9] * bike[11] * (0.6 + random.random() * 0.8)
#|   bike[11] = min(1.8, bike[11] * FASTER)
#| else:
#|  bike[10] = 0
#| if aim > TOO_HIGH:
#|  aim = min(TIPPED, aim + 0.25)
#|  bike[3] += 1
#| else:
#|  bike[3] = 0
#|  if hop == 0:
#|   if bike[12]:
#|    aim -= 0.08
#|   elif aim > 39:
#|    aim += (aim - 38) * SLIPPERY[bike[7]]
#|   else:
#|    aim -= PULL[bike[7]] * (3 if bike[15] else 1 if aim > 15 else 1.6)
#|    bike[15] = max(0, bike[15] - 1)
#|   bike[4] -= bike[12] == 0
#| bike[0] = max(0, aim)
#| if bike[4] <= 0:
#|  if random.randint(0, 1):
#|   tip(bike)
#|  else:
#|   bike[15] = 32
#|   bike[4] = random.randint(*SLIP_TIME[bike[7]])
#|   sound(420, 320, 240)
#| if angle < 6:
#|  bike[1] = False
#|  bike[13] = 0
#| bike[12] = max(0, bike[12] - 1)
#| if bike[7] < 4:
#|  if aim < TOO_LOW - 3 or aim > TOO_HIGH:
#|   bike[14] = True
#|  elif bike[14] and 29 < angle < 43:
#|   bike[14] = False
#|   good_one(bike)
#| now = angle + (aim - angle) * 0.14
#| bike[19] = bike[19] + 1 if aim > TOO_HIGH and now > 44 else 0
#| if bike[19] == SHAKE_FIRST + 1:
#|  sound(300, 380, 480)
#| return now
#=
#|def board(first=True):
#| hub = 50
#| seats = pictures("BOARD")
#| def scene(n):
#|  display.fill(0)
#|  road()
#|  p = seats[n]
#|  put(p, hub + p[3], HUB_Y + p[4])
#| things.clear()
#| A.justPressed()
#| for i in range(64):
#|  display.fill(0)
#|  road()
#|  put(SEAT4, hub - 7, 4)
#|  put(GW1 if (i // 4) % 2 and i < 54 else GW0, min(18, i * 6 // 10 - 14), 10)
#|  show()
#|  if A.justPressed():
#|   break
#| for i in range(18):
#|  scene(0)
#|  show()
#| for i in range(14):
#|  scene(1)
#|  put(HAT, hub + 2 - i, max(0, 3 - i // 2) if i < 8 else i // 4)
#|  show()
#| t = 0
#| A.justPressed()
#| while first and t < 96:
#|  scene(2)
#|  if t < 20:
#|   put(KIDS[(t // 3) % 4], t - 20, 14)
#|  else:
#|   put(KIDYELL, 0, 14 - HOPS[t % 8])
#|  if 20 < t < 54:
#|   say("MOM", 1, 17)
#|   say("SAID", 13, 15)
#|  elif t >= 54:
#|   say("TAKE", 1, 14)
#|   say("ME", 13, 21)
#|  show()
#|  t += 1
#|  if A.justPressed():
#|   break
#| t = 0
#| while True:
#|  scene(2)
#|  if first:
#|   put(KID0, 0, 14)
#|  say("POP IT", 1, 2)
#|  if t % 24 < 17:
#|   outlined(BIG_A, 24, 18, 2)
#|  show()
#|  t += 1
#|  if A.justPressed():
#|   break
#| sound(900, 900, 1400, 1800)
#| for n, hold in ((3, 8), (4, 5), (5, 8)):
#|  for i in range(hold):
#|   scene(n)
#|   if first:
#|    put(KID0, 0, 14)
#|   for x, y in ((37, 3), (35, 6), (49, 2)):
#|    display.setPixel(x, y, 1)
#|   show()
#| away = 0
#| for i in range(44):
#|  display.fill(0)
#|  road()
#|  away += min(3, i // 5)
#|  p = seats[(5, 6, 5, 7)[(i // 4) % 4]]
#|  if away < 60:
#|   put(p, hub + p[3] + away, HUB_Y + p[4])
#|  if first:
#|   put(KIDYELL, 0, 14 - HOPS[i % 8])
#|   if i > 10:
#|    say("HEY!!", 1, 23)
#|  show()
#|  if not first and i > 24:
#|   break
#| wipe()
#=
#|def ice_cream():
#| eat = pictures("EAT")
#| A.justPressed()
#| U.justPressed()
#| ups = 0
#| for t in range(130):
#|  display.fill(0)
#|  display.drawLine(0, 35, 71, 35, 1)
#|  put(SHOP, 0, 0)
#|  put(eat[(t // 14) % 2], 26, 8)
#|  for i in range(3):
#|   k = (t // 2 + i * 6) % 18
#|   y = 12 - k
#|   if y > -5:
#|    put(H_SMALL, 45 + (k // 4) % 2, y)
#|  show()
#|  ups += U.justPressed()
#|  if ups > 1:
#|   display.fill(0)
#|   flipbook("ADMIRE")
#|   break
#|  if A.justPressed():
#|   break
#| wipe()
#| A.justPressed()
#| for t in range(120):
#|  display.fill(0)
#|  road()
#|  put(SHOP, 46, 0)
#|  if t < 24:
#|   put(KIDS[(t // 3) % 4], t - 20, 14)
#|  else:
#|   put(KIDYELL, 4, 14 - HOPS[t % 8] if t > 28 else 14)
#|  if t > 28:
#|   if t < 66:
#|    say("I WANT", 1, 6)
#|   else:
#|    display.drawFilledRectangle(0, 0, 72, 13, 0)
#|    say("ICE CREAM!", 1)
#|  show()
#|  if A.justPressed():
#|   break
#| x = 84.0
#| cam = 0
#| for t in range(124):
#|  x -= 1.9
#|  if x < 28 and t < 88:
#|   cam += 28 - x
#|   x = 28.0
#|  display.fill(0)
#|  road(-cam)
#|  if cam < 26:
#|   put(SHOP, 46 + cam, 0)
#|  kid = min(50, 4 + cam)
#|  if t > 88:
#|   kid -= (t - 88) * 17 // 10
#|  if cam < 14:
#|   put(KID0, kid, 14)
#|  else:
#|   put_flip(KIDS[(t // 3) % 4], kid, 14)
#|  pair_left(x, min(34, t * 1.2), t / 3)
#|  show()
#| wipe()
#=
#|def dog_runs(dog, speed, hub, safe, hop):
#| dog[4] = max(0, dog[4] - 1)
#| if dog[0] is not None:
#|  dog[1] -= 1
#|  do = dog[7]
#|  if do != 2 and dog[0] > hub - 21:
#|   dog[0] -= 4
#|  elif do == 4:
#|   dog[0] -= speed * 0.7
#|   if dog[0] < -13:
#|    dog[0] = None
#|    dog[4] = 300
#|  elif do == 2:
#|   dog[0] = min(hub - 9, dog[0] + 4.5)
#|   if dog[0] + 16 >= hub - 3 and hop < 3 and not safe:
#|    things.append([dog[0], DOG])
#|    return 1
#|  else:
#|   dog[0] += (hub - (37 if do == 1 else 31) - dog[0]) * (0.08 if do == 0 else 0.2)
#|  if dog[1] <= 0 and do < 4:
#|   if do == 0 and hop > 0:
#|    pass
#|   elif do == 0:
#|    dog[7] = 1
#|    dog[1] = WIND_UP
#|    sound(500, 250, 60, 500, 250)
#|   elif do == 1:
#|    dog[7] = 2
#|    dog[1] = 7
#|    sound(700, 1000, 1300)
#|   elif do == 2:
#|    dog[6] -= 1
#|    dog[7] = 0 if dog[6] else 4
#|    dog[1] = random.randint(28, 85)
#|    if dog[7]:
#|     sound(200, 150, 60, 900, 1300)
#| elif dog[5] and speed < 0.95 and hop == 0 and not safe and dog[4] == 0 and dog[2] < 3:
#|  dog[3] += 1
#|  if dog[3] > 100:
#|   dog[3] = 0
#|   return 2
#| else:
#|  dog[3] = max(0, dog[3] - 1)
#| return 0
#=
#|def draw_things():
#| for real, kind in things:
#|  x = int(real)
#|  if kind == BUMP:
#|   display.drawLine(x - 3, 35, x + 3, 35, 0)
#|   display.drawLine(x - 1, 32, x + 1, 32, 1)
#|   for side in (-1, 1):
#|    display.setPixel(x + 2 * side, 33, 1)
#|    display.setPixel(x + 3 * side, 34, 1)
#|  elif kind == HOLE:
#|   display.drawFilledRectangle(x, 35, 16, 5, 0)
#|   display.drawLine(x - 1, 35, x + 3, 39, 1)
#|   display.drawLine(x + 3, 39, x + 12, 39, 1)
#|   display.drawLine(x + 12, 39, x + 16, 35, 1)
#|  elif kind == BALL:
#|   put(BALLS[(-x // 3) % 4], x - 2, 30 - int(ball_height(real)))
#|  elif kind == SKATE:
#|   put(SKATES[x & 1], x, 30)
#|  elif kind == DOG:
#|   step = (x // 4) % 2
#|   (put_flip if cat[0] == 2 else put)(DOGS[step], x, 26 - (1 - step))
#|  else:
#|   step = 1 if cat[0] in (1, 3) else (x // 4) % 2
#|   y = 25 - (1 - step)
#|   if cat[0] == 2:
#|    put_flip(CATS[step], x, y)
#|   else:
#|    put(CATS[step], x, y)
#|   bee = int(cat[2])
#|   put(BEE1 if (cat[1] // 2) % 2 else BEE0, bee, 11 + (0, 1, 2, 1)[(bee // 2) % 4])
#=
#|def her_house():
#| for t in range(140):
#|  display.fill(0)
#|  road(-min(t, 40) * 1.2)
#|  put(MAILBOX, min(1, t * 1.2 - 47), 26)
#|  if t < 76:
#|   chaser(57 - min(7, max(0, t - 36)), min(t, 40), 1 if 44 < t < 60 else 0)
#|  elif t < 92:
#|   chaser(50, 0)
#|  else:
#|   put_flip(KIDFLY0, 47, 14)
#|   for i in range(3):
#|    n = (t // 3 + i * 4) % 12
#|    x, y = SPARK[n]
#|    display.drawFilledRectangle(58 + x, 13 + y // 4, 2, 2, 1)
#|  pair_left(33 - min(5, t // 8), max(0, 34 - t), min(t, 40) / 3)
#|  if t == 60:
#|   sound(900, 700, 500)
#|  if 60 <= t < 76:
#|   n = t - 60
#|   put(ROCK, 56 - n * 3.5, 14 - n * (15 - n) * 0.5 + n * 0.7)
#|   if n == 14:
#|    sound(2000, 2000)
#|  elif 76 <= t < 92:
#|   n = t - 76
#|   put(ROCK, 4 + n * 3.5, 23 - n * (16 - n) * 0.5 - n * 0.8)
#|  elif t == 92:
#|   sound(300, 200, 150, 100)
#|  if t > 91:
#|   say("BONK!", 1, 41)
#|  show()
#| wipe()
#=
#|def title(tests):
#| logo = pictures("LOGO")
#| t = 0
#| A.justPressed()
#| while True:
#|  display.fill(0)
#|  for p in logo:
#|   put(p, 0, p[4] - 1)
#|  if t < 40:
#|   put(WHEELS[(t // 2) % 4], 11, 18)
#|  elif t < 44:
#|   put(WHEELBIG, 10, 17)
#|  elif t < 49:
#|   if t == 44:
#|    sound(900, 1800)
#|   burst(17, 24, t - 44)
#|   if t > 45:
#|    put(O_SMALL if t < 47 else O_BIG, 13 if t < 47 else 11, 20 if t < 47 else 18)
#|  else:
#|   beat = (t - 49) % 40
#|   if beat in (12, 13, 14, 18, 19, 20):
#|    put(O_BIG, 11, 18)
#|   else:
#|    put(O_HEART, 12, 19)
#|  if t > 55:
#|   outlined(ST, 14, 33)
#|   outlined(RT, 44, 33)
#|   if t % 24 < 17:
#|    outlined(A_SMALL, 32, 29)
#|  show()
#|  t += 1
#|  if A.justPressed():
#|   return 1
#|  if tests and R.justPressed():
#|   return 2
#|  if tests and D.justPressed():
#|   return 3
#|  if B.justPressed():
#|   thumby.reset()
#=
#|def send(kind, part, after, dog):
#| wait = random.randint(58, 74)
#| heart_next = after in ALL_HEARTS
#| if kind in ALL_HEARTS:
#|  floats.append([76.0, heart_at(kind, part), 0, kind])
#|  return random.randint(40, 58) + (20 if heart_next else 0)
#| if kind == CHASE:
#|  dog[:3] = -16.0, random.randint(45, 80), dog[2] + 1
#|  dog[6:] = random.randint(2, 3), 0
#|  sound(300, 180, 320, 180, 340, 180)
#|  return 34
#| if kind == PAIR:
#|  things.append([92.0, HOLE])
#|  things.append([138.0, HOLE])
#|  wait = 116
#| else:
#|  things.append([92.0 if kind == HOLE else 76.0, kind])
#| if kind == HOLE:
#|  wait = max(wait, 78)
#| if heart_next:
#|  wait += 40 if after == JUMPH else 22
#| if kind == BALL and after == DOG:
#|  wait = 36
#| if kind == DOG:
#|  dog[5] = True
#|  cat[0] = 0
#| if kind == CAT:
#|  cat[:] = 0, 0, 60.0
#|  wait = 122
#| return wait
#|def girl(n, x, t, mood=0):
#| x = int(x)
#| if x > 80:
#|  return
#| y = 11
#| box = x + 18
#| if mood == 2:
#|  g = G_SHRUG
#| elif mood == 3:
#|  g = G_COVER
#| elif n == 0 and mood == 0:
#|  g = G_LOOK1 if (t // 8) % 2 else G_LOOK0
#|  box = x + 12
#| elif mood == 1 and n < 3:
#|  if n == 0:
#|   g = G_HIP if t > 16 else G_STAND
#|  elif n == 1:
#|   g = G_WOW if t > 8 else G_STAND
#|   if 8 < t < 24:
#|    y -= (0, 1, 2, 2, 1, 0, 0, 0)[(t - 8) // 2]
#|  else:
#|   g = G_CLAP1 if (t // 3) % 2 else G_CLAP0
#|   y -= (t // 3) % 2
#| elif n == 1 and mood == 0:
#|  g = G_STAND
#| elif n == 3 and mood == 1:
#|  h = (0, 3, 5, 5, 3, 0)[(t // 2) % 6]
#|  g = G_JUMP if h > 1 else G_LOW
#|  y -= h
#|  if h > 1:
#|   y += 1
#| else:
#|  g = WAVE[(t // 4) % 4]
#|  if n == 3 and mood == 0:
#|   y -= (t // 4) % 2
#| put(MAILBOX, box, 26)
#| put(g, x - 5, y)
#=
#|def crash(n, hub, gx, hearts, tally, scroll, forward=False):
#| sound(900, 700, 760, 560, 600, 400, 300, 120, 90, 90)
#| for t in range(62):
#|  display.fill(0)
#|  road(scroll)
#|  draw_things()
#|  earned_hearts(tally)
#|  girl(n, gx, t, 3)
#|  k = min(2, t // 5)
#|  lift = (0, 5, 8, 9, 8, 6, 3, 0)[min(7, t // 2)]
#|  b = TUMBLE[k] if t < 10 else FLAT
#|  if forward:
#|   put(b, hub - 20, (35 if t < 10 else 34) - b[2] - lift)
#|   boy = hub + 12 + min(6, t // 2)
#|  else:
#|   put(b, hub + 9 + (min(6, t // 3) if t < 10 else 6), (35 if t < 10 else 34) - b[2] - lift)
#|   boy = hub - 16
#|  put(SAT, boy, 18 - lift)
#|  put(HAT, boy + 15 + (0 if t > 51 else (t // 4) % 2), min(31, 6 + t // 2))
#|  if t < 5:
#|   burst(hub, 28, t)
#|  if t > 14:
#|   say("OUCH!", 8, 9 if forward else None)
#|  show()
#| wipe()
#|def intro():
#| logo = pictures("LOGO")
#| cap = pictures("BIGCAP")
#| for i in range(24):
#|  front = -12 + i * 84 // 23
#|  display.fill(0)
#|  for p in logo:
#|   put(p, 0, p[4])
#|  put(O_HEART, 12, 20)
#|  if front > 3:
#|   display.drawFilledRectangle(0, 0, min(72, front - 3), 40, 0)
#|  for k in (0, 2, 4):
#|   put_masked(cap[k], cap[k + 1], front - 63, (0, 1, 2, 1)[(i // 2) % 4] + k * 8)
#|  show()
#|  if A.justPressed():
#|   return
#| logo = cap = None
#| gc.collect()
#| for z in load("ZOOM"):
#|  display.blit(z[0], 0, 0, 72, 40, -1, 0, 0)
#|  show()
#|  display.update()
#| for i in range(26):
#|  street()
#|  put(PARK, 28, 4)
#|  w = WALK[(i // 3) % 4]
#|  put_masked(w[0], w[1], 3 + i, 9)
#|  show()
#|  if A.justPressed():
#|   return
#| for i in range(6):
#|  show()
#=
#|def bumps_come(speed, hub, hop, safe, angle):
#| what = 0
#| for thing in things:
#|  old = thing[0]
#|  kind = thing[1]
#|  x = thing[0] = old + speed + ROLL[kind]
#|  if kind == BUMP:
#|   if old + 5 < hub <= x + 5:
#|    what = 1 if hop > 1 or safe else 2
#|  elif kind == HOLE:
#|   if old + 14 < hub <= x + 14 or old + 14 < hub - 17 <= x + 14 or safe or hop > 0:
#|    pass
#|   elif x + 3 <= hub <= x + 12 or angle < 5 and x + 3 <= hub - 17 <= x + 12:
#|    return 3
#|  else:
#|   a, b, tall = TRIP[kind]
#|   if kind == BALL:
#|    tall += ball_height(x) / 3
#|   if x + a <= hub + 1 and x + b >= hub - 1 and hop < tall and not safe:
#|    return 3
#| if things and things[0][0] > 80:
#|  things.pop(0)
#| return what
#|def crash_two(hub, full, scroll, word="OUCH!"):
#| sound(900, 700, 760, 560, 600, 400, 300, 120, 90, 90)
#| for t in range(64):
#|  display.fill(0)
#|  road(scroll)
#|  for q in things:
#|   if q[1] >= DOG:
#|    q[0] -= 2.5
#|    cat[0] = 4
#|  draw_things()
#|  meter(full, 4)
#|  lift = (0, 5, 8, 9, 8, 6, 3, 0)[min(7, t // 2)]
#|  b = TUMBLE[t // 5] if t < 10 else FLAT
#|  put(b, 23 if t < 10 else 26, (35 if t < 10 else 34) - b[2] - lift)
#|  put(SAT_G, 2, 22 - lift)
#|  put(SAT, 53, 18 - lift)
#|  put(HAT, 18 + (0 if t > 40 else (t // 4) % 2), min(8, t // 2) if t < 0 else min(31, 2 + t))
#|  if t < 5:
#|   burst(hub, 28, t)
#|  if t > 14:
#|   say(word if t < 44 else "OUCH!", 8)
#|  show()
#| wipe()
#=
#|def pop_hearts(angle, hop, hub, way, step, caught):
#| lean = angle * 0.01745
#| fx = hub + way * (17 * math.cos(lean) + math.sin(lean))
#| fy = HUB_Y - 17 * math.sin(lean) + math.cos(lean) - hop
#| popped = False
#| for f in floats:
#|  f[0] -= step * way
#|  ahead = (f[0] - fx) * way
#|  if f[2] > 0:
#|   f[2] += 1
#|  elif f[2] < 0:
#|   f[2] -= 1
#|   f[1] -= 1
#|  elif meets(ahead, f[1] - fy):
#|   f[2] = 1
#|   caught.append(1)
#|   popped = True
#|   sound(*((900, 1300) if sum(caught) < 4 else (1000, 1300, 1700)))
#|  elif ahead < -6:
#|   f[2] = -1
#|   caught.append(0)
#| if floats and (floats[0][2] > 6 or floats[0][1] < -6):
#|  floats.pop(0)
#| return popped
#|def level_one():
#| her_poses(True)
#| global poses, bare
#| poses = bare = None
#| edges.clear()
#| poses = pictures("RIDE")
#| bare = pictures("BARE")
#| hearts = 0
#| tally = 0
#| misses = 0
#| while hearts < 4:
#|  good, tally, rolled = one_pass(hearts, hearts, tally, misses > 0)
#|  if good:
#|   hearts += 1
#|   misses = 0
#|   if hearts == 4 and tally < NEED:
#|    walks_away()
#|    heart_pops()
#|    hearts = tally = 0
#|  else:
#|   misses += 1
#|   if misses == TRIES:
#|    if not rolled:
#|     eye_roll()
#|    walks_away()
#|    heart_pops()
#|    hearts = tally = misses = 0
#| poses = bare = None
#| return tally
#=
#|def outlined(pic, x, y, edge=1):
#| d, w, h = pic
#| m = edges.get((d, w, edge))
#| if m is None:
#|  if len(edges) > 28:
#|   edges.clear()
#|  col = [0] * (w + edge * 2)
#|  for i in range(w):
#|   v = 0
#|   for k in range((h + 7) >> 3):
#|    v |= d[k * w + i] << k * 8
#|   for k in range(edge):
#|    v |= v << 1
#|    v |= v << 1
#|   for k in range(edge * 2 + 1):
#|    col[i + k] |= v
#|  m = edges[(d, w, edge)] = bytes([v >> k * 8 & 255 for k in range((h + edge * 2 + 7) >> 3) for v in col])
#| display.blitWithMask(BLACK, x - edge, y - edge, w + edge * 2, h + edge * 2, 0, 0, 0, m)
#| put(pic, x, y)
#|def heart_pops():
#| t = 0
#| A.justPressed()
#| while True:
#|  display.fill(0)
#|  if t < 22:
#|   giant(H_FULL, 25, 4 if t < 4 else 3)
#|  elif t < 28:
#|   giant(H_FULL, 25 + t % 2, 3)
#|  elif t < 44:
#|   if t == 28:
#|    sound(900, 1800, 600, 300)
#|   n = t - 28
#|   size = 3 if n < 4 else 2 if n < 9 else 1
#|   for x, y in SPARK:
#|    far = 9 + n * 2.2
#|    y = int(12 + y * far * 0.08)
#|    if y < 24:
#|     display.drawFilledRectangle(int(36 + x * far / 8), y, size, size, 1)
#|  else:
#|   giant(H_EMPTY, 25, 3)
#|  again(t)
#|  show()
#|  t += 1
#|  if A.justPressed() and t > 8:
#|   wipe()
#|   return
#=
#|def superman(bike, hub, hop, scroll, left, hearts, n):
#| pics = pictures("SUPER")
#| sound(500, 600, 700, 850, 1000, 1200, 1400, 1700, 2000)
#| for t in range(38):
#|  scroll += 0.7
#|  left = max(12, left - 0.7)
#|  for thing in things:
#|   thing[0] -= 0.7
#|  hop += (6 - hop) * 0.3
#|  display.fill(0)
#|  road(scroll)
#|  earned_hearts(hearts)
#|  girl(n, 50 + left, t)
#|  draw_things()
#|  p = pics[0 if t < 4 or t > 33 else 1 + t // 5 % 2]
#|  put(p, hub + min(5, t, 37 - t) + p[3], HUB_Y + p[4] - int(hop))
#|  show()
#| bike[0] = GOOD
#| bike[3] = bike[16] = bike[18] = 0
#| return scroll, left
#|def draw_dog(dog, hub, t):
#| x = int(dog[0])
#| do = dog[7]
#| if do == 4 and x <= hub - 21:
#|  outlined(DOGSIT, x, 24)
#|  if dog[2] == 9:
#|   display.drawFilledRectangle(x + 11, 29, 4, 2, 1)
#|   display.drawFilledRectangle(x + 12, 28, 2, 4, 1)
#|  display.drawLine(0, 35, 71, 35, 1)
#|  put(H_SMALL, x + 5, 13 + x // 5)
#| elif do == 2:
#|  outlined(DOGLEAP, x - 1, 26)
#|  display.drawLine(0, 35, 71, 35, 1)
#| else:
#|  put_flip(DOGS[(t // 3) % 2], x, 25 + (t // 3) % 2)
#|  if do == 1:
#|   say("WOOF", 1 + t // 2 % 2, 1)
#|def score(t, n, mid=61):
#| if t == 0:
#|  sound(1000, 1300, 1700, 2000)
#| text = str(n)
#| if t > 8:
#|  say(text, 1, mid - wide(text) // 2)
#|  return
#| w = wide(text)
#| x = min(mid, 71 - w) - w
#| display.drawFilledRectangle(x - 1, 0, w * 2 + 2, 25, 0)
#| for c in text:
#|  i = LETTERS.index(c)
#|  for a in range(7):
#|   v = TALL[i * 14 + a] | TALL[i * 14 + 7 + a] << 8
#|   for b in range(11):
#|    if v >> b & 1:
#|     display.drawFilledRectangle(x + a * 2, 1 + b * 2, 2, 2, 1)
#|  x += WIDE[i] * 2 + 2
#=
#|def pop_it():
#| t = 0
#| A.justPressed()
#| while True:
#|  street()
#|  put(SEAT0, 28, 4)
#|  if t > 8:
#|   outlined(POP_BIG, 2, 3)
#|   outlined(IT_BIG, 6, 17)
#|   warn_a(t)
#|  show()
#|  t += 1
#|  if A.justPressed():
#|   break
#| sound(700, 700, 1100, 1400)
#| for n, hold in ((1, 4), (2, 4), (3, 5), (4, 10)):
#|  for i in range(hold):
#|   street()
#|   put(SEAT[n], 28, 4)
#|   if n > 1:
#|    for x, y in ((29, 3), (27, 5), (42, 2), (44, 4)):
#|     display.setPixel(x, y, 1)
#|   show()
#|def pair_left(x, angle, pedal, hop=0, crowd=True):
#| i = min(8, int(angle + 4) // 8)
#| y = HUB_Y - int(hop)
#| x = int(x)
#| p = poses[i * 4 + int(pedal) % 4]
#| q = bare[i * 3 + breeze]
#| px = x - p[3] - p[1] + 1
#| h = p[2] if crowd else 8
#| for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
#|  display.blitWithMask(BLACK, px + ox, y + p[4] + oy, p[1], h, 0, 1, 0, p[0])
#| put_flip(p, px, y + p[4])
#| put_flip(q, x - q[3] - q[1] + 1, y + q[4])
#|def way_home():
#| guest, other = mixed(BALL, DOG, CAT, HOLE)[:2]
#| a, b, c, d = mixed(HEART, HEART, LOWH, JUMPH)
#| plan = [HOLE, a, BURST, b, c, ROCKS, d]
#| a, b, c, d = mixed(HEART, HEART, LOWH, JUMPH)
#| plan += [ROCKS, a, BURST, b, guest, c, d]
#| a, b, c, d = mixed(HEART, HEART, LOWH, JUMPH)
#| boss = mixed(HOLE, random.choice((BALL, DOG, CAT)))
#| return plan + [a, other, b, ROCKS, c, BURST, d, STORM, boss[0], STORM, boss[1], STORM]
#=
#|def cat_moves(thing):
#| cat[1] += 1
#| x = thing[0]
#| if cat[0] == 0:
#|  x -= 2.2
#|  if x < 50:
#|   cat[0], cat[1] = 1, 0
#| elif cat[0] == 1:
#|  if cat[1] > 7:
#|   cat[0], cat[1] = 2, 0
#| elif cat[0] == 2:
#|  x += 1.6
#|  if x > 66:
#|   cat[0], cat[1] = 3, 0
#| elif cat[0] == 3:
#|  if cat[1] > 4:
#|   cat[0], cat[1] = 4, 0
#| else:
#|  x -= 2.3
#| thing[0] = x
#| goal = x + 18 if cat[0] in (1, 2) else x - 8
#| cat[2] += max(-4, min(4, goal - cat[2]))
#|def he_follows(gap, run, hide, speed, easy):
#| if easy:
#|  gap -= 0.5 if gap > 9.5 else CATCH_UP
#| elif run:
#|  if 45 < run < 80:
#|   gap += (3 - gap) * 0.1
#|  elif run <= 45:
#|   gap -= max(-0.25, (1.25 - speed) * (0.7 if speed < 1.25 else 2))
#| elif hide:
#|  gap = min(30, gap + 0.35)
#| elif speed > 1.75:
#|  gap = min(30, gap + 0.12)
#| elif gap > 9.5:
#|  gap -= 0.25
#| else:
#|  gap = min(9, gap + 0.06)
#| return gap
#|def level_two(tally):
#| global poses, bare
#| her_poses(False)
#| start = tally
#| first = True
#| while True:
#|  poses = bare = None
#|  gc.collect()
#|  board(first)
#|  first = False
#|  poses = bare = None
#|  edges.clear()
#|  poses = pictures("DUO")
#|  bare = pictures("DUOHAIR")
#|  done, tally = ride_two(start)
#|  if done:
#|   break
#|  heart_pops()
#| ice_cream()
#| poses = bare = None
#| gc.collect()
#| return tally
#=
#|def pair(hub, angle, pedal, hop=0, hat=0):
#| i = min(8, int(angle + 4) // 8)
#| p = poses[i * 4 + int(pedal) % 4]
#| y = HUB_Y - int(hop)
#| put(p, hub + p[3], y + p[4])
#| p = bare[i * 3 + breeze]
#| put(p, hub + p[3], y + p[4])
#| if hat:
#|  cx = hub + DUO_CAP[i][0]
#|  cy = y + DUO_CAP[i][1]
#|  display.drawFilledRectangle(cx, cy, 9, 4, 0)
#|  put(HAIRTOP, cx + 1, cy)
#|  put(CAPBACK, cx, cy - hat)
#|def meter(full, n=4, pop=0, fill=0):
#| for i in range(n):
#|  x = 72 - n * 8 + i * 8
#|  if i < full:
#|   put(H_FULL, x, 1)
#|  elif i == full and pop:
#|   put(H_SMALL if pop > 6 else H_FULL, x + (1 if pop > 6 else 0), 2 if pop > 6 else 1)
#|  else:
#|   put(H_EMPTY, x, 1)
#|   if i == full and fill:
#|    put((bytes([b & (63 << 6 - fill) for b in H_FULL[0]]), 7, 6), x, 1)
#|def ride_plan():
#| parts = [[HEART, road_thing(), HEART, BALL, DOG, LOWH, HEART]]
#| a, b, c, d = mixed(HEART, HEART, LOWH, JUMPH)
#| parts.append([road_thing(), a, CAT, b, SKATE, c, d])
#| a, b, c, d = mixed(HEART, HEART, LOWH, JUMPH)
#| parts.append([a, CHASE, HOLE, b, random.choice((CAT, BALL, HOLE)), c, d])
#| return parts[0] + parts[1] + parts[2]
#|def draw_hearts(full, hold, sad=0, tally=0):
#| for x, y, n, kind in floats:
#|  if n > 0:
#|   burst(int(x), y, n // 2)
#|  else:
#|   put(H_FULL, x - 3, y - 3)
#| if full is not None:
#|  if full == 4 and hold:
#|   win_row(66 - hold, tally)
#|  else:
#|   meter(full, 4)
#|  if sad % 10 > 4:
#|   display.drawFilledRectangle(40 + 8 * full, 0, 32 - 8 * full, 8, 0)
#=
#|def flipbook(film):
#| screen = display.display.buffer
#| for d, w, h, x, y, long in load(film):
#|  i = 0
#|  for row in range(y, y + h):
#|   for at in range(row * 72 + x, row * 72 + x + w):
#|    screen[at] ^= d[i]
#|    i += 1
#|  long = long.split("/")
#|  if len(long) > 1:
#|   sound(*[int(n) for n in long[1:]])
#|  for i in range(int(long[0])):
#|   show()
#|def finish(tally):
#| t = 0
#| A.justPressed()
#| while True:
#|  display.fill(0)
#|  if t % 100 < 62 or tally > 9:
#|   x = 15 if tally < 10 else 6
#|   giant(H_FULL, x, 4 if t % 24 < 4 else 3)
#|   number(tally, x + 26, 2)
#|  else:
#|   outlined(GET_WIDE, 4, 8)
#|   number(10, 32, 2)
#|  again(t)
#|  show()
#|  t += 1
#|  if A.justPressed() and t > 25:
#|   return
#|def level_three(tally):
#| global poses, bare
#| her_poses(False)
#| start = tally
#| while True:
#|  gc.collect()
#|  poses = bare = None
#|  edges.clear()
#|  poses = pictures("DUO")
#|  bare = pictures("DUOHAIR")
#|  done, tally, misses = ride_three(start)
#|  if done:
#|   break
#|  heart_pops()
#| her_house()
#| poses = bare = None
#| gc.collect()
#| return tally
#|def road(scroll=0):
#| global breeze
#| breeze = (0, 1, 2, 1)[int(scroll / 5) % 4]
#| display.drawLine(0, 35, 71, 35, 1)
#| x = 2 - int(scroll) % 9
#| part = scroll - int(scroll)
#| while x < 72:
#|  for q in things:
#|   if q[1] == HOLE and -16 < x - part - q[0] < 28:
#|    break
#|  else:
#|   display.drawLine(x, 38, x + 4, 38, 1)
#|  x += 9
#=
#|def ending(tally):
#| display.fill(0)
#| flipbook("GIVE")
#| if tally < 5:
#|  reel = ("WAVE", "STARE")
#| elif tally < 8:
#|  reel = ("CUDDLE", "HUG")
#| elif tally < 10:
#|  reel = ("SMOOCH", "BLUSH", "KISS")
#| else:
#|  reel = ("SMOOCH", "LOVE", "KISS", "TEN")
#| for film in reel:
#|  flipbook(film)
#| for i in range(20):
#|  show()
#| wipe()
#|def chaser(x, t, wind=0, fly=0, lift=0):
#| x = int(x)
#| if fly:
#|  put_flip(SCOOT, x - 3, 22 - (2 if fly > 14 else 0))
#|  put_flip(KIDFLY1 if (fly // 3) % 2 else KIDFLY0, x - 3, 11 - fly * (24 - fly) // 22)
#| elif wind:
#|  put_flip(KIDWIND, x - 3, 14 - lift)
#| else:
#|  put_flip(KIDS[(t // 3) % 4], x, 14 - lift)
#|def lean_hint(t, bike, angle, way, x):
#| if not bike[1] and t % 24 < 17:
#|  outlined(BIG_A, 61 if way > 0 else 1, 9, 2)
#| if bike[1] and not bike[2]:
#|  if bike[19] > SHAKE_FIRST:
#|   outlined(RIGHT if way > 0 else LEFT, x, 8)
#|  elif bike[0] < 19 and angle < 22:
#|   outlined(LEFT if way > 0 else RIGHT, x, 8)
#|def sparkle(bike, hub, way, t):
#| if bike[12] > 40 or bike[12] % 6 > 2:
#|  for i in range(4):
#|   if (t // 3 + i) % 4:
#|    x = int(hub) - way * (9 + (t * 2 + i * 7) % 28)
#|    y = (9, 27, 17, 22)[i] + (t // 4 + i) % 3
#|    display.drawLine(x - 1, y, x + 1, y, 1)
#|    display.drawLine(x, y - 1, x, y + 1, 1)
#|def walks_away(left=False):
#| things.clear()
#| for t in range(58):
#|  display.fill(0)
#|  road()
#|  g = GW1 if t > 8 and (t // 4) % 2 else GW0
#|  if left:
#|   put_flip(SEAT0, 72 - SEAT0[1], 4)
#|   put_flip(g, 8 - max(0, t - 8), 10)
#|  else:
#|   ride(14, 0, 0)
#|   put(g, 36 + max(0, t - 8), 10)
#|  show()
#| wipe()
#=
#|def send_left(kind, part, after):
#| if BUMP <= kind <= CAT:
#|  things.append([-6.0 if kind == BUMP else -17.0, kind])
#|  return 74 + (18 if after == JUMPH else 0)
#| floats.append([-4.0, heart_at(kind, part), 0, kind])
#| return random.randint(40, 50) + (14 if after in ALL_HEARTS else 0)
#|def earned_hearts(n, fill=0):
#| for i in range(n):
#|  put(H_FULL, 40 + i * 8, 1)
#| x = 43 + n * 8
#| if fill > 3:
#|  put(H_SMALL, x - 2, 2)
#| elif fill > 1:
#|  display.drawFilledRectangle(x - 1, 3, 3, fill - 1, 1)
#|  display.setPixel(x, 2 + fill, 1)
#| elif fill:
#|  display.setPixel(x, 4, 1)
#|def looks_back(x, angle, hop):
#| i = min(8, int(angle + 4) // 8)
#| x = int(x) - DUO_CAP[i][0]
#| y = HUB_Y - int(hop) + DUO_CAP[i][1] - 1
#| display.setPixel(x - 6, y + 6, 1)
#| display.setPixel(x - 4, y + 6, 0)
#| display.setPixel(x - 7, y + 6, 0)
#| display.setPixel(x - 9, y + 7, 0)
#|def count_up(t, n):
#| if t > 63 or not n and t > 10:
#|  meter(0, 4)
#| elif t > 25:
#|  score(t - 26, n)
#| else:
#|  for i in range(n):
#|   k = t - i * 5
#|   if k < 0:
#|    put(H_FULL, 40 + i * 8, 1)
#|   elif k < 6:
#|    burst(43 + i * 8, 4, k)
#|    if k == 0:
#|     sound(900 + i * 200)
#|def too_soon(kind, part, hide, hop, throwing, storm, busy, later):
#| if kind == ROCKS:
#|  return busy or hide and part == 0
#| if BUMP <= kind <= CAT:
#|  return throwing or storm
#| return kind in (BURST, STORM) and (busy or things or floats or later or hop or hide)
#=
#|def walk_home():
#| for i in range(84):
#|  display.fill(0)
#|  road()
#|  put(PARK, 0, 4)
#|  put(WALK0, 22, 9)
#|  put(GW1 if (i // 5) % 2 and i > 18 else GW0, 38 + max(0, i - 18) * 7 // 10, 10)
#|  if i > 20:
#|   put(H_CRACK, 27, max(1, 8 - i // 6))
#|  show()
#| wipe()
#|def win_row(t, n):
#| if t < 6:
#|  meter(4, 4)
#| elif t < 28:
#|  for i in range(4):
#|   k = t - 6 - i * 4
#|   if k < 0:
#|    put(H_FULL, 40 + i * 8, 1)
#|   elif k < 7:
#|    burst(43 + i * 8, 4, k)
#|    if k == 0:
#|     sound(900 + i * 200)
#| else:
#|  score(t - 28, n)
#|def fresh_start(plan, later, rocks, storm, stormy, wind, run):
#| things.clear()
#| cat[0] = 2
#| not_reached(plan)
#| later.clear()
#| if stormy and (storm or rocks or wind):
#|  plan.insert(0, STORM)
#| rocks.clear()
#| storm.clear()
#| if run:
#|  plan.insert(0, BURST)
#|def rock_storm(left):
#| storm = []
#| for i in range(random.randint(1, 2)):
#|  storm.append((random.randint(44, 60), 1.6))
#|  if random.randint(0, 1):
#|   storm.append((5, 1.6))
#|  else:
#|   storm += [(4, 1.6), (4, 1.6)]
#| storm[0] = (24, 1.6)
#| return storm
#|def ride_speed(speed, angle, usual):
#| if angle < 16:
#|  want = 1 if usual == SPEED else 0.8
#| elif angle < GOOD:
#|  want = 1 + (angle - 16) * 0.011
#| else:
#|  want = min(1.45, 1.2 + (angle - GOOD) * 0.02)
#| return speed + (want * usual - speed) * 0.08
#|def ride_bare(hub, angle, pedal, hop, hat):
#| i = min(3, int(angle + 4) // 8)
#| p = bare[i * 4 + int(pedal) % 4]
#| put(p, hub + p[3], HUB_Y + p[4] - int(hop))
#| put(CAPBACK, hub + CAP_AT[i][0], HUB_Y + CAP_AT[i][1] - max(int(hop), hat))
#=
#|def roll_in(shop, hub, scroll, angle, pedal, hop):
#| for i in range(34):
#|  angle = max(0, angle - 3)
#|  hop = max(0, hop - 2)
#|  display.fill(0)
#|  road(scroll)
#|  put(SHOP, shop, 0)
#|  pair(int(hub), angle, pedal, hop)
#|  show()
#| wipe()
#|def drop_wheel(hub, full, scroll, angle, pedal):
#| sound(160, 120, 100)
#| for i in range(5):
#|  display.fill(0)
#|  road(scroll)
#|  draw_things()
#|  meter(full, 4)
#|  pair(int(hub), max(0, angle - i * 6), pedal, -2 if i else -1)
#|  show()
#|def say(text, y, x=None):
#| if x is None:
#|  x = (72 - wide(text)) // 2
#| for c in text:
#|  if c == " ":
#|   x += 4
#|  else:
#|   i = LETTERS.index(c)
#|   outlined((TALL[i * 14:i * 14 + 14], 7, 11), x, y)
#|   x += WIDE[i] + 1
#|def secret(film, bike):
#| display.fill(0)
#| gc.collect()
#| flipbook(film)
#| bike[0] = GOOD
#| bike[3] = bike[10] = bike[16] = bike[17] = bike[18] = 0
#| bike[12] = ON_A_ROLL
#| things.clear()
#| return 0.1, 0.0, GOOD
#|def ride(hub, angle, pedal, hop=0):
#| i = 0
#| while i < 9 and angle > ANGLES[i] + (ANGLES[i + 1] - ANGLES[i]) / 2:
#|  i += 1
#| p = poses[i * 4 + int(pedal) % 4]
#| put(p, hub + p[3], HUB_Y + p[4] - int(hop))
#|def rocks_fly(rocks, hub):
#| hit = False
#| for rock in rocks:
#|  rock[0] -= rock[2]
#|  rock[1] += 1
#|  if abs(rock[0] + 2 - hub) < 2:
#|   hit = True
#| if rocks and rocks[0][0] < -6:
#|  rocks.pop(0)
#| return hit
#|def giant(pic, x, y, m=3):
#| d, w, h = pic
#| for i in range(w):
#|  for j in range(h):
#|   if d[(j >> 3) * w + i] >> (j & 7) & 1:
#|    display.drawFilledRectangle(x + i * m, y + j * m, m, m, 1)
#=
#|def her_poses(here):
#| global WAVE
#| WAVE = None
#| for g in load("GIRL"):
#|  globals()[g[5]] = g[:3] if here else None
#| WAVE = G_WAVE0, G_WAVE1, G_WAVE2, G_WAVE1
#|def took_off(bike):
#| if bike[6]:
#|  tip(bike)
#|  bike[3] += 20
#| bike[18] = 0
#| bike[16] = 0 if bike[12] else random.choice((1, 1, 2, 0))
#| sound(500, 700, 950)
#|def new_bike(level, up=False):
#| return [random.choice((31, 36, 41)), up, 14 if up else 0, 0, 90, 0, 0, level, 0, 0, 0, 0, 0, 0, False, 0, 0, 0, 0, 0]
#|def on_bump(hub, way=1):
#| for x, kind in things:
#|  if kind == BUMP and -8 <= (x - hub) * way <= 12:
#|   sound(300, 380, 480)
#|   return 14
#| return 0
#|def pop_up(bike):
#| bike[1] = True
#| bike[2] = 21
#| bike[0] = random.choice((22, 27, 31, 35, 40, 44, 50))
#| bike[8] = 0
#| sound(400, 500, 700, 1000)
#|def falls(bike, over, hop_speed):
#| if over and bike[18]:
#|  return hop_speed - 0.12
#| return hop_speed - (RISE2 if hop_speed > 0 else FALL2)
#|def burst(cx, cy, n):
#| for i in range(12):
#|  r = 4 + n * 3
#|  display.setPixel(cx + SPARK[i][0] * r // 10, cy + SPARK[i][1] * r // 10, 1)
#|def dust(x, wide, tall, many):
#| for i in range(many):
#|  display.setPixel(x + random.randint(0, wide), 34 - random.randint(0, tall), 1)
#|def he_sinks(x):
#| for hole, kind in things:
#|  if kind == HOLE and -10 < hole - x <= 2:
#|   return 4 if hole - x > -7 else 2
#| return 0
#|def draw_rocks(rocks):
#| for x, n, fast in rocks:
#|  put(ROCK, x, 12 + n * n * 19 // 81 if n < 9 else 31 - (0, 2, 3, 3, 2, 0)[n % 6])
#|def close_by(hub, rocks):
#| return rocks or any(-34 < q[0] - hub < 14 for q in things) or any(-34 < f[0] - hub < 10 for f in floats)
#=
#|def things_are_low(things, hub):
#| for x, kind in things:
#|  if kind == HOLE and x - 20 < hub < x + 18:
#|   return True
#| return False
#|def good_one(bike):
#| bike[13] += 1
#| if bike[13] > 2:
#|  bike[13] = 0
#|  bike[12] = ON_A_ROLL
#|  sound(800, 1000, 1200, 1500, 1800)
#|def look_out(wait):
#| if wait > 1:
#|  display.drawFilledRectangle(7, 9, 3, 11, 1)
#|  display.drawFilledRectangle(7, 22, 3, 3, 1)
#|def cry():
#| for thing in things:
#|  if thing[1] >= DOG:
#|   return "WOOF!" if thing[1] == DOG else "MEOW!"
#| return "OUCH!"
#|def pop_it_now():
#| display.drawFilledRectangle(38, 0, 34, 9, 0)
#| outlined(POP_BIG, 34, 1)
#| outlined(IT_BIG, 52, 15)
#|def again(t):
#| outlined(AG_WIDE, 11, 26)
#| outlined(IN_WIDE, 45, 26)
#| if t % 24 < 17:
#|  outlined(BIG_A, 32, 24, 2)
#|def put_masked(spr, mask, x, y):
#| display.blitWithMask(spr[0], int(x), int(y), spr[1], spr[2], 0, 0, 0, mask[0])
#|def lurch(bike):
#| return (0, 0, -1, -1, -2, -3, -3, -4, -4, -3, -2, 0, 1, 2, 3, 4, 4, 3, 3, 2, 1, 0)[bike[2]]
#|def button(letter, x, y, t):
#| if (t // 5) % 4 < 3:
#|  outlined(BIG_A if letter == "A" else BIG_B, x, y, 2)
#|def number(n, x, y):
#| for c in str(n):
#|  i = int(c) * 5
#|  giant((DIGITS[i:i + 5], 5, 7), x, y)
#|  x += 18
#|def mixed(*kinds):
#| bag = list(kinds)
#| return [bag.pop(random.randint(0, len(bag) - 1)) for k in kinds]
#|def wide(text):
#| n = -1
#| for c in text:
#|  n += 4 if c == " " else WIDE[LETTERS.index(c)] + 1
#| return n
#|def tip(bike):
#| bike[0] = TIPPED
#| bike[4] = random.randint(*SLIP_TIME[bike[7]])
#| sound(300, 380, 480)
#|def wipe():
#| for i in range(0, 73, 9):
#|  display.drawFilledRectangle(0, 0, i + 1, 40, 0)
#|  show()
#=
#|def not_reached(plan):
#| for f in floats:
#|  if f[2] == 0:
#|   plan.insert(0, f[3])
#| floats.clear()
#|def heart_at(kind, part):
#| return 27 if kind == LOWH else 13 if kind == JUMPH else HIGH_Y[part]
#|def put_flip(spr, x, y):
#| display.blit(spr[0], int(x), int(y), spr[1], spr[2], 0, 1, 0)
#|def jump(bike):
#| bike[5] -= 1
#| if A.justPressed():
#|  bike[5] = 6
#| return bike[5] > 0
#|def put(spr, x, y):
#| display.blit(spr[0], int(x), int(y), spr[1], spr[2], 0, 0, 0)
#|def trembles(t, angle, hop):
#| return t % 4 // 2 if angle > 44 and hop == 0 else 0
#|def show():
#| if queue:
#|  thumby.audio.play(queue.pop(0), 45)
#| display.update()
#|def boing(n):
#| sound(n, 900, 1300, 1700, 1500, 1200, 900, 600)
#| return 24
#|def eye_roll():
#| queue.clear()
#| display.fill(0)
#| flipbook("ROLL")
#| wipe()
#|def road_thing():
#| return random.choice((BUMP, BUMP, BUMP, HOLE, HOLE))
#|def all_done(part):
#| sound(1200, 1600, 2000)
#| return min(2, part + 1)
#|def sound(*notes):
#| queue.clear()
#| for n in notes:
#|  queue.append(n)
#|def meets(ahead, down):
#| return -6 <= ahead <= 7 and -5 <= down <= 5
#|def ball_height(x):
#| k = (x % 16) / 16
#| return 20 * k * (1 - k)
#|def hint(which):
#| hints[which] += 1
#| return hints[which] < 3
#|def street():
#| display.fill(0)
#| road()
#| put(MAILBOX, 64, 26)
#|def say_hop():
#| shout("HOP")
#| outlined(A_SMALL, 59, 22, 2)
#|def tells_mom():
#| display.fill(0)
#| flipbook("MOM")
#| wipe()
#|def shout(text, y=8):
#| say(text, y, 71 - wide(text))
#|def wow():
#| display.fill(0)
#| flipbook("WOW")
#| wipe()
#|def gone(bike):
#| return bike[3] > SHAKES[bike[7]]
#|def nod(bike):
#| if bike[0] > 14:
#|  bike[0] = 14
#|def warn_a(t):
#| button("A", 61, 9, t)
#|def last_bits():
#| global TALL, WHEELS, WALK, SEAT, BALLS, SKATES, DOGS, CATS, KIDS
#| TALL = TALL[0]
#| WHEELS = (WHEEL0, WHEEL1, WHEEL2, WHEEL3)
#| WALK = ((WALK0, WALK0_M), (WALK1, WALK1_M), (WALK2, WALK2_M), (WALK3, WALK3_M))
#| SEAT = (SEAT0, SEAT1, SEAT2, SEAT3, SEAT4)
#| BALLS = (BALL0, BALL1, BALL2, BALL3)
#| SKATES = (SKATE0, SKATE1)
#| DOGS = (DOGP0, DOGP1)
#| CATS = (CATP0, CATP1)
#| KIDS = (KIDPUSH, KID1, KID2, KID3)
#=


# ---------- ART ----------
#: the pictures
#=
#:BIG TALL 462 1 0 0 /P+Dg//8AAcHAAAHBwD//2Nj/5wABwcGBgcBAPz/AwMPDAABBwYGBwEA//8DD/zwAAcHBgcBAAD//2NjYwMABwcGBgYGAP//Y2MDAwAHBwAAAAAA/P8Dg4+MAAEHBgYHAQD//2Bg//8ABwcAAAcHAAP//wMAAAAGBwcGAAAA///wnA8DAAcHAAEHBgD//wAAAAAABwcGBgYGAP//DjwO//8HBwAAAAcH//9w4P//AAcHAAAHBwD8/wMD//wAAQcGBgcBAP//Y2N/HAAHBwAAAAAA///j438cAAcHAAEHBgAcf2Nj44MABgYGBgcBAAMD//8DAwAAAAcHAAAA//8AAP//AAEHBgYHAQD//4DggP//BwcDAQMHBw8f8PAfDwAAAAcHAAAA/P8DA//8AAEHBgYHAQAM//8AAAAABgcHBgAAAAwPg+N/HAAGBwcGBgYAAwMTf++DAAEHBgYHAQDg8Jz//4AAAAAABwcAAB8fExPz4wABBwYGBwEA8PxvY+OAAAEHBgYHAQADg+NzHw8AAAcHAAAAAJz/Y2P/nAABBwYGBwEAHH9jY//8AAAGBgcBAAD//wAAAAAABgYAAAAAAACA4HAcDAABAQAAAAAA
#=
#:BIGCAP CAP 80 16 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAwMDAYHC4uDj48ODAwMDAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDg8Pj8/n+f7+f7/f7/5+///Af//////x8fHz8eHjz48MCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:BIGCAP CAP_M 80 16 0 0 AAAAAAAAAAAAAAAAAAAAAACAwMDg4PDw8Pj8/v7+/v7+/v78+PDw8PDg4MCAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDw+Pz+//////////////////////////////////////////788OCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:BIGCAP CAP 80 16 0 16 AAAAAAAAAAAAAAAA+P//////D/n////////////////A///////++PDg8Pz+//////78+Pj4+Pj4+Pj4+Pj4eHh8PDwcGAAAAAAAAAAAAAAAAAAAAAAAAAAAAACBwfn5+fn4+fkJ+fn5+fn5+fn5+Pn5+fn5+fn5+fn5+fn5+fn74wEBAQEBAQEBAQEAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:BIGCAP CAP_M 80 16 0 16 AAAAAAAAAAAAAP7////////////////////////////////////////////////////////+/v7+/v7+/v7+/////////39+AAAAAAAAAAAAAAAAAAAAAIDA5/f/////////////////////////////////////////////////////BwcHBwcHBwcHBwMDAwEBAQAAAAAAAAAAAAAAAA==
#:BIGCAP CAP 80 8 0 32 AAAAAAAAAAAAAILDw+f///fPP///+Pdvn/////////9/////////Hg4Gdi7+/v7///8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:BIGCAP CAP_M 80 8 0 32 AAAAAAAAAADv/////////////////////////////////////////////////////////wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#=
#:BARE - 26 29 -5 -24 AAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAADgAAAA/v///o4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMTI88fO3LixAQUDAeY4MBAQMCAAAcIEBAREREJBwICAgEHBwYEAA8YERIQGA8=
#:BARE - 26 30 -5 -24 AAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAADgAAAA/v///o4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMDD3/zgwIChGQUDAeY4MBAQMCAAAcIEBAREREJBAEnPjkgAAAAAA8YERIQGA8=
#:BARE - 26 29 -5 -24 AAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAADgAAAA/v///o4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMTIwfv/xoChGQUDAeY4MBAQMCAAAcIEBAREREMBwcEAgEAAAAAAA8YERIQGA8=
#:BARE - 26 29 -5 -24 AAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAADgAAAA/v///g4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMTI8MDg/H/h2AUDAeY4MBAQMCAAAcIEBAREREJBwICAgEAAAAAAA8YERIQGA8=
#:BARE - 27 29 -6 -24 AAAADP729tb3d04EAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiICAgEBAIE+AAAAAAAAAAABw7WI1OTExMTI8cPHTnx4YkHAQboMHCQEDDgAAAHCBAQERERCQcBAQEAAwMDAgADBgQEBAYD
#:BARE - 27 29 -6 -24 AAAADP729tb3d04EAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiICAgEBAIE+AAAAAAAAAAABw7WI1OTExMDDz/xgQHBIRkHAQboMHCQEDDgAAAHCBAQERERCQYAEx4YEAAAAAADBgQEBAYD
#:BARE - 27 29 -6 -24 AAAADP729tb3d04EAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiICAgEBAIE+AAAAAAAAAAABw7WI1OTExMTIQPHdh3FIRkHAQboMHCQEDDgAAAHCBAQERERCwcDAgEAAAAAAAADBgQEBAYD
#:BARE - 27 29 -6 -24 AAAADP729tb3d04EAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiIiIiEhAIE+AAAAAAAAAAABw7WI1OTExMTIcEBQXn/QxgHAQboMHCQEDDgAAAHCBAQERERCQcBAQEAAAAAAAADBgQEBAYD
#:BARE - 29 29 -8 -24 AAAAAAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7EhAKBgYOc4AAAAAAAAAAAAAEOFhPjY5ORERERIMGDg4YOOOaBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwAAAAABAQEBAAAAAAAAAAA=
#:BARE - 29 29 -8 -24 AAAAAAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7EBAKBgYOc4AAAAAAAAAAAAAEOFhPjY5ORERERBx94wQBgGAYBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwAJDwwIAAAAAAAAAAAAAAA=
#:BARE - 29 29 -8 -24 AAAAAAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7EhAKBgYOc4AAAAAAAAAAAAAEOFhPjY5ORERERIIHjO45iGAYBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwEBAAAAAAAAAAAAAAAAAAA=
#:BARE - 29 29 -8 -24 AAAAAAAM/vb21vd3TgQAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7ExMLBwcMc4AAAAAAAAAAAAAEOFhPjY5ORERERIMCAoLx/IQYBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwAAAAAAAAAAAAAAAAAAAAA=
#:BARE - 29 30 -9 -25 AAAAAAAM/vb21vd3TgQAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EBAKBgEH+gIAAAAAAAAAAAAIEOFhMjMYmJiMjIUGDAoKGPvnAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8BAAABAQEBAAAAAAAAAAA=
#:BARE - 29 30 -9 -25 AAAAAAAM/vb21vd3TgQAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EBAKBgEH+gIAAAAAAAAAAAAIEOFhMjMYmJiMjI0+eOPDAHgEAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8ACQ8OCAAAAAAAAAAAAAA=
#:BARE - 29 30 -9 -25 AAAAAAAM/vb21vd3TgQAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EBAKBgEH+gIAAAAAAAAAAAAIEOFhMjMYmJiMjIQPC9nweBAEAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8BAQAAAAAAAAAAAAAAAAA=
#:BARE - 29 30 -9 -25 AAAAAAAM/vb21vd3TgQAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EhIKBwME+gIAAAAAAAAAAAAIEOFhMjMYmJiMjI0OAAKD/PyAAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8BAAAAAAAAAAAAAAAAAAA=
#=
#:BOARD - 32 29 -11 -24 4PBwIPD4+Lj48IQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAQCA4fn////oEBAQ/v///ggQEAgICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#:BOARD - 32 29 -11 -24 4PBwIPD4+Lj48IAM/vb21vd/7gQAAAAAAAAAAAAAAAAAAQCA4fn////oEBAQ/v///gMAAAAICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#:BOARD - 32 29 -11 -24 AICAgPzu7q7u7IgI6vb21vd3TgQAAAAAAAAAAAAAAAADAQGA4fn////oEBAQ/v///ggQEAgICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#:BOARD - 32 29 -11 -24 AICAgPbv76/v5oD8APb21vd3TgQAAAAAAAAAAAAAAAADAQGA4fn////iAgEA/v///ggQEAgICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#:BOARD - 32 29 -11 -24 AIiIiPzu7q7u7ID8APb21vd3TgQAAAAAAAAAAAAAAAADAQGA4fn////iAgEA/v///ggQEAgICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#:BOARD - 32 29 -11 -24 AIiIiPzu7q7u7IAM/vb21vd3TgQAAAAAAAAAAAAAAAADAQGA4fn////oEBAQ/v///ggQEAgICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#:BOARD - 32 29 -11 -24 gIiIiPzu7q7u7IAM/vb21vZ3RwIAAAAAAAAAAAAAAAABAQCA4fn////oEBAQ/v///ggQEAgICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#:BOARD - 32 29 -11 -24 AAiIiPzu7q7u7IAO/vb31/d2RgAAAAAAAAAAAAAAAAAGAwOB4fn////oEBAQ/v///ggQEAgICBDgAAAAAAAAAAAAAAAAAAPPMzPTHxMTI8MP//AChGQUDAeY4MBAQMCAAAAAAAAAAAcIEBAREREJBwIBHx4AAAAAAA8YERIQGA8=
#=
#:DUO - 31 28 -10 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAQHB8////9IiIiP////+ECAgEBAQI8AAAAAAAAAAAAAAAAAHnGRlpj4mJkeEBAQOGHvzCBgPMcOAgIGDAAAAAAAAAAwQICAgICAQDAQEBAAIDAwIABwwICQgMBw==
#:DUO - 31 28 -10 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAQHB8////9IiIiP////+ECAgEBAQI8AAAAAAAAAAAAAAAAAHnGRlpj4mJkeEH//gBQjIKBgPMcOAgIGDAAAAAAAAAAwQICAgICAQDAQAPDwAAAAAABwwICQgMBw==
#:DUO - 31 28 -10 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAQHB8////9IiIiP////+ECAgEBAQI8AAAAAAAAAAAAAAAAAHnGRlpj4mJEaHB938cSCIKBgPMcOAgIGDAAAAAAAAAAwQICAgICAYDAwIAAAAAAAAABwwICQgMBw==
#:DUO - 31 28 -10 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAQHB8////9IiIiP////+EiAgEhAQI8AAAAAAAAAAAAAAAAAHnGRlpj4mJkeEBQVH9XwcBBAPMcOAgIGDAAAAAAAAAAwQICAgICAQDAQEBAAAAAAAABwwICQgMBw==
#:DUO - 32 28 -11 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAAABgeH9/fvzIiIikv///x4SEAoKBgvwAAAAAAAAAAAAAAAAAAwfrESlPiYmJkOCAgYNjDv7hAAP0GDhICBjwAAAAAAAAAAMECAgICAgEAwAAAAABAQEBAAEDAgICAwE=
#:DUO - 32 28 -11 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAAABgeH9/fvzIiIikv///xwSEgoKBgvwAAAAAAAAAAAAAAAAAAwfrESlPiYmJkIE//MAgEAwDAAP0GDhICBjwAAAAAAAAAAMECAgICAgEAwAJDw4IAAAAAAEDAgICAwE=
#:DUO - 32 28 -11 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAAABgeH9/fvzIiIikv///x4QEgoKBgvwAAAAAAAAAAAAAAAAAAwfrESlPiYmJkMDhez8OBAQDAAP0GDhICBjwAAAAAAAAAAMECAgICAgFAwEBAAAAAAAAAAEDAgICAwE=
#:DUO - 32 28 -11 -23 hERE/vf31/d2QAZ/e/vrezsjAAAAAAAAAAAAAAAAAAAAAABgeH9/fvzIiIikv///x4SEgoLBgvwAAAAAAAAAAAAAAAAAAwfrESlPiYmJkOCAoKh+LwMAAAP0GDhICBjwAAAAAAAAAAMECAgICAgEAwAAAAAAAAAAAAEDAgICAwE=
#:DUO - 32 29 -11 -24 EBAQ+NzcXNzYAAZ/e/vrezsjAAAAAAAAAAAAAAAAAAACAQHD8////9EhoJD/////hIQDgYOc4AAAAAAAAAAAAAAAAQEPFxPjY5e5MTERIMCBg4MGPvjBAQJ8xoqSgsZ8AAAAAAAAAAcIEBAREREJBwAAAAABAQEBAAAAAAAAAAA=
#:DUO - 32 29 -11 -24 EBAQ+NzcXNzYAAZ/e/vrezsjAAAAAAAAAAAAAAAAAAACAQHD8////9EhoJD/////BASDgYOc4AAAAAAAAAAAAAAAAQEPFxPjY5e5MTERIIc/+MAgGAYBAQJ8xoqSgsZ8AAAAAAAAAAcIEBAREREJBwAJDw4IAAAAAAAAAAAAAAA=
#:DUO - 32 29 -11 -24 EBAQ+NzcXNzYAAZ/e/vrezsjAAAAAAAAAAAAAAAAAAACAQHD8////9EhoJD/////hASDgYOc4AAAAAAAAAAAAAAAAQEPFxPjY5e5MTERIMHhez4OBAYBAQJ8xoqSgsZ8AAAAAAAAAAcIEBAREREJBwEBAAAAAAAAAAAAAAAAAAA=
#:DUO - 32 29 -11 -24 EBAQ+NzcXNzYAAZ/e/vrezsjAAAAAAAAAAAAAAAAAAACAQHD8////9EhoJD/////hISDgYOcYAAAAAAAAAAAAAAAAQEPFxPjY5e5MTERIMCAoLh+JwEAAQJ8xoqSgsZ8AAAAAAAAAAcIEBAREREJBwAAAAAAAAAAAAAAAAAAAAA=
#:DUO - 32 30 -12 -25 QEBA4HBwcHBgAAZ/e/vrezsjAIAAAAAAAAAAAAAAAAAIBAQPz//9/+dEQCAXf///woKBAEH+gIAAAAAAAAAAAAAAAAYHP19Pj840ZmMjI0OAAYPjDv7gAAE+Z0VJQWM+AAAAAAAAAAAPECEhIiIhEQ8BAAABAQEBAAAAAAAAAAA=
#:DUO - 32 30 -12 -25 QEBA4HBwcHBgAAZ/e/vrezsjAIAAAAAAAAAAAAAAAAAIBAQPz//9/+dEQCAXf///wgKBgEH+gIAAAAAAAAAAAAAAAAYHP19Pj840ZmMjI0GHP/jAHgEAAAE+Z0VJQWM+AAAAAAAAAAAPECEhIiIhEQ8ACQ8OCAAAAAAAAAAAAAA=
#:DUO - 32 30 -12 -25 QEBA4HBwcHBgAAZ/e/vrezsjAIAAAAAAAAAAAAAAAAAIBAQPz//9/+dEQCAXf///woIBgEH+gIAAAAAAAAAAAAAAAAYHP19Pj840ZmMjIwPB838eBAEAAAE+Z0VJQWM+AAAAAAAAAAAPECEhIiIhEQ8BAQAAAAAAAAAAAAAAAAA=
#:DUO - 32 30 -12 -25 QEBA4HBwcHBgAAZ/e/vrezsjAIAAAAAAAAAAAAAAAAAIBAQPz//9/+dEQCAXf///goKBgIG+gAAAAAAAAAAAAAAAAAYHP19Pj840ZmMjI0OAAKD4PicBAAE+Z0VJQWM+AAAAAAAAAAAPECEhIiIhEQ8BAAAAAAAAAAAAAAAAAAA=
#:DUO - 32 30 -13 -25 QEBA4HBwcHBgBn97++t7OyOAQIAAAAAAAAAAAAAAAAAIBAQPj//9/8dEgEAzf///goEAQCd4QECAgMBAQEDAgAAAAAwHZ3e3n45Y4qOjISDAgEFxA5/84IAPGRESEBgPAAAAAAAAAAAADxEhIiIhIRAPAAAAAAAAAAAAAAAAAAA=
#:DUO - 32 30 -13 -25 QEBA4HBwcHBgBn97++t7OyOAQIAAAAAAAAAAAAAAAAAIBAQPj//9/8dEgEAzf///woEAQCf4QECAgMBAQEDAgAAAAAwHZ3e3n45Y4qOjISDDjz74gwAAAAAPGRESEBgPAAAAAAAAAAAADxEhIiIhIRAPBAcHBAAAAAAAAAAAAAA=
#:DUO - 32 30 -13 -25 QEBA4HBwcHBgBn97++t7OyOAQIAAAAAAAAAAAAAAAAAIBAQPj//9/8dEgEAzf///woGAQCf4QECAgMBAQEDAgAAAAAwHZ3e3n45Y4qOjISDAofu/DwIAAAAPGRESEBgPAAAAAAAAAAAADxEhIiIhIRAPAAAAAAAAAAAAAAAAAAA=
#:DUO - 32 30 -13 -25 QEBA4HBwcHBgBn97++t7OyOAQIAAAAAAAAAAAAAAAAAIBAQPj//9/8dEgEAzf///wsHAwMfYwACAgMBAQEDAgAAAAAwHZ3e3n45Y4qOjISDAgGB4PycAAAAPGRESEBgPAAAAAAAAAAAADxEhIiIhIRAPAAAAAAAAAAAAAAAAAAA=
#:DUO - 33 30 -15 -25 gICAwODg4ODGH3v763s7IwDAQECAAAAAAAAAAAAAAAAAEAgIHx7++t7uiACAZ39///GAgCAjfBAgIEDgcJCQEDDgAAAAAAAfD8/vvx2wxCYjISAgwcFBMw9+eGBDBgQEBAYDAAAAAAAAAAAAAAEPESEjIiEhEA8AAAAAAAAAAAAAAAAA
#:DUO - 33 30 -15 -25 gICAwODg4ODGH3v763s7IwDAQECAAAAAAAAAAAAAAAAAEAgIHx7++t7uiACAZ39///GAQCAj/BAgIEDgcJCQEDDgAAAAAAAfD8/vvx2wxCYjISEhw8Ye/cAAAAADBgQEBAYDAAAAAAAAAAAAAAEPESEjIiEhEA8CAwMCAAAAAAAAAAAA
#:DUO - 33 30 -15 -25 gICAwODg4ODGH3v763s7IwDAQECAAAAAAAAAAAAAAAAAEAgIHx7++t7uiACAZ39///GAgCAj/BAgIEDgcJCQEDDgAAAAAAAfD8/vvx2wxCYjISBg0f1fBwEAAAADBgQEBAYDAAAAAAAAAAAAAAEPESEjIiEhEA8AAAAAAAAAAAAAAAAA
#:DUO - 33 30 -15 -25 gICAwODg4ODGH3v763s7IwDAQECAAAAAAAAAAAAAAAAAEAgIHx7++t7uiACAZ39//3FAQEBD7PAAIEDgcJCQEDDgAAAAAAAfD8/vvx2wxCYjISAgwMBQPx8QAAADBgQEBAYDAAAAAAAAAAAAAAEPESEjIiEhEA8AAAAAAAAAAAAAAAAA
#:DUO - 33 29 -17 -24 AAAAgMDAwMCGP3v763s7owAQIMAAAAAAAAAAAAAAAAAAIRERPz199f3dkICCYhg/v/hAQJCLvIQICAh81pKSgsZ8AAAAAAAAH4/P77+cmOKjkRAQkFAg0QsHHhwYEAAAAAAAAAAAAAAAAAAAAAAAAAcJEREREBAIBwAAAAAAAAAAAAAA
#:DUO - 33 29 -17 -24 AAAAgMDAwMCGP3v763s7owAQIMAAAAAAAAAAAAAAAAAAIRERPz199f3dkICCYhg/v/hgwNCLfAQICAh81pKSgsZ8AAAAAAAAH4/P77+cmOKjkRAQkFEhh//wgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcJEREREBAIBwAAAAAAAAAAAAAA
#:DUO - 33 29 -17 -24 AAAAgMDAwMCGP3v763s7owAQIMAAAAAAAAAAAAAAAAAAIRERPz199f3dkICCYhg/v/hAQFBLXMTICAh81pKSgsZ8AAAAAAAAH4/P77+cmOKjkRAQkFA83xMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcJEREREBAIBwAAAAAAAAAAAAAA
#:DUO - 33 29 -17 -24 AAAAgMDAwMCGP3v763s7owAQIMAAAAAAAAAAAAAAAAAAIRERPz199f3dkICCYhg/v/ggIBATPPyACAh81pKSgsZ8AAAAAAAAH4/P77+cmOKjkRAQkFAg1A8HBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcJEREREBAIBwAAAAAAAAAAAAAA
#:DUO - 33 29 -19 -24 AAAAAICAgIY/e/vrezujgGAQEGCAAAAAAAAAgICAgIAAQiIif3v763s7oAAChnF/v/iggLCJjrSEBAQfNSQkIDEfAAAAAAAAAAd/P///OTBnwyAQEBCQUCHTBx4cGBAAAAAAAAAAAAAAAAAAAQEBAQEBBwkREREQEAgHAAAAAAAAAAAA
#:DUO - 33 29 -19 -24 AAAAAICAgIY/e/vrezujgGAQEGCAAAAAAAAAgICAgIAAQiIif3v763s7oAAChnF/v/iggLAJDnQEBAQfNSQkIDEfAAAAAAAAAAd/P///OTBnwyAQEBGRUSPPfHBAAAAAAAAAAAAAAAAAAAAAAQEBAQEBBwkREREQEAgHAAAAAAAAAAAA
#:DUO - 33 29 -19 -24 AAAAAICAgIY/e/vrezujgGAQEGCAAAAAAAAAgICAgIAAQiIif3v763s7oAAChnF/v/hgQFBJTuTkBAQfNSQkIDEfAAAAAAAAAAd/P///OTBnwyAQEBCQXj/QDAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEBBwkREREQEAgHAAAAAAAAAAAA
#:DUO - 33 29 -19 -24 AAAAAICAgIY/e/vrezujgGAQEGCAAAAAAAAAgICAgIAAQiIif3v763s7oAAChnF///hgcDAZFnzwxAQfNSQkIDEfAAAAAAAAAAd/P///OTBnwyEQEBCQUCDTDwMCAAAAAAAAAAAAAAAAAAAAAQEBAQEBBwkREREQEAgHAAAAAAAAAAAA
#:DUO - 32 27 -20 -22 AAAAAICAhr87e+t7O6OACAgIGGCAAAAAgOCwkJAQMOBCIiJ/e/vr+7vggIKA/p/8cCAoJiMtYWHAw4YEBAQGAwAAAAAAAAADPx+f//6cj7HwyERERDQMDvABAwMDAgAAAAAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#:DUO - 32 27 -20 -22 AAAAAICAhr87e+t7O6OACAgIGGCAAAAAgOCwkJAQMOBCIiJ/e/vr+7vggIKA/p/8cCAoJiMtYeGAAwYEBAQGAwAAAAAAAAADPx+f//6cj7HwyERERDQIE/8cEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#:DUO - 32 27 -20 -22 AAAAAICAhr87e+t7O6OACAgIGGCAAAAAgOCwkJAQMOBCIiJ/e/vr+7vggIKA/p/8cBAQCgn9/QEAAwYEBAQGAwAAAAAAAAADPx+f//6cj7HwyERERjcPDvEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#:DUO - 32 27 -20 -22 AAAAAICAhr87e+t7O6OACAgIGGCAAAAAgOCwkJAQMOBCIiJ/e/vr+7vggIKA/p/8eBgMDgUPPPngw4YEBAQGAwAAAAAAAAADPx+f//6cj7HwyERERDQMDvEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#=
#:DUOHAIR - 20 10 -11 -24 AIAAAAAAAAAAAAAAAAAAAAEBCAQDAAEAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 20 9 -11 -24 gIAAAAAAAAAAAAAAAAAAAAABAQIBAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 17 11 -11 -24 AAAAAAAAAAAAAAACAAABAQEGAgMBAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 20 10 -12 -24 AIAAAAAAAAAAAAAAAAAAAAEBCAQDAAEAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 20 9 -12 -24 gIAAAAAAAAAAAAAAAAAAAAABAQIBAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 17 11 -12 -24 AAAAAAAAAAAAAAACAAABAQEGAgMBAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 20 12 -12 -25 AAAAAAAAAAAAAAAAAAAAAAEBCAQMAgQAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 20 11 -12 -25 AAAAAAAAAAAAAAAAAAAAAAABAQIGAgAAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 17 13 -12 -25 AAAAAAAAAAAAAAQCAAABAQEYCAwEAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 20 14 -13 -26 AAAAAAAAAAAAAAAAAAAAAAEBCAQwCBAAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 20 13 -13 -26 AAAAAAAAAAAAAAAAAAAAAAABAQIYCAAAAAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 17 15 -13 -26 AAAAAAAAAAAABAwCAAABAQFgIDAQAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 19 14 -14 -26 AAAAAAAAAAAAAAAAAAAAAQEIBDAIEAAAAAAAAAAAAAAAAAAAAAA=
#:DUOHAIR - 19 13 -14 -26 AAAAAAAAAAAAAAAAAAAAAAEBAhgIAAAAAAAAAAAAAAAAAAAAAAA=
#:DUOHAIR - 16 15 -14 -26 AAAAAAAAAAAEDAIAAAEBAWAgMBAAAAAAAAAAAAAAAAA=
#:DUOHAIR - 18 15 -16 -26 AAAAAAAAAAAAAAAAAAABAQgEYBAgAAAAAAAAAAAAAAAAAAAA
#:DUOHAIR - 18 14 -16 -26 AAAAAAAAAAAAAAAAAAAAAQECMBAAAAAAAAAAAAAAAAAAAAAA
#:DUOHAIR - 15 16 -16 -26 AAAAAAAAAAQMAgAAAQEBwEBgIAAAAAAAAAAAAAAA
#:DUOHAIR - 18 16 -18 -25 AAAAAAAAAAAAAAAAAAABAQgEwCBAAAAAAAAAAAAAAAAAAAAA
#:DUOHAIR - 18 15 -18 -25 AAAAAAAAAAAAAAAAAAAAAQECYCAAAAAAAAAAAAAAAAAAAAAA
#:DUOHAIR - 15 17 -18 -25 AAAAAAAAAAQMAgAAAQEBgIDAQAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAA
#:DUOHAIR - 17 17 -20 -25 AAAAAAAAAAAAAAAAAAEBCASAQIAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAA
#:DUOHAIR - 17 16 -20 -25 AAAAAAAAAAAAAAAAAAABAQLAQAAAAAAAAAAAAAAAAAAAAA==
#:DUOHAIR - 14 18 -20 -25 AAAAAAAABAwCAAABAQEAAICAAAAAAAAAAAAAAAMBAQAAAAAAAAAAAAAA
#:DUOHAIR - 16 17 -21 -23 AAAAAAAAAAAAAAAAAQEIBIBAgAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAA
#:DUOHAIR - 16 16 -21 -23 AAAAAAAAAAAAAAAAAAEBAsBAAAAAAAAAAAAAAAAAAAA=
#:DUOHAIR - 13 18 -21 -23 AAAAAAAEDAIAAAEBAQAAgIAAAAAAAAAAAAADAQEAAAAAAAAAAAAA
#=
#:RIDE - 26 29 -5 -24 BAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAADgAAAA/v///o4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMTI88fO3LixAQUDAeY4MBAQMCAAAcIEBAREREJBwICAgEHBwYEAA8YERIQGA8=
#:RIDE - 26 30 -5 -24 BAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAADgAAAA/v///o4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMDD3/zgwIChGQUDAeY4MBAQMCAAAcIEBAREREJBAEnPjkgAAAAAA8YERIQGA8=
#:RIDE - 26 29 -5 -24 BAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAADgAAAA/v///o4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMTIwfv/xoChGQUDAeY4MBAQMCAAAcIEBAREREMBwcEAgEAAAAAAA8YERIQGA8=
#:RIDE - 26 29 -5 -24 BAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAADgAAAA/v///g4IEBAQCAgICBDgAAAAAAAAAAPPMzPTExMTI8MDg/H/h2AUDAeY4MBAQMCAAAcIEBAREREJBwICAgEAAAAAAA8YERIQGA8=
#:RIDE - 27 29 -6 -24 AAQEBP7399f3dkAAAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiICAgEBAIE+AAAAAAAAAAABw7WI1OTExMTI8cPHTnx4YkHAQboMHCQEDDgAAAHCBAQERERCQcBAQEAAwMDAgADBgQEBAYD
#:RIDE - 27 29 -6 -24 AAQEBP7399f3dkAAAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiICAgEBAIE+AAAAAAAAAAABw7WI1OTExMDDz/xgQHBIRkHAQboMHCQEDDgAAAHCBAQERERCQYAEx4YEAAAAAADBgQEBAYD
#:RIDE - 27 29 -6 -24 AAQEBP7399f3dkAAAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiICAgEBAIE+AAAAAAAAAAABw7WI1OTExMTIQPHdh3FIRkHAQboMHCQEDDgAAAHCBAQERERCwcDAgEAAAAAAAADBgQEBAYD
#:RIDE - 27 29 -6 -24 AAQEBP7399f3dkAAAAAAAAAAAAAAAAAAAAAAwAAAAAD+///+joiIiIiEhAIE+AAAAAAAAAAABw7WI1OTExMTIcEBQXn/QxgHAQboMHCQEDDgAAAHCBAQERERCQcBAQEAAAAAAAADBgQEBAYD
#:RIDE - 29 29 -8 -24 AAAABAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7EhAKBgYOc4AAAAAAAAAAAAAEOFhPjY5ORERERIMGDg4YOOOaBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwAAAAABAQEBAAAAAAAAAAA=
#:RIDE - 29 29 -8 -24 AAAABAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7EBAKBgYOc4AAAAAAAAAAAAAEOFhPjY5ORERERBx94wQBgGAYBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwAJDwwIAAAAAAAAAAAAAAA=
#:RIDE - 29 29 -8 -24 AAAABAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7EhAKBgYOc4AAAAAAAAAAAAAEOFhPjY5ORERERIIHjO45iGAYBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwEBAAAAAAAAAAAAAAAAAAA=
#:RIDE - 29 29 -8 -24 AAAABAQE/vf31/d2QAAAAAAAAAAAAAAAAAAAAACAAAAAAAAA/////s7ExMLBwcMc4AAAAAAAAAAAAAEOFhPjY5ORERERIMCAoLx/IQYBAQJ8xoqSgsZ8AAAAAAcIEBAREREJBwAAAAAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -9 -25 AAAABAQE/vf31/d2QAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EBAKBgEH+gIAAAAAAAAAAAAIEOFhMjMYmJiMjIUGDAoKGPvnAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8BAAABAQEBAAAAAAAAAAA=
#:RIDE - 29 30 -9 -25 AAAABAQE/vf31/d2QAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EBAKBgEH+gIAAAAAAAAAAAAIEOFhMjMYmJiMjI0+eOPDAHgEAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8ACQ8OCAAAAAAAAAAAAAA=
#:RIDE - 29 30 -9 -25 AAAABAQE/vf31/d2QAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EBAKBgEH+gIAAAAAAAAAAAAIEOFhMjMYmJiMjIQPC9nweBAEAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8BAQAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -9 -25 AAAABAQE/vf31/d2QAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6EhIKBwME+gIAAAAAAAAAAAAIEOFhMjMYmJiMjI0OAAKD/PyAAAAE+Z0VJQWM+AAAAAAAPECEhIiIhEQ8BAAAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -10 -25 AAAABAQE/vf31/d2QACAQIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v4CAQBAQCf4QECAgMBAQEDAgAgQYHCwmIxMJiMjISHDgkJmHvzwwIAPGRESEBgPAAAAAAAADxEhIiIhIRAPAAAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -10 -25 AAAABAQE/vf31/d2QACAQIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v4CgYBAQCf4QECAgMBAQEDAgAgQYHCwmIxMJiMjIyPGjDz4hwAAAAAPGRESEBgPAAAAAAAADxEhIiIhIRAPBAcHBAAAAAAAAAAAAAA=
#:RIDE - 29 30 -10 -25 AAAABAQE/vf31/d2QACAQIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v4CAQBAQCf4QECAgMBAQEDAgAgQYHCwmIxMJiMjISHD4vqeBgAAAAAPGRESEBgPAAAAAAAADxEhIiIhIRAPAAAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -10 -25 AAAABAQE/vf31/d2QACAQIAAAAAAAAAAAAAAAAAAAAAAAAAAAP///v6CwUBA4OcYQECAgMBAQEDAgAgQYHCwmIxMJiMjISDAgGB/PyAAAAAPGRESEBgPAAAAAAAADxEhIiIhIRAPAAAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -11 -25 AAQEBP7399f3dkAAgEBAQIAAAAAAAAAAAAAAAAAAAAAAAAAB//7+/uIBQEAgI/wQICBA4HCQkBAw4BAgIMDgsBiMTCYjISEhwcFDJx58cGBDBgQEBAYDAAAAAAAAAQ8RISIiISEQDwAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -11 -25 AAQEBP7399f3dkAAgEBAQIAAAAAAAAAAAAAAAAAAAAAAAAAB//7+/uIBQEAgI/wQICBA4HCQkBAw4BAgIMDgsBiMTCYjISMnxgx884AAAAADBgQEBAYDAAAAAAAAAQ8RISIiISEQDwIDAwIAAAAAAAAAAAA=
#:RIDE - 29 30 -11 -25 AAQEBP7399f3dkAAgEBAQIAAAAAAAAAAAAAAAAAAAAAAAAAB//7+/uKBgICgo/wQICBA4HCQkBAw4BAgIMDgsBiMTCYjISFh8f9PMQAAAAADBgQEBAYDAAAAAAAAAQ8RISIiISEQDwAAAAAAAAAAAAAAAAA=
#:RIDE - 29 30 -11 -25 AAQEBP7399f3dkAAgEBAQIAAAAAAAAAAAAAAAAAAAAAAAAAB//7+/uKBwEBA4/wQICBA4HCQkBAw4BAgIMDgsBiMTCYjISAgwMBQPx4QAAADBgQEBAYDAAAAAAAAAQ8RISIiISEQDwAAAAAAAAAAAAAAAAA=
#:RIDE - 28 29 -12 -24 BAQE/vf31/d2QABgECDAAAAAAAAAAAAAAAAAAAAAAAAAAQ38fn/xgICgkIu8hAgICHzWkpKCxnwAYIDA4LCYjMYjERAQkFAg0QsHHhwYEAAAAAAAAAAAAAAAAAAHCRERERAQCAcAAAAAAAAAAAAAAA==
#:RIDE - 28 29 -12 -24 BAQE/vf31/d2QABgECDAAAAAAAAAAAAAAAAAAAAAAAAAAQ38fn/xgICgEAt8BAgICHzWkpKCxnwAYIDA4LCYjMYjERAQkVEhh//wgAAAAAAAAAAAAAAAAAAAAAAHCRERERAQCAcAAAAAAAAAAAAAAA==
#:RIDE - 28 29 -12 -24 BAQE/vf31/d2QABgECDAAAAAAAAAAAAAAAAAAAAAAAAAAQ38fn/xwEBAUEvs5AgICHzWkpKCxnwAYIDA4LCYjMYjERAQkFA+3xAAAAAAAAAAAAAAAAAAAAAAAAAHCRERERAQCAcAAAAAAAAAAAAAAA==
#:RIDE - 28 29 -12 -24 BAQE/vf31/d2QABgECDAAAAAAAAAAAAAAAAAAAAAAAAAAQ38fn/x4HAwGBv85AgICHzWkpKCxnwAYIDA4LCYjMYjERAQkFAg1A8HBAAAAAAAAAAAAAAAAAAAAAAHCRERERAQCAcAAAAAAAAAAAAAAA==
#:RIDE - 29 28 -15 -23 BAQE/vf31/d2QACAcAgIMMAAAAAAAIDAQEBAwIAAAAAAAAEBBB5+v/3wwMDYxMfaggICDxoSEhAYDwAAACBAgODwnI6D4ZCIiIhIKBHpAw4ODAgAAAAAAAAAAAAAAAAAAAADBAgICAgIBAMAAAAAAAAAAAA=
#:RIDE - 29 28 -15 -23 BAQE/vf31/d2QACAcAgIMMAAAAAAAIDAQEBAwIAAAAAAAAEBBB5+v/3wgKCYhIe6AgICDxoSEhAYDwAAACBAgODwnI6D4ZCIiIhIKQf/PDAgAAAAAAAAAAAAAAAAAAAAAAADBAgICAgIBAMAAAAAAAAAAAA=
#:RIDE - 29 28 -15 -23 BAQE/vf31/d2QACAcAgIMMAAAAAAAIDAQEBAwIAAAAAAAAEBBB5+v/1wQGAoJPf6AgICDxoSEhAYDwAAACBAgODwnI6D4ZCIiIhILx/oBgAAAAAAAAAAAAAAAAAAAAAAAAADBAgICAgIBAMAAAAAAAAAAAA=
#:RIDE - 29 28 -15 -23 BAQE/vf31/d2QACAcAgIMMAAAAAAAIDAQEBAwIAAAAAAAAEBBB5+//1wMBgcCB948sKCDxoSEhAYDwAAACBAgODwnI6D4ZCIiIhIKBDpBwEBAAAAAAAAAAAAAAAAAAAAAAADBAgICAgIBAMAAAAAAAAAAAA=
#:RIDE - 29 27 -17 -22 BAQE/vf31/d2QADwCAgIGGCAAAAAgOCwkJAQMOAAAAAAAAEBAA4/f774YFBIRkNtQcGAgwYEBAQGAwAAAAAAQECA4Pieh4HwSERERDQMDvABAwMCAgAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#:RIDE - 29 27 -17 -22 BAQE/vf31/d2QADwCAgIGGCAAAAAgOCwkJAQMOAAAAAAAAEBAA4/f774YFBIRkNt8YEAAwYEBAQGAwAAAAAAQECA4Pieh4HwSERERDQIE/4YEAAAAAAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#:RIDE - 29 27 -17 -22 BAQE/vf31/d2QADwCAgIGGCAAAAAgOCwkJAQMOAAAAAAAAEBAA4/f/74YDAYHB/9wQEAAwYEBAQGAwAAAAAAQECA4Pieh4HwSERERjcPDvEAAAAAAAAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#:RIDE - 29 27 -17 -22 BAQE/vf31/d2QADwCAgIGGCAAAAAgOCwkJAQMOAAAAAAAAEBAA4/f/74cDgcDgUPPPngw4YEBAQGAwAAAAAAQECA4Pieh4HwSERERDQMDvEAAAAAAAAAAAAAAAAAAAAAAAAAAAECBAQEBAQCAQAAAAAAAAA=
#:RIDE - 30 25 -20 -20 BAQE/vf31/d2QAD4BAQEBBggwMAgICB81pKSgsZ8AAAAAAABAQACDj9/P9zwMCQzEBEeGDBw4MDAgAAAAAAAAAAAAABAQIDA/L9DQHyiIRERDQOCfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEAAAAAAAAA
#:RIDE - 30 25 -20 -20 BAQE/vf31/d2QAD4BAQEBBggwMAgICB81pKSgsZ8AAAAAAABAQACDj9/P9zwMCQzEBEeePDAAAAAAAAAAAAAAAAAAABAQIDA/L9DQHyiIRERDAODfwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEAAAAAAAAA
#:RIDE - 30 25 -20 -20 BAQE/vf31/d2QAD4BAQEBBggwMAgICB81pKSgsZ8AAAAAAABAQACDj9/P/zwPB4HA5/84JDAAAAAAAAAAAAAAAAAAABAQIDA/L9DQHyiIRERDQOCfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEAAAAAAAAA
#:RIDE - 30 25 -20 -20 BAQE/vf31/d2QAD4BAQEBBggwEAgICB81pKSgsZ8AAAAAAABAQACDj9/P/zwPB4HAgMGDhzYGBAAAAAAAAAAAAAAAABAQIDA/L9DQHyiIRERDQOCfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAQEAAAAAAAAA
#=
#:S SHOP 26 35 0 0 AIDA4PD4GAQEBP7+///+/gQEBBj48ODAgACBo+MjISEhIaGhoSM/v6MhoaGhISEhIyPjIQMA/wDAICAA6K9IAOeoKADPqsgA4MDgAP8AAAAPCMkqGpgbKMsICwoKCMsoG5gbKMsIDwAAAAAAAQIEBAQCAQAAAAAAAQIEBAQCAQAAAA==
#:S SEAT0 32 31 0 0 AAAAAAD43Nxc3NgQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAP7///7ESEgIBAQABAQ4AAAAAAAAAAAAAAAAAAADz7OyEtDR0eEBAT8/AAQEJBTPGCAAAAAAAAAAAAAAAAAHyBAQ0RERCQPID8/ICIBAAAAPmNBSUFjPgAAAAA=
#:S SEAT1 32 31 0 0 AAAAAAD43Nxc3NgQ8BAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAP7///7CQUDAAAQEBAQ4AAAAAAAAAAAAAAAAAAADz7OyEtDR0eEBAT8/AAQEJBTPGCAAAAAAAAAAAAAAAAAHyBAQ0RERCQPID8/ICIBAAAAPmNBSUFjPgAAAAA=
#:S SEAT2 32 31 0 0 AAAAAADs3t5e3swA8AAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAP7///7CQUDAAAQEBAQ4AAAAAAAAAAAAAAAAAAADz7OyEtDR0eEBAT8/AAQEJBTPGCAAAAAAAAAAAAAAAAAHyBAQ0RERCQPID8/ICIBAAAAPmNBSUFjPgAAAAA=
#:S SEAT3 32 31 0 0 AAAQEBD43Nxc3NgA8AAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAP7///7CQUDAAAQEBAQ4AAAAAAAAAAAAAAAAAAADz7OyEtDR0eEBAT8/AAQEJBTPGCAAAAAAAAAAAAAAAAAHyBAQ0RERCQPID8/ICIBAAAAPmNBSUFjPgAAAAA=
#:S SEAT4 32 31 0 0 AAAQEBD43Nxc3NgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAP7///7ESEgIBAQABAQ4AAAAAAAAAAAAAAAAAAADz7OyEtDR0eEBAT8/AAQEJBTPGCAAAAAAAAAAAAAAAAAHyBAQ0RERCQPID8/ICIBAAAAPmNBSUFjPgAAAAA=
#:S PARK 32 31 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAAAAAAAAAAAAAAQEBAQ4AAAAAAAAAAAAAAAAAAADz7OzExMTEyMDHzkIBAQEJBTPGCAAAAAAAAAAAAAAAAAHyBAQ0RERCRfOAsMBAIBAAAAPmNBSUFjPgAAAAA=
#:S KIDWIND 25 21 0 0 wODg4MAAmP/u7O+O7O8CAAAAAAAAAAAAAAABAQMECAgIa9vXVtbYaAgIHPwcAAAAAAAAAAAADBISDAQHBwQHBwYEBAwTEgwAAAAA
#:S KIDFLY0 25 21 0 0 AAAAAAAAYPy4sLw4sLwIAAAAAAAAAAAAAAAAAAAECBIjj29fWltjoBAMAgAAAAAAAAAAAAAAAAAAAAEfAQEfAQEAAAAAAAAAAAAA
#:S KIDFLY1 25 21 0 0 AAAAAAAAYPy4sLw4sLwIAAAAAAAAAAAAAAAAAAACDBIjj29fWltjoBAIBAAAAAAAAAAAAAAAAAAAEA0DAQEDDREAAAAAAAAAAAAA
#:S GW0 16 25 0 0 AACAwMCAwODg4ODAAAAAAAAAAwcBgEf3//73Q4IAAAAAAAAAABMe/x8f/x4TAAAAAAAAAAAAAAEBAAEBAAAAAA==
#:S GW1 16 25 0 0 AACAwMCAwODg4ODAAAAAAAAAAwcBgEf3//73Q4IAAAAAAAAAAJNePx8fP16TAAAAAAAAAAABAQAAAAAAAQEAAA==
#:S WALK0_M 15 26 0 0 AAAA/P7+/v7+/vy4ODgAAAAA/////////wMDAAAAAAAAA//////zAwAAAAAAAAAAAAMDAwMDAwAAAAAA
#:S WALK1_M 15 26 0 0 AAAA/P7+/v7+/vy4ODgAAAAA/////////wMDAAAAAMDw////f///++CAAAAAAAMDAwMDAwMDAwMDAwAA
#:S WALK2_M 15 26 0 0 AAAA/P7+/v7+/vy4ODgAAAAA/////////wMDAAAAAAAAA//////zAwAAAAAAAAAAAAMDAwMDAwAAAAAA
#:S WALK3_M 15 26 0 0 AAAA/P7+/v7+/vy4ODgAAAAA/////////wMDAAAAAADA////////88AAAAAAAAMDAwMDAwMDAwMDAwAA
#:S WALK0 15 26 0 0 AAAAAPjc3Fzc2BAQEAAAAAAAAPv7///7AQEAAAAAAAAAAAH//+EBAAAAAAAAAAAAAAADAwMCAAAAAAAA
#:S WALK1 15 26 0 0 AAAAAPjc3Fzc2BAQEAAAAAAAAPv7///7AQEAAAAAAACA4HkfDz3xwAAAAAAAAAADAwICAAACAwMCAAAA
#:S WALK2 15 26 0 0 AAAAAPjc3Fzc2BAQEAAAAAAAAPv7///7AQEAAAAAAAAAAAH//+EBAAAAAAAAAAAAAAADAwMCAAAAAAAA
#:S WALK3 15 26 0 0 AAAAAPjc3Fzc2BAQEAAAAAAAAPv7///7AQEAAAAAAAAAgPl/H3nhgAAAAAAAAAACAwMCAAADAwICAAAA
#:S KIDPUSH 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAAAAAABh21dX11loCAgc/BwAAAwSEgwEHxQEBwYEBAQMExIM
#:S KIDYELL 18 21 0 0 AAAAmP/u7O+O7O8CAAAAAAAAAgQICAhr29dW1thoCAgc/BwAAAwSEgwEBwcEBwcGBAQMExIM
#:S KID0 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAAAAAABh29dX19loCAgc/BwAAAwSEgwEBwcEBwcGBAQMExIM
#:S KID1 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAACAgIDh21dX11loCAgc/BwAAAwSEgwEBAQEBwYEBAQMExIM
#:S KID2 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAEBAQEDh21dX11loCAgc/BwAAAwSEgwEBAQEBwYEBAQMExIM
#:S KID3 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAAAAAABh21dX11loCAgc/BwAAAwSEgwEBwQEBwYEBAQMExIM
#:S SCOOT 25 13 0 0 AAAAAAAAAAAAAAAAAAAAAAAM/AwAAAAAAAAAAAAMEhIMBAQEBAQEBAQEDBMSDAAAAAA=
#:S DOGLEAP 17 9 0 0 gsR4cHA4ODg4ODh8/tueHAwAAAAAAAAAAAAAAAAAAAEBAA==
#:S SAT_G 16 12 0 0 HD4OBD6///e/HhAAAAAAAAAAAAgODw8PDw8MCAgICA4=
#:S WHEELBIG 15 15 0 0 4PicjoaDg/+Dg4aOnPjgAw8cODBgYH9gYDA4HA8D
#:S CATP0 15 10 0 0 HCMq4qOckJCQkJCQ+AYBAAIBAQAAAAAAAAEBAgAA
#:S CATP1 15 10 0 0 HCMq4qOckJCQkJCQ+AYBAAAAAwADAAADAAMAAAAA
#:S DOGP0 14 9 0 0 PDye/3x4cHBwcPD4BAIAAAEAAAAAAAAAAAEAAA==
#:S DOGP1 14 9 0 0 PDwe//x4cHBw8PB4BAIAAAABAQAAAAABAQAAAA==
#:S SAT 14 16 0 0 AAAM/vb21vd3TgQAAAAgGAT+/v///sDAwMDw8A==
#:S WHEEL0 13 13 0 0 8PxeRkdD/0NDRk788AEHDgwYGB8YGAwOBwE=
#:S WHEEL1 13 13 0 0 8PweJifDY5uHBg788AEHDgweGRgYGA0PBwE=
#:S WHEEL2 13 13 0 0 8PweDhejQ6MTDg788AEHDg4ZGBgYGQ4OBwE=
#:S WHEEL3 13 13 0 0 8PweBoebY8MjJh788AEHDw0YGBgZHgwOBwE=
#:S O_BIG 13 13 0 0 fP7//48OHA6P///+fAAAAQMHDx4PBwMBAAA=
#:S O_HEART 11 11 0 0 Pn//58aMxuf/fz4AAAABAwcDAQAAAA==
#:S BUTTON 11 11 0 0 +AQCAQEBAQECBPgAAQIEBAQEBAIBAA==
#:S DOGSIT 12 11 0 0 QIAAgMDg+Pz33jw8AAAHBwcHBwUDBwQA
#:S BIG_A 10 13 0 0 +Pz+x8PDx/78+B8fHwEBAQEfHx8=
#:S BIG_B 10 13 0 0 ////w8PD5/++HB8fHxgYGB0fDwc=
#:S MAILBOX 7 9 0 0 DgsL+w8PDgAAAAEAAAA=
#:S SKATE0 13 5 0 0 AwYeHgYGBgYGHh4GAw==
#:S SKATE1 13 5 0 0 AwYeFgYGBgYGHhYGAw==
#:S HAT 12 3 0 0 AAAABgcHBwcGBAQE
#:S CAPBACK 9 3 0 0 BAQEBgcHBwcG
#:S H_EMPTY 7 6 0 0 BgkRIhEJBg==
#:S H_CRACK 7 6 0 0 Bg8LNB8PBg==
#:S O_SMALL 9 8 0 0 Dh8/cuRyPx8O
#:S HAIRTOP 9 4 0 0 DAgMDg4ODgwA
#:S H_FULL 7 6 0 0 Bg8fPh8PBg==
#:S DOWNW 7 8 0 0 EDB//38wEA==
#:S H_SMALL 5 4 0 0 AgcOBwI=
#:S UPW 7 8 0 0 CAz+//4MCA==
#:S BALL0 5 5 0 0 DhsfHw4=
#:S BALL1 5 5 0 0 Dh8dHw4=
#:S BALL2 5 5 0 0 Dh8fGw4=
#:S BALL3 5 5 0 0 Dh8XHw4=
#:S ROCK 5 4 0 0 Bg8PDwY=
#:S BEE0 3 2 0 0 AgIC
#:S BEE1 3 2 0 0 AQIB
#=
#:TUMBLE - 19 28 0 0 AAAAAAAAAACAfmNRSUFjPgAAAHAMBAQCAh7jBAQICBAQ4AAAAAAAAAAAAAf8wwAAfIJBIR8BAYJ8AAAAAAAAAQ8GAgEAAQEBAQEAAA==
#:TUMBLE - 21 25 0 0 AD5jwXlBYz4AAAAAAAAAAAAAAAAAgGAcGyhIiAQEBAQE6BAoSIgICBDgAwwAAAAAAgUOCBAwY0TI+A8ICAQDAAAAAAAAAAAAAAAAAAAAAQAAAAAA
#:TUMBLE - 26 18 0 0 PmNBSXHjPgAAAMAgEAgICHySERERYYGCfAAAAAAAAAADHOYFBAgICBgYEBARERkZGRkeGAAAAAAAAAAAAAEBAgAAAAAAAAAAAAAAAAAA
#=
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgIDAwOBgYLjYmPj48ODgwMDAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA4Pj8/v8/z/fz/f7///f//wD//////w8PDw8PDvz48MAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAH5/f39/H3h/f39/f39/f39/fwB/f39/f398eHh8f39/f////v7+fHx8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAwOD8/v7+/v7+AP7+/v7+/v7+/v7+/v7+/v6+vr6+nt7e/v78AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIGBweHh8///888///36L9////////+8f//////+DAQWPx///////4MCAAAAA
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAwEBgoODgwMCAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA4Pj8/j7P9/v9/vf3/wD/////jw8PDgz48OCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABwfn5+fgJ8fn5+fn5+fn4Cfn5+fn56cnp+fn5+/Hx8fHx4eHh4ODw8HBwcDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAiIzO//+ff//w3z////9/f3///////z8fe3v7+///AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJDY3N7//fP/n/P8f7/////7/f4//////z4/P7/////fz48OAAAAAAAAAAAAAAAAAAA
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg8Pg8zvb7/fb+cP///48ODIz44MCAgICAgICAgICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgMfn9/PyF/f39/f38Pf39/f39/f39+cHBwcHBwMDAwMBAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIiMz+37zzf8T7//+72+f////h5/P////48EAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEDw8BBgf//////////w8PDwsPBQMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA8Pic7PL6/QH+/syMyPDAwMDAwMDAwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIDZ/d29wb39vbz9/b0d/f39gQEBAQEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGFhwHHP////7//x8XHxcPAwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA////9wd///uDP//gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADgOOj0+AL8zMjw4MDAQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAj+05j3/9f//2N9fjAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4/Pyf//+fffEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+8PDw8MDAwMDAwMDAwMDAwMDAAAAAAAAAAAAAAAAPD+/v7OnDDgwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADHx/j4+PjY2NjY2NjY4ODA39/
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcHh4fHx4eGBgYGAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAALn5////+dHR8MAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMAAAAAAAAAAAAAAAAAAAAAABAQEBAT4+AAAAAAAAAAAAAAAAAAAAAAAP7y/uT8/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA9/j4+MjIyMjIwMDAz8xMRAMDAwMDCzs3zAAAAAAAAAAAAAAAAAAAAAAP////6AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8AwMDDDAwMDAzM/zAT09wMAgIBAMAAAD4Dw8ERAQE
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKC4uLy4uLAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGfn////7gcCAAAAAAAAAAAAAAAAAAAAAAAA8MDAgICAgICAgICAgAACAgICfIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAALj/v/3hwAAAAAAAAAAAAAAAAAAAAAAAAAAAc8xMdEREREhIcEf+AgGhkYmFg+Y4OBAQEDAgAAAAAAAAAAAAOCwICAgICAAGB8fGAAHHxwYACAgICAgICAgICAgICAgICAgICcoMDAxMTEpKTcuIiMhICAgICAvODgwMjA4LyAgICAgICAgICAg
#:ZOOM - 72 40 0 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPC4uLi4sCAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPf3//73AwIAAAAAAAAAAAAAAAAAAAAA+ODgwMDAwMDAwMBAAAEBAQE+wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPP/P/PDAAAAAAAAAAAAAAAAAAAAAAAAAPMMDDRERERI8Ie+wkEhEQkFA+Y4EJAQMOAAAAAAAAAAADgsLOw8PDgACAhISEhITw8MDAxPT0xISAgICAhISEhISAgICAhISElKTAwMDAxKTUtISAgICAhISEtOTAwMDgtISEhISAgICAhISE9ISAgI
#=
#:GIVE 0 72 2 0 1 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICAgMDg4ODgwAAAAAAAIHC4uLCwsPBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAPgEBAQEAQMDAwMDAwMDA4OD4AAAAABg8BB/e/vreDggAAAAAAAID9/7/9/dAgAAAAAAAAAAAAAAA
#:GIVE 19 72 2 0 3 AAAAAAAAAOAwEJAQOOYDBQkRIUHCvofwSERERDQMDPMAAAAAAAAATnn/f3//eU4AAAAAAAAA//8D//8ABwAAAAAAAAAAAAAACAhISEhISAsODAxMTktISAgICAhISEhJSgwMDAxMSklISAgICAhISEhPTAgPDAhISEhISAgMDw9MT09ISAgICAhISEhISAgI
#:GIVE 3/700/900 11 3 36 1 AKCgoPBYWFhY8AAOBzsGAAEBAQFBMAAAAAAAAAAAAAEO
#:GIVE 3 11 3 37 0 AAAAAAAAgICAgAAgICIyOjs7OzP7AwAAAAAAAAAAAAcA
#:GIVE 3 12 3 39 0 AAAAAICA4PBwcHBgAgICAwMDA/sD4BgAAAAAAAAAAAcOAQAA
#:GIVE 3 9 1 45 0 YHBwQEhYODgw
#:GIVE 3/1200 9 1 48 0 sLi4+NjQ4ODA
#:GIVE 3 11 2 48 0 gICAwODg4ODAAAAgKAQEBA4PBwcHBg==
#:GIVE 14 15 3 45 1 AAAAwDAkBFQGDw8PDwZgQDAOAQAAAAAAAAAAAAAAAQ4AAAAAAAAAAAAAAAAA
#:GIVE 4 12 4 36 1 AAAAAACAAAAAgAAADhEYBR3AIAQk0AcIAAAATjeGgACAhjdOAAAAAAAHAwQHAwQA
#:GIVE 17 12 4 37 1 AACAgAAAQEBAwIAADhgIAR5QEAQi4I8EAAAATl7DgEDAhnInAAAAAAAHAwQHAwQA
#=
#:WAVE 4 12 4 37 1 AIAAgIBAAAAAQIAABwgMAo5gEAISaIMEAAAAJxvDwADAwxsnAAAAAAAHAwQHAwQA
#:WAVE 4 12 4 36 1 AIAAgIBAAAAAQIAABwgMAo5gEAISaIMEAAAAJxvDwADAwxsnAAAAAAAHAwQHAwQA
#:WAVE 4 12 4 35 1 AIAAgIBAAAAAQIAABwgMAo5gEAISaIMEAAAAJxvDwADAwxsnAAAAAAAHAwQHAwQA
#:WAVE 4 12 4 34 1 AIAAgIBAAAAAQIAABwgMAo5gEAISaIMEAAAAJxvDwADAwxsnAAAAAAAHAwQHAwQA
#:WAVE 5/900/700 5 2 42 2 gICAQD8ODQcAAA==
#:WAVE 5 4 1 45 2 wF8YBg==
#:WAVE 5 4 1 45 2 wF8YBg==
#:WAVE 5 4 1 45 2 wF8YBg==
#:WAVE 5/900/700 17 2 45 2 wF8YBgAAAAAAAAAAAAAgmAYAAAAAAAAAAAAAAAAAAAAHAA==
#:WAVE 5 19 1 45 2 wF8YBgAAAAAAAAAAAAAACA4IBA==
#:WAVE 5 19 1 45 2 wF8YBgAAAAAAAAAAAAAACA4IBA==
#:WAVE 5 19 1 45 2 wF8YBgAAAAAAAAAAAAAACA4IBA==
#:WAVE 5 19 1 45 2 wF8YBgAAAAAAAAAAAAAACA4IBA==
#:WAVE 3 33 4 29 1 AAAAAICAAAAAgMDAwMCAAAAAAAAAAAAAAAAAAAAAAAAAAACI99/88Nwejejg828HhEA/AAAAAAAAAAAAAAAAIJgGAAy9ef9/f/9ecv8/P/ExIAAAAAAAAAAAAAAAAAAAAAcABAYHAQAAAAAFBgcEAAcEAAAAAAAAAAAAAAAAAAAAAAAA
#:WAVE 3 14 4 28 1 AAAAAIAAAACAAAAAAAAAAIhn0CQEIMAdBRgRDgAMTjeGgACAhjdOAAAABAQCBwEAAAAFAwYAAAA=
#:WAVE 3 13 4 28 1 AAAAAIAAAACAAAAAAAAAiGfQJAQgwB0FHw4ADE43hoAAgIY3TgAABAAEAAQHAAQCBgAAAA==
#:WAVE 3 10 4 29 1 AAAAgAAAAIAAAACIZ9AkBCDAHQIMTjeGgACAhjdOAAIFAwcEAwcAAA==
#:WAVE 3 14 4 24 1 AAAAgICAgACAgICAAAAAiM8fOz+3EJ384NEfAkgKPbtLf7EAsX9//3lOBgIFAAAAAAEBAAQHAAA=
#:WAVE 3 13 4 23 1 AAAAgAAAAIAAAAAAAACIR9AkBCDAXYUYEQ7wTjeGgACAhjdOAAAABQIHBQAABAUDBgAAAA==
#:WAVE 3 12 4 23 1 AAAAgAAAAIAAAAAAAIhH0CQEIMBdhR8O8E43hoAAgIY3TgAABQQBAAMEBAIGAAAA
#:WAVE 3 10 4 23 1 AAAAgAAAAIAAAACIR9AkBCDAXbrwTjeGgACAhjdOAAIEAwcEAwcBAA==
#:WAVE 3 14 4 18 1 AAAAgICAgACAgICAAAAACQ+fOz+XEJ08IBH/oiEPu0H4f7EAsX9L83W9BAYBAAABAAEBAAADAgA=
#:WAVE 3 13 4 17 1 AAAAgAAAAIAAAAAAAAAJB9AkBCDAXYUYEQ4RTjeGgACAhjdORAAABAIHAQAAAAUDBgQAAA==
#:WAVE 3 12 4 17 1 AAAAgIAAAICAAAAAAAkO1/QgJOCd2J0OEW95sQaAgAaxeQo0BAYBAAQHAAEBAAAA
#:WAVE 3 12 4 17 1 AAAAgIAAAICAAAAAAAkO1/QgJOCd34IAEW95sQaAgAaxeQo0AAAEBwQDBwQDBAAA
#:WAVE 3 15 4 12 1 AAAAAICAgICAgICAAAAAAACIMd7699DAuTgA0YIAAOZNfPZ/MYaGMX8PMQpEBgcGAQAAAAQCBgQGAgAA
#:WAVE 3 15 4 10 1 AAAAAICAAACAgAAAAAAAAAAID5f0ICTg3RgdCR8OABB2ebEGgIAGsXnwhwAABAAGBQYBAAAFBgUGAAAA
#:WAVE 3 13 4 10 1 AAAAAICAAACAgAAAAAAACA+X9CAk4N0YHQ4AEHZ5sQaAgAaxefCHBAAAAgAEBwABAQAAAA==
#:WAVE 3 12 4 11 1 AAAAgIAAAICAAAAAAAgPl/QgJODdHwIAEHZ5sQaAgAaxefCHAAYHBwQDBwQHAAAA
#:WAVE 3 14 4 7 1 AAAAgICAgICAgIAAAAAACA/f+/fQwPn4wBECAOB+aW9/MYaGMX/uWA/CBwAFAAAGBAIGBAcAAAA=
#:WAVE 3/600/500/400/300 15 4 5 1 AAAAgIAAAICAAAAAAAAAAAgP1/QgJODd2B0JHw8BAE55sQaAgAaxeUsJAAAABAYFAgUABAMGBQYAAAAA
#:WAVE 3 13 4 5 1 AAAAgIAAAICAAAAAAAAID9f0ICTg3dgdDgEATnmxBoCABrF5SwkABAYCBAADAAEBAAAAAA==
#:WAVE 3 11 4 6 1 AACAgAAAgIAAAAAID9f0ICTg3d88AU55sQaAgAaxeUsJAAcHBAMHBAQAAAA=
#:WAVE 3 14 4 1 1 AAAAgICAgICAgIAAAAAACA/f+/fQwPn4wBECAABOef9/MYaGMX/vQagDBAYBAAAABAIGBAMGAAA=
#:WAVE 3 13 4 0 1 AAAAgAAAAIAAAAAAAAAIB9AkBCDAHQUYEQ4ATjeGgACAhjdOkAAABAIHAQAAAAUDBgQAAA==
#:WAVE 3 12 4 0 1 AAAAgAAAAIAAAAAAAAgH0CQEIMAdBR8OAE43hoAAgIY3TpAABAYBBAcABAIGBAAA
#:WAVE 3 10 4 1 1 AACAAAAAgAAAAAgH0CQEIMAdAgBON4aAAICGN06QAAQDBwQDBwYAAA==
#:WAVE 3 10 4 0 1 gIAAgICAgAAAAP/XEN384NEfAgB/sQCxf3//mX4QAAABAQAEBwMAAA==
#:WAVE 3 7 4 0 1 AIAAAAAAACDAHQUYEQ6AhjdOAAAAAAUDBgAAAA==
#:WAVE 3 6 4 0 1 AIAAAAAAIMAdBR8OgIY3TgAABAIGAAAA
#:WAVE 3 4 4 0 1 AIAAACDAHQKAhjdOAwcAAA==
#:WAVE 3 3 4 0 1 gAAA0R8C/3lOBwAA
#:WAVE 37 1 1 0 2 Dg==
#:WAVE 24 11 4 50 1 QJCYCAAAAAiQAADAI/X9CAAI1DdAgAMA///4APz//AAHAAQHAwcAAwMHAAA=
#=
#:HUG 3 16 4 38 1 AICAgADARA4cTsSAAAAAAAcPBA6M7nASEHrrh4RAQEAAAAAnPNgDwMAD2DwnAAAAAAAAAAAHBAcDBAcEAAAAAA==
#:HUG 2 5 1 44 1 BgkSCQY=
#:HUG 2 5 2 44 0 AIAAgAADBAkEAw==
#:HUG 2 6 2 44 0 AICAgIAAAQIEBAIB
#:HUG 2 5 2 45 0 gECAQIABAgQCAQ==
#:HUG 3 5 2 45 0 wCBAIMAAAQIBAA==
#:HUG 2 8 2 44 0 IDAAsMBAAAAAAAAFDhwuBA==
#:HUG 2 5 1 44 0 MEiQSDA=
#:HUG 2 5 1 47 1 BgkSKQY=
#:HUG 2 8 2 44 0 GCRIJJgAgAAAAAADBAkEAw==
#:HUG 2 9 2 44 0 CBg2AIaEgIAAAAAAAQIEBAIB
#:HUG 2 5 2 48 0 gECAQIABAgQCAQ==
#:HUG 2 8 2 45 0 BgkSySZAIMAAAAAAAQIBAA==
#:HUG 2 5 1 45 0 AwQJBAM=
#:HUG 2 9 2 44 0 AQIEJDIBsMBAAAQOHA4EAQAA
#:HUG 2 8 1 44 0 AQIEMkmQSDA=
#:HUG 2 5 2 45 0 AQIBAAAGCRIJBg==
#:HUG 2 7 2 45 0 AIAYpEgkGAMECQQDAAA=
#:HUG 2 8 2 45 0 AIGImLYABgQBAgQEAgEAAA==
#:HUG 2 5 2 46 0 gECAQIABAgQCAQ==
#:HUG 2 7 2 46 0 wCBGKdIJBgABAgEAAAA=
#:HUG 2 5 1 48 0 AwQJBAM=
#:HUG 6 8 3 46 0 QODB40cDAQAAAAEAAAAAAAAAAACAQEBA
#:HUG 4 12 4 39 1 AIAAgIBAAAAAQIAABwgMAo5gEAISaIMEAAAAJxvDwADAwxsnAAAAAAAHAwQHAwQA
#:HUG 9 12 4 38 1 AIAAgIBAAAAAQIAABwgMAo5gEAISaIMEAAAAJxvDwADAwxsnAAAAAAAHAwQHAwQA
#:HUG 2 20 4 29 1 AAAAAICAgIAAAICAAIDAwMDAgAAAAIj33/v/3x8FCBwPj+///e+HBAAMvXn/f3//eU4AACc8/z8//zwnBAYHAQAAAAAFBgAAAAAHBAAHBAA=
#:HUG 2 14 4 28 1 AAAAAIAEDhyOBAAAAAAAAIhn0CQEIMAdBRgRDgAMTjeGgACAhjdOAAAABAQCBwEAAAAFAwYAAAA=
#:HUG 2 13 4 28 1 AAAAAICAAACAgAAAAAAAiO+39CAk4N0YHQ4ADEJ5sQaAgAaxeU4ABAAEAAAEBwABAQAAAA==
#:HUG 2 11 4 29 1 AAAAgIYJEomGAAAAiO+39CAk4N0fAgxCebEGgIAGsXlOAAIFBwQDBwQHAAA=
#:HUG 2 14 5 24 0 AAAAAAAAAAAAAIAAgAAAAAAAgICAgICDhIkEAwAAiM8fO5fQwPn4wBECAEQKPct/MYaGMX//eU4CAAIFAAACBAIGBAcAAA==
#:HUG 2 15 5 24 0 AAAAAAAAAAAAAICAgIAAAAAAgAAAAIAAAQIEBAIBAIhH0CQEIMBdBRgRDgAASE43hoAAgIY3TgAAAAAABAIHBQAAAgUDBgAAAAAA
#:HUG 2 15 5 24 0 AAAAAAAAAAAAAIBAgECAAAAAgIAAAICAAAECBAIBAIjPl/QgJOCdGB0OAAAASAp5sQaAgAaxeU4AAAAABgIFBAADAAEBAAAAAAAA
#:HUG 2 14 5 25 0 AAAAAAAAAAAAwCBAIMAAAACAAAAAgAAAAQIBAACIR9AkBCDAHQIAAAAARE43hoAAgIY3TgAAAAAABAQDBwQDBwAAAAAAAA==
#:HUG 2 14 4 20 1 AAAAgICAgACAgICAAAAACM8fOz+XEJ08IBH/AsLw/g83f7EAsX9zDHlOBAYBAQAAAAEBAAYGAAA=
#:HUG 2 20 5 19 0 AAAAAAAAAAAAAAAAAAAgMACwwEAAAACAAAAAhA4cDgQAAAAAAAEAAAAIR9AkBCDAXYUYES4YAAAAAAAAQU43hoAAgIY3TgwAAAAAAAAAAAAEAgcBAAAEBQMGBAAAAAAAAAAAAA==
#:HUG 2 19 5 19 0 AAAAAAAAAAAAAAAAAAAwSJBIMAAAAICAAACAgAAAAAAAAAAAAAAACE+X9CAk4J3YnS4AAAAAAAAAQYx5sQaAgAaxeUIMAAAAAAAAAAQGAQAEBQABAQAAAAAAAAAAAAA=
#:HUG 2/900/1200/1500 11 4 20 1 AAAAgAAABokSCQYACEfQJAQgwF2CAMJON4aAAICGN04MAAAEAwcEAwcEAAA=
#:HUG 2 22 5 16 0 AAAAAAAAAAAAAACAAIAAAAAYJEgkGAAAAICAgICAgICDBAkEAwAAAAAAAAAACQ7e+7fQwLk4ANGCAAAAAAAAAAAACV9Yvn8xhoYxf7s9egwAAAAAAAAAAAQGAQAAAAQCBgQDBAAAAAAAAAAAAAA=
#:HUG 2 26 5 13 0 AAAAAAAAAAAAAAAAAACAgICAAAAIGDYABgQAAAAAgIAAAICAAAAAAQIEBAIBAAAAAAAAAAAAFg7X9CAk4J3YnQkfDgAAAAAAAAAAAAAAAANLebEGgIAGsXkGRAAAAAAAAAAAAAAAAAACBAYFBgEAAAUGBQQEAAAAAAAAAAAAAAAAAA==
#:HUG 2 19 5 13 0 AAAAAAAAAAAAAAAAAACAQIBAgAAAAACAgAAAgIAAAAAAAQIEAgEAABYO1/QgJOCd2J0OAAAAAAAAAANLebEGgIAGsXkGRAAAAAAAAAIEBgEABAcAAQEAAAAAAAAAAAA=
#:HUG 2 24 5 15 0 AAAAAAAAAAAAAAAAwCBAIMAAAAYJEgkGAAAAgAAAAIAAAAAAAAECAQAAAAAAAAAAHAkH0CQEIMBdggAAAAAAAAAAAAAAAAAABU43hoAAgIY3TkQAAAAAAAAAAAAAAAAAAAAEAwcEAwcBAAAAAAAAAAAAAAAAAAAA
#:HUG 0 29 4 10 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwQJBAMAAAAAgICAgICAgIAAAAAAAAAAAAAAAAAAAAAAAAAACA8f2ffQwPn4gNGCAAAAAAAAAAAAAAAAAAAAABB2n/x/MYaGMX9B/r5IAAAAAAAAAAAAAAAAAAA=
#:HUG 2 29 1 10 4 BAAAAgAAAAQCBgQHAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 0 30 4 9 0 AAAAAAAAAAAAAAAAAAAAAAAgMACwwEAAAQIEBAIBAAAAAIAABA6cDgQAAAAAAAAAAAABAAAAAAAAAAAAAAAIB9AkBCDAHQUYEQ4AAAAAAAAAAAAAAAAAAAAAAJBON4aAAICGN07CAAAAAAAAAAAAAAAAAAAAAAAA
#:HUG 2 30 1 9 4 BAQCBwEAAAAFAwYAAAAAAAAAAAAAAAAAAAAAAAAA
#:HUG 0 29 4 9 0 AAAAAAAAAAAAAAAAAAAAAAAwSJBIMAAAAQIEAgEAAAAAgAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAfQJAQgwB0FHw4AAAAAAAAAAAAAAAAAAAAAAJBON4aAAICGN07CAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 2 29 1 9 4 BAACAQQHAAQCBgAAAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 2 27 5 10 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQIBAAAAgAAGCZIJBgAAAAAAAAAAAAAAAAAAAAAAAAgH0CQEIMAdAgAAAAAAAAAAAAAAAAAAAAAAkE43hoAAgIY3TsIAAAAAAAAAAAAAAAAAAAAAAAQEAwcEAwcAAAAAAAAAAAAAAAAAAAAAAAAA
#:HUG 2 25 5 6 0 AAAAAAAAAAAAAIAAgAAAAAAAAAAYJEgkGAAAAICAgICAgIOECQQDAAAAAAAAAAAAAAAACA/f+/fQwLn4wBECAQAAAAAAAAAAAAAAAK5J738xhoYxf/Zob0EAAAAAAAAAAAAAAAQFBwAABAQCBgQHAAAAAAAAAAAAAAAAAAA=
#:HUG 0 31 4 5 0 AAAAAAAAAAAAAACAgICAAAAAAAAACBg2AAYEAAAAAQAAAIAAAACAAAABAgQEAgEAAAAAAAAAAAAAAAAAAAAACAfQJAQgwB2FGBEOAQAAAAAAAAAAAAAAAAAAAAAAAE43hoAAgIY3TgUAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 2 31 1 5 4 BAIHBQAABAUDBgAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 2 16 5 5 0 AAAAAAAAAAAAAACAQIBAgAAAAICAAACAgAAAAQIEAgEACA/X9CAk4N3YHQ4BAAAAAE55sQaAgAaxeUsJAAAAAAQGAgQAAwABAQAAAAAAAAA=
#:HUG 2 26 5 6 0 AAAAAAAAAAAAAMAgQCDAAAAAAAAABgkSCQYAAICAAACAgAAAAAECAQAAAAAAAAAAAAAAAAgP1/QgJODd3zwBAAAAAAAAAAAAAAAAAAAATnmxBoCABrF5SwkAAAAAAAAAAAAAAAAAAAAABwcEAwcEBAAAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 0 31 4 1 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADBAkEAwAAAICAgICAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA/f+/fQwPn4wBECAAAAAAAAAAAAAAAAAAAAAAAAAE55/38xhoYxf+9BqAMAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 2 31 1 1 4 BAYBAAAABAIGBAMGAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 0 32 4 0 0 AAAAAAAAAAAAAAAAAAAAIDAAsMBAAAAAAAABAgQEAgEAAACABA4cjgQAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAIB9AkBCDAHQUYEQ4AAAAAAAAAAAAAAAAAAAAAAAAAAE43hoAAgIY3TpAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 2 32 1 0 4 BAIHAQAAAAUDBgQAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 0 31 4 0 0 AAAAAAAAAAAAAAAAAAAAMEiQSDAAAAAAAAABAgQCAQAAAICAAACAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA/X9CAk4N0YHQ4AAAAAAAAAAAAAAAAAAAAAAAAAAE55sQaAgAaxed4QAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 2 31 1 0 4 BAYBAAQHAAEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 2 28 5 2 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAECAQAAhgkSCYYAAAAAAAAAAAAAAAAAAAAAAAAAAAAIB9AkBCDAHQIAAAAAAAAAAAAAAAAAAAAAAAAATjeGgACAhjdOEAAAAAAAAAAAAAAAAAAAAAAAAAAEAwcEAwcEAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 2 20 5 0 0 AAAAAACAAIAAAAAAAAAAGCRIJBiAgIAAg4SJhAMAAAAAAAAAAAAAAPv/1xDd/ODRHwIAAAAAAAAAAAAAf3+xALF/fx9JXpAAAAAAAAAAAAAAAAABAQAEBAYAAAAAAAAAAAAAAA==
#:HUG 0 29 4 0 0 AAAAAACAgICAAAAAAAAACBg2AAYEAAAAAAAAAAEAAIAAAQIEBAIBAAAAAAAAAAAAAAAAAAAAAAAAAAQgwB0FGBEOAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICGN04AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 2 29 1 0 4 AAAFAwYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 2 10 5 0 0 AAAAAACAQIBAgAAAgIAAAQIEAgEgJODdGB0OAAAAgIAGsXlOAAAAAAcAAQEAAAAAAAA=
#:HUG 2 21 5 0 0 AAAAAADAIEAgwAAAAAAAAAYJEgkGAAAAgAAAAQIBAAAAAAAAAAAAAAAAJAQgwB0CAAAAAAAAAAAAAAAAAAAAgACAhjdOAAAAAAAAAAAAAAAAAAAABwQDBwAAAAAAAAAAAAAAAAAAAAAA
#:HUG 2 21 5 0 0 AAAAAAAAAAAAAAAAAAAAAAMECQQDgICAAAAAAAAAAAAAAAAAAAAAAAAA+fjAEQIAAAAAAAAAAAAAAAAAAAAAMX//eU4AAAAAAAAAAAAAAAAAAAAABgQHAAAAAAAAAAAAAAAAAAAAAAAA
#:HUG 2 21 5 0 0 AAAAACAwALDAQAAAAAAAAQIEBAIBDgQAAAAAAAEAAAAAAAAAAAAAAAAAHQkfDgAAAAAAAAAAAAAAAAAAAAAATgAAAAAAAAAAAAAAAAAAAAAAAAAABgAAAAAAAAAAAAAAAAAAAAAAAAAA
#:HUG 2 20 4 0 0 AAAAADBIkEgwAAAAAAAAAQIEAgEAAAAAAAAAAAAAAAAAAAAAAAAAAB0OAAAAAAAAAAAAAAAAAAAAAAAATgAAAAAAAAAAAAAAAAAAAAAAAAA=
#:HUG 2 19 4 0 0 AAAAAAAAAAAAAAAAAAAAAAECAQkGAAAAAAAAAAAAAAAAAAAAAAACAAAAAAAAAAAAAAAAAAAAAAAATgAAAAAAAAAAAAAAAAAAAAAAAA==
#:HUG 2 9 2 0 0 gAAAABgkSCQYBAMAAAAAAAAA
#:HUG 2 18 2 0 0 gIAAAAgYNgAGBAAAAAAAAAABBAIBAAAAAAAAAAAAAAAAAAAA
#:HUG 2 3 2 0 0 gECABAIB
#:HUG 2 10 2 0 0 QCDAAAAGCRIJBgIBAAAAAAAAAAA=
#:HUG 10 10 2 0 0 wOBAAAACBw4HAgEAAAAAAAAAAAA=
#:HUG 5 5 1 54 0 IHDgcCA=
#:HUG 5 5 1 54 0 MEiQSDA=
#:HUG 5 6 1 53 0 CAwAbDAQ
#:HUG 5 5 1 53 0 DBIkEgw=
#:HUG 5 6 1 53 0 BAwbAAMC
#:HUG 5 5 1 54 0 AwQJBAM=
#:HUG 5 3 1 56 0 BgMB
#:HUG 5 3 1 54 0 AQIB
#=
#:KISS 11 12 4 38 1 AABAwAAAICAgYMAABwwEAA+oCAIRcEeCAAAAJy/hwCDgwzkTAAAAAAAHAwQHAwQA
#:KISS 12 5 1 46 1 AgcOBwI=
#:KISS 2 16 2 46 0 AAAAAAAAAACAgICAAAAAAAIHDgcgClILQwsLCwNgIgg=
#:KISS 2/1500/1800 19 3 47 0 AIAAAAAAYPDw8PBgACAAAACAAAgAAAIKAgNDAwMDAwAiCAAAgAgAAAAAAAAAAAAAAAAAAgAAAAAA
#:KISS 2 27 3 42 0 AAAAQAAAgAQAAABsfn5+fmwIKAgAAIAAAEAAAgcOBwIIAAAAAAAAAAAAAAAAAAAAAIgUOBwIAAAAAAAAAAAQAAAAAAAAAAAAAgAQAAAAAAEA
#:KISS 2 33 3 39 0 AAAQgACAQAAAAAQAAAANDw8PDw0ICAgAAAAAAEAAAAAQCAABAQANBgIAAAAAAAAAAAAAAAAAAAAAAAwSJBIMAAAAAAAEAAAAAAAAgAAQAAAAAAAAAAAAAAAQAIAAAAEAAAAE
#:KISS 2 33 3 39 0 AIDQAMAAAAAAAAAAAAABAQEBAQEAAAAAAAAAAAAAAAAQCAAAAAYDAQAAAAAAAAAAAAAAAAAAAAAAAAYJEgkGAAAAAAAEAAAAAAAAgAAAAAAAAAAAAAAAAAAAAIAAAAAAAAAE
#:KISS 2/600/1200/2000/2400 30 2 39 0 QGAAYICAAAAAAAAAAAAAAAAAAAAAAAAAAACAAIAAAAAAAwEAAAAAAAAAAAAAAAAAAAAAAAAAAAMECQQD
#:KISS 0 33 4 39 0 QODA4EAAAABA5M7cTgQAAAAAAAAAAAAAAACAAJA4cDgQgMDBAEBgYODgwAEAAAAAAAAAAAAAAAAAAAEDBwMBAAAAAw8OX7wIIOH1RJ0OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAE557GGA4GaxHhMAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 3 33 1 39 4 AAAEBwADAwAHBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 36 4 36 0 AAAAAAAAAAAgcOAwxM7cTgAOHA4EAAAAAAAAAAAAIGDYABgQAAAAgICAAICAgAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgP3/PwAOT92AAMBx8OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAE55/zEGAAYx/3lOAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 3 36 1 36 4 BAYBAAAEBwUCBwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 37 3 34 0 AAAAAAAAAAAgcMAAwHAgAAAABA4cDgAOHA4EAAAAIHDAAMBwIAAAgICAAICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAID9/z8ADk/dgADAcfDgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 3 37 2 34 3 Tnn/MQYABjH/eU4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAwYFBwAAAAUGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 40 3 29 0 AAAAAAAAAAAAAAAAEBgA2GAgAAAAAAAAAAAABA4cDkTkztxudOBwIAAAAACAgIAAgICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAIj33/PwAOT92AAMBx8OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 3 40 2 29 3 AAy9ef8xBgAGMf95TgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQGBwEAAAQHBQIHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 51 2 18 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQMGwADAgAAAAAAAAAAABA4MDgAOTO3EYYOBwIAAAAAAAQHr/3/78+BA4+nICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAABAAAAAAAA
#:KISS 0 51 2 18 2 AQABgoKyv7+//39+UOj33/v/3x8CBx8OAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADCQYcAAAAAAAAADL15/39//3lOAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 3 51 1 18 4 AAICAwAAAAAAAAAEBgcBAAAAAAUGAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 3 29 2 42 0 CBwwADAcCAAAAEDgwOAA4MDgQAAAAAgcMAAwHAgAAAAAAAAAAAAAAAABAAAAAQAAAAAAAAAAAAAAAA==
#:KISS 3 28 2 44 0 CBw4XOzO3E5E4MDgQAAAAAAAAAAAAAgMAGwwEAAAAAAAAQAAAAABAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 3 28 2 44 0 IHDgMMTO3E4ADhwOBAAAAAAAAAAAACBg2AAYEAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 3 29 1 42 0 IHDAAMBwIAAAAAQOHA4ADhwOBAAAACBwwADAcCA=
#:KISS 2 28 2 41 0 EBgA2GAgAAAAAAAAAAAABA4cDkTkzuxudOBwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAA=
#:KISS 2 28 2 41 0 EDBsAAwIAAAAAAAAAAAAQODA4ADkzuxGGDgcCAAAAAAAAAAAAAAAAAAAAAAAAQAAAAEAAAAAAAA=
#:KISS 2 29 2 42 0 CBwwADAcCAAAQODA4EBA4MDgQAAAAAgcMAAwHAgAAAAAAAAAAAAAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:KISS 2 51 2 21 0 AQEBAQEBAQEBAAAAAAAAAAAAAAAAAAAIHDhc7M7sDuTA4EAAAAAAAAAAAAAACAwAbDAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAABAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 51 2 21 0 AQEBBwYGBgYHAAAAAAAAAAAAAAAAAAAgcOAwxM7sTgAOHA4EAAAAAAAAAAAAIGDYABgQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 47 1 24 0 HhsbGxseEBAQAAAAAAAAAAAAIHDAAMBwIAAAAAQOHA4ADhwOBAAAACBwwADAcCA=
#:KISS 3 45 2 24 0 mNzc3NyYEBAQAAAAAAAAAAAQGADYYCAAAAAAAAAAAAAEDhwOROTO7G504HAgAwICAgIBDXcPHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAA
#:KISS 3 28 2 41 0 EDBsAAwIAAAAAAAAAAAAQODA4ADkzuxGGDgcCAAAAAAAAAAAAAAAAAAAAAAAAQAAAAEAAAAAAAA=
#:KISS 3 29 2 42 0 CBwwADAcCAAAQODA4EBA4MDgQAAAAAgcMAAwHAgAAAAAAAAAAAAAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:KISS 3 28 2 44 0 CBw4XOzO3A7kwOBAAAAAAAAAAAAAAAgMAGwwEAAAAAAAAQAAAAEAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 3 28 2 44 0 IHDgMMTO3E4ADhwOBAAAAAAAAAAAACBg2AAYEAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 64 2 7 0 AAAAAAAAAAAAAAAAAAAAAADgsLCwsGBAQEAAAAAAAAAAAAAgcMAAwHAgAAAABA4cDgQEDhwOBAAAIHDAAMBwIAAAAAAAAAAAAOAQABAgIEBU2lIIAlKwDX09DAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 64 2 7 2 APAYCEgoGDg6DsHwMRHSQj4wcFBQ0HF8QDjwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOAxE5ISOuUCDQceKEEM9xAAYGAAABAYAAEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 2 64 1 7 4 AwYEBAQGAwAAAAAAAgIDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 54 2 15 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQGADYYCAAAAAAAAAAAAAABA4cTuDO3G504HAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAA
#:KISS 2 54 2 15 2 AADw4PDQcGBgQAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACC43NicMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 53 2 16 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAwbAAMCAAAAAAAAAAAAEDgwOAA5M7cRhg4HAgAAAAAAAAAAAAAAAAAAAAIABQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAQAAAAAAAA==
#:KISS 2/300/400/500/600/700 53 2 16 2 AABAYACgAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgOH9Yf0gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 53 2 18 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACBwwADAcCAAAQODA4EBA4MDgQAAAAAgcMAAwHAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:KISS 2 53 2 18 2 QGAAoAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAf1h/KAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 54 2 18 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIHDhc7M7cDuTA4EAAAAAAAAAAAAAACAwAbDAQAAAAAAAAAAAAAAAACBAUKAAAAAAAAAAAAAAAAAAAAAEAAAABAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 54 2 18 2 MLAggEBgQAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAuNCcKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 55 2 17 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIHDgMMTO3E4ADhwOBAAAAAAAAAAAACBg2AAYEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 2 55 2 17 2 EKhMGBigAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgcADQgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 54 2 17 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACBwwADAcCAAAAAEDhwOBAQOHA4EAAAgcMAAwHAgAAAAAAAAAAAAAAAAAAgYFDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 54 2 17 2 EIbCHPygACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAwICAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 53 2 16 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAYANhgIAAAAAAAAAAAAAAEDhxO4M7sbnTgcCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAA==
#:KISS 2 53 2 16 2 APDy4swsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAwIBAQEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 54 2 15 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQMGwADAgAAAAAAAAAAABA4MDgAOTO7EYYOBwIAAAAAAAAAAAAAAAAAAAAAAgAFAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAABAAAAAAAA
#:KISS 0 54 2 15 2 AAAADCw4OCAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAwMCgIAAAAAAAAAAAAAAAAAAAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 54 1 15 4 AAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 56 2 15 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACBwwADAcCAAAQODA4EBA4MDgQAAAAAgcMAAwHAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:KISS 2 56 2 15 2 AADw4PDQcGBgQAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAILjc2JwwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 56 2 16 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgcOFzszuwO5MDgQAAAAAAAAAAAAAAIDABsMBAAAAAAAAAAAAAAAAAAAAgQFCgAAAAAAAAAAAAAAAAAAAABAAAAAQAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 2 56 2 16 2 AABAYACgAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgOH9Yf0gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 65 2 7 0 AAAAAAAAAAAAAAAAAAAAAGAQAAAAkKAAAEAAAAAAAAAAAAAAACBw4DDEzuxOAA4cDgQAAAAAAAAAAAAgYNgAGBAAAAAAAAAAAODwEBAwAGAEgygSAhBggxAEKDAAAAAAAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 65 2 7 2 8OgQQGAw4PwLPyCQYKCgTCMgAGAAoAMMADDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAgEAAAECAQAAAEBYQHjg2AxgAGAwGP7zAQAAAICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 2 65 1 7 4 AAAAAAAAAAAAAAAAAAAAAQMGAAAAAAYDAQACAgAAAAACAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 65 2 6 0 AAAAAAAAAAAAAAAAAAAAAGAQAAAAkKAAAEAAAAAAAAAAAAAAIHDAAMBwIAAAAAQOHA4EBA4cDgQAACBwwADAcCAAAAAAAAAAAODwEBAwAGAEgygSAhBgiwgQFDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 65 2 6 2 8OgQQGAw4PwLPxBgICBALGMAIGAAoAMMADDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAgEAAAECAQAAAAAJLCDC2AxgAGAwGP7zAQAAAICAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 2 65 1 6 4 AAAAAAAAAAAAAAAAAAAAAQMGAAAAAAYDAQACAgAAAAACAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 65 2 4 0 AAAAAAAAAAAAAAAAAAAAAGBwEAAAkDCgAEBAAAAAAAAAAAAAABAYANhgIAAAAAAAAAAAAAAEDhxO4M7sbnTgcCAAAAAAAAAAAOAQ4AAgMGBkh6s6EBJw64sICAwMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAA==
#:KISS 0 65 2 4 2 8Bj4UCBQ0Bz3JIcM2IhgrG9DYGBAoKMPDDDA8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAwMBAAEDAwEAAAIOCxv5N95sYGBQKOYN8gEAAIAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 2 65 1 4 4 AAAAAAAAAAAAAAAAAAAAAQIFBgAAAAYFAgECAAIAAAACAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 67 2 2 0 AAAAAAAAAAAAAAAAAAAAAGBwEAAAkDCgAEBAAAAAAAAAAAAAAAAAEDBsAAwIAAAAAAAAAAAAQODA4ADkzuxGGDgcCAAAAAAAAAAA4BDgACAwYGSHqzoQEnDrgwgcDAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAEAAAAAAAA=
#:KISS 0 67 2 2 2 8Bj4UCBQ0Bz3NAHebDjYtO9DYGBAoKMPDDDA8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEDAwEAAQMDAQABAw0LHvs61mxgYFAo5g3yAQAAgACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 2 67 1 2 4 AAAAAAAAAAAAAAAAAAAAAQIFBgAAAAYFAgECAAIAAAACAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 71 2 0 0 AAAAAAAAAAAAAAAAAAAAAGBwEAAAkDCgAEBAAAAAAAAAAAAAAAAAAAAACBwwADAcCAAAQODA4EBA4MDgQAAAAAgcMAAwHAgAAAAAAAAAAOAQ4AAgMGBkh6s6EBJw64MIFAwYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:KISS 0 71 2 0 2 8Bj4UCBQ0Bz3xPMsJtbESE9DQGBAoKMPDDDA8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAwMBAAEDAwMDAwINCx35ONRsYGBQKOYN8gEAAIAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 2 71 1 0 4 AAAAAAAAAAAAAAAAAAAAAQIFBgAAAAYFAgECAAIAAAACAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 72 2 0 0 AAAAAAAAAAAAAAAAAGBwcBAAkDAwoEBAQAAAAAAAAAAAAAAAAAAAAAAAAAAIHDhc7M7cDuTA4EAAAAAAAAAAAAAACAwAbDAQAAAAAADgEADwMCBQZOevuTgAcvPzlzQMDBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAABAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 72 2 0 2 uDAQsCwXOPQ/0OwcZGcvYwBg4KOvDzzAwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwEBAwoNDgkCDwsS/CA0tGwAUEjWFQzyAQCAAACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 72 1 0 4 AAAAAAAAAAAAAAAAAQIEBQYAAAYFBAIDAAACAAACAAACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 72 2 0 0 AAAAAAAAAAAAAGBwcBAAkDAwoEBAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgcOAwxM7cTgAOHA4EAAAAAAAAAAAAIGDYABgQAADgEADwMCBQZOevuTgAcvPzlzwcGDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 72 2 0 2 sCwXyBTPAJBQPB8PQyBg4KOvDzzAwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwIjOTcpDwEQ/CA0tGwAUEjWFQzyAQCAAACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 72 1 0 4 AAAAAAAAAAAAAQIEBQYAAAYFBAIDAAACAAACAAACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 71 2 0 0 AAAAAAAAYHBwcBCQMDAw4EBAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIHDAAMBwIAAAAAQOHA4EBA4cDgQAACBwwADAcCAAEMAwQFTnz727KGD5++ODDBwYMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 0 71 2 0 2 qKTP8HDs729vQ2DAw6+vP8zAwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABBf194L9coLFS0DDBItiUUDPIBgAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 2 71 1 0 4 AAAAAAABAgQEBQYABgUEBAABAAACAAIAAAACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 69 2 0 0 AABgcHBwEJAwMDDgQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQGADYYCAAAAAAAAAAAAAABA4cTuDO3G504HAgQFTnz727KGD5++ODBAQMDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAAAAAAAA
#:KISS 0 69 2 0 2 MIzPz29DQMDDr68/zMDA8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAeI9XZFS0DDBItiUUDPIBgAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 69 1 0 4 AAECBAQFBgAGBQQEAAEAAAIAAgAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 69 2 0 0 cHCAMDAwcOBAQEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQMGwADAgAAAAAAAAAAABA4MDgAOTO3EYYOBwIv6tI6/Hz948EBAwMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAABAAAAAAAA
#:KISS 0 69 2 0 2 D0PAw8+vn8/MwMDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfNQ8KLZFJBQM8oEAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 69 1 0 4 BAUGBgUEBAYCAQAAAgIAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 71 2 0 0 MHDgQEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACBwwADAcCAAAQODA4EBA4MDgQAAAAAgcMAAwHAjz948EDAwYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:KISS 0 71 2 0 2 r5/PzMDA8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABFJBQM8oEAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==
#:KISS 2 71 1 0 4 BAQGAgEAAAICAAAAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 0 72 2 0 0 QAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIHDhc7M7cDuTA4EAAAAAAAAAAAAAACAwAbDAQDBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAABAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 72 2 0 2 wPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 72 1 0 4 AAACAgAAAAACAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 69 2 3 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgcOAwxM7cTgAOHA4EAAAAAAAAAAAAIGDYABgQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 0 69 2 3 2 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 2 69 1 3 4 AgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:KISS 3 28 2 44 0 IHDgMMTO3E4ADhwOBAAAAAAAAAAAACBg2AAYEAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 3 28 2 44 0 IHDgMMTO3E4ADhwOBAAAAAAAAAAAACBg2AAYEAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:KISS 3 29 1 42 0 IHDAAMBwIAAAAAQOHA4EBA4cDgQAACBwwADAcCA=
#:KISS 3 28 2 41 0 EBgA2GAgAAAAAAAAAAAAAAQOHE7gzuxudOBwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAA=
#=
#:TEN 3 68 2 1 0 8PAwMPDAAPDwMDAwMADw8DAw8MAA8PAwMDAwAPDwMDAwMADA8DAw8NA4QAjg8DAwAAAAAAAAAEDgwOAA5M7sRhg4HAh/fwYGBwEAf39mZmZgAH9/Dh53YQB/fwYGAAAAf39mZmZgAB9/YGBwEAAAAH9/AAAAAAAAAAAAAAABAAAAAQAAAAAAAA==
#:TEN 3/1000/1300/1600/1300/1600/2000/2000 20 2 51 0 QODA4EBA4MDgQAAAAAgcMAAwHAgAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:TEN 3 22 2 50 0 7A7kwOBAAAAAAAAAAAAAAAgMAGwwEAAAAAEAAAAAAAAAAAAAAAAAAAAAAAA=
#:TEN 0 60 2 12 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADsTgAOHA4EAAAAAAAAAAAAIGDYABgQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:TEN 3 60 2 12 2 MDD8/AAAAAAAAPDwDAwMDAwM8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwMD//8DAAAAAAD8/wMDAwMDAPz8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:TEN 3 19 1 52 0 BA4cDgQEDhwOBAAAIHDAAMBwIA==
#:TEN 3 12 2 57 0 BA4cTuDO7G504HAgAAAAAAABAAAAAAAA
#:TEN 3 13 2 56 0 QODA4ADkzuxGGDgcCAAAAQAAAAEAAAAAAAA=
#:TEN 3 20 2 51 0 QODA4EBA4MDgQAAAAAgcMAAwHAgAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:TEN 3 22 2 50 0 3A7kwOBAAAAAAAAAAAAAAAgMAGwwEAAAAAEAAAAAAAAAAAAAAAAAAAAAAAA=
#:TEN 3 22 1 50 0 3E4EBA4cDgQAAAAAAAAAACBg2AAYEA==
#:TEN 3 18 1 53 0 BA4cDgAOHA4EAAAgcMAAwHAg
#:TEN 3 12 2 57 0 BA4cTuDO3G504HAgAAAAAAABAAAAAAAA
#:TEN 3 13 2 56 0 QODA4ADkztxGGDgcCAAAAQAAAAEAAAAAAAA=
#:TEN 3 20 2 51 0 QODA4EBA4MDgQAAAAAgcMAAwHAgAAAEAAAAAAQAAAAAAAAAAAAAAAA==
#:TEN 3 22 2 50 0 3A7kwOBAAAAAAAAAAAAAAAgMAGwwEAAAAAEAAAAAAAAAAAAAAAAAAAAAAAA=
#:TEN 3 22 1 50 0 3E4EBA4cDgQAAAAAAAAAACBg2AAYEA==
#:TEN 3 18 1 53 0 BA4cDgAOHA4EACBw4FBQ4HAg
#:TEN 3 11 2 57 0 BA4cTuDOzD7kcCAAAAAAAAEAAAAAAA==
#:TEN 3 14 2 55 0 QODA4EBA5M7sRhg4HAgAAAEAAAAAAQAAAAAAAA==
#:TEN 24 20 2 51 0 QODA4ADgwOBAAAAAAAgcMAAwHAgAAAEAAAABAAAAAAAAAAAAAAAAAA==
#=
#:WOW 0 36 4 19 0 AAAAAACAwODw8PD4+Pj4ePjw8PDgwIAAwMDg8PDg4MDAgAAAAMB4Pr/f3+/h7+/v7+/z9Pv7+/fv39+/vnnHP/////GP//7wAH3+//+GWgoIeHqF/////4daCAh6eob///59AAADB//A/38HAAADDx8/f////9/f393d39//////fz8fDwMAAAAAAAADAQAA
#:WOW 10 36 1 19 4 gODw8Pj4+Pz17enL29vb29vr7fX8+Pj48PDggAAAAAAAAAAA
#:WOW 1/600/900/1400/1900 24 3 21 1 gMBAgICAjoAAAAAAAAAAAICAgICAQECAAeYbcEQUFo6enAAAAACevv4WZGRwG+YBAAADAgQEBAIDAAACAgAAAwIEBAQCAwAA
#:WOW 1 22 2 22 1 AIBgYEBAQIAAAAAAAACAQEBAYGCAAAUCAQUFBQECBQAAAAAFAgEFBQUBAgU=
#:WOW 1 22 4 22 1 gECgoLCwsFCQEAAAAIBAoKCwoKBAgAIBAAAAAAABAgAAAAACAQAAAAAAAQIAGDBAgAAAIMDA0NDQwOAAAIBAMBgAAAAAAAABAAAAAAEBAQACAAEAAAAAAA==
#:WOW 1 24 2 21 1 AECgUFBQUFCgQAAAAAhAoFBYUFBQoEAAAQEAAAAAAAAAAQAAAAABAAAAAAAAAAEB
#:WOW 2 24 4 21 1 hCBQKCgoKChQoAAAAACkVCwoKCgoUKCEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAEECAAAAAIAAAAAAAIAAAgEAQAAQAAAAAAAAAAQYCDA0ODg4NAgYBAAAAAAAA
#:WOW 2 22 2 22 3 CAAggAAAAAAAAAAAAAAAAAAAgCAACAAAAAABBgwMCRocHBwaDQwGAQAAAAA=
#:WOW 8 20 2 23 3 CEAAAAAAAAAAAAAAAAAAAAAAQAgAAAAGBAAIEhQYGBgUCgAEBgAAAA==
#:WOW 7 18 1 24 2 IJAAkCAAAAAAAAAAACCQAJAg
#:WOW 2 20 2 23 2 YPD4+PjwYAAAAAAAAGDw+Pj48GAAAAEBAQAAAAAAAAAAAAABAQEAAA==
#:WOW 3 22 2 22 2 GLRciBCIXLQYAAAAABi0XIgQiFy0GAAAAQIDAgEAAAAAAAAAAAECAwIBAAA=
#:WOW 3 24 2 21 2 fD5OhgIAAoZOPnwAAHw+ToYCAAKGTj58AAAAAAECAQAAAAAAAAAAAAABAgEAAAAA
#:WOW 1 28 2 19 2 OAF8x4MBAA8HA4NFunx8ukWDAwcPAAGDx3wBOAAAAwIPGxYcCgUAAQAAAAABAAUKHBYbDwIDAAA=
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1/900/1300 28 2 19 2 OAEA4Rkrcud1KRljxnx8xmMZKXXncisZ4QABOAAAAwIPGhQcCAQAAQAAAAABAAQIHBQaDwIDAAA=
#:WOW 1 26 2 20 1 gECAwEDAgAAAAAAAAAAAAAAAAACAwECAwMABBwwABAIDAAAAAAAAAAAAAAAAAAMGBAgNBA==
#:WOW 1 27 3 19 1 AECgQIBgoEAAAAAAAAAAAAAAAAAAQKBAgGCAAAAFCgQCAQIAAAAAAAAAAAAAAAAAAgUCDAoFAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:WOW 1 27 2 20 1 ANAwQCDAIAAAAAAAAAAAAAAAAAAgwCBQMMAgAQIFBgUCAQAAAAAAAAAAAAAAAAABAgUGBQAA
#:WOW 1 33 3 16 1 AAAAACA4CLjAwOAAAAAAAAAAAAAAAAAA4MDIuAgwOHAAQAIAAAAAAgMDAQAAAAAAAAAAAAAAAAAAAAEDAwIAAAAAAAgAAgCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAAI
#:WOW 1 28 2 20 1 4GTcBBwUIAAAAAAAAAAAAAAAAAAgFBwE3OQgcAAAAQEAAAAAAAAAAAAAAAAAAAAAAAAAAQABAAA=
#:WOW 0 38 3 13 1 AIAAAAAABABYJsqmWiQAAAAAAAAAAAAAAAAAJFqmyiRaJAAAAABAAABAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAIAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAACAAQ
#:WOW 1 38 1 13 4 AAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAAAA=
#:WOW 0 38 3 13 1 AIAAAAAABAQGAHd5KAQAAAAAAAAAAAAAAAAABChZNkEHBw4AAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQ
#:WOW 1 38 1 13 4 AAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAAAA=
#:WOW 1 28 2 20 0 AAAAAIAAAAAAAAAAAAAAAAAAAAAAAACAgICAAAYpEgkGAQAAAAAAAAAAAAAAAAAAAAEGCTIJFgk=
#:WOW 1 28 2 20 0 AIAAgACAAAAAAAAAAAAAAAAAAAAAgADAQMBAgAMUGQQDBAAAAAAAAAAAAAAAAAAAAAQLFBkECwQ=
#:WOW 1 30 2 19 0 gMAAwAAAgAAAAAAAAAAAAAAAAAAAAIAAAMAg4ODAAAAIDg8HAwAAAAAAAAAAAAAAAAAAAAMHDw4AAAAB
#:WOW 1 30 2 19 0 wCBAIMAAAAAAAAAAAAAAAAAAAAAAAAAAwCBAMNAgAAEGBQIBAAAAAAAAAAAAAAAAAAAAAAABAgUGBQIB
#:WOW 1 30 2 19 0 YJAgkGCAAAAAAAAAAAAAAAAAAAAAAAAAYJAgkGCAAAABAgEAAAAAAAAAAAAAAAAAAAAAAAAAAAADAgEA
#:WOW 1 33 2 17 0 EDhQSPBwIAAAAAAAAAAAAAAAAAAAAAAAAADgsHBIULhwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAAAA
#:WOW 1 33 4 17 0 GCRIJBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFikyKRYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAYPD4+PjwYAAAAAAAAGDw+Pj48GAAAAAAAAAAAAAAAAAAAAABAQEAAAAAAAAAAAAAAQEBAAAAAAAAAAAA
#:WOW 1 33 1 17 0 DBIkEgwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACxSZFIs
#:WOW 1 35 4 16 0 AgMAGwwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEPDsgAwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABi0XIgQiFy0GAAAAAAYtFyIEIhctBgAAAAAAAAAAAAAAAAAAAABAgMCAQAAAAAAAAAAAQIDAgEAAAAAAAAAAAA=
#:WOW 1 35 1 16 0 AwQJBAMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAxQJBAM=
#:WOW 1 35 1 16 0 AQIEAgEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQIEAgE=
#:WOW 1 31 4 18 0 AwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB8Pk6GAgAChk4+fAAAfD5OhgIAAoZOPnwAAAAAAAAAAAAAAAECAQAAAAAAAAAAAAABAgEAAAAAAAAAAA==
#:WOW 2 33 1 17 0 AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB
#:WOW 1 28 2 19 2 OAF8x4MBAA8HA4NFunx8ukWDAwcPAAGDx3wBOAAAAwIPGxYcCgUAAQAAAAABAAUKHBYbDwIDAAA=
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1/900/1300 28 2 19 2 OAEA4Rkrcud1KRljxnx8xmMZKXXncisZ4QABOAAAAwIPGhQcCAQAAQAAAAABAAQIHBQaDwIDAAA=
#:WOW 1 26 2 20 1 gECAwEDAgAAAAAAAAAAAAAAAAACAwECAwMABBwwABAIDAAAAAAAAAAAAAAAAAAMGBAgNBA==
#:WOW 1 27 3 19 1 AECgQIBgoEAAAAAAAAAAAAAAAAAAQKBAgGCAAAAFCgQCAQIAAAAAAAAAAAAAAAAAAgUCDAoFAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:WOW 1 27 2 20 1 ANAwQCDAIAAAAAAAAAAAAAAAAAAgwCBQMMAgAQIFBgUCAQAAAAAAAAAAAAAAAAABAgUGBQAA
#:WOW 1 33 3 16 1 AAAAACA4CLjAwOAAAAAAAAAAAAAAAAAA4MDIuAgwOHAAQAIAAAAAAgMDAQAAAAAAAAAAAAAAAAAAAAEDAwIAAAAAAAgAAgCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAAI
#:WOW 1 28 2 20 1 4GTcBBwUIAAAAAAAAAAAAAAAAAAgFBwE3OQgcAAAAQEAAAAAAAAAAAAAAAAAAAAAAAAAAQABAAA=
#:WOW 0 38 3 13 1 AIAAAAAABABYJsqmWiQAAAAAAAAAAAAAAAAAJFqmyiRaJAAAAABAAABAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAIAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAACAAQ
#:WOW 1 38 1 13 4 AAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAAAA=
#:WOW 0 38 3 13 1 AIAAAAAABAQGAHd5KAQAAAAAAAAAAAAAAAAABChZNkEHBw4AAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQ
#:WOW 1 38 1 13 4 AAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAAAA=
#:WOW 1 28 2 20 0 AAAAAIAAAAAAAAAAAAAAAAAAAAAAAACAgICAAAYpEgkGAQAAAAAAAAAAAAAAAAAAAAEGCTIJFgk=
#:WOW 1 28 2 20 0 AIAAgACAAAAAAAAAAAAAAAAAAAAAgADAQMBAgAMUGQQDBAAAAAAAAAAAAAAAAAAAAAQLFBkECwQ=
#:WOW 1 30 2 19 0 gMAAwAAAgAAAAAAAAAAAAAAAAAAAAIAAAMAg4ODAAAAIDg8HAwAAAAAAAAAAAAAAAAAAAAMHDw4AAAAB
#:WOW 1 30 2 19 0 wCBAIMAAAAAAAAAAAAAAAAAAAAAAAAAAwCBAMNAgAAEGBQIBAAAAAAAAAAAAAAAAAAAAAAABAgUGBQIB
#:WOW 1 30 2 19 0 YJAgkGCAAAAAAAAAAAAAAAAAAAAAAAAAYJAgkGCAAAABAgEAAAAAAAAAAAAAAAAAAAAAAAAAAAADAgEA
#:WOW 1 33 2 17 0 EDhQSPBwIAAAAAAAAAAAAAAAAAAAAAAAAADgsHBIULhwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAAAA
#:WOW 1 33 4 17 0 GCRIJBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFikyKRYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAYPD4+PjwYAAAAAAAAGDw+Pj48GAAAAAAAAAAAAAAAAAAAAABAQEAAAAAAAAAAAAAAQEBAAAAAAAAAAAA
#:WOW 1 33 1 17 0 DBIkEgwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACxSZFIs
#:WOW 1 35 4 16 0 AgMAGwwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEPDsgAwIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABi0XIgQiFy0GAAAAAAYtFyIEIhctBgAAAAAAAAAAAAAAAAAAAABAgMCAQAAAAAAAAAAAQIDAgEAAAAAAAAAAAA=
#:WOW 1 35 1 16 0 AwQJBAMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAxQJBAM=
#:WOW 1 35 1 16 0 AQIEAgEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQIEAgE=
#:WOW 1 31 4 18 0 AwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB8Pk6GAgAChk4+fAAAfD5OhgIAAoZOPnwAAAAAAAAAAAAAAAECAQAAAAAAAAAAAAABAgEAAAAAAAAAAA==
#:WOW 2 33 1 17 0 AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB
#:WOW 1 28 2 19 2 OAF8x4MBAA8HA4NFunx8ukWDAwcPAAGDx3wBOAAAAwIPGxYcCgUAAQAAAAABAAUKHBYbDwIDAAA=
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1 28 3 19 1 AIAAAICAAICAgICAAAAAAICAgICAAICAgACAACRCgQEBAgUCAQGBQqVCQqVCgQEBAgUCAQGBQiQAAAIBChQYFAoFAAEAAAAAAQAFChQYFAoBAgAA
#:WOW 1/900/1300 28 2 19 2 OAEA4Rkrcud1KRljxnx8xmMZKXXncisZ4QABOAAAAwIPGhQcCAQAAQAAAAABAAQIHBQaDwIDAAA=
#:WOW 1 26 2 20 1 gECAwEDAgAAAAAAAAAAAAAAAAACAwECAwMABBwwABAIDAAAAAAAAAAAAAAAAAAMGBAgNBA==
#:WOW 1 27 3 19 1 AECgQIBgoEAAAAAAAAAAAAAAAAAAQKBAgGCAAAAFCgQCAQIAAAAAAAAAAAAAAAAAAgUCDAoFAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
#:WOW 1 27 2 20 1 ANAwQCDAIAAAAAAAAAAAAAAAAAAgwCBQMMAgAQIFBgUCAQAAAAAAAAAAAAAAAAABAgUGBQAA
#:WOW 1 33 3 16 1 AAAAACA4CLjAwOAAAAAAAAAAAAAAAAAA4MDIuAgwOHAAQAIAAAAAAgMDAQAAAAAAAAAAAAAAAAAAAAEDAwIAAAAAAAgAAgCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAAI
#:WOW 1 28 2 20 1 4GTcBBwUIAAAAAAAAAAAAAAAAAAgFBwE3OQgcAAAAQEAAAAAAAAAAAAAAAAAAAAAAAAAAQABAAA=
#:WOW 0 38 3 13 1 AIAAAAAABABYJsqmWiQAAAAAAAAAAAAAAAAAJFqmyiRaJAAAAABAAABAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAIAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAACAAQ
#:WOW 1 38 1 13 4 AAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAAAA=
#:WOW 0 38 3 13 1 AIAAAAAABAQGAHd5KAQAAAAAAAAAAAAAAAAABChZNkEHBw4AAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQ
#:WOW 1 38 1 13 4 AAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAAAAAA=
#:WOW 1 28 2 20 0 AAAAAIAAAAAAAAAAAAAAAAAAAAAAAACAgICAAAYpEgkGAQAAAAAAAAAAAAAAAAAAAAEGCTIJFgk=
#:WOW 1 28 2 20 0 AIAAgACAAAAAAAAAAAAAAAAAAAAAgADAQMBAgAMUGQQDBAAAAAAAAAAAAAAAAAAAAAQLFBkECwQ=
#:WOW 1 30 2 19 0 gMAAwAAAgAAAAAAAAAAAAAAAAAAAAIAAAMAg4ODAAAAIDg8HAwAAAAAAAAAAAAAAAAAAAAMHDw4AAAAB
#:WOW 1 30 2 19 0 wCBAIMAAAAAAAAAAAAAAAAAAAAAAAAAAwCBAMNAgAAEGBQIBAAAAAAAAAAAAAAAAAAAAAAABAgUGBQIB
#:WOW 1 30 2 19 0 YJAgkGCAAAAAAAAAAAAAAAAAAAAAAAAAYJAgkGCAAAABAgEAAAAAAAAAAAAAAAAAAAAAAAAAAAADAgEA
#:WOW 1 33 2 17 0 EDhQSPBwIAAAAAAAAAAAAAAAAAAAAAAAAADgsHBIULhwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQEBAAAA
#:WOW 1 33 1 17 0 GCRIJBgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFikyKRY
#:WOW 1 33 1 17 0 DBIkEgwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACxSZFIs
#:WOW 1 35 1 16 0 AgMAGwwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEPDsgAwI=
#:WOW 1 35 1 16 0 AwQJBAMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAxQJBAM=
#:WOW 1 35 1 16 0 AQIEAgEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQIEAgE=
#:WOW 1 31 1 18 0 AwEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAw==
#:WOW 2 33 1 17 0 AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB
#=
#:SUPER - 39 30 -18 -24 wMDAgICAgICAgMCAgICAAP7399f3dkQEBAAAAAAAAAAAAAAAAAAABwfx8XEzMz9/Pw8HB8cHDg4MDR0IGBAwEBAQGAAI8AAAAAAAAAAAAAABAQAAAAAAAAAAAAefZ2amJiYmRoY+8hAICIhIKR4wwICAgIAAAAAAAAAAAAAAAAAAAAAPECAhIiIiEg8EBQYCAQAAAAAfMSAkIDEf
#:SUPER - 45 30 -24 -24 8PBwMDBgYGDgwMDAwICAgMCAgICAAP7399f3dkQEBAAAAAAAAAAAAAAAAAAAAQEAAPj4OBgwMDh8PR8PDwcHB8cHDg4MDR0IGBAwEBAQGAAI8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAefZ2amJiYmRoY+8hAICIhIKR4wwICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPECAhIiIiEg8EBQYCAQAAAAAfMSAkIDEf
#:SUPER - 45 30 -24 -24 fHwcGBgYGDBwYGDgwMCAgMCAgICAAP7399f3dkQEBAAAAAAAAAAAAAAAAAAAAAAAAPj4MDAwYHD4fD8fDwcHB8cHDg4MDR0IGBAwEBAQGAAI8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAefZ2amJiYmRoY+8hAICIhIKR4wwICAgIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPECAhIiIiEg8EBQYCAQAAAAAfMSAkIDEf
#=
#:BRAT - 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAAAAAABh21dX11loCAgc/BwAAAwSEgwEHxQEBwYEBAQMExIM
#:BRAT - 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAACAgIDh21dX11loCAgc/BwAAAwSEgwEBAQEBwYEBAQMExIM
#:BRAT - 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAEBAQEDh21dX11loCAgc/BwAAAwSEgwEBAQEBwYEBAQMExIM
#:BRAT - 18 21 0 0 AAAAON/u7O8u7O8CAAAAAAAAAAAAAABh21dX11loCAgc/BwAAAwSEgwEBwQEBwYEBAQMExIM
#:BRAT - 25 21 0 0 wODg4MAAmP/u7O+O7O8CAAAAAAAAAAAAAAABAQMECAgIa9vXVtbYaAgIHPwcAAAAAAAAAAAADBISDAQHBwQHBwYEBAwTEgwAAAAA
#:BRAT - 5 4 0 0 Bg8PDwY=
#=
#:FETCH 0 32 1 17 3 CBDgwMDg4ODg4ODw+Gx4cDAAAAEBHyJDRUVCQiEfAQE=
#:FETCH 0 72 1 0 4 CAhISEhISAgICAhISEhISAgKCwlJSUhISAgICAlLS05MSAgICAhISEhISAgICAhISEhISAgICAhISEhISAgICAhISEhISAgI
#:FETCH 2 30 3 31 0 AICA4ODgxE731/bW9n4MQOAAAAAAAAAAAAAAAAAACB4a/vr+j4AAgGf//v6EAwCBTvCAgAAAgICAgIAAABgPz+9vPxyxxEZGQ0GBQ/d+HgUAAAEfMyIkIDEf
#:FETCH 0 18 1 16 3 CBjwIAAgAAAAAAAQCJQUCEAw
#:FETCH 2 69 1 1 4 QAAAAABAAAAAQAAAAABAAgECQAABAABAAAABQgAFAgRAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0/900/1100 12 1 22 1 Bg8PBggIEBAgIEBA
#:FETCH 2 18 2 15 3 CBjwIAAgAAAAAAAQCJQUCEAwAgECAAABAAAAAAABAgAFAgQA
#:FETCH 0 19 1 13 3 CBDo0CAAACAAEByYEAD4bHhwMA==
#:FETCH 2 69 1 0 4 QAAAAABAAAAAQAAAAABABQAAQAABAQFDBgABQwMGBABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0 15 1 12 3 CBjwIAAAAAAgEAyEiADw
#:FETCH 2 68 1 4 4 QAAAAEAAAAAAQAcEAkAAAAAAQgUGAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 0 16 1 10 3 CBDo0CAAAAAgMByIDIjw8A==
#:FETCH 2 68 1 3 4 QAAAAEAAAAAAQQcAAkAAAAYGQQMGAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 2 15 2 9 3 CBjwIAAAAAAgEAyEiADwAAAHAgYGAAAAAAQBAAAA
#:FETCH 0/1100/1400/1700 6 1 26 1 SEhQUGBg
#:FETCH 0 15 1 8 3 QIgQYAAgODw3PszAePDw
#:FETCH 0 68 1 2 4 QAAAAEAAAAAHQAQGBkQCBgUDRgAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 2 7 3 46 1 gIAAwEAAgEI2j2FKAQAAAQEAAAAA
#:FETCH 0 6 1 20 1 Bg8JCQ8G
#:FETCH 0 13 1 7 3 QMCAgEAgGAQLKeIAPA==
#:FETCH 2 68 1 1 4 QAAAAEAAAAAHQAAAAEIGBAMEQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 2 13 2 6 3 QMCAgEAgGAQLKeIAPAAABwAAAAACBgQDBAA=
#:FETCH 0 6 1 18 1 Bg8JCQ8G
#:FETCH 0 13 1 5 3 QMCAgEAgGAQLKeIAPA==
#:FETCH 2 68 1 0 4 QAAAAEAAAAcAQAAAAkYEAwQAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 0 4 1 18 1 ChERCg==
#:FETCH 2 69 1 3 4 QAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0 6 1 16 1 GDwwBh4M
#:FETCH 2 13 2 4 3 QMCAgEAgGAQLKeIAPAAABwAAAAACBgQDBAA=
#:FETCH 0 18 1 16 1 KEREKAAAAAAAAEBAQEBAQEBA
#:FETCH 0 13 1 3 3 QMCAgEAgGAQLKeIAPA==
#:FETCH 2 69 1 2 4 QAAABwBAAAACRgQDBABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0 6 1 14 1 YPDAGHgw
#:FETCH 0 13 1 2 3 QMCAgEAgGAQLKeIAPA==
#:FETCH 2 69 1 1 4 QAAABwBAAAACRgQDBABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0 13 1 1 3 QMCAgEAgGAQLKeIAPA==
#:FETCH 0 69 1 0 4 QAAABwBAAAACRgQDBABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0 4 2 14 1 4DAw4AEDAwE=
#:FETCH 2 9 3 45 1 gICAAMBAAIAAAABDE3lx+cAAAAAAAAABAQEB
#:FETCH 2 6 2 12 1 AACAwMCABg8OBQMB
#:FETCH 0 69 1 3 4 BEQEBARHAgQGAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABA
#:FETCH 2 15 2 1 2 AAAAAAAAAACAAAA2d3c2YMCAQCAQBAIMMSIiAAAA
#:FETCH 0/1500/2000/2400 68 1 3 4 QwMDA0MCAQMCQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 2 15 2 1 2 AAAAAAAAAIBgwMDw+HgwKFBgMBgMA0GFFJkZAQAA
#:FETCH 2 15 3 1 2 AAAAAAAAAIDgwMDAgAAASJDgcDgcB0OJJYtj8fBgAAAHBwcHBwUDBwQAAAAA
#:FETCH 0 68 1 2 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 2 30 4 31 0 AICAICAgTNIZeRp6GoIUwCAAAAAAAAAAAAAAAAAAGCMvAw8DkIABgagAAwIMBQGD0hCAgAAAgICAgIAAACgRUDCwQCXTTcrLxMKDA4YnCkMJQQMhVGdtYVIhAAAAAQEDAyFnxM/PxsZiIQEBAAMCAgMAAAAAAAAA
#:FETCH 0 2 1 1 3 QEA=
#:FETCH 0 68 1 1 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAUEBAQEAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 2 30 4 31 0 AAAAQEBAmKQy8jT0NAQogEAAAAAAAAAAAAAAAAAAMEdfBh4GIAECAlAABgUYCwIGpCAAAAAAAAAAAAAAAFAioGBggUumm5WWiIQGBgxPFYYTgwZCqc/bw6VCAAAAAgIHBkLPiJ+fjY3FQgMCAAYEBAYAAAAAAAAA
#:FETCH 0 2 1 1 3 QEA=
#:FETCH 0 20 2 31 0 AAAAgICAMEhk5GjoaAhQAIAAAABgjr4MPAxBAwQFoAEMCjAXBAxIQA==
#:FETCH 2 29 3 32 2 oERAwMAClkw2KiwQCDj86A4r9OYGDIRSnraGSoQAAAUEDg2EnxE/PxsbioRBfHhEBwcEAAEBAQEBAAAAAAAAAAABAwMDAwMBAAAAAAAAAAAAAAAAAAAA
#:FETCH 0 9 1 37 0 YJDIyNDQ0BCg
#:FETCH 0 68 1 0 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAABA0YGBgYGQwEAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FETCH 2 30 3 31 1 wBx8GXkZggYIC0ADGBRgLgkYkIAAAAAAAAAAAAAAAEGJgICABCyYbFVYIBBECCCMVhAMDBgIpDxsDJQIAAEACgkdGgk+In5+NjYUCcSAiMAAAAABAgMDAwIB
#:FETCH 0 2 1 1 3 QEA=
#:FETCH 2 69 1 3 4 QAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0 2 1 1 3 QEA=
#:FETCH 4 69 1 2 4 QAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FETCH 0 15 1 1 3 QIAAgMDg+Pz33gxk8PBg
#:FETCH 0 72 1 0 4 CAhIT09PTw8NCw9MSEhISAgICAhISEhISAgICAhISEhISAgICAhJSkxMTAwMCglISEhISAgICAhISEhISAgICAhISEhISAgI
#:FETCH 0 29 2 32 2 gfH////4yBBIZm8/H3jwwAhkHwgIEPA4KEgIGPABAAwOFhPxKzxUVCQkGPGH//CAAAAAAQMCAgIDAQ==
#:FETCH 3 19 2 31 0 AAAAAAAAQOBwcGBgYODAAAAAAIDoqO6u7vwEDw1//e/nQDQOEOA=
#:FETCH 0 42 3 19 0 AAAAAAD/Dhx48MCAAAAAAAAAAAAAAACAwPB4HA7/AAAAAAAAAAAAAAAAAACA8P//7Pb2ejt39/f/////////9/d3O3r29uz///CAAAAAAADA+Pg4gOL7//8/j+P7+vj6+8uDCwsDAwODy/v6+Pr7448////74oAAAPz//wMA
#:FETCH 12/500/700 42 2 19 3 AAA4Pz8A/////+/v39/v9/f49+/v39/v7/////8APz84AAAA/P//AwAAAAAAAAAAAQcfDwcffz8PH3//fx8PP38fBw8fBwEAAAAAAAAAAAAAAAAA
#:FETCH 8/900/1200 23 2 25 1 FMoqdDV6KsoAAAAAAAAAyip6NXQqyhQAAQIBAwECAQAAAAAAAAABAgEDAQIBAA==
#:FETCH 1 15 2 29 3 EGDY2Oz09Pj07OzY2GAQAAAAAAEBAQEBAQEAAAAA
#:FETCH 1 5 1 34 0 AQEBAQE=
#:FETCH 1 11 2 31 0 Hx9v8f7+/v5/Px8AAAEBAQEBAQEAAA==
#:FETCH 1 13 3 30 0 gB+f75AfHx8fv78fgA1CIpEOAQEBAYECQg0AAAABAQEBAQEBAAAA
#:FETCH 1 13 4 30 0 gACAgGDg4ODgwIAAgA3CInAvICAgIOACwg17x/Vd6vX9/f19tcd7AAABAwICAQICAwEAAA==
#:FETCH 7/1600/2000 19 4 27 1 AAAAAIAA4CAgICAgYACAAAAAAAAAAHvH9Vzr9Pz8/Hy1x3sAAABw+PiM/Pt8gv7+/v7++/yM+PhwAAAAAQEDBQkJCQkJBQIBAQAAAA==
#:FETCH 1 23 2 25 1 DMamMjM2psYAAAAAAAAAxqY2MzKmxgwAAgMAAAADAgAAAAAAAAACAwAAAAMCAA==
#:FETCH 1/1200/1500/1800/2400 8 3 55 1 AADA+BjA+BgAfAcAfAcAABwAABwAAAAA
#:FETCH 1 6 2 58 1 AGAYAGAYAQAAAQAA
#:FETCH 1 9 3 55 1 AAAA4HgY4HgYAHgHAXgHAQAAHAAAHAAAAAAA
#:FETCH 0 23 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 0 5 1 6 3 AgcOBwI=
#:FETCH 1 12 3 55 1 AMD4GMD4GAAAAAAA/AcA/AcAAAgcOBwIAwAAAwAAAAAAAAAA
#:FETCH 0 5 2 6 2 AIAAgAADBAkEAw==
#:FETCH 1 13 3 54 1 APg4APg4AAAAAAAAAD8DAP8DAAAADBIkEgwCAAADAAAAAAAAAAAA
#:FETCH 0 5 2 6 2 gECAQIABAgQCAQ==
#:FETCH 1 13 3 54 1 APgAAPgAAAAAAAAAAD8AAP8AAAAABgkSCQYCAAADAAAAAAAAAAAA
#:FETCH 0 5 2 6 2 wCBAIMAAAQIBAA==
#:FETCH 1 12 3 55 1 APg4APg4AACAAIAA/wMA/wMAAAMECQQDAwAAAwAAAAAAAAAA
#:FETCH 0 23 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 0 6 2 6 2 QMCwADAgAAABAAAA
#:FETCH 1 12 3 55 1 AADA+BgAmNgAwAAAAHwHAHwGAAAABgMBHAAAHAAAAAAAAAAA
#:FETCH 0 5 1 7 2 MEiQSDA=
#:FETCH 1 8 2 58 1 AGA40DBIIMABAAEAAQIBAA==
#:FETCH 0 5 1 7 2 GCRIJBg=
#:FETCH 1 11 3 55 1 AAAA4HiIaJgokGAAeAcBeAcAAAEAABwAABwAAAAAAAAA
#:FETCH 0 5 1 7 2 DBIkEgw=
#:FETCH 1 11 3 55 1 AMD4GMCIMEiQSDD8BwD8BwAAAAAAAAMAAAMAAAAAAAAA
#:FETCH 0 42 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgwAAAAAAAAA+DgA+DgAEDBsAAwI
#:FETCH 0 6 1 6 2 AgMAGwwE
#:FETCH 1 5 2 54 2 PwMA/wMCAAADAA==
#:FETCH 0 5 2 6 1 AIAAgAADBAkEAw==
#:FETCH 1 13 3 54 1 APgAAPgAAAAMEiQSDD8AAP8AAAAAAAAAAAACAAADAAAAAAAAAAAA
#:FETCH 0 5 2 6 1 gECAQIABAgQCAQ==
#:FETCH 1 12 3 55 1 APg4APg4AAYJEgkG/wMA/wMAAAAAAAAAAwAAAwAAAAAAAAAA
#:FETCH 0 5 2 6 1 wCBAIMAAAQIBAA==
#:FETCH 1 12 4 55 0 AAAAAAAAAACAAIAAAADA+BjA+BsECQQDAHwHAHwHAAAAAAAAHAAAHAAAAAAAAAAA
#:FETCH 0 23 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 0 6 2 6 1 QMCwADAgAAABAAAA
#:FETCH 1 9 3 58 0 AAAAgMAAwAAAAGAYAGAYBgMBAQAAAQAAAAAA
#:FETCH 0 5 1 7 1 MEiQSDA=
#:FETCH 1 11 4 55 0 AAAAAAAAwCBAIMAAAADgeBjgeRoBAAB4BwF4BwEAAAAAHAAAHAAAAAAAAAA=
#:FETCH 0 5 1 7 1 GCRIJBg=
#:FETCH 1 11 4 55 0 AAAAAAAAYJAgkGAAwPgYwPgYAAEAAPwHAPwHAAAAAAAAAwAAAwAAAAAAAAA=
#:FETCH 0 5 1 61 0 MEiQSDA=
#:FETCH 0 5 1 7 1 DBIkEgw=
#:FETCH 1 6 3 54 1 APg4APg4PwMA/wMAAgAAAwAA
#:FETCH 0 6 1 61 0 EDBsAAwI
#:FETCH 0 4 2 54 2 PwAA/wIAAAM=
#:FETCH 1 53 1 6 1 AgMAGwwEAAAAAAAAAAAAAAAAAAwGBgIDBgYGAAAAAAAAAAYGBgMCBgYMAAAAAAAAAPgAAPg=
#:FETCH 0 5 1 62 0 DBIkEgw=
#:FETCH 0 6 3 55 1 APg4APg4/wMA/wMAAwAAAwAA
#:FETCH 1 5 2 6 0 AIAAgAADBAkEAw==
#:FETCH 0 5 4 6 0 gECAQIABAgQCAQAAAAAAAgcOBwI=
#:FETCH 1 12 4 55 0 AAAAAAAAAAYJEgkGAADA+BjA+BgAAAAAAHwHAHwHAAgcOBwIHAAAHAAAAAAAAAAA
#:FETCH 0 5 4 6 0 wCBAIMAAAQIBAACAAIAAAwQJBAM=
#:FETCH 1 9 3 58 0 AAAAAAMECQQDAGAYAGAYAAAAAQAAAQwSJBIM
#:FETCH 0 23 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 0 6 4 6 0 QMCwADAgAAABAAAAgECAQIAAAQIEAgEA
#:FETCH 1 12 4 55 0 AAAAAAAAAAAABgMBAAAA4HgY4HgYAAAAAHgHAXgHAQYJEgkGHAAAHAAAAAAAAAAA
#:FETCH 0 6 4 6 0 ADBIkEgwAAAAAAAAwCBAIMAAAAECAQAA
#:FETCH 1 12 4 55 0 AAAAAAAAAAEDAQAAAMD4GMD4GACAAIAA/AcA/AcAAAMECQQDAwAAAwAAAAAAAAAA
#:FETCH 0 6 4 6 0 ABgkSCQYAAAAAAAAQMCwADAgAAABAAAA
#:FETCH 1 13 3 54 1 APg4APg4AIDAAMAAAD8DAP8DAAAAAAAGAwECAAADAAAAAAAAAAAA
#:FETCH 0 5 3 7 0 DBIkEgwAAAAAADBIkEgw
#:FETCH 1 12 3 54 1 APgAAPgAAMAgQCDAPwAA/wAAAAABAgEAAgAAAwAAAAAAAAAA
#:FETCH 0 23 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 0 11 3 55 1 APg4APgIYJAgkGD/AwD/AwAAAAEAAAMAAAMAAAAAAAAA
#:FETCH 1 6 3 6 0 AgMAGwwEAAAAAAAAABgkSCQY
#:FETCH 0 6 3 6 0 AwQJBAMAAAAAAAAAAAwSJBIM
#:FETCH 1 11 3 55 1 AADA+BjIsEiQSDAAfAcAfAcAAAAAABwAABwAAAAAAAAA
#:FETCH 0 9 2 58 1 AGAgcHBsAAwIAQAAAQAAAAAA
#:FETCH 1 6 3 6 0 AQMHAwEAAAAAAAAAAgMAGwwE
#:FETCH 0 5 2 6 1 AIAAgAADBAkEAw==
#:FETCH 1 12 3 55 1 AAAA4HgY8EwSJBIMAHgHAXgHAQAAAAAAHAAAHAAAAAAAAAAA
#:FETCH 0 5 2 6 1 gECAQIABAgQCAQ==
#:FETCH 0 5 2 55 2 /wcA/wcDAAADAA==
#:FETCH 1 42 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgwAAAAAAAAAAPj4GPj4EAYJEgkG
#:FETCH 0 4 2 54 2 PwAA/wIAAAM=
#:FETCH 0 5 2 6 1 wCBAIMAAAQIBAA==
#:FETCH 1 12 2 55 0 AAAAAAAAAACAAIAA+AAA+AAAAAMECQQD
#:FETCH 0 4 2 54 2 PwAA/wIAAAM=
#:FETCH 0 6 2 6 1 QMCwADAgAAABAAAA
#:FETCH 1 12 2 55 0 AAAAAAAAgMAAwAAA+AAA+AAAAAAABgMB
#:FETCH 0 5 1 7 1 MEiQSDA=
#:FETCH 1 11 4 55 0 AAAAAAAAwCBAIMAA+DgA+DgAAQIBAP8DAP8DAAAAAAAAAwAAAwAAAAAAAAA=
#:FETCH 0 41 1 7 1 GCRIJBgAAAAAAAAAAAAAAAAADAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 1 11 4 55 0 AAAAAAAAYJAgkGAAAMD4GMD4GAEAAAB8BwB8BwAAAAAAHAAAHAAAAAAAAAA=
#:FETCH 0 5 1 7 1 DBIkEgw=
#:FETCH 1 8 3 58 0 AAAAMEiQSDAAYBgAYBgAAAEAAAEAAAAA
#:FETCH 0 6 1 6 1 AgMAGwwE
#:FETCH 1 12 4 55 0 AAAAAAAAEDBsAAwIAAAA4HgY4HgYAAAAAHgHAXgHAQAAAAAAHAAAHAAAAAAAAAAA
#:FETCH 0 5 1 62 0 DBIkEgw=
#:FETCH 0 5 2 6 0 AIAAgAADBAkEAw==
#:FETCH 1 7 3 55 1 APj4GPj4GP8HAP8HAAADAAADAAAA
#:FETCH 0 5 1 62 0 BgkSCQY=
#:FETCH 0 34 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgwAAAAAAAAA+AAA+A==
#:FETCH 0 5 4 6 0 gECAQIABAgQCAQAAAAAAAgcOBwI=
#:FETCH 1 13 2 54 2 PwAA/wAAAAAIHDgcCAIAAAMAAAAAAAAAAAA=
#:FETCH 0 5 4 6 0 wCBAIMAAAQIBAACAAIAAAwQJBAM=
#:FETCH 1 13 4 54 0 AAAAAAAAAAADBAkEAwD4AAD4AAAAAAAAAAA/AAD/AAAAAAwSJBIMAgAAAwAAAAAAAAAAAA==
#:FETCH 0 6 4 6 0 QMCwADAgAAABAAAAgECAQIAAAQIEAgEA
#:FETCH 1 12 4 55 0 AAAAAAAAAAAABgMBAPg4APg4AAAAAAAA/wMA/wMAAAYJEgkGAwAAAwAAAAAAAAAA
#:FETCH 0 6 4 6 0 ADBIkEgwAAAAAAAAwCBAIMAAAAECAQAA
#:FETCH 1 12 4 55 0 AAAAAAAAAAEDAQAAAADA+HjYeDiYAIAAAHwHAXwHAAMECQQDHAAAHAAAAAAAAAAA
#:FETCH 0 23 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 0 7 2 60 1 wODgAMAAAAEAAAAGAwE=
#:FETCH 1 6 4 6 0 ABgkSCQYAAAAAAAAQMCwADAgAAABAAAA
#:FETCH 0 5 3 7 0 DBIkEgwAAAAAADBIkEgw
#:FETCH 1 11 3 55 1 AAAA4Hg40DhYIMAAeAcBeAYAAQIBABwAABwAAAAAAAAA
#:FETCH 0 11 3 55 1 APj4GPgYaJAgkGD/BwD/BwAAAAEAAAMAAAMAAAAAAAAA
#:FETCH 1 6 3 6 0 AgMAGwwEAAAAAAAAABgkSCQY
#:FETCH 0 6 3 6 0 AwQJBAMAAAAAAAAAAAwSJBIM
#:FETCH 1 12 3 54 1 APgAAPgAADBIkEgwPwAA/wAAAAAAAAAAAgAAAwAAAAAAAAAA
#:FETCH 0 42 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgwAAAAAAAAA+AAA+AAAEDBsAAwI
#:FETCH 0 4 2 54 2 PwAA/wIAAAM=
#:FETCH 1 6 3 6 0 AQMHAwEAAAAAAAAAAgMAGwwE
#:FETCH 0 5 2 6 1 AIAAgAADBAkEAw==
#:FETCH 1 12 3 55 1 APg4APg4AAwSJBIM/wMA/wMAAAAAAAAAAwAAAwAAAAAAAAAA
#:FETCH 0 5 2 6 1 gECAQIABAgQCAQ==
#:FETCH 1 12 3 55 1 AADA+HjY+HYJEgkGAHwHAXwHAQAAAAAAHAAAHAAAAAAAAAAA
#:FETCH 0 5 2 62 0 AIAAgAALFAkEAw==
#:FETCH 1 5 2 6 1 wCBAIMAAAQIBAA==
#:FETCH 0 23 1 25 1 DAYGAgMGBgYAAAAAAAAABgYGAwIGBgw=
#:FETCH 0 6 2 6 1 QMCwADAgAAABAAAA
#:FETCH 1 12 4 55 0 AAAAAAAAgMAAwAAAAAAA4HgY4HgQBgMBAHgHAXgHAQAAAAAAHAAAHAAAAAAAAAAA
#:FETCH 0 5 1 7 1 MEiQSDA=
#:FETCH 1 11 4 55 0 AAAAAAAAwCBAIMAA+PgY+PgYAQIBAP8HAP8HAAAAAAAAAwAAAwAAAAAAAAA=
#:FETCH 0 5 1 7 1 GCRIJBg=
#:FETCH 1 12 4 54 0 AAAAAAAAAGCQIJBgAPgAAPgAAAAAAQAAPwAA/wAAAAAAAAAAAgAAAwAAAAAAAAAA
#:FETCH 0 5 1 61 0 MEiQSDA=
#:FETCH 0 5 1 7 1 DBIkEgw=
#:FETCH 1 5 3 54 1 APgAAPg/AAD/AAIAAAMA
#:FETCH 0 5 1 7 1 BA4cDgQ=
#:FETCH 0 42 1 24 0 /w4cePDAgAAAAAAAAAAAAAAAgMDweBwO/wAAAAAAAAAAAAAAABA4cDgQ
#:FETCH 0 40 3 19 1 AACA8P//+Px8Pj49ff3//////////X09Pj58/Pj///CAAAAAAPj4+IDi+///P4/g+vv7+/rIgwsLAwMDg8j6+/v7+uCPP///++KAAP///wAAADg/PwD//48HBwP7/XyD//////79+wMHB4///wA/PzgAAAD///8A
#:FETCH 3 40 1 19 4 AAAAAAAAAQcfDwcefjwLF3f3dxcLPX4eBw8fBwEAAAAAAAAAAAAAAA==
#=
#:FLY 0/500/600/700/850/1000/1200/1400/1700/2000 25 1 24 0 gEAgQIABE5299f09PwMAALC4uLi48CAgIA==
#:FLY 0 72 1 0 4 SEhICAgICEhISEhICAgICEhISEhICAgIC09PT0tICAgICEhISEhICAgICEhISEhICAgICEhISEtMDAsJCUlJSUlJCQkLDExL
#:FLY 0 57 2 14 1 gMBAQEDAgEAgIH+QICAAgeH//+GtiIgQEDIzN7Y3d/fy5saEgAAAAIDgwAAAAACAwACAwACAwAAADxgQEhEZDwAAAACH8HwO51NIiIhJSTHjExYOAQAAAAABAwcPDz8/fz8/f0iIkBAga2sL+/t7Nw4A
#:FLY 2 57 1 14 3 AAAAAAAAAAAAAAKDg4IAAwQICAgICAQDAAAAAAAAAAAAAAAAAAAAAAAAh/4GAAMbkPUVFfYYAICA
#:FLY 0 24 1 25 0 QCBEznbkS0sDAzE/A8DgUFhYeDhwoCAg
#:FLY 0 68 1 3 4 QAAAAEAAAAAAQAAAAEAAAAAAQAMHBEAEBwMAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAERgAAAEA=
#:FLY 0 53 2 12 1 AACAwEBAQMAAwN5h/xEiJIR/H3hIwY3IyNje7OnpaOi/L2p2RgSAAIDgYODAAAAAAAAAAAA+Y05RVXUvGA8AAR7Ad8jiQcRwa66uj8V9uysSDAEAAQMDBgwIEHBAQEAAG1sMQFgIOCiQwA==
#:FLY 2 53 1 12 3 AAAAAAAAAAAAAAiOjQqDjREiJiopKRgHBAMAAAAAAAAAAAAAAAAAAAAAAAAAAAACAQEGAAA=
#:FLY 0 68 1 4 4 QAAAAEAAAAAAQAAAAEAAAAEDQAQGB0MAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 0 35 2 20 0 AAAAAIAInOqg2xs6Cu7+DIDAACAgYODAgICAAAAAAAAAAAB8Av9DhIkK+Hnxkcb2oKDQ3XV7Y2dhT255eBhQQEDA4HDg4A==
#:FLY 2 53 2 10 2 fMa88cuHOWU/AAM8gP+wzKfZCGRub6o+Xj09UT0FAwEBAAIEAAgAAEBgYDY2LT1dy8sYGDgAAAAAAAAAAAAAkNzXXQ+WIk1VZWBgAD4QDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAEBAAAAAA==
#:FLY 0 19 1 23 0 CJzmckICQBD0/BiAwEAAAEDAgA==
#:FLY 0 16 1 18 3 gMBQHlzMol1mBgYGY10hHw==
#:FLY 0 5 1 66 3 wCAgICA=
#:FLY 0 69 1 0 4 QAAAAABAAAAAQAAAAABAAAAAQQMCAAJDAQAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAEBgBA
#:FLY 2 52 2 8 1 AAAAAAAAAAAAAPyC/YAFCgz09fOSTi7BwRAdLSgACAIsDiARMVBwICAgOKCwQEBAwMAAAHzG/lQIXPbMfQMCCT7FbWV3f9gACgvBVBSp6bh0CAQAAAAAAgIEAAgQACAdHQsPDxkZAwM=
#:FLY 0 23 1 18 0 gAAABE5/azgYWhLg/BjA4GAgIABAAIA=
#:FLY 0 16 1 16 3 gMBAAUHNkj4AYGVlUk0hHw==
#:FLY 0 11 1 61 3 gGAAAODAIiIiIgE=
#:FLY 0 69 1 1 4 QAAAAABAAAAAQAAAAABAAQMCQAIDAQBAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 65 2 6 1 AAAAAAAAAACAgP5BfAMDBoD29ntKL08BAUhOTkdja2J1Z0lhcVh4CAAQEMDYYGBgICDAwAAAAIDAgEDAgEDAgMA+Yz2Px/W0z3wCAAUddMs776UkYGFhi8DAQKC1cwkFAQEBAQAAAgIAABAAHh4DAQEGBgAAAAAACENAYAAAgAgpAg==
#:FLY 0 25 1 16 0 gACABE5zuaEBIAj6/gzA4CAAACBgQACAgA==
#:FLY 0 15 1 15 3 gABBwc6QLjMDAwMxLhAP
#:FLY 0 69 1 2 4 QAAAAABAAAAAQAAAAwdGBAADQQAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 52 2 4 1 AAAAAAAAAACAgH7BfsCChYb6enlJp5dgYIiOFhQABAEWBxAIGCg8BAQAANDQAAAAQEBgYD5jfyoELntmPgEBBB946L714yACBQXgqorUdFw6BAIAAAAAAQEAAAACDBgeHgACAgMDAAA=
#:FLY 0 25 1 14 0 gACABE5zuaEBIAj6/gzA4CAAACBgQACAgA==
#:FLY 0 15 1 13 3 gIABgY4QLjMDAwMxLhAP
#:FLY 0 69 1 3 4 QAAAAABAAAAAQwcEAARHAwAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 52 2 2 1 AAAAAAAAAACAgH7BfsCChYb6enlJp5dgYIiOFhQABAEWBxAIGCA4BAIABNjQAAAAQEBgYD5jfyoELntmPgEBBB946L714yACBQXgqorUdFw6BAIAAAAAAQEAAAAAAgwOHgACAgMDAAA=
#:FLY 0 10 1 17 0 BEKJAQAAIYlCBA==
#:FLY 0 5 1 11 3 gIAAgIA=
#:FLY 0 68 1 0 4 QAAAAEAAAAAAQAMHBEAEBwMAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 6 2 39 1 AAAAAAIGAgIAAAII
#:FLY 0 68 1 1 4 QAAAAEAAAAEDQAQGB0MAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 0 5 2 40 1 CAQCAQEAAgAABg==
#:FLY 2 12 3 8 1 AAAAAMCAQACAgAAAAAAAACE74dz2QkACgMDAQACAAAEAAAAA
#:FLY 0 7 1 6 3 gMBAAEDAgA==
#:FLY 0 68 1 2 4 QAAAAEEDAgACQwEAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 4 2 40 1 AAgEAQQEBgI=
#:FLY 0 7 1 4 3 gMBAAEDAgA==
#:FLY 0 68 1 3 4 QAEDAkACAwEAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 6 2 39 1 AAAACAYBAgQACAQC
#:FLY 0 6 1 3 3 gABAwMCA
#:FLY 0 70 1 2 4 AwdGBAADQQAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQA==
#:FLY 2 6 2 39 1 CAgAAAgCAAAAAAgM
#:FLY 0 5 1 1 3 gIAAgIA=
#:FLY 0 69 1 0 4 QwcEAARHAwAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 5 2 40 1 AAgAAAwCBAgQEA==
#:FLY 0 14 1 0 3 gACAgAAAAAAAAAEBAQE=
#:FLY 0 70 1 0 4 BEAEBwMAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQA==
#:FLY 0 4 2 40 1 BAQMCAACBBA=
#:FLY 2 9 2 11 1 AMCAQACAgAAAwNkBeSICAwIC
#:FLY 0 1 1 1 3 gA==
#:FLY 0 71 1 0 4 BgdDAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEAAAABAAAAAAEA=
#:FLY 2 6 2 39 1 CAQAAgQIAAAAAgwQ
#:FLY 0 1 1 0 3 gA==
#:FLY 0 72 1 0 4 AQAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 6 2 39 1 AAAAAAIGAgIAAAII
#:FLY 0 68 1 0 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 5 2 40 1 CAQCAQEAAgAABg==
#:FLY 0 68 1 1 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 4 2 40 1 AAgEAQQEBgI=
#:FLY 0 68 1 2 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 0 6 2 39 1 AAAACAYBAgQACAQC
#:FLY 2 10 2 10 2 AMD4IEZyOh0OAgEBCQ8PCQEAAAA=
#:FLY 0 68 1 3 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 6 2 39 1 CAgAAAgCAAAAAAgM
#:FLY 0 68 1 4 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 5 2 40 1 AAgAAAwCBAgQEA==
#:FLY 0 69 1 0 4 QAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 4 2 40 1 BAQMCAACBBA=
#:FLY 0 69 1 1 4 QAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 6 2 39 1 CAQAAgQIAAAAAgwQ
#:FLY 0 10 1 17 0 BEKJAQAAIYlCBA==
#:FLY 0 69 1 2 4 QAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 0 6 2 39 1 AAAAAAIGAgIAAAII
#:FLY 2 8 2 12 2 ABrejM5cTAIIDg8IAQAAAA==
#:FLY 0 69 1 3 4 QAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABAAAAAQAAAAABA
#:FLY 2 5 2 40 1 CAQCAQEAAgAABg==
#:FLY 0 23 1 14 0 gAAADNKZGXoaGgIUAABAICAgIECAgIA=
#:FLY 0 11 1 15 3 AwIQM2NmZmNjMRA=
#:FLY 0 68 1 0 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 50 2 2 1 AAAAAAAAAACAgALDgYMGDIwCA4jYYWHAwFhTY29jY2BZaWlwQBAQGAwDAWBgYGBgoKBCpcPbz6lCAwEBAgwjhRpGBGJkZGtqSpTU6UkNBwEBAQEBAQICBAwMDgYCAwMDBQUAAA==
#:FLY 0 68 1 1 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 17 2 35 1 gIAAAGBg4PB8HkBAQEBAwMACAgwMCBBw8Hg8EBAgYmIMDA==
#:FLY 0 68 1 2 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 2 20 3 32 1 AAAAAACAgICAAACA4AAAAAAAAAACAgYMHTExceGDB4fBMjICJCTMzAAAAAAAAAAAAAEHBwcBAQIGBgAA
#:FLY 0 68 1 3 4 QAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEAAAAAAQAAAAEA=
#:FLY 0 34 2 4 0 AAAAAAAAAAAAAAAAgAzSmRl6GhoCFMDgYCAgAEAAgAAAAICAgICAAAAAfDKPg4SLjAID8AjBQQgObmdDq6K1p4kBMSA=
#:FLY 2 50 2 2 2 fNmzsq7sTx0AAQJHQggthYYCBAELiD0Ep96exgoZAwMHDx4+Pn7+/Pj4/iAgIEBAwMAAAAAAAAAAAAAAAAAAAgMAAwAGAQcBAwABAQAAAAAAAAAAAAAAAAABBwcHAQECBgYAAA==
#:FLY 0 72 1 0 4 QAAAAEBAAABAQAAAAEBAAABAQAAAAEBAAABAQAAAAEBAAABAQAAAAEBAAABAQAAAAEBAAABAQAAAAEBAAABAQAAAAEBAAABA
#:FLY 2 36 4 3 0 AAAAAAAAAAAAAAAAAIAETnf/ShgYUuAsHPhgIABAQAAAAAAAAICAgICAAAAAgLCOgeCfhv/495t9/0eP/+rj4+r1JSchMTFgHzEgGkFyVkRnP01/8l7+YsJARcVDPJC2Ddaw0MefHjAAAAAAAAAAAAAAAAAAAAAAAAAfIEN8BsHHqJWGRD4CAgEBAAAAAAAA
#:FLY 0 70 1 1 4 QEAAAABAQAAAQEAAAABAQAAAQEAAAABAQQEBQUEAAABAQAAAQEAAAABAQAAAQEAAAABAQAAAQEAAAABAQAAAQEAAAABAQA==
#:FLY 0 26 2 16 0 AAAAAAic7v6UMDCkwFg48MBAAICAAAAAAABgHALBPgz+8e42+v6PHv7VxsbU6kpOQmJiwA==
#:FLY 2 32 2 6 2 PmNBNYPlrIjOf5v/5b39xYWBi4uGeSBtG61hoY8/PGAAAAAAAAAAAAAAAAABAD9Ah/gMg45QKw2IfQUFAwMAAA==
#:FLY 0 14 1 23 0 EDjc/ChgYEiAsHDggIA=
#:FLY 0 72 1 0 4 QAAAQEAAAABAQAAAQEAAAABAQAAAQEAAAAFBQAMDQkICAQBAQAAAQEAAAABAQAAAQEAAAABAQAAAQEAAAABAQAAAQEAAAABA
#:FLY 2 36 3 9 1 AAAAAAAAAAAAAMA4BIJ8Gf3j3Wz0/R88/KuNjKjVlZyExMSAfMaCagbKWBCc/jb6AvE0EhcHExYN80HaN1vDQx9/eMAAAAABAAAAAAEBAQEBAAkPDAp8gQ3xGQcdoFYaEPsKCwcGAAAAAAAA
#:FLY 0 9 1 26 0 IHC4uLCwsPBg
#:FLY 0 72 1 0 4 SAgICAhISEhISAgICAhISEhISAgICAhISEhISQoKCgpKSUhISAgICAhISEhISAgICAhISEhISAsMDAtJSUlJSQkJCQlLTExL
#:FLY 0 33 3 12 1 AAAAAAAAAAAAAIBwCAQYIvP3/j8HB0B299f39/5ExMSA+IwEJBSc+AgExPcyFBAICA8fNzMkiOT8f39/eMAAAAABAAEBAQEBAAgODwkABwT4DBISKioeFfgJCwcGAAAAAAAA
#:FLY 3 16 3 56 1 AAAAAAAAAIDAAIDAAIDAAAAAAAAACDi7q/v7+z8nAgCH/wcCApr29RX19hoCgoIB
#:FLY 0 41 3 16 0 AAAAAOD8+OCAAADA/P/84IAA4Pz44IAAAMD8//zggADg/PjggAAAAAAAAAAO8/PzMzNzc3Pz8/Pz8/Pz8/Pz8/Pz8/Pz83NzczMz8/PzDggAAMDg8HD///////7+5sDk/Pn5//////////n5/OTA5v7+//////9w8ODA
#:FLY 12 41 2 16 3 Bw8fHh8PHy9/7////////7+/39/f39+/v////////+9/Lx8PHx4fDweAgMDg4PCwuLi4ubm7u7uzt7e3t7e3t7e3s7u7u7m5uLi4sPDg4MCAgA==
#:FLY 5/600/900/1300 27 3 23 1 wICgoKAgICAgQAAAAAAAAABAICAgIKCgoIDA+IwDAmhOagAEivgAAAAAAPiKBABqTmgCA4z4AAECBgQEBAYCAQAAAAAAAAABAgYEBAQGAgEA
#:FLY 38 19 1 27 2 SEhIAAAAAAAAAAAAAAAAAEhISA==
#:FLY 5/400/300/200 27 3 23 1 wICgoKAgICAgQAAAAAAAAABAICAgIKCgoIDA+IwDAiAGIgAEivgAAAAAAPiKBAAiBiACA4z4AAECBgQEBAYCAQAAAAAAAAABAgYEBAQGAgEA
#:FLY 0 42 3 15 0 AAAAAOAcBBhggADAPAMDHGCA4BwEGGCAAMA8AwMcYIDgHAQYYIAAAAAAAAAADv0AAMAAQAAAgAAAAAAAAAAAAAAAAAAAAACAAABAAMAAAP0GCAAAwCAQgI8AAAAAAQAYJiQYBQAGAAAAAAAABgAFGCQmGAABAAAAAI+AECDA
#:FLY 1 42 2 15 3 BwgQAQEQEDBQkBAAAAAAAEAAYAAAAABgAEAAAAAAABCQUDAQEAEBEAgHgABAIAAQQAgAAAEAAgAACAQAAAAAAAAAAAQIAAACAAEAAAhAEAAgQACA
#:FLY 0 42 3 15 0 AAAAAOAcBBhggADAPAMDHGCA4BwEGGCAAMA8AwMcYIDgHAQYYIAAAAAAAAAADv0AAMAAQAAAgAAAAAAAAAAAAAAAAAAAAACAAABAAMAAAP0GCAAAwCAQgI8AAAAAAQAYJiQYBQAGAAAAAAAABgAFGCQmGAABAAAAAI+AECDA
#:FLY 2 42 2 15 3 BwgQAQEQEDBQkBAAAAAAAEAAYAAAAABgAEAAAAAAABCQUDAQEAEBEAgHgABAIAAQQAgAAAEAAgAACAQAAAAAAAAAAAQIAAACAAEAAAhAEAAgQACA
#:FLY 0 42 3 16 0 AAAAAOAcBBhggADAPAMDHGCA4BwEGGCAAMA8AwMcYIDgHAQYYIAAAAAAAAAADv0AAMAAQAAAgAAAAAAAAAAAAAAAAAAAAACAAABAAMAAAP0GCAAAwCAQgI8AAAAAAQAYJiQYBQAGAAAAAAAABgAFGCQmGAABAAAAAI+AECDA
#:FLY 2 42 2 16 3 BwgQAQEQEDBQkBAAAAAAAEAAYAAAAABgAEAAAAAAABCQUDAQEAEBEAgHgABAIAAQQAgAAAEAAgAACAQAAAAAAAAAAAQIAAACAAEAAAhAEAAgQACA
#:FLY 0 42 3 16 0 AAAAAOAcBBhggADAPAMDHGCA4BwEGGCAAMA8AwMcYIDgHAQYYIAAAAAAAAAADv0AAMAAQAAAgAAAAAAAAAAAAAAAAAAAAACAAABAAMAAAP0GCAAAwCAQgI8AAAAAAQAYJiQYBQAGAAAAAAAABgAFGCQmGAABAAAAAI+AECDA
#:FLY 2 42 2 16 3 BwgQAQEQEDBQkBAAAAAAAEAAYAAAAABgAEAAAAAAABCQUDAQEAEBEAgHgABAIAAQQAgAAAEAAgAACAQAAAAAAAAAAAQIAAACAAEAAAhAEAAgQACA
#:FLY 0 42 3 15 0 AAAAAOAcBBhggADAPAMDHGCA4BwEGGCAAMA8AwMcYIDgHAQYYIAAAAAAAAAADv0AAMAAQAAAgAAAAAAAAAAAAAAAAAAAAACAAABAAMAAAP0GCAAAwCAQgI8AAAAAAQAYJiQYBQAGAAAAAAAABgAFGCQmGAABAAAAAI+AECDA
#:FLY 2 42 2 15 3 BwgQAQEQEDBQkBAAAAAAAEAAYAAAAABgAEAAAAAAABCQUDAQEAEBEAgHgABAIAAQQAgAAAEAAgAACAQAAAAAAAAAAAQIAAACAAEAAAhAEAAgQACA
#:FLY 0 42 3 15 0 AAAAAOAcBBhggADAPAMDHGCA4BwEGGCAAMA8AwMcYIDgHAQYYIAAAAAAAAAADv0AAMAAQAAAgAAAAAAAAAAAAAAAAAAAAACAAABAAMAAAP0GCAAAwCAQgI8AAAAAAQAYJiQYBQAGAAAAAAAABgAFGCQmGAABAAAAAI+AECDA
#:FLY 12 42 2 15 3 BwgQAQEQEDBQkBAAAAAAAEAAYAAAAABgAEAAAAAAABCQUDAQEAEBEAgHgABAIAAQQAgAAAEAAgAACAQAAAAAAAAAAAQIAAACAAEAAAhAEAAgQACA
#:FLY 0 41 3 16 0 AAAAAOD8+OCAAADA/P/84IAA4Pz44IAAAMD8//zggADg/PjggAAAAAAAAAAO8/PzMzNzc3Pz8/Pz8/Pz8/Pz8/Pz8/Pz83NzczMz8/PzDggAAMDg8HD///////7+5sDk/Pn5//////////n5/OTA5v7+//////9w8ODA
#:FLY 3 41 2 16 3 Bw8fHh8PHy9/7////////7+/39/f39+/v////////+9/Lx8PHx4fDweAgMDg4PCwuLi4ubm7u7uzt7e3t7e3t7e3s7u7u7m5uLi4sPDg4MCAgA==
#=
#:ADMIRE 0 24 1 1 0 gMDg8PgYBAQE/v7///7+BAQEGPjw4MCA
#:ADMIRE 0 72 1 0 4 CAgICAkKDAwMCgkICAgICAkKDAwMCgkICAgICAgICA8PDA8PDAgICAgICAgICAgICAgICAgICAgICA8MCA8MCAgICAgICAgI
#:ADMIRE 0 46 3 0 1 gaPjIyEhISGhoaEjP7+jIaGhoSEhISMj4yEAAAAAYPCwsLC4uHAgAACAwMDAgAMA/wDAICAA6K9IAOeoKADPqsgA4MDgAP8AAAAAgED39//+90OCAACAgU19DQEAAA8IySoamBsoywgLCgoIyygbmBsoywgPAAAAAAcA//8D//8AAAEBAAAAAAAA
#:ADMIRE 2 18 3 54 1 gICAwODg4ODAAAAAAAAAAAAAGDwEH97++t4OCAAAAAY39zcGAABOef9/f/95QgICAQEBAQAA
#:ADMIRE 0 25 1 0 0 wGAwGOj8HAD6+gEBAQH6+gAc/OgYMGDAgA==
#:ADMIRE 0 40 2 0 3 DwjGItOyAbDQIMACAQLBINCwALDQIMQIDwAAAAcH/wD8/AD/AAEAAQAAAQIFBgAGBQIBAAAAAQIFBgAGBQIBAAAAAAAAAAcAAwMAAwQAAAA=
#:ADMIRE 0 72 2 0 1 YoDCAgAAgIAAgp6cnJ4CgACAgAACAsAC4yEAAABgkEAAAAgAyFAgAIBAAABAgAAAAAAAAACAAABAIAAAACDAAAAAAAAAAAAA/AA/IOAgyK+gr6+oz6jnqgeqKMAAwB8A/wAAAIDAtwAIAQm0wYIAgAHMMHAMAQAAAAAAAAAYJDgbwSAEJNAGCAAABjHAwDEG
#:ADMIRE 2 15 2 55 3 TjeGgACAhjtAAAMAAAABAAAHAwQHAwQAAAAAAAAA
#:ADMIRE 0 23 1 0 0 MBjo/BwA+voBAQEB+voAHPzoGDBgwIA=
#:ADMIRE 0 39 2 0 3 xiLTsgGw0CDAAgECwSDQsACw0CDECA8AAAAABwf/APz8AP8AAQABAQIFBgAGBQIBAAAAAQIFBgAGBQIBAAAAAAAAAAADBAcHBAcEAAAA
#:ADMIRE 0 71 2 0 1 wgIAAICAAIKenJyeAoAAgIAAAgLAAuMhAAAAAGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAAA/IOAgyK+gr6+oz6jnqgeqKMAAwB8A/wAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 54 3 TjeGgACAhjtAAAMAAAABAAADBwQDBwQAAAAAAAAA
#:ADMIRE 0 21 1 0 0 6PwcAPr6AQEBAfr6ABz86BgwYMCA
#:ADMIRE 0 70 2 0 1 AACAgACCnpycngKAAICAAAICwALjIQAAAAAAYJBAAAAIAMhQIACAQAAAQIAAAAAAAAAAgAAAQCAAAAAgwAAAAAAAAAAAAOAgyK+gr6+oz6jnqgeqKMAAwB8A/wAAAAAAgMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQY=
#:ADMIRE 0 15 2 53 3 TjeGgACAhjtAAAMAAAABAAADAwADAwAAAAAAAAAA
#:ADMIRE 2 38 2 0 3 07IBsNAgwAIBAsEg0LAAsNAgxAgPAAAAAAAHB/8A/PwA/wABAAEFBgAGBQIBAAAAAQIFBgAGBQIBAAAAAAAAAAAAAwADAwADAAAAAA==
#:ADMIRE 0 19 1 0 0 HAD6+gEBAQH6+gAc/OgYMGDAgA==
#:ADMIRE 0 69 2 0 1 gIAAgp6cnJ4CgACAgAACAsAC4yEAAAAAAABgkEAAAAgAyFAgAIBAAABAgAAAAAAAAACAAABAIAAAACDAAAAAAAAAAAAAyK+gr6+oz6jnqgeqKMAAwB8A/wAAAAAAAIDAtwAIAQm0wYIAgAHMMHAMAQAAAAAAAAAYJDgbwSAEJNAGCAAABjHAwDEG
#:ADMIRE 0 15 2 52 3 TjeGgACAhjtAAAMAAAABAAAHBwAHBwAAAAAAAAAA
#:ADMIRE 2 37 2 0 3 AbDQIMACAQLBINCwALDQIMQIDwAAAAAAAAcH/wD8/AD/AAEAAQAGBQIBAAAAAQIFBgAGBQIBAAAAAAAAAAAAAAcEBwcEBwAAAAA=
#:ADMIRE 0 17 1 0 0 +vsBAAH7+voc/PT4OHDgwIA=
#:ADMIRE 0 68 2 0 1 gp4egB4eAoCAgIACAsICI+MhAAAAAAAAAGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAADoSOAo52eCyM9KCODgP+AA/wAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 0 15 2 51 3 TjeGgACAhjtAAAMAAAABAAAHAwQHAwQAAAAAAAAA
#:ADMIRE 2 36 2 0 3 EyPBAgPBIhNTMzNTEyfLCA8AAAAAAAAABwf/APz8AP8AAQABBAIBAAABAgQFBgYFBAIBAAAAAAAAAAAAAAAHAAMDAAMEAAAA
#:ADMIRE 0 12 2 23 3 Bwf/APz8AP8AAQABAAADBAcHBAcEAAAA
#:ADMIRE 0 15 5 0 0 AQEB+voAHPzoGDBgwIAAnJyeAoAAgIAAAgLAAuMhqM+o56oHqijAAMAfAP8AAgECwSDQsACw0CDECA8AAAAAAQIFBgAGBQIBAAAA
#:ADMIRE 0 44 2 23 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 50 3 TjeGgACAhjtAAAMAAAABAAADBwQDBwQAAAAAAAAA
#:ADMIRE 0 13 5 0 0 Afr6ABz86BgwYMCAAJ4CgACAgAACAsAC4yGo56oHqijAAMAfAP8AAsEg0LAAsNAgxAgPAAABAgUGAAYFAgEAAAA=
#:ADMIRE 0 12 2 22 3 Bwf/APz8AP8AAQABAAADAAMDAAMAAAAA
#:ADMIRE 0 44 2 22 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 49 3 TjeGgACAhjtAAAMAAAABAAADAwADAwAAAAAAAAAA
#:ADMIRE 0 11 5 0 0 +gAc/OgYMGDAgACAAICAAAICwALjIaoHqijAAMAfAP8AINCwALDQIMQIDwACBQYABgUCAQAAAA==
#:ADMIRE 0 12 2 21 3 Bwf/APz8AP8AAQABAAAHBAcHBAcAAAAA
#:ADMIRE 0 44 2 21 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 48 3 TjeGgACAhjtAAAMAAAABAAAHBwAHBwAAAAAAAAAA
#:ADMIRE 0 12 2 20 3 Bwf/APz8AP8AAQABAAAHAAMDAAMEAAAA
#:ADMIRE 0 9 5 0 0 HPzoGDBgwIAAgIAAAgLAAuMhqijAAMAfAP8AsACw0CDECA8ABgAGBQIBAAAA
#:ADMIRE 0 44 2 20 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 47 3 TjeGgACAhjtAAAMAAAABAAAHAwQHAwQAAAAAAAAA
#:ADMIRE 0 12 2 19 3 Bwf/APz8AP8AAQABAAADBAcHBAcEAAAA
#:ADMIRE 0 7 5 0 0 +Dhw4MCAAAICwgIj4yHg4D/gAP8AUxMnywgPAAUEAgEAAAA=
#:ADMIRE 0 44 2 19 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 46 3 TjeGgACAhjtAAAMAAAABAAADBwQDBwQAAAAAAAAA
#:ADMIRE 0 4 5 0 0 YMCAAMAC4yEfAP8AxAgPAAEAAAA=
#:ADMIRE 0 12 2 18 3 Bwf/APz8AP8AAQABAAADAAMDAAMAAAAA
#:ADMIRE 0 44 2 18 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 45 3 TjeGgACAhjtAAAMAAAABAAADAwADAwAAAAAAAAAA
#:ADMIRE 0 2 4 0 0 gADjIf8ADwA=
#:ADMIRE 0 12 2 17 3 Bwf/APz8AP8AAQABAAAHBAcHBAcAAAAA
#:ADMIRE 0 44 2 17 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 44 3 TjeGgACAhjtAAAMAAAABAAAHBwAHBwAAAAAAAAAA
#:ADMIRE 0 12 2 16 3 Bwf/APz8AP8AAQABAAAHAAMDAAMEAAAA
#:ADMIRE 0 44 2 16 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 43 3 TjeGgACAhjtAAAMAAAABAAAHAwQHAwQAAAAAAAAA
#:ADMIRE 0 12 2 15 3 Bwf/APz8AP8AAQABAAADBAcHBAcEAAAA
#:ADMIRE 0 44 2 15 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 42 3 TjeGgACAhjtAAAMAAAABAAADBwQDBwQAAAAAAAAA
#:ADMIRE 0 1 1 71 2 +A==
#:ADMIRE 0 12 2 14 3 Bwf/APz8AP8AAQABAAADAAMDAAMAAAAA
#:ADMIRE 0 44 2 14 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 41 3 TjeGgACAhjtAAAMAAAABAAADAwADAwAAAAAAAAAA
#:ADMIRE 0 4 3 68 2 +ODgOADzDAwAAQIE
#:ADMIRE 0 12 2 13 3 Bwf/APz8AP8AAQABAAAHBAcHBAcAAAAA
#:ADMIRE 0 44 2 13 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 40 3 TjeGgACAhjtAAAMAAAABAAAHBwAHBwAAAAAAAAAA
#:ADMIRE 0 6 3 66 2 +OAYICAAAPMM/zhIAAECBQYA
#:ADMIRE 0 12 2 12 3 Bwf/APz8AP8AAQABAAAHAAMDAAMEAAAA
#:ADMIRE 0 44 2 12 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 39 3 TjeGgACAhjtAAAMAAAABAAAHAwQHAwQAAAAAAAAA
#:ADMIRE 0 7 3 64 2 +OAYICAAAADzDP84SHAAAQIFBgAA
#:ADMIRE 0 12 2 11 3 Bwf/APz8AP8AAQABAAADBAcHBAcEAAAA
#:ADMIRE 0 44 2 11 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAAIAAAEAgAAAAIMAAAAAAAAAAAACAwLcACAEJtMGCAIABzDBwDAEAAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBg==
#:ADMIRE 2 15 2 38 3 TjeGgACAhjtAAAMAAAABAAADBwQDBwQAAAAAAAAA
#:ADMIRE 0 34 1 11 1 YJBAAAAIAMhQIACAQAAAQIAAAAAAAAAAgAAAQCAAAAAgwA==
#:ADMIRE 0 9 2 63 3 8wz/OEhwAAy0AQIFBgAAAAYF
#:ADMIRE 0 57 1 10 2 gMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQYAAAAAAAAAAPjgGCAg
#:ADMIRE 0 12 2 10 3 Bwf/APz8AP8AAQABAAADAAMDAAMAAAAA
#:ADMIRE 2 15 2 37 3 TjeGgACAhjtAAAMAAAABAAADAwADAwAAAAAAAAAA
#:ADMIRE 0 34 1 10 1 YJBAAAAIAMhQIACAQAAAQIAAAAAAAAAAgAAAQCAAAAAgwA==
#:ADMIRE 0 63 1 9 2 gMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQYAAAAAAAAA+OAYICAAAAAAAACA
#:ADMIRE 0 12 2 9 3 Bwf/APz8AP8AAQABAAAHBAcHBAcAAAAA
#:ADMIRE 2 36 2 36 3 TjeGgACAhjtAAAMAAAABAAAAAAAAAAAAAPMM/zhIcAAMtM9OAAAHBwAHBwAAAAAAAAAAAAAAAAAAAAAAAAECBQYAAAAGBQIB
#:ADMIRE 0 34 1 9 1 YJBAAAAIAMhQIACAQAAAQIAAAAAAAAAAgAAAQCAAAAAgwA==
#:ADMIRE 0 64 1 8 2 gMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQYAAAAAAPjg4DggIAAAAAAAgMDBQQ==
#:ADMIRE 0 12 2 8 3 Bwf/APz8AP8AAQABAAAHAAMDAAMEAAAA
#:ADMIRE 2 37 2 35 3 TjeGgACAhjtAAAMAAAABAAAAAAAAAADzDAzHSEhwDLTD9jLGnwAABwMEBwMEAAAAAAAAAAAAAAAAAAAAAQIEBQYAAAYFBAIBAAA=
#:ADMIRE 0 34 1 8 1 YJBAAAAIAMhQIACAQAAAQIAAAAAAAAAAgAAAQCAAAAAgwA==
#:ADMIRE 0 63 1 7 2 gMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQYAAAAA+OAYICAAAAAAAACAwEEB
#:ADMIRE 0 12 2 7 3 Bwf/APz8AP8AAQABAAADBAcHBAcEAAAA
#:ADMIRE 2 38 2 34 3 TjeGgACAhjtAAAMAAAABAAAAAAAAAPMM/zhIcAAMtM9ORf/jUCgAAAMHBAMHBAAAAAAAAAAAAAAAAAAAAQIFBgAAAAYFAgEAAAAAAA==
#:ADMIRE 0 34 1 7 1 YJBAAAAIAMhQIACAQAAAQIAAAAAAAAAAgAAAQCAAAAAgwA==
#:ADMIRE 0 66 1 6 2 gMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQYAAAD44BggIAAAAAAAAIDAQQEAAD/B
#:ADMIRE 0 12 2 6 3 Bwf/APz8AP8AAQABAAADAAMDAAMAAAAA
#:ADMIRE 2 39 2 33 3 TjeGgACAhjtAAAMAAAABAAAAAAAA8wz/OEhwAAy0z05F/+NQKBQKAAADAwADAwAAAAAAAAAAAAAAAAAAAQIFBgAAAAYFAgEAAAAAAAAA
#:ADMIRE 0 34 1 6 1 YJBAAAAIAMhQIACAQAAAQIAAAAAAAAAAgAAAQCAAAAAgwA==
#:ADMIRE 0 67 1 5 2 gMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQYAAPjgGCAgAAAAAAAAgMBBAQAAP8E+wA==
#:ADMIRE 0 12 2 5 3 Bwf/APz8AP8AAQABAAAHBAcHBAcAAAAA
#:ADMIRE 2 40 2 32 3 TjeGgACAhjtAAAMAAAABAAAAAADzDP84SHAADLTPTkX/41AoFArjOwAABwcABwcAAAAAAAAAAAAAAAAAAQIFBgAAAAYFAgEAAAAAAAAAAwY=
#:ADMIRE 0 10 1 29 1 gAAAQCAAAAAgwA==
#:ADMIRE 2 43 3 29 2 GCQ4G8EgBCTQBggAAAYxwMAxBvjg4DggIAAAAAAAgMDBQQEAP8EBPsAAAAAATjeGgACAhjtAAAMAAAABAAAA8wwMx0hIcAy0w/Yyxp/TSCQS7z0TdigAAAAABwMEBwMEAAAAAAAAAAAAAAECBAUGAAAGBQQCAQAAAAAAAAMGBAcC
#:ADMIRE 0 33 1 5 1 YJBAAAAIAMhQIACAQAAAQIAAAAAAAACAAABAIAAAACDA
#:ADMIRE 0 63 1 4 2 gMC3AAgBCbTBggCAAcwwcAwBAAAAAAAAGCQ4G8EgBCTQBggAAAYxwMAxBvgYACAAAAAAAAAAgEABAAAAP/7A
#:ADMIRE 0 12 2 4 3 Bwf/APz8AP8AAQABAAADBAcHBAcEAAAA
#:ADMIRE 2 42 2 30 3 TjeGgACAhjtAAAMAAAABAAAA8/8AOHAAAAy4dzl8g2AwGAwG5d4ogIAgAAADBwQDBwQAAAAAAAAAAAAAAQMGAAAAAAYDAQAAAAAAAAAAAwUCAAAC
#:ADMIRE 0 12 2 3 3 Bwf/APz8AP8AAQABAAADAAMDAAMAAAAA
#:ADMIRE 0 43 2 3 1 AGCQQAAACADIUCAAgEAAAECAAAAAAAAAgAAAQCAAAAAgwAAAAAAAAAAAAIDAtwAIAQm0wYIAgAHMMHAMAQAAAAAAABgkOBvBIAQk0AYIAAAGMcDAMQY=
#:ADMIRE 2 15 2 29 3 TjeGgACAhjtAAAMAAAABAAADAwADAwAAAAAAAAAA
#:ADMIRE 0/700/900/1200/1500 4 1 7 0 gMBAwA==
#:ADMIRE 0 18 1 32 0 gICADg4GDgYOBgYGBgYGPvzA
#:ADMIRE 0 48 1 4 1 YPCwv6+I1r++Pr+y/r7mvDwkPDwEHByeXk7H5+Ph4cAAAAAAgICAgIAA8PD//zAw
#:ADMIRE 0 72 2 0 2 AAAAgED39//+90MCweHHnzWdgQzNTU0dmtrEfF0zISYGdtIIDgMDAwe2NlY3MwPvnx9Y0BAQEBAQUMAAAQEBAT7AAAAAAAAAAAAABwD//wP///7/ggF8khCRRx7YAFSUFJR0Fpa4j+npuRkHvMSEDQ4KAQAABvH8v01POng0A0igzvmFD93hCQUD5jgQkBAw
#:ADMIRE 8 72 1 0 4 iIiIiIiLi4iLi4iLj4aUsLn67Ozv7Oz6ubCUho+LiIuLj4WEho+TmJiYmJiIiImPh5awvu3s8+rourSUho+JiIiIi46MjIyO
#:ADMIRE 2/2200/2800 1 1 0 0 AA==
#:ADMIRE 2 4 1 45 0 BgIQGA==
#:ADMIRE 2 8 1 43 0 BgIEChFqBAQ=
#:ADMIRE 2 10 1 42 0 BgQAAABAgAAABA==
#:ADMIRE 2 10 1 42 0 BgQAAABAgAAABA==
#:ADMIRE 2 8 1 43 0 BgIEChFqBAQ=
#:ADMIRE 2/2200/2800 4 1 45 0 BgIQGA==
#:ADMIRE 2 4 2 7 0 AADAwAMCAAA=
#:ADMIRE 2 7 2 5 0 gIBAMECAgAAADQoBAgE=
#:ADMIRE 2 9 2 4 0 gAAAAAgAAACAAAAAABgQAAAA
#:ADMIRE 2 9 2 4 0 gAAAAAgAAACAAAAAABgQAAAA
#:ADMIRE 2 7 2 5 0 gIBAMECAgAAADQoBAgE=
#:ADMIRE 2/2200/2800 4 2 7 0 AADAwAMCAAA=
#:ADMIRE 2 5 2 54 2 wJAw0IAAAAABAA==
#:ADMIRE 2 8 2 52 2 wIBQoBigQEAAAAEAAwABAA==
#:ADMIRE 2 9 2 52 2 QAAAAAQAAABAAAAAAAQIAAAA
#:ADMIRE 2 9 2 52 2 QAAAAAQAAABAAAAAAAQIAAAA
#:ADMIRE 2/2200/2800 8 2 52 2 wIBQoBigQEAAAAEAAwABAA==
#:ADMIRE 0 5 1 24 3 EARMBBA=
#:ADMIRE 2 5 2 54 2 wJAw0IAAAAABAA==
#:ADMIRE 2 9 1 22 3 EAAUqMYqFCAw
#:ADMIRE 2 10 3 22 2 AAAAgIAAAAAAABAAAAABAAAAEBAAAAAAAQIAAAAA
#:ADMIRE 2 10 3 22 2 AAAAgIAAAAAAABAAAAABAAAAEBAAAAAAAQIAAAAA
#:ADMIRE 2 9 1 22 3 EAAUqMYqFCAw
#:ADMIRE 2/2200/2800 5 1 24 3 EARMBBA=
#:ADMIRE 2 5 1 46 1 cNCI2DA=
#:ADMIRE 2 7 2 45 1 IKBQilYgEAAAAwIDAAA=
#:ADMIRE 2 9 2 44 1 IAAAAAMBAAAgAAAABAYEAAAA
#:ADMIRE 2 9 2 44 1 IAAAAAMBAAAgAAAABAYEAAAA
#:ADMIRE 2 7 2 45 1 IKBQilYgEAAAAwIDAAA=
#:ADMIRE 2/2200/2800 5 1 46 1 cNCI2DA=
#:ADMIRE 2 5 1 11 3 OBA4bBA=
#:ADMIRE 2 8 2 10 3 KFSrxigQABAAAAEAAAAAAA==
#:ADMIRE 2 9 3 9 2 AAAAgIAAAAAAEAAAAAEAAAAQAAAAAgMAAAAA
#:ADMIRE 2 9 3 9 2 AAAAgIAAAAAAEAAAAAEAAAAQAAAAAgMAAAAA
#:ADMIRE 2 8 2 10 3 KFSrxigQABAAAAEAAAAAAA==
#:ADMIRE 2/2200/2800 5 1 11 3 OBA4bBA=
#:ADMIRE 2 4 1 35 0 CgACDg==
#:ADMIRE 2 8 1 33 0 BAQKMQoEAg4=
#:ADMIRE 2 10 1 32 0 BAAAAEAAAAAEBg==
#:ADMIRE 2 10 1 32 0 BAAAAEAAAAAEBg==
#:ADMIRE 2 8 1 33 0 BAQKMQoEAg4=
#:ADMIRE 2/2200/2800 4 1 35 0 CgACDg==
#:ADMIRE 2 4 2 31 0 AIAAgAMCAgA=
#:ADMIRE 2 8 2 29 0 AAAAgGCAAAACAgUCDAIBAQ==
#:ADMIRE 2 10 2 28 0 AAAAAAAQAAAAAAIBAAAAEAAAAAE=
#:ADMIRE 2 10 2 28 0 AAAAAAAQAAAAAAIBAAAAEAAAAAE=
#:ADMIRE 2/2200/2800 8 2 29 0 AAAAgGCAAAACAgUCDAIBAQ==
#:ADMIRE 0 4 1 58 4 DBgAAw==
#:ADMIRE 2 4 2 31 0 AIAAgAMCAgA=
#:ADMIRE 2 7 2 57 3 AABAwMAAAAYUCjEKBQQ=
#:ADMIRE 2 9 2 56 3 AAAAAEAgAAAABAAAgMCAAAAE
#:ADMIRE 2 9 2 56 3 AAAAAEAgAAAABAAAgMCAAAAE
#:ADMIRE 2 7 2 57 3 AABAwMAAAAYUCjEKBQQ=
#:ADMIRE 6 4 1 58 4 DBgAAw==
#:ADMIRE 0 4 1 7 0 gMBAwA==
#:ADMIRE 0 18 1 32 0 gICADg4GDgYOBgYGBgYGPvzA
#:ADMIRE 0 49 1 3 1 YPCwsL+niB7vnj4/8v6+pjw8JDw8BBycnl4O5+fj4cEAAAAAAICAgICAAPDw//8wMA==
#:ADMIRE 0 72 2 0 2 AACAQPf3//73Q4KAwWHGUwXtjQ3NTU0dmtrcWGUo4AYCUgIOBgMDBTZ29mcxMwPvnx9Y0BAQEBAQUMAAAQEBAT7AAAAAAAAAAAAHAP//A///AP7+ggB8khCRRx7YAFSUFJR0FtiPCWnpOZ88/MSHDQ4KAAAABvH8v01POng0A0igzvmFD93hCQUD5jgQkBAw
#:ADMIRE 11 72 1 0 4 iIiIiI+PjI+PjIiLj4aUsLn67Ozv7Oz6ubCUho+Lj4yLiIKEho+TmJiYmJiIiImPh5awvu3s8+rourSUho+JiIiIi46MjIyO
#:ADMIRE 1 5 1 28 1 CFxYfCg=
#:ADMIRE 2 5 1 28 1 DFJkUiw=
#:ADMIRE 1/1100/1400/1100/1400 6 1 28 1 BAw7IAMC
#:ADMIRE 1 18 4 26 1 oKCgMEBAQFBwAAAAAIDAwMCAHjOFWCkBBClNioCAQEd6ijoHAABdZwBgYABnUgICAQEBAQAAAAAAAAYFAAYFAAAAAAAAAAAA
#:ADMIRE 2 5 2 29 0 AIAAgAADFBkUCw==
#:ADMIRE 1 18 5 26 0 AACAwADAAAAAAAAAAAAAAAAAMLCwCGhu72VoAAAAAEAgICBABQhBZAwAAQxiw8DAYGFrQwsBAAAaEQCQEACRGAAAAAAAAAAAAAAAAAEBAAEBAAAAAAAAAAAA
#:ADMIRE 1 7 1 38 1 DF7enN5eDA==
#:ADMIRE 1 5 2 28 0 wCBAIMAAAQYFAA==
#:ADMIRE 0 19 2 26 1 MLCwCGRk5GRoAAAAChGhwqERCgUIQWQMAAEMYsPAwGBha0MLAQA=
#:ADMIRE 1 8 2 28 3 GhEAkBAAkRgAAAEBAAEBAA==
#:ADMIRE 0 3 1 55 2 BA4E
#:ADMIRE 1 6 2 28 0 QMCwADAgAAABAAAA
#:ADMIRE 1 8 2 38 0 AACAgACAgAAGDFhxQAABAw==
#:ADMIRE 0 7 2 53 1 AAAAgAAAAAQESnFKBAQ=
#:ADMIRE 1 18 5 26 0 AAAAMEiQSDAAAAAAAAAAAAAAoKCgMFhYWFhwAAAAAIDAwMCAHjOFWCkBBClNioCAQEd6ijoHAABdZwBgYABnUgICAQEBAQAAAAAAAAYFAAYFAAAAAAAAAAAA
#:ADMIRE 1 7 2 39 0 gEBAgEBAgAIECBAIBAI=
#:ADMIRE 0 6 1 28 0 CAwAbDAQ
#:ADMIRE 1 9 2 52 1 AAAAAEAAAAAABAAAgMCAAAAE
#:ADMIRE 1 20 5 26 0 AAAAAAAAAAAAAAAAwGAgAGAgAICgoKAwWFhYWHAAAAAAgMDAzIYDAR4zhVgpAQQpTYqAgEBHeoo6BwAAAABdZwBgYABnUgICAQEBAQAAAAAAAAAABgUABgUAAAAAAAAAAAAAAA==
#:ADMIRE 0 5 1 28 0 DBIkEgw=
#:ADMIRE 1 11 2 50 1 CBw4HAgAQAAAAAAAAAQAAIDAgAAABA==
#:ADMIRE 1 7 2 38 0 oBAQIBAQoAABAgQCAQA=
#:ADMIRE 0 6 1 28 0 BAwbAAMC
#:ADMIRE 0 8 2 28 3 GhEAkBAAkRgAAAEBAAEBAA==
#:ADMIRE 1 34 2 26 1 MLCwCGRk5GRoAAAAAEAgICBAAAAAAAAADBIkEgwAgAAAAAUIQWQMAAEMYsPAwGBha0MLAQAAAAAAAAAAAAQESnFKBAQ=
#:ADMIRE 1 8 2 38 0 YMCIGAAIGDAAAAEDAAAAAA==
#:ADMIRE 0 5 1 29 0 AwQJBAM=
#:ADMIRE 1 8 2 50 1 BAwbAAMCAAAAAAAAAAQOBA==
#:ADMIRE 0 8 2 28 3 GhEAkBAAkRgAAAEBAAEBAA==
#:ADMIRE 1 20 3 26 0 AAAAAAAAAAAAAAAAAChEhAiERCgwsLAIZGTkZGgAAAAAQCAgIUAAAAUIQWQMAAEMYsPAwGBha0MLAQAA
#:ADMIRE 0 3 1 31 0 BgMB
#:ADMIRE 1 5 2 51 0 AIAAgAADBAkEAw==
#:ADMIRE 1 8 1 38 0 DAYCAMZiMBg=
#:ADMIRE 0 6 2 50 0 gMAAwAAAAAAABgMB
#:ADMIRE 1 18 5 26 0 AAAAAQMBAAAAAAAAAAAAAAAAoKCgMFhYWFhwAAAAAIDAwMCAHjOFWCkBBClNioCAQEd6ijoHAABdZwBgYABnUgICAQEBAQAAAAAAAAYFAAYFAAAAAAAAAAAA
#:ADMIRE 1 11 2 34 0 AAAAAAoRIUIhEQoMHj58Ph4MAAAAAA==
#:ADMIRE 1 5 2 50 0 wCBAIMAAAQIBAA==
#:ADMIRE 0 8 1 38 0 BgwYMQAAAQM=
#:ADMIRE 1 18 4 26 1 oKCgMFhYWFBqESFCIZHKwMCAHjOFWCkBBClNioCAQEd6ijoHAABdZwBgYABnUgICAQEBAQAAAAAAAAYFAAYFAAAAAAAAAAAA
#:ADMIRE 1 6 2 50 0 QMCwADAgAAABAAAA
#:ADMIRE 1 13 2 33 0 AAAAgIAAgoQIEAgEAggWDBgxAAABAwAAAAA=
#:ADMIRE 0 5 1 51 0 MEiQSDA=
#:ADMIRE 1 18 4 26 1 MLCwCGRk5GRoAAAAAEAgICBABQhBZAwAAQxiw8DAYGFrQwsBAAAaEQCQEACRGAAAAAAAAAAAAAAAAAEBAAEBAAAAAAAAAAAA
#:ADMIRE 1 11 2 35 0 gEBAgEBAgAwGAwECBAgQCAQCAAAAAA==
#:ADMIRE 1 6 1 50 0 CAwAbDAQ
#:ADMIRE 1 18 5 26 0 AAAAAAAAAADAYCAAYCEDhwMBMLCwCGRk5GRoAAAADEYjISBABQhBZAwAAQxiw8DAYGFrQwsBAAAaEQCQEACRGAAAAAAAAAAAAAAAAAEBAAEBAAAAAAAAAAAA
#:ADMIRE 1 5 1 50 0 DBIkEgw=
#:ADMIRE 1 7 2 34 0 oBAQIBAQoAABAgQCAQA=
#:ADMIRE 0 6 1 50 0 BAwbAAMC
#:ADMIRE 1 18 4 26 1 oKCgMFhYWFhwAAAAAIDAwMCAHjOFWCkBBClNioCAQEd6ijoHAABdZwBgYABnUgICAQEBAQAAAAAAAAYFAAYFAAAAAAAAAAAA
#:ADMIRE 1 8 2 34 0 YMCIGAAIGDAAAAEDAAAAAA==
#:ADMIRE 1 5 1 51 0 AwQJBAM=
#:ADMIRE 1 7 2 35 0 KESECIREKAAAAAEAAAA=
#:ADMIRE 1 3 1 53 0 BgMB
#:ADMIRE 1 8 1 34 0 DAYCAMZiMBg=
#:ADMIRE 1 3 1 51 0 AQMB
#:ADMIRE 2 7 1 34 0 ChEhQiERCg==
#:ADMIRE 2 8 1 34 0 BgwYMQAAAQM=
#:ADMIRE 2 7 1 35 0 AgQIEAgEAg==
#:ADMIRE 2 4 1 38 0 DAYDAQ==
#:ADMIRE 11 5 1 35 0 AQMHAwE=
#=
#:SMOOCH 0 6 1 13 0 gICAgICA
#:SMOOCH 0 27 1 40 0 8HiG+/3+58ODB4PD5//++Yd///9X/7+r/ljw
#:SMOOCH 0 72 2 0 1 /v//fpzs8Pj8/n+/v79HP///////H/78+PDggAAAAAAgGBgYHNzcXlbWWt5eHl6eXh6+/r6u5qYmZm4eXh6enhDH9/fw/AAAPw8D3Of7+/39/m+vr49PkX/////+vp5tTUtjZxzA4OD4AAAAADnEwAQah+UEBuh4+/////0E7PX0DAxHf/////zB3w/jwQAA
#:SMOOCH 11 72 2 0 3 AAAABz///x/P72jnzxbz8PHu3r4dYX8Hv7S0cTMMDPMAAAACAwcPD2/ZwgHBwSDj+N/f39//AQH9AQH/+P//fx8PAwYDAQAACAhISEhIyYjpw9OTkZSXltXV1dWV1cZOSQ0MDAxMSklISAiIiIiIiKiouf7///irp6enp+fj4OCruLi7ufn4+PioqKiIiIiI
#:SMOOCH 3 20 2 40 2 GJzIxDRkOAAAAAAAADiExMQ0ZDgAAQEBAQEAAAAAAAAAAAEBAQEBAA==
#:SMOOCH 3 20 2 40 2 GJzIxDRkOAAAAAAAADiExMQ0ZDgAAQEBAQEAAAAAAAAAAAEBAQEBAA==
#:SMOOCH 9 11 1 44 3 ECBgYGBgYGBgIBA=
#:SMOOCH 0/700/900 8 1 15 4 AQAAAAAAAAM=
#:SMOOCH 2 17 1 41 2 4BAA8AAAAAAAAAAAAOAQAPA=
#:SMOOCH 0 18 1 41 0 gPh8BgMZJECEhEAkGAEHfviA
#:SMOOCH 0 8 1 32 1 IHggICRAAAI=
#:SMOOCH 0 3 1 64 1 CGRw
#:SMOOCH 1 24 3 37 2 OAAA2PzgEADw/PgAAAAAAPj84BAA8Pz4AAAAYIEAABAwYQAAAAAAAGAxEAAAAAEAAAAAAAABAAIEABAIAAAAAAAAAAAAAAAA
#:SMOOCH 0 1 1 13 0 gA==
#:SMOOCH 1 30 4 0 1 AAEAgOBwEAgEAoHAAADweMAAAAAAYOACBAgQYIAAQDAM3zscAAYAA5HAACAAINGAAAAAAKDzIAYoBHvMAAAABzjAAAAAAAcPAAcABQ0HAAAgACcPAAcAxTIHAAAAAAAAgQJkKBAAAAAAAAIAAAAAQBCKBAIBAAAA
#:SMOOCH 0 12 1 11 0 gICAQEBAQEDAgICA
#:SMOOCH 0 21 1 42 0 gPh8BgIYJECEhEAkGAEHfviAqABA
#:SMOOCH 0 38 2 3 1 AUIQBAgEAoHAYGBo5KCAgICAABGBgoQIEGAAAAAAYFgAACRAAQIAEAACAgEDAZCYeFjI6KnBAQEBAaG7Z2mDjqcAAAAAAAAAAMAAAA==
#:SMOOCH 0 15 2 54 1 AAAAAAAAAAAAAAR6HFRw+PzgEADw/PgAAAAAAAAA
#:SMOOCH 1 61 2 4 3 BzjAgAAAAAcLDAsIDQIDAAAgMBcJCg2MCQoAAAAAAAIDBw8OAECAAAAQIEBgYGJiYGAAEQAAAAABAAAAIACAgAFDJjw4MDAwMDAyMzMzM3NDxYKBgAAAAAAAAAAAAAAAAAAAAAEAAAQAAAAAAAAAAAAIEAAAAgAAAAA=
#:SMOOCH 0 1 1 11 0 gA==
#:SMOOCH 1 31 4 0 1 4AAAAMCQaAgEAoHAYAAAIBDgAAAAAABwAQKECADAAIBAMAzPOx4CBQIBAMjgAJAAkOjAAAAAAOn9CcIJQms/AAAAAAQ4QAAAAAADBwADAAIGAwAAkICRgwCBQDEFAAAAAACAAABAADIUCAAAAAAAAQAAAAEpBUIBAIAAAA==
#:SMOOCH 0 42 1 0 1 IgIBAQBgEBAIAACAgEAAUCwAAAAAQDCAwAAAABggAAAAAGBYAAAkQAEC
#:SMOOCH 0 5 1 65 1 ZCKY4PA=
#:SMOOCH 0 49 1 12 0 gAAAAAAAAAAAAACAAAAAAAAAAAAAAAAAAAAAAACgANT4fAcDGCRAhIRAJBgBB374gA==
#:SMOOCH 0 63 2 0 2 4YBAEADQIBACAQMBAEgoKLi4KEAAAABAgOiUnJyQkPAAAAAAAMDgwADA+OAQAPD8+AAAAAAAAPj84BAA8Pz4Bx8AAAADACDAAAAAAAMNBg0GAAMAAIAYGQCCAoMDCgEAAAAAAAEDBwwwQYAAAAABIAACAAIAACABAAAAAAEA
#:SMOOCH 1 63 1 0 4 AAAAAAAAgAAAQQAwAAgAAAAAAAEAAAkAIARCAQCAAAAAAAAAAAAAAAAAAAABAgAEEAgAAAAAAAAAAAAAAAAA
#:SMOOCH 0 32 4 0 0 AAAAAAAAAAAAAACAgEAgICAgICBAQEBAgAAAAAAAAAACAgEBAGJaGAwCAcDgUDASbFDAwMCg/EBgwcKEgICAACEAQBACACQWBgMDAQAAAAAAAIDAAAAAYECAwMFiZQaQBBAAAAAABAAAgAAAAAAMAw8ABwCAgIDMzcHAAMAgCAE=
#:SMOOCH 1 32 1 0 4 AAAAAACAgEBAQCEiFBQYGBgYGBgZGRUUFCQiQUBAgIA=
#:SMOOCH 0 10 1 13 0 QCAAAAAAAAAAIA==
#:SMOOCH 0 18 1 44 0 gPh8BQEYJECEhEAkGAEHfviA
#:SMOOCH 0 22 2 42 2 8PzgEADw/PgAAAAAAAD4/OAQAPD8+AABAAAAAAEgAAIAAgAAIAEAAAAAAQA=
#:SMOOCH 0 33 3 0 2 P4BAMA4Mvx4AAwABAICAAAAAgIAAAAAAgADAAGESA51AIjMOAAAAAxggQIAAAAAFBAQEAwKAgIBEQERAAMDwaikAAAAAAACAAEAAACABEgAQEBAQAAAAAAQAABACIQAAQACA
#:SMOOCH 1 71 1 0 1 IgABAABgShwEAgFAYBAgLh4AAAAAABwMAAABwkQYwIAAAABgWIAAJEABAgAAAAAAAAAAAAAAAAAAAAAAAAAAAARoLILYNGA=
#:SMOOCH 0 34 4 0 0 AAAAAAAAAAAAAACAAAAAIAAAAAAAIAAAAIAAAAAAAAAAACSCAgEAgpBICAQAgMBAECAQAGAAAAAAABBgAACCQCBAAADxYYDAMANQJBYGAgAAAAAAAAAAwMAAACBgwMAAAHEwADgAEQR1GAAAAAYYAAAAAAAABAQEBAMCAAAABAAEAACQGh8UAA==
#:SMOOCH 1 34 1 0 4 AAAAAAAAgABAAAAgARIUAAAAEAAAAAAAAAgQAiAAAEAAgA==
#:SMOOCH 0 11 1 14 0 QAAgAAAAICAAIEA=
#:SMOOCH 1 36 4 0 1 yEQAAAAA4LAQCAIBgKAAEAocEAAAIEAcDABgIQCEWICAAAAADr7AAMAcDtssAAcDAQCAgAAAAADAwAAAIGAAAAAAEROEMAAACCdDZxAAAAEEOECAAAAAAQQEBAQDAgAAAAQABACACEEiFAAAAAAAAAAAAIAAQAAAIAASFAAACBAAAAAEAAgIEAMgAABAAICA
#:SMOOCH 0 15 1 13 0 QEAgIBAQEBAgEBAgQMCA
#:SMOOCH 0 37 3 0 1 CICAAAACAABECAABAAAQMCQyCHBgYFAwIjgwcFFjpNDgAAAAAABRKYAAYAkcmBgGAwAAAIBAgICAgKAAAAAwYGBgUDAZA08QAAAGECdHbwAAAAMEOGCAgAAAAQcBBwEDAAAAAAYGAAAASA0PCgAA
#:SMOOCH 1 37 1 0 4 AAAAAAAAAACAQAAgIAERAh4UGBAEBAwMCgoGDhoQMCAgYEDAgA==
#:SMOOCH 0 17 1 12 0 gEAAAAAQAAAAAAAAACAAQIA=
#:SMOOCH 0 38 3 0 1 GEhEAgAAAOC4GAQBAMDwIAAIFCgAABAgDAYAAAAgQgzwYAAAAAAADuZBAIB0A1M0HgcAAQAAAAAAAADgYAAAEDAAADAAGAyArgAAAAAOECZHfgAAAAMAGGAAgAAAAgICAgEBAAAAAgACAIBAJAYHBQAA
#:SMOOCH 3 38 1 0 4 AAAAAAAAAAAAwAAgAAAQAQgKBAAEAAgAAgAEAAQIABAAACAAwIA=
#:SMOOCH 2/1500/1900 23 2 42 2 cHRwlob2AHRwAAAAAABwdHCWhvYAdHAAAQADAwMAAQAAAAAAAAABAAMDAwABAA==
#:SMOOCH 2 5 1 33 1 AgcOBwo=
#:SMOOCH 0 9 2 31 0 AACAgACAgAAABAMFCBEoFQsB
#:SMOOCH 1 23 1 42 3 CAQIBAAAAAAAAAAAAAAAAAAAAAQIBAg=
#:SMOOCH 0 8 2 31 0 AIBAQIBAQIAEAgQIECgUCg==
#:SMOOCH 1 18 1 44 2 cAAAcAAAAAAAAAAAAABwAABw
#:SMOOCH 4 11 2 30 0 AMBgIAAAACBgwOACBQIECBAoFAoBAQ==
#:SMOOCH 2 11 2 30 0 ACAQECBAIBAQIBACBQIECBAoFAoBAA==
#=
#:LOVE 1 19 2 44 2 EEgASBAAAAAAAAAAAAAQSABIEAAAAAAQIGBgYGBgYGAgEAAAAAA=
#:LOVE 1 21 1 43 2 MHj8/Px4MAAAAAAAAAAwePz8/Hgw
#:LOVE 1/900/1100/1300/1500/1700/1900 1 1 0 0 AA==
#:LOVE 0 10 2 31 0 kAgIECAQCAiQAAABAgQIBAoBAAE=
#:LOVE 1 22 2 43 2 Wq5EiESuWgwAAAAAAAxarkSIRK5aDAAAAQEBAAAAAAAAAAAAAAABAQEAAAA=
#:LOVE 2 13 2 47 3 MGDQsLCwsLCwsNBgMAAAAAABAQEBAQAAAAA=
#:LOVE 1 10 2 31 0 SIQECBAIBIRIgAAAAQIEAgEAAQA=
#:LOVE 2 24 2 41 2 BhwmQ4EAgUMnHz4AAAA+HydDgQCBQyccAAAAAAABAAAAAAAAAAAAAAAAAAEAAAAA
#:LOVE 1 10 2 31 0 JEKCBAgEgkIkQAAAAAECAQAAAAA=
#:LOVE 1 29 3 39 1 AACAgACAgAAAAACAgAAAAACAgIAAAACAgACAAAAOQ//jwYECBQKBweP/Yz5j/+PBgQIFAoHB4/9DDgAAAAECBwsKDwcCAQAAAAAAAQIHDwoLBwIBAAAA
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 0 10 1 31 0 EiFBggSCQSESIA==
#:LOVE 1 33 3 35 1 AQAAAACAQMCAgECAAMCAgECAAAAAgMCAAAAAgICAQIAAAAAAAAFSoUCAAAECAQCAQKFSIVKhQIAAAQIBAIBAoVIBAAAAAAAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 0 10 1 31 0 CRAgQYJBIBAJEA==
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 0 9 1 31 0 BAgQIEEgEAgE
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 1 29 3 39 1 AIBAwICAQIAAwICAQIAAAACAwIAAAACAgIBAgAABUqFAgAABAgEAgEChUiFSoUCAAAECAQCAQKFSAQAAAAECBQoMCgUCAQAAAAAAAQIFCgwKBQIBAAAA
#:LOVE 0 72 2 0 0 AAAAAAAAAAAAAAAAAIDA4ODg8PDw4PDw4ODAwIAAAAMHDx8/Hw8HA/BY/qv/f4f5/v/nw4MHg8Pn//75h3//q/5Y8AAAAAAA4PA4/P7+/Pwc4Pj+//8/z+/p0+ff39/P7eHv7+//3pyQYAAAYDi4OZUVGF5e3t6enp6+Pj6u5qYmJm4eXh6enpgVFbm4OGAA
#:LOVE 0 72 2 0 2 ///wPv//fwMM1+P5/v4/wb5+fn5/P18/Pz8vHx8fDw8L/74AAMHkD82esJAAAhF4+38/n8zjOWHAiAi/fv//fz+fzgDjwQAAAQEPHjh+AOAwEJcXJ5l8+vbu3L4/QXkPt7u7ucnz84wfHQ0FAAEDBgMoC4XLxgT1qw4PDw0N8PAM8XPJ/Pn0ejcPAwYDAQAA
#:LOVE 9 72 1 0 4 CAhISEhISAsODMyMrquouPnx+/+/u7uysfX18fG0urmoqOjIyAiIiKiouP/8+fy/v6+npubi4eGjqLi7u/n4+PioqKiIiIiI
#=
#:BLUSH 8 1 1 0 0 AA==
#:BLUSH 0/900/1200 11 1 48 3 ECBgYGBgYGBgIBA=
#:BLUSH 14 10 2 31 0 4PDw4MDg8PDg8AABAwcPBwsBAQE=
#:BLUSH 0 72 2 0 0 AAAAAAAAAAAAAAAAAIDA4ODg8PDw4PDw4ODAwIAAAAAAAAAAAAAAAPBY/qv/f4f5/v/nw4MHg8Pn//75h3//q/5Y8AAAAAAA4PA4/P7+/Pwc4Pj+//8/z+/p0+ff39/P7eHv7+//3pyQYAAAYDi4ORXVWN5eHl6eXh6+/r6u5qYmZm4eXh6enhjVlbm4OGAA
#:BLUSH 0 72 2 0 2 ///wPv//fwMM1+P5/v4/wb5+fn5/P18/Pz8vHx8fDw8L/74AAMHkANzGD50EcGIK/3OP//38CAFwhAzNDY37c4zB3w/jwQAAAQEPHjh+AOAwEJcXJ5l8+vbu3L4/QXkPt7u7ucnz84wfHQ0FAAEDBgMoC4XJxgLByd6/v729QEC8IRH9+vn2ejcPAwYDAQAA
#:BLUSH 9 72 1 0 4 CAhISEhISAsODMyMrquouPnx+/+/u7uysfX18fG0urmoqOjIyAiIiKiouP/8+fy/v6+np+fj4OCjqLi7u/n4+PioqKiIiIiI
#=
#:STARE 0 27 1 23 0 8Fj+q/9/h/n+/+fDgweDw+f//vmHf/+r/ljw
#:STARE 0 72 1 0 4 CAhISEhISAsODAxMTktISAgIiIjIiIipqvz8/P2/ub6vp+fn5+enp6+/u/v5+Pi4qKiojM+PiI9PTEhISAgICAhISEhISAgI
#:STARE 0 52 2 7 1 AAAAAAAAAAAAAAAAYDi4uZXV2B6e3p4eXh6e3p4eXh6e3p4eXh6enhjVldkIgNi4uLiwYAAAAAAAAADAPgEBAQHBo88fBzA+P8c7++vz+wf///8H+xsLC/sH///8wd/PwDb+//73I8A=
#:STARE 42 52 1 7 3 4DAQkBA45gMFCREhQcO9gfNHezu7y/LyDf7e393d39/e/v7+/v//fz8PAwUD/v8H//8AAw==
#:STARE 3/2600/2400/2600 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#:STARE 8 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#:STARE 3 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#:STARE 24/2600/2400/2600 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#:STARE 16 15 1 28 2 EPAQ8PAAAAAAABDwEPDw
#:STARE 5 15 1 28 2 EPAQ8PAAAAAAABDwEPDw
#:STARE 5 7 1 33 3 ICAAAAAgIA==
#:STARE 14 15 1 29 3 cKio+Kio2IiI+Kio+Khw
#:STARE 5/300/250 1 1 0 0 AA==
#:STARE 15/700/600 1 1 0 0 AA==
#:STARE 3 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#:STARE 14 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#:STARE 12 15 1 29 3 cKiouOjo2IiI2Li4+Khw
#:STARE 5 9 1 32 3 QGBgAAAAADAQ
#:STARE 9/500/400/300/200 1 1 0 0 AA==
#:STARE 3 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#:STARE 24 17 2 28 2 uMQkNDTEuAAAALjEJDQ0xLgAAQEBAQEAAAAAAAEBAQEBAA==
#=
#:CUDDLE 0 6 1 13 0 gICAgICA
#:CUDDLE 0 27 1 40 0 8HiG+/3+58ODB4PD5//++Yd///9X/7+r/ljw
#:CUDDLE 0 72 2 0 1 /v//fpzs8Pj8/n+/v79HP///////H/78+PDggAAAAAAgGBgYHNzcXlbWWt5eHl6eXh6+/r6u5qYmZm4eXh6enhDH9/fw/AAAPw8D3Of7+/39/m+vr49PkX/////+vp5tTUtjZxzA4OD4AAAAADnEwAQah+UEBuh4+/////0E7PX0DAxHf/////zB3w/jwQAA
#:CUDDLE 9 72 2 0 3 AAAABz///x/P72jnzxbz8PHu3r4dYX8Hv7S0cTMMDPMAAAACAwcPD2/ZwgHBwSDj+N/f39//AQH9AQH/+P//fx8PAwYDAQAACAhISEhIyYjpw9OTkZSXltXV1dWV1cZOSQ0MDAxMSklISAiIiIiIiKiouf7///irp6enp+fj4OCruLi7ufn4+PioqKiIiIiI
#:CUDDLE 11 11 1 44 3 ECBgYGBgYGBgIBA=
#:CUDDLE 0 9 1 13 0 gICAAAAAgICA
#:CUDDLE 0 11 1 44 3 ECBgYGBgYGBgIBA=
#:CUDDLE 1 31 4 0 1 gnMBgGMTzmQQDodDQcD4gEC4wAAA4AED5w4YcODAALNwPNPk+h0OBgeSUlHgIADxcVGAAACgU3PXDixfp68HAAAHP/zgAAAABwgICAcCCA8KByAgJygICAfC9zAVAAAAAAAAgYNmTDgQAAAAAQIDAAAAQFOajQYDAQAAAA==
#:CUDDLE 0 3 1 64 1 CGRw
#:CUDDLE 0 61 2 0 0 AAAAAAAAgAAAAAAAAAAAAICAAAAAAIAAAAAAAAAAAAAAAAAAAAAAAACA+HwGAxkkQISEQCQYAQd++IAAAIDwcAAAAMGjchwIBAKBwAAA+HjAAAAAAODhBgwYIMAAIHggICRAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:CUDDLE 0 61 2 0 2 c3vAMBwG5x8IAAYAA5HAACAAINGAAAAAAKIR0pqw6E+YAAAAADgAANgcEADwAPz4AAAAAAD4HBAA8AD8+BkGAAAAAx/ggAAAAAAHDwAHAAUNBwAgACAHBxgf0XQrAQAAAAAAAABggQAAAAAhAAAAAAAAIAEAAAAAAQA=
#:CUDDLE 1 61 1 0 4 AAAAAAAAAACBA2YoEAAAAAABAwAAAABAE4kEAgMBAAAAAAAAAAAAAAAAAQACBAAQCAAAAAAAAAAAAAAAAA==
#:CUDDLE 0 41 2 0 1 PIzycHEAAMChcz4MBAaDwQAA+CD4AAAAAOHAwgQYMOAAYFgAACRAAQIA+/vAIBgG7R0KAgQAA5HAACAAINGAAAAAAkDlQAxQCNe4AAAAAMAAAA==
#:CUDDLE 0 65 2 0 3 HQkGAwAAAB98gAAAAAAHDwAHAAUNBwAgACAPHwAOgEoqDwACAwcPDgBAgAAAAAAgAAACAgAAIAEAAAAAAQAAACAAAAAAAAAAAACAAWYsEAAAAAABAwAAAAAAE4oMBAIBAAAAAAAAAAAAAAAAAQAABAAAAAAAAAAAAAgQAAACAAAAAA==
#:CUDDLE 0 57 1 6 0 gICAAAAAAAAAAAAAgAAAAACAgAAAAAAAAAAAAAAAAAAAAAAAgPh8BgIYJECEhEAkGAEHfviAqABA
#:CUDDLE 1 15 2 54 1 AAAAAAAAAAAAAAR6HFRw+BwQAPAA/PgAAAAAAAAA
#:CUDDLE 0/700/900/1100 42 1 0 1 wPC8fnbBcADAYDHLNx4MhkNBwaC4QLjYAAHBwQLGDhzw4KA4AAAkQAEC
#:CUDDLE 0 5 1 65 1 ZCKY4PA=
#:CUDDLE 0 40 1 10 4 gIFjTjwYEAAAAQIDwEAARkbk4vD4fP7+/vy4AAAAAAAAAAECAAQQCA==
#:CUDDLE 0 63 2 0 2 ///7ADj9OB7h8BgXDgADkVNR4CAA8XFRgAAAQaTnqhxUv0deEIDgwADAGBAA8AD8+AAAAAAAAPgcEADwAPz4Aw8HBA8DAAADf/zgAAAABwgICAcCCA8KJyAAT1AQEY7E7mErAAEDBwwwQYAAAAABIAACAAIAACABAAAAAAEA
#:CUDDLE 1 54 1 7 0 gIAAgIAAAAAAAAAAgICAAAAAgAAAAAAAAAAAAAAAAAAAAKAA1Ph8BwMYJECEhEAkGAEHfviA
#:CUDDLE 0 34 1 11 4 gAABIwc+PDgwMDEyMhMVBQYABg8LjY2PDEj4vD4eHozIcA==
#:CUDDLE 0 69 2 2 0 AAAAAAAAAIAAQMDAwIAAAAAAAAAAAABAwICAgIAAAAAAAAAAAAAAAAAAgPh8BQEYJECEhEAkGAEHfviAAAAAAAAAAAAAwPD4znMB4BwAwDCZbx8HAgLBAACY+CBc4IABwQED7x48+NhwoKRAAQIAAAAAAAAAAAAAAAAAAAAAAAAAAAAEaCyC2DRg
#:CUDDLE 1 69 2 2 2 //8AHcCeMAzm7/MPBAACAJBQmFhY6DkrwwMDAkOlpVpeTVfOWg8AAPAcEADwAPz4AAAAAAAA+BwQAPAA/PgAAAAAAAAAAQcPAgcBAAADH//wwAAAAAcICwsLjQAFA0BAIC8QHw6OSmEqAwIAAAABAAAAAAEgAAIAAgAAIAEAAAAAAQAAAAAAAAAA
#:CUDDLE 0 36 2 5 0 AAAAAIAAQAAAAGDAAAAAAACAAABAQEAAAACAAAAAAAAAAAAA8AwG4fwYDACA4PgcD4cCwYBgAAB8sPyAAAAA4OEDBBg42DCA
#:CUDDLE 0 61 2 4 2 B/uAfv5yCAYB8wkHAgABAMioKLi4KMCBAAAAAECj5ei0qH4/3wBwdJCGhgYAdHAAAAAAAHB0kIaGBgB0cAABBgIBAAAAAA84wIAAAAADAAWOhQ8CAAAgACEJFBSanFYPBwMAAAEAAwMDAAEAAAAAAAAAAQADAwMAAQA=
#:CUDDLE 1 61 1 4 4 AAAAAAAAAIAAAEAAMRIUCAgAAAABAAADAAADAQQEAgEACAyOjo4MQPwPDQ2L3mwAAAAAAAAAAAAAAAAAAA==
#:CUDDLE 0 46 1 12 4 gAAAQAAxAhQACAAAAAEAAAMAAAMBAAQCAQAAAAAAAAgMj42NC0r6kxEREZPWZA==
#:CUDDLE 0 37 3 5 0 AAAAAACAAEBAACAg4IAAAAAAgIAAAEBAAAAAgIAAAAAAAAAAAADwGA7heDwMAIBgeDwchwJBwWAAAHAc/MAAAADggMIGCDDoEMAEf4A+vvcIBgLxCQcCAAEAgECAAAAAgAEAAAAAAAAHCBwg+B/X
#:CUDDLE 1 37 1 5 3 AAEDAgEAAAAABztAgAAAAAQFCIsIiwEBACABJwIAAAaAchwHDw==
#:CUDDLE 0 51 1 13 4 gIAAQEAxMxcUGAgAAAEBAAMDAAMCAgQGAwMBAAAAAAAAAAAABA4LiYmJD0D/CQ0Njchw
#:CUDDLE 0 38 3 7 0 AAAAAICAAEAAICBA4OCAAAAAgIAAQAAAAAAAgIAAAAAAAAAAAADg8P5vNw1wCI5gMJh0kw2Fw6FhYEBc4GD8AACAwQHGTh389FAAAH//4Afg5x0G8/o8BAMBAUGAQIAAAAABAQEAAAIABgcePPjfHwSL
#:CUDDLE 9 38 1 7 3 AAMBAQEAAAAEP3/ggAAABAEJBosLgwkBICEmJQIACork/B8gPgA=
#:CUDDLE 1 15 1 47 2 cAAAAAAAAAAAAABwAABw
#:CUDDLE 7 21 1 44 3 CAQAAAAAAAAAAAAAAAAAAAAECAQI
#:CUDDLE 0/1100/1400/1700 21 2 44 2 AEJCQmRMcAAAAAAAcExkQkJCZExwAQICAhEhYGBgYGBgYCERAgICAQEA
#:CUDDLE 1 7 2 2 3 MHj48Ph4MAAAAAEAAAA=
#:CUDDLE 1 7 2 2 3 KESECIREKAAAAAEAAAA=
#:CUDDLE 1 7 1 2 3 FCJChEIiFA==
#:CUDDLE 1 7 1 2 3 ChEhQiERCg==
#:CUDDLE 1 9 2 2 2 AACAgACAgACABgwYMQAAAQMB
#:CUDDLE 1 8 2 3 2 gEBAgEBAoEACBAgQCAQCAA==
#:CUDDLE 1 8 2 3 2 QCAgQCAgQCABAgQIBAIBAA==
#:CUDDLE 1 8 2 3 2 oBAQIBAQoBAAAQIEAgEAAQ==
#:CUDDLE 1 8 2 3 2 UIgIEAiIUIgAAAECAQAAAA==
#:CUDDLE 1 8 2 3 2 KESECIREKkQAAAABAAAAAA==
#:CUDDLE 1 8 1 3 2 FCJChEIiFSI=
#:CUDDLE 0 8 1 3 2 ChEhQiERKhE=
#:CUDDLE 1 6 1 64 3 MChw4HAg
#:CUDDLE 0 5 1 65 3 NEiUSDA=
#:CUDDLE 1 9 2 2 1 AICAAICAAAAAAwEAADEYDAYP
#:CUDDLE 0 6 1 64 3 JBomSiYY
#:CUDDLE 1 7 2 2 1 gEBAgEBAgAIECBAIBAI=
#:CUDDLE 0 6 1 64 3 Eg0TJBMN
#:CUDDLE 1 8 2 2 1 QCAgQCAgQAABAgQIBAIBAg==
#:CUDDLE 0 8 2 2 1 oBAQIBAQoAAAAQIEAgEAAQ==
#:CUDDLE 1 7 2 64 2 AACAAICAAAYMDBsAAwI=
#:CUDDLE 0 6 2 65 2 gECAQMAABAMECQQD
#:CUDDLE 1 7 2 2 1 UIgIEAiIUAAAAQIBAAA=
#:CUDDLE 0 6 2 65 2 QIBAoECAAgECBAIB
#:CUDDLE 1 7 2 2 1 KESECIREKAAAAAEAAAA=
#:CUDDLE 0 7 1 2 1 FCJChEIiFA==
#:CUDDLE 1 6 2 65 2 ANAgQCDAAQIFAgEA
#:CUDDLE 0 7 1 2 1 ChEhQiERCg==
#:CUDDLE 1 6 2 65 2 gGiYIJBgAAECAwAA
#:CUDDLE 0 8 2 2 0 AACAgACAgAAGDBgxAAABAw==
#:CUDDLE 1 6 2 65 2 QLRMkEgwAAAAAQEA
#:CUDDLE 0 5 1 66 2 WibKpBg=
#:CUDDLE 1 7 2 3 0 gEBAgEBAgAIECBAIBAI=
#:CUDDLE 0 5 1 66 2 DRNlUww=
#:CUDDLE 1 8 4 3 0 QCAgQCAgQAABAgQIBAIBAAAAAAAAAAAAAAAAIHDgcCA=
#:CUDDLE 0 7 2 64 1 AICAgIAAAAQDAwA7DAQ=
#:CUDDLE 1 8 4 3 0 oBAQIBAQoAAAAQIEAgEAAAAAAAAAAAAAAAAAMEiQSDA=
#:CUDDLE 0 6 2 64 1 AECAAIAABAMUCQQD
#:CUDDLE 1 8 4 3 0 UIgIEAiIUAAAAAECAQAAAAAAAAAAAAAAAAAAGCRIJBg=
#:CUDDLE 0 6 2 65 1 gECgYKBAAQoMAgEA
#:CUDDLE 1 8 4 3 0 KESECIREKAAAAAABAAAAAAAAAAAAAAAAAAAADBIkEg0=
#:CUDDLE 0 6 2 65 1 0DBQMNAgAAUGAQAA
#:CUDDLE 1 9 4 3 0 FCJChEIiFAAAAAAAAAAAAAAAAAAAAAAAAICAAAAABAwbAAMD
#:CUDDLE 0 7 1 3 0 ChEhQiERCg==
#:CUDDLE 0 6 2 64 1 EGCQKJhoAAECAwIB
#:CUDDLE 1 6 2 7 2 AIAAwECAAwQJBAMA
#:CUDDLE 0 8 1 2 0 AwEAADEYDAY=
#:CUDDLE 0 6 2 7 2 gECgYKBAAQIEAgEA
#:CUDDLE 1 7 2 64 1 CLRMkEgwQAAAAQEBAAA=
#:CUDDLE 0 7 1 2 0 AgQIEAgEAg==
#:CUDDLE 0 6 1 65 1 WKTIpBgg
#:CUDDLE 1 6 2 7 2 wCBAMMAgAAECAQAA
#:CUDDLE 0 7 1 2 0 AQIECAQCAQ==
#:CUDDLE 0 6 1 64 1 EA0TJRIs
#:CUDDLE 1 6 2 7 2 YJAgmGiAAAABAAEA
#:CUDDLE 0 5 1 3 0 AQIEAgE=
#:CUDDLE 0 7 2 64 0 AACAAAAAAAgUHDsgAwI=
#:CUDDLE 1 6 2 7 2 MEiQTLRAAAAAAQAA
#:CUDDLE 0 6 2 65 0 AECAAIAABAMUGRQD
#:CUDDLE 1 9 3 4 0 AQIBAAAAAAAAAAAAAAAAAAAAAAAAGCRKplog
#:CUDDLE 0 6 2 65 0 QKBAgECAAAUKDAoB
#:CUDDLE 0 7 2 1 3 MHj48Ph4MAAAAAEAAAA=
#:CUDDLE 1 7 3 5 0 AQAAAAAAAAAAAAAAAAAAAAwSJVMt
#:CUDDLE 0 6 2 65 0 ANAgQCDAAQABAgEA
#:CUDDLE 1 11 4 1 1 AAAAAAAAAAAAgAAAAAAAAAIDADs8DChEhAiERCgAAAAAAAAAAQAAAAAAAAA=
#:CUDDLE 0 6 2 65 0 EGCQIJBgAAEAAQAA
#:CUDDLE 1 11 3 1 1 AAAAAAAAgACAQIAAAAAAAAMECQQLBBQiQoRCIhQAAAAA
#:CUDDLE 0 6 2 65 0 SLBIkEgwAAABAAAA
#:CUDDLE 1 11 3 1 1 AAAAAACAQIBAoEAAAAAAAAECBAIFAgoRIUIhEQoAAAAA
#:CUDDLE 0 5 1 66 0 WCRIJBg=
#:CUDDLE 1 11 3 1 1 AAAAAADAIEAg0CAAAICAAICBAgECAQYMGDEAAAEDAAAA
#:CUDDLE 0 6 1 65 0 ECwSJBIM
#:CUDDLE 1 10 3 2 1 AAAAAGCQIJBgkIBAQIBAQIECAQACBAgQCAQCAAAA
#:CUDDLE 0 7 1 64 0 BgIDABsMBA==
#:CUDDLE 1 10 3 2 1 AAAAADBIkEiwSEAgIEAgIEAhAAABAgQIBAIBAAAA
#:CUDDLE 0 6 1 64 0 BAsUCQQD
#:CUDDLE 1 10 3 2 1 AAAAABgkSCRYIKAQECAQEKAAAAAAAQIEAgEAAAAA
#:CUDDLE 0 6 1 64 0 AgECBAIB
#:CUDDLE 1 10 3 2 1 AAAAAAwSJBIsEFCICBAIiFAAAAAAAAECAQAAAAAA
#:CUDDLE 0 3 1 66 0 AQIB
#:CUDDLE 1 11 3 2 1 AAAAAAQMGwADAgYoRIQIhEQoAAAAAAAAAAEAAAAAAAAA
#:CUDDLE 0 1 1 67 0 AQ==
#:CUDDLE 1 11 3 2 0 AAAAAAAAgACAAAAAAAAAAAMECRQLBBQiQoRCIhQiAAAA
#:CUDDLE 1 11 3 2 0 AAAAAACAQIBAgAAAAAAAAAECBAIBAgoRIUIhEQoBAAAA
#:CUDDLE 1 11 3 1 0 AAAAAAAAwCBAIMAAgIAAgIAAAQIBAAMBAAAxGAwGAwAA
#:CUDDLE 1 11 3 1 0 AAAAAAAAYJAgkGCAQECAQECAAAEAAAIECBAIBAIAAAAA
#:CUDDLE 1 11 3 1 0 AAAAAAAAMEiQSDBAICBAICBAAAAAAAECBAgEAgEAAAAA
#:CUDDLE 1 11 3 1 0 AAAAAAAAGCRIJBigEBAgEBCgAAAAAAABAgQCAQAAAAAA
#:CUDDLE 1 11 3 1 0 AAAAAAAADBIkEgxQiAgQCIhQAAAAAAAAAQIBAAAAAAAA
#:CUDDLE 1 11 3 1 0 AAAAAAACAwAbDAQoRIQIhEQoAAAAAAAAAAEAAAAAAAAA
#:CUDDLE 1 10 2 1 0 AAAAAAADBAkEAxQiQoRCIhQAAAA=
#:CUDDLE 1 10 2 1 0 AAAAAAABAgQCAQoRIUIhEQoAAAA=
#:CUDDLE 1 9 2 1 0 AACAgACAgQIBBgwYMQAAAQMA
#:CUDDLE 1 7 2 2 0 gEBAgEBAgQIECBAIBAI=
#:CUDDLE 1 7 2 2 0 QCAgQCAgQAECBAgEAgE=
#:CUDDLE 0 72 2 0 0 AADA4ODA4ODAAAAAAICAwMDAwODggAAAAAAAgICAgICAgICAAAAAAPBY/qv/f4f5/v/nw4MHg8Pn//75h3//q/5Y8AAAAAAAAAAAAQMHAwEAAPD4/o/38f//f4/vc/t8fr6/39/fnwP//////z6+fHnhCN5eHl6eXh6+/r6u5qYmZm4eXh6enhjVlbm4OGAA
#:CUDDLE 0 72 2 0 2 AAAAAAAAAAAAI//v4B7HPQDB+/z+vj4/f78/Pz8/Hx8G/v78/fz+9OTOEJn/MiBImz////38CAEAyGiPT8+fP/zB3w/jwQAAAAAAAAAAAOAwEJEROOYDBQkRPj49QXgPt7+6sUn68gz/3975+/f3+/s4I7/IxADDyN+/v729QEC8IBD/+Pv3ezcPAwYDAQAA
#:CUDDLE 0 72 1 0 4 CAhISEhISAsODAxMTktIyIiIyMi4u3/uxcPD4+q6vDw9PX1/f3s7OTg4OH98eXw/Pz8/P397eHw1M7G2tnQwiPioqKiIiIiI
#=
#:ROLL 0 36 4 19 0 AAAAAACAwODw8PD4+Pj4ePjw8PDgwIAAwMDg8PDg4MDAgAAAAMB4Pr/f3+/h7+/v7+/z9Pv7+/fv39+/vnnHP/////GP//7wAH3+//+GWgoIeHqF/////4daCAh6eob///59AAADB//A/38HAAADDx8/f////9/f393d39//////fz8fDwMAAAAAAAADAQAA
#:ROLL 14 36 1 19 4 gODw8Pj4+Pz17enL29vb29vr7fX8+Pj48PDggAAAAAAAAAAA
#:ROLL 4 20 1 23 2 EAgUBAYWFAgQAAAQCBQGBhQUCBA=
#:ROLL 4 20 2 23 1 AICAgICAAAAAAAAAAEBAQEBAQAAQCQ1NZRUUCxAAABAIDU1lFRUJEA==
#:ROLL 4 14 1 25 2 ICAIAAAAAAAAAAAgIAg=
#:ROLL 2 15 1 25 2 GAAACAAAAAAAAAAYAAAI
#:ROLL 2/720/693/666/639/612/585/558/531/504/477/450/423/396/369/342/315/288/261/234/207 1 1 0 0 AA==
#:ROLL 4 15 1 26 2 GAAQGAAAAAAAAAAYABAY
#:ROLL 12 14 1 27 2 CCAgAAAAAAAAAAAIICA=
#:ROLL 3 20 2 23 1 AICAgICAAAAAAAAAAEBAQEBAQAAQCTV1ZS0sCxAAABAINXVlLS0JEA==
#:ROLL 19 13 1 25 2 QAAAAAMAAAAAAAJDAQ==
#=
#:MOM 0/1500/1200 68 2 3 0 Bv7+BgAmPh4A/v44OP7+AAAAAAAGBv7+BgYA/v7GxsYGAP7+AAAAAAD+/gAAAAAABv7+BgD+/uDA/v4A/P4GBsbGzswMDw8MAAAAAAAPDwAADw8AAAAAAAAADw8AAAAPDwwMDIyADw8MDAwMAA8PDAwMDAAMDw8MAA8PAAEPDwAHDwwMDAwPBw==
#:MOM 3 45 3 20 2 AAAAAHjg0NC/z/bu3L7P39+/zvTu3r/P4NDQeAAAAABwwI6en7u3v768mMBwAAAAAAAH///AvKShobPD///Ds6GhpLzA//83AAAAAAAAAAABw/v/Hx8FAAAAgEBgIBAQEQYPHT9/f39z8vJzf39/Px0PBhMQEBAQEAwCBAqWr18fAAAAAAAA
#:MOM 0 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0/1500/1200 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0/1500/1200 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0/1500/1200 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0/1500/1200 8 1 32 4 GDwwMDAwPBg=
#:MOM 3 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0 8 1 32 4 GDwwMDAwPBg=
#:MOM 1 13 3 52 1 AAAAAICAgIAAAAAAAEigyVFQZmxgYWLUoEgAAAABIgYAABAHAAAA
#:MOM 0 68 2 3 0 Bv7+BgAmPh4A/gHHx/DiHA7///8GBgIA+QED/fk5ODoGAAEB/w4cHA4BAf8AAAAABv7+BgABAR/A/v4A/P4GBsbGzswMDw8MAAAAAAAPMD8/Dw8AAD8/PwAAABA/ODA/NzMTA4yAMDAzDAwMADAwMwwMDAAMDw8MALa2uYEPDwAHDwwMDAwPBw==
#:MOM 2 45 3 20 2 AAAAAIggcHDBURoyZMJRYGDBUhwyYsFRIHBwiAAAAABIoMlRUGZsYGFi1KBIAAAAAAAIAABBxe3i4tREAABE1OLi7cVBAABYAAAAAAAAAAABIgYAIBAHAAAAgMCgYDAwMgsQJkCAqMTER0fExKiAQCYQCzQwMDAwMBQGDB668OAgAAAAAAAA
#:MOM 2/1800/1500 1 1 0 0 AA==
#:MOM 0 2 1 35 1 gIA=
#:MOM 0 1 1 59 3 IA==
#:MOM 0 39 1 20 4 gMCgYDAwMgsQJkCAqMTER0fExKiAQCYQCzQwMDAwMBQGDB668OAg
#:MOM 4 24 2 24 2 iCBwcMFRGjJkwlFgYMFSHDJiwVEgcHCIAAgAAEHF7eLi1EQAAETU4uLtxUEAAFgA
#:MOM 0/1800/1500 2 1 35 1 gIA=
#:MOM 0 1 1 59 3 IA==
#:MOM 0 39 1 20 4 gMCgYDAwMgsQJkCAqMTER0fExKiAQCYQCzQwMDAwMBQGDB668OAg
#:MOM 4 24 2 24 2 iCBwcMFRGjJkwlFgYMFSHDJiwVEgcHCIAAgAAEHF7eLi1EQAAETU4uLtxUEAAFgA
#:MOM 0 2 1 35 1 gIA=
#:MOM 0 1 1 59 3 IA==
#:MOM 0 39 1 20 4 gMCgYDAwMgsQJkCAqMTER0fExKiAQCYQCzQwMDAwMBQGDB668OAg
#:MOM 2 24 2 24 2 iCBwcMFRGjJkwlFgYMFSHDJiwVEgcHCIAAgAAEHF7eLi1EQAAETU4uLtxUEAAFgA
#:MOM 2/1800/1500 1 1 0 0 AA==
#:MOM 0 2 1 35 1 gIA=
#:MOM 0 1 1 59 3 IA==
#:MOM 0 39 1 20 4 gMCgYDAwMgsQJkCAqMTER0fExKiAQCYQCzQwMDAwMBQGDB668OAg
#:MOM 4 24 2 24 2 iCBwcMFRGjJkwlFgYMFSHDJiwVEgcHCIAAgAAEHF7eLi1EQAAETU4uLtxUEAAFgA
#:MOM 0/1800/1500 2 1 35 1 gIA=
#:MOM 0 1 1 59 3 IA==
#:MOM 0 39 1 20 4 gMCgYDAwMgsQJkCAqMTER0fExKiAQCYQCzQwMDAwMBQGDB668OAg
#:MOM 4 24 2 24 2 iCBwcMFRGjJkwlFgYMFSHDJiwVEgcHCIAAgAAEHF7eLi1EQAAETU4uLtxUEAAFgA
#:MOM 0 2 1 35 1 gIA=
#:MOM 0 1 1 59 3 IA==
#:MOM 0 39 1 20 4 gMCgYDAwMgsQJkCAqMTER0fExKiAQCYQCzQwMDAwMBQGDB668OAg
#:MOM 2 24 2 24 2 iCBwcMFRGjJkwlFgYMFSHDJiwVEgcHCIAAgAAEHF7eLi1EQAAETU4uLtxUEAAFgA
#:MOM 2/1800/1500 1 1 0 0 AA==
#=
#:EAT EAT0 46 27 0 0 AAAAYPCwsLC4uHAgAACAwMDAgAAAAAAAAAAAAAAAAAAAwODg4ODAgICAAAAAAAAAgED39//+90OCAACAgU19DQEAAAAAAAY39zcGAAAACA7e+v7eHwQ8GAAAAAAAAAcA//8D//8AAAEBAAAAAAAAAAAAAAAAAAEBAQECAkJ5/39//3lOAAAAAAAAAAAAAAcHBAcHBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAcABAcAAAAAAAAAAA==
#:EAT EAT1 46 27 0 0 AAAAYPCwsLC4uHAgAICAgAAAAAAAAAAAAAAAAAAAAAAAwODg4ODAgICAAAAAAAAAgED39//+90OCAIGNfQ0BAAAAAAAAAAAABDb2NgQACA7e+v7eHwQ8GAAAAAAAAAcA//8D//8AAAEAAAAAAAAAAAAAAAAAAAAAAQEBAkJ5/39//3lOAAAAAAAAAAAAAAcHBAcHBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAcABAcAAAAAAAAAAA==
#=
#:GIRL G_LOOK0 20 25 0 0 AAAAwODgQODw8HDw4AAAAAAAAAAAAADBIxAQA/v///shQYCAAAAAAAAAAAAAAIj/D4//Dw8IAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_LOOK1 20 25 0 0 AAAAwODgQODw8HDw4AAAAAAAAAAAAADBIxAQA/v///tBgYAAAAAAAAAAAAAAAIj/D4//Dw8IAAEBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_WAVE0 20 25 0 0 AAAAAAAA4PBw8PDgQODgwAAAAAAAAgQECAkR+///+xPgAAMBAAAAAAAAAAAACA8P/48P/4kAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_WAVE1 20 25 0 0 AACAAAAA4PBw8PDgQODgwAAAAAAAAAEGCAkR+///+xPgAAMBAAAAAAAAAAAACA8P/48P/4kAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_WAVE2 20 25 0 0 AAAAgAAA4PBw8PDgQODgwAAAAAAAAAADDAkR+///+xPgAAMBAAAAAAAAAAAACA8P/48P/4kAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_STAND 20 25 0 0 AAAAAAAA4PBw8PDgQODgwAAAAAAAAAAAAOER+///+xPgAAMBAAAAAAAAAAAACQ8P/48P/4kAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_CLAP0 20 25 0 0 AAAAAAAA4PBw8PDgQODgwAAAAAAAAIKGSDER+///+xMAAAMBAAAAAAAAAQAACA8P/48P/4gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_CLAP1 20 25 0 0 AAAAAAAA4PBw8PDgQODgwAAAAAAAADgwMDER+///+xMAAAMBAAAAAAAAAAAACA8P/48P/4gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_SHRUG 20 25 0 0 AAAAAAAA4PBw8PDgQODgwAAAAAAAABAgQCER+///+xMgQCMRAAAAAAAAAAAACA8P/48P/4gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_COVER 20 25 0 0 AAAAAACAoLCwsLDgQODgwAAAAAAAAAAADxER+f39+RPgAAMBAAAAAAAAAAAACA8P/48P/4kAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_JUMP 20 25 0 0 AADAAAAA4PBw8PDgOHg8AAAAAAAAAAADBAkR+///+xMQEBAMAgAAAAAAAAAAaB8PDw8PH2gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_HIP 20 25 0 0 AAAAAAAA4PBw8PDgQODgwAAAAAAAAABAoBER+///+xPgAAMBAAAAAAAAAAAACQ8P/48P/4kAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_WOW 20 25 0 0 AAAAAAQI4PB28PDoRODgwAAAAAAABAwIEBER+///+xMQEBMJDAQAAAAAAAAACA8P/48P/4gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#:GIRL G_LOW 20 25 0 0 AAAAAAAA4PBw8PDgQODgwAAAAAAAAAAMCBER+///+xMQEBMJAAAAAAAAAAAACA8P/48P/4gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=
#=
#:LOGO LOGO 72 16 0 0 AAAAAAD8/vwQAAAAgP7//HAAADj4/Py8np6eDgwAAADg+Pw+//7wgAAAAODg8Py+nvz44AAAODg4uPz8PBwcHBgAAAAEACAAAAAAcP//fx8eDg8/f39/BwAAPP//9/Pz8/NxMAAAHD8fAwcHFz8/DwEAPH9/Hz9/c3Px4OAAAAB8/0cAAAAAAAAAAAEAEAAE
#:LOGO LOGO 72 16 0 16 AMDg+Pyent7+/PAAAAAAAAAAAAAAAAAAAIDg+Pg8vLz8+PAAAOD4/v7v7+///nwAADj4/Py8np6eDgwAAMDg4Pg8vPjwwAAAAP//fwcHBwMDAQAAAAAAAAAAAAAAAAAAAP//fwcHBwcDAwEAAD8/HwEBAQEAAAAAPP//9/Pz8/NxMAAAOH9/Hz9/d3Pj4eAA
#:LOGO LOGO 72 2 0 32 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
