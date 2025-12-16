# Pong - 2 Players (turtle)
# Left:  W/S   Right: Up/Down

import turtle
import random
import time
import math

# ---- Config ----
WIDTH, HEIGHT = 800, 600
PADDLE_W, PADDLE_H = 20, 100
PADDLE_STEP = 20
BALL_SPEED = 6.0
SPEED_GAIN = 1.05
WIN_SCORE = 11

# ---- Screen ----
wn = turtle.Screen()
wn.title("Pong - 2 Players")
wn.bgcolor("black")
wn.setup(width=WIDTH, height=HEIGHT)
wn.tracer(0)

# center net
net = turtle.Turtle(visible=False)
net.color("#4c4c4c"); net.penup()
net.goto(0, HEIGHT//2 - 20); net.setheading(270); net.pensize(3)
for _ in range(25):
    net.pendown(); net.forward(10)
    net.penup();   net.forward(14)

# scoreboard
pen = turtle.Turtle(visible=False)
pen.speed(0); pen.color("white"); pen.penup()
pen.goto(0, HEIGHT//2 - 60)

def draw_score(l, r):
    pen.clear()
    pen.write(f"{l:<6}{r}", align="center", font=("Courier", 36, "bold"))

# ---- Helpers ----
def make_paddle(x):
    t = turtle.Turtle()
    t.speed(0); t.shape("square"); t.color("white")
    t.shapesize(stretch_wid=PADDLE_H/20, stretch_len=PADDLE_W/20)
    t.penup(); t.goto(x, 0); return t

def clamp_paddle(t):
    ymax = HEIGHT//2 - PADDLE_H/2
    ymin = -HEIGHT//2 + PADDLE_H/2
    t.sety(max(ymin, min(ymax, t.ycor())))

# ---- Sprites ----
left  = make_paddle(-WIDTH//2 + 40)
right = make_paddle( WIDTH//2 - 40)

ball = turtle.Turtle()
ball.speed(0); ball.shape("square"); ball.color("white")
ball.shapesize(stretch_wid=1.2, stretch_len=1.2)
ball.penup(); ball.goto(0, 0)
ball.dx = BALL_SPEED; ball.dy = BALL_SPEED

def serve(toward_right=True):
    ball.goto(0, 0)
    base = random.uniform(-35, 35)
    angle = base + (0 if toward_right else 180)
    rad = math.radians(angle)
    dx = BALL_SPEED * math.cos(rad)
    dy = BALL_SPEED * math.sin(rad)
    if abs(dy) < 2:  # avoid too flat
        dy = 2 if dy >= 0 else -2
    ball.dx, ball.dy = dx, dy

# controls
def l_up():   left.sety(left.ycor() + PADDLE_STEP);  clamp_paddle(left)
def l_dn():   left.sety(left.ycor() - PADDLE_STEP);  clamp_paddle(left)
def r_up():   right.sety(right.ycor() + PADDLE_STEP); clamp_paddle(right)
def r_dn():   right.sety(right.ycor() - PADDLE_STEP); clamp_paddle(right)

wn.listen()
# Left
wn.onkeypress(l_up, "w"); wn.onkeypress(l_dn, "s")
wn.onkeypress(l_up, "W"); wn.onkeypress(l_dn, "S")
# Right
wn.onkeypress(r_up, "Up"); wn.onkeypress(r_dn, "Down")

ls = rs = 0
draw_score(ls, rs)
serve(toward_right=bool(random.getrandbits(1)))

top = HEIGHT//2 - 8
bottom = -HEIGHT//2 + 8

# ---- Main loop ----
while True:
    wn.update()

    # move ball
    ball.setx(ball.xcor() + ball.dx)
    ball.sety(ball.ycor() + ball.dy)

    # wall bounce
    if ball.ycor() > top:
        ball.sety(top); ball.dy *= -1
    if ball.ycor() < bottom:
        ball.sety(bottom); ball.dy *= -1

    # collide right paddle
    if (ball.xcor() > right.xcor() - PADDLE_W/2 - 10 and
        right.ycor() - PADDLE_H/2 - 6 < ball.ycor() < right.ycor() + PADDLE_H/2 + 6 and
        ball.dx > 0):
        ball.setx(right.xcor() - PADDLE_W/2 - 10)
        ball.dx *= -SPEED_GAIN
        ball.dy *= SPEED_GAIN

    # collide left paddle
    if (ball.xcor() < left.xcor() + PADDLE_W/2 + 10 and
        left.ycor() - PADDLE_H/2 - 6 < ball.ycor() < left.ycor() + PADDLE_H/2 + 6 and
        ball.dx < 0):
        ball.setx(left.xcor() + PADDLE_W/2 + 10)
        ball.dx *= -SPEED_GAIN
        ball.dy *= SPEED_GAIN

    # score: out of bounds
    if ball.xcor() > WIDTH//2 + 25:
        ls += 1; draw_score(ls, rs)
        if ls >= WIN_SCORE:
            pen.goto(0, 0); pen.write("Left Wins!", align="center", font=("Courier", 40, "bold"))
            break
        serve(toward_right=False); time.sleep(0.5)

    if ball.xcor() < -WIDTH//2 - 25:
        rs += 1; draw_score(ls, rs)
        if rs >= WIN_SCORE:
            pen.goto(0, 0); pen.write("Right Wins!", align="center", font=("Courier", 40, "bold"))
            break
        serve(toward_right=True); time.sleep(0.5)