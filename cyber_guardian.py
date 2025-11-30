#!/usr/bin/env python3
"""
CYBER-GUARDIAN GAME
Created by Kingsley Nyarko
author: king_Bless XMD

Terminal Pong (Ping-Pong) game for Termux / Linux terminals using curses.
Controls:
 - Player 1 (left): 'w' (up), 's' (down)
 - Player 2 (right): Up Arrow, Down Arrow
 - Space: pause / resume
 - q or Q: quit
Modes:
 - Single player vs simple AI (selectable at start)
 - Two-player local

Save as cyber_guardian.py and run with: python3 cyber_guardian.py
"""

import curses
import time
import math
import sys

# Game settings
FRAME_DELAY = 0.03  # seconds per frame (~33 FPS)
PADDLE_HEIGHT_RATIO = 0.2  # fraction of screen height
PADDLE_MARGIN = 2  # columns from edges
BALL_SPEED = 0.6  # base ball speed (cells per frame)
AI_SPEED = 0.7  # how fast the AI paddle follows
WIN_SCORE = 7  # score to win (0 for unlimited)

TITLE = "CYBER-GUARDIAN GAME"
CREATED_BY = "Created by Kingsley Nyarko"
AUTHOR = "author: king_Bless XMD"


class Paddle:
    def __init__(self, y, x, height, scr_h):
        self.x = x
        self.h = height
        self.scr_h = scr_h
        # center y coordinate (float for smooth movement)
        self.y = float(y)

    def top(self):
        return int(round(self.y - (self.h - 1) / 2))

    def bottom(self):
        return int(round(self.y + (self.h - 1) / 2))

    def clamp(self):
        half = (self.h - 1) / 2
        min_y = 0 + half
        max_y = self.scr_h - 1 - half
        if self.y < min_y:
            self.y = min_y
        if self.y > max_y:
            self.y = max_y

    def move(self, dy):
        self.y += dy
        self.clamp()

    def set_center(self, center_y):
        self.y = float(center_y)
        self.clamp()


class Ball:
    def __init__(self, y, x, angle_deg, speed):
        self.x = float(x)
        self.y = float(y)
        self.set_velocity(angle_deg, speed)

    def set_velocity(self, angle_deg, speed):
        rad = math.radians(angle_deg)
        self.vx = math.cos(rad) * speed
        self.vy = -math.sin(rad) * speed  # negative because screen y grows down

    def step(self):
        self.x += self.vx
        self.y += self.vy


def draw_border(stdscr, h, w):
    stdscr.attron(curses.color_pair(3))
    for col in range(w):
        stdscr.addch(0, col, " ")
        stdscr.addch(h - 2, col, " ")
    stdscr.attroff(curses.color_pair(3))


def draw_center_line(stdscr, h, w):
    for row in range(1, h - 2):
        if row % 2 == 0:
            stdscr.addch(row, w // 2, '|')


def draw_paddle(stdscr, paddle):
    top = paddle.top()
    bottom = paddle.bottom()
    for row in range(top, bottom + 1):
        if 0 <= row < curses.LINES - 1:
            stdscr.addch(row, paddle.x, '█')


def draw_ball(stdscr, ball):
    by = int(round(ball.y))
    bx = int(round(ball.x))
    if 0 <= by < curses.LINES - 1 and 0 <= bx < curses.COLS:
        stdscr.addch(by, bx, '●')


def clamp_int(n, low, high):
    return max(low, min(high, n))


def choose_mode(stdscr):
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    lines = [
        TITLE,
        "",
        CREATED_BY,
        AUTHOR,
        "",
        "Choose mode:",
        "1) Single player (vs AI)",
        "2) Two player (local)",
        "",
        "Press 1 or 2 to choose. Q to quit.",
    ]
    for i, line in enumerate(lines):
        x = (w - len(line)) // 2
        y = h // 2 - len(lines) // 2 + i
        if 0 <= y < h:
            stdscr.addstr(y, x, line)
    stdscr.refresh()

    stdscr.nodelay(False)
    while True:
        c = stdscr.getch()
        if c in (ord('1'),):
            stdscr.nodelay(True)
            return 'single'
        if c in (ord('2'),):
            stdscr.nodelay(True)
            return 'two'
        if c in (ord('q'), ord('Q')):
            return None


def start_screen(stdscr):
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    lines = [
        TITLE,
        "",
        CREATED_BY,
        AUTHOR,
        "",
        "High-energy terminal ping-pong.",
        "Controls: W/S (left), Up/Down (right), Space pause, Q quit",
        "",
        "Press any key to continue..."
    ]
    for i, line in enumerate(lines):
        x = (w - len(line)) // 2
        y = h // 2 - len(lines) // 2 + i
        if 0 <= y < h:
            stdscr.addstr(y, x, line)
    stdscr.refresh()
    stdscr.getch()


def game_loop(stdscr, mode):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(0)

    last_time = time.time()
    score_left = 0
    score_right = 0
    paused = False

    while True:
        h, w = stdscr.getmaxyx()
        playable_h = h - 2  # leave bottom line for messages
        paddle_h = max(3, int(playable_h * PADDLE_HEIGHT_RATIO))

        # Initialize paddles and ball centered each round
        left = Paddle(playable_h // 2, PADDLE_MARGIN, paddle_h, playable_h)
        right = Paddle(playable_h // 2, w - 1 - PADDLE_MARGIN, paddle_h, playable_h)
        # Ball starts toward the last scorer (or random)
        angle = 25 if (score_left >= score_right) else 155
        ball = Ball(playable_h / 2, w // 2, angle, BALL_SPEED * (1 + min(0.8, (score_left + score_right) * 0.03)))

        # Keep current last direction: alternate serve
        serving_dir = -1 if (score_left >= score_right) else 1
        ball.vx = serving_dir * abs(ball.vx)

        while True:
            now = time.time()
            dt = now - last_time
            if dt < FRAME_DELAY:
                time.sleep(max(0, FRAME_DELAY - dt))
                now = time.time()
                dt = now - last_time
            last_time = now

            # Input
            c = stdscr.getch()
            if c != -1:
                if c in (ord('q'), ord('Q')):
                    return  # exit game
                if c in (ord(' '),):
                    paused = not paused
                # Player 1 (left): W/S
                if c in (ord('w'), ord('W')):
                    left.move(-1.2)
                elif c in (ord('s'), ord('S')):
                    left.move(1.2)
                # Player 2 (right): Up/Down
                elif c == curses.KEY_UP:
                    right.move(-1.2)
                elif c == curses.KEY_DOWN:
                    right.move(1.2)

            if paused:
                # Draw paused message
                stdscr.erase()
                stdscr.attron(curses.color_pair(2))
                paused_msg = "[ PAUSED ]  Press SPACE to resume"
                stdscr.addstr(h // 2, max(0, (w - len(paused_msg)) // 2), paused_msg)
                stdscr.attroff(curses.color_pair(2))
                stdscr.refresh()
                continue

            # AI movement (if single player)
            if mode == 'single':
                # move right paddle to track ball with some lag
                target = ball.y
                diff = target - right.y
                right.move(clamp_int(int(math.copysign(1, diff)), -1, 1) * AI_SPEED)

            # Advance ball (scale by dt relative to FRAME_DELAY)
            speed_scale = dt / FRAME_DELAY
            ball.x += ball.vx * speed_scale
            ball.y += ball.vy * speed_scale

            # Collisions: top/bottom
            if ball.y < 0:
                ball.y = 0
                ball.vy = -ball.vy
            if ball.y > playable_h - 1:
                ball.y = playable_h - 1
                ball.vy = -ball.vy

            # Collisions: left paddle
            bx = int(round(ball.x))
            by = int(round(ball.y))
            # Left paddle collision
            if bx <= left.x and left.top() - 1 <= by <= left.bottom() + 1 and ball.vx < 0:
                ball.x = left.x + 1
                # calculate deflection based on hit position
                offset = (ball.y - left.y) / ((left.h) / 2)
                angle = clamp_int(int(-offset * 45), -75, 75)
                # send to right
                speed = math.hypot(ball.vx, ball.vy) * 1.05
                ball.set_velocity(360 - angle, speed)

            # Right paddle collision
            if bx >= right.x and right.top() - 1 <= by <= right.bottom() + 1 and ball.vx > 0:
                ball.x = right.x - 1
                offset = (ball.y - right.y) / ((right.h) / 2)
                angle = clamp_int(int(offset * 45), -75, 75)
                speed = math.hypot(ball.vx, ball.vy) * 1.05
                ball.set_velocity(angle, speed)

            # Score: ball out of left or right
            if ball.x < 0:
                score_right += 1
                break
            if ball.x > w - 1:
                score_left += 1
                break

            # Drawing
            stdscr.erase()
            # Title and credits
            stdscr.attron(curses.A_BOLD)
            stdscr.addstr(0, 2, TITLE[:w-4])
            credit = f"{CREATED_BY} — {AUTHOR}"
            stdscr.addstr(0, max(2, w - len(credit) - 2), credit[:w-4])
            stdscr.attroff(curses.A_BOLD)

            # Scores
            score_text = f"{score_left}  :  {score_right}"
            stdscr.attron(curses.color_pair(4))
            stdscr.addstr(1, max(0, (w - len(score_text)) // 2), score_text)
            stdscr.attroff(curses.color_pair(4))

            # Borders and center line
            draw_border(stdscr, h, w)
            draw_center_line(stdscr, h, w)

            # Draw paddles and ball
            draw_paddle(stdscr, left)
            draw_paddle(stdscr, right)
            draw_ball(stdscr, ball)

            # Bottom line instructions
            stdscr.attron(curses.color_pair(2))
            instr = "W/S left | Up/Down right | SPACE pause | Q quit"
            stdscr.addstr(h - 1, max(0, (w - len(instr)) // 2), instr[:w-2])
            stdscr.attroff(curses.color_pair(2))

            stdscr.refresh()

        # after round end, small scoreboard pause
        if WIN_SCORE > 0 and (score_left >= WIN_SCORE or score_right >= WIN_SCORE):
            # show final winner and exit to menu
            stdscr.erase()
            winner = "Left Player wins!" if score_left > score_right else "Right Player wins!"
            lines = [
                winner,
                f"Final score: {score_left} : {score_right}",
                "",
                "Press any key to return to main menu..."
            ]
            for i, ln in enumerate(lines):
                y = h // 2 - len(lines) // 2 + i
                x = max(0, (w - len(ln)) // 2)
                if 0 <= y < h:
                    stdscr.addstr(y, x, ln)
            stdscr.refresh()
            stdscr.nodelay(False)
            stdscr.getch()
            stdscr.nodelay(True)
            return

        # brief inter-round pause and continue serving
        time.sleep(0.8)
        # continue to next serve loop (keeps score)


def init_colors():
    if not curses.has_colors():
        return
    curses.start_color()
    # Define color pairs: pair number must be >=1
    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)  # default
    curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)   # info
    curses.init_pair(3, curses.COLOR_BLUE, curses.COLOR_BLUE)    # border (filled)
    curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK)  # score


def main(stdscr):
    try:
        curses.use_default_colors()
    except Exception:
        pass
    init_colors()
    stdscr.clear()
    stdscr.keypad(True)
    start_screen(stdscr)

    while True:
        mode = choose_mode(stdscr)
        if mode is None:
            break
        game_loop(stdscr, mode)


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print("An error occurred:", e)
        print("If this is running in Termux and curses failed to import, ensure Python is installed:")
        print("pkg update && pkg install python -y")
        sys.exit(1)