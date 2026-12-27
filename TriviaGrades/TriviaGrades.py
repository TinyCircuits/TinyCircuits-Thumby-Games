from thumby import display, buttonA, buttonB
import time
import random

# Each grade has 5 types of question, with 20 variations per type.
# Questions are generated when needed to save memory.
def question(grade, index):
    kind = index // 20
    n = index % 20
    scale = (1, 2, 3, 5, 8, 12)[grade - 1]
    a = (2 + n // 5) * scale
    b = (1 + n % 5) * scale
    if kind == 0:
        prompt = "%d + %d?" % (a, b)
        correct = a + b
    elif kind == 1:
        prompt = "%d - %d?" % (a + b, b)
        correct = a
    elif kind == 2:
        if grade == 1:
            prompt = "Double %d?" % a
            correct = a * 2
        else:
            prompt = "%d x %d?" % (a, 1 + n % 5)
            correct = a * (1 + n % 5)
    elif kind == 3:
        divisor = 2 + n % 5
        if grade == 1:
            prompt = "%d + ? = %d" % (a, a + b)
            correct = b
        else:
            prompt = "%d / %d?" % (a * divisor, divisor)
            correct = a
    else:
        if grade <= 2:
            prompt = "Half of %d?" % (a * 2)
            correct = a
        elif grade <= 4:
            prompt = "Perim. %dx%d?" % (a, b)
            correct = 2 * (a + b)
        else:
            percent = (10, 20, 25, 50, 75)[n % 5]
            whole = 100 * (1 + n // 5) * scale
            prompt = "%d%% of %d?" % (percent, whole)
            correct = percent * whole // 100
    wrong = correct + 1 + n % 3
    if index % 2:
        return prompt, wrong, correct, 1
    return prompt, correct, wrong, 0

def release():
    while buttonA.pressed() or buttonB.pressed():
        time.sleep_ms(20)

def choice():
    release()
    while True:
        if buttonA.pressed():
            release()
            return 0
        if buttonB.pressed():
            release()
            return 1
        time.sleep_ms(20)

def show(lines):
    display.fill(0)
    for i, line in enumerate(lines):
        display.drawText(line[:12], 0, i * 8, 1)
    display.update()

def quiz_screen(number, score, prompt, a, b):
    display.fill(0)
    display.drawText("Q%d/10 %dpt" % (number, score), 0, 0, 1)
    display.setFont("/lib/font3x5.bin", 3, 5, 1)
    display.drawText(prompt[:18], 0, 10, 1)
    display.setFont("/lib/font5x7.bin", 5, 7, 1)
    display.drawText("A: %d" % a, 0, 24, 1)
    display.drawText("B: %d" % b, 0, 32, 1)
    display.update()

def pick_ten():
    pool = list(range(100))
    for i in range(10):
        j = i + random.getrandbits(16) % (100 - i)
        pool[i], pool[j] = pool[j], pool[i]
    return pool[:10]

grade = 1
while True:
    grade_name = ("1st", "2nd", "3rd", "4th", "5th", "6th")[grade - 1]
    show(["TRIVIA GRADES", "%s grade" % grade_name,
          "A: Next grade", "B: Start"])
    if choice() == 0:
        grade = grade % 6 + 1
        continue
    score = 0
    for number, index in enumerate(pick_ten(), 1):
        prompt, a, b, correct = question(grade, index)
        quiz_screen(number, score, prompt, a, b)
        if choice() == correct:
            score += 10
            show(["Correct!", "+10 points", "Score: %d" % score])
        else:
            show(["Wrong!", "Answer: %d" % (a if correct == 0 else b),
                  "Score: %d" % score])
        time.sleep_ms(1000)
    show(["Game over!", "Score: %d" % score, "A: Replay",
          "B: Grades"])
    if choice() == 0:
        # Replay the same grade immediately.
        replay = True
    else:
        replay = False
    while replay:
        score = 0
        for number, index in enumerate(pick_ten(), 1):
            prompt, a, b, correct = question(grade, index)
            quiz_screen(number, score, prompt, a, b)
            if choice() == correct:
                score += 10
                show(["Correct!", "+10 points", "Score: %d" % score])
            else:
                show(["Wrong!", "Answer: %d" % (a if correct == 0 else b),
                      "Score: %d" % score])
            time.sleep_ms(1000)
        show(["Game over!", "Score: %d" % score, "A: Replay", "B: Grades"])
        replay = choice() == 0
