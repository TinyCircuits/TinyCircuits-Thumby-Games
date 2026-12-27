# Worm
#
# Worm your way around with the d-pad and eat the plums without colliding into yourself.
#
# Author: Dave Birdsall
# Version: 1.0 - initial version (27/12/2026)
#
# - Uses a linked list to represent the worm
# - Moves the body by copying coordinates from tail to head
# - Moves the head
# - Uses a sprite and two frames to draw the worm and the plum

import thumby
import random

# Screen states

TITLE_SCREEN    = 1
GAMEPLAY_SCREEN = 2
GAMEOVER_SCREEN = 3

# Directions

U = ( 0, -1)
D = ( 0,  1)
L = (-1,  0)
R = ( 1,  0)

# Fonts

LARGE_FONT = (5, 7)
SMALL_FONT = (3, 5)

# Sprite

SIZE = 4
DATA = bytearray([0, 6, 6, 0, 6, 15, 15, 6])
TILE = thumby.Sprite(SIZE, SIZE, DATA)

# Display dimensions

DISPLAY_W = thumby.display.width
DISPLAY_H = thumby.display.height

# The world dimensions are based on size & display to avoid hardcoded values

WORLD_MIN_X = 0
WORLD_MIN_Y = 0
WORLD_MAX_X = int(DISPLAY_W / SIZE) - 1
WORLD_MAX_Y = int(DISPLAY_H / SIZE) - 1

# A Cell either holds a reference to the next Cell or is randomly positioned

class Cell:
    def __init__(self, next = None):
        self.next = next
        self.x = next.x if next else random.randint(WORLD_MIN_X, WORLD_MAX_X)
        self.y = next.y if next else random.randint(WORLD_MIN_Y, WORLD_MAX_Y)

# Helpers

def quit():
    thumby.reset()

def speed(value):
    thumby.display.setFPS(value)

def beep():
    thumby.audio.playBlocking(200, 30)
    thumby.audio.playBlocking(400, 30)

def wipe():
    thumby.display.fill(0)

def draw(cell, frame):
    TILE.setFrame(frame)
    while cell:
        TILE.x = cell.x * SIZE
        TILE.y = cell.y * SIZE
        thumby.display.drawSprite(TILE)
        cell = cell.next

def text(font, y, string):
    w, h = font
    l = len(string)
    x = int(DISPLAY_W / 2) - int((l * w + l - 1) / 2)
    thumby.display.setFont(f"/lib/font{w}x{h}.bin", w, h, 1)
    thumby.display.drawText(string, x, y, 1)

def show():
    thumby.display.update()

def pressed(button = None):
    return button.justPressed() if button else thumby.inputJustPressed()

def updatedDirection(direction):
    if pressed(thumby.buttonU) and direction != D: return U
    if pressed(thumby.buttonD) and direction != U: return D
    if pressed(thumby.buttonL) and direction != R: return L
    if pressed(thumby.buttonR) and direction != L: return R
    return direction

def moveBody(cell):
    while cell:
        next = cell.next
        if next:
            cell.x = next.x
            cell.y = next.y
        cell = next

def moveHead(cell, direction):
    x, y = direction
    cell.x += x
    cell.y += y
    if cell.x < WORLD_MIN_X: cell.x = WORLD_MAX_X
    if cell.x > WORLD_MAX_X: cell.x = WORLD_MIN_X
    if cell.y < WORLD_MIN_Y: cell.y = WORLD_MAX_Y
    if cell.y > WORLD_MAX_Y: cell.y = WORLD_MIN_Y

def collides(head, cell):
    while cell:
        if head != cell and head.x == cell.x and head.y == cell.y:
            return True
        cell = cell.next
    return False

# Main Game Loop

speed(5)
screen = TITLE_SCREEN

while True:

    if screen == TITLE_SCREEN:

        if pressed():
            screen = GAMEPLAY_SCREEN
            plum = Cell()
            head = Cell()
            body = Cell(head)
            direction = D
            score = 0

        wipe()
        text(LARGE_FONT, 12, "Worm")
        text(SMALL_FONT, 22, "Press to start")
        show()

    elif screen == GAMEPLAY_SCREEN:

        direction = updatedDirection(direction)

        moveBody(body)
        moveHead(head, direction)

        if collides(head, body):
            screen = GAMEOVER_SCREEN

        if collides(head, plum):
            body = Cell(body)
            plum = Cell()
            score += 1
            beep()

        wipe()
        draw(body, 0)
        draw(plum, 1)
        show()

    elif screen == GAMEOVER_SCREEN:

        if pressed(thumby.buttonA):
            quit()

        if pressed(thumby.buttonB):
            screen = TITLE_SCREEN

        wipe()
        text(LARGE_FONT, 1, "Game Over")
        text(SMALL_FONT, 11, f"Score: {score}")
        text(LARGE_FONT, 22, "Again?")
        text(LARGE_FONT, 32, "A:N B:Y")
        show()
