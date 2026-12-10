import random

import pygame

from level1 import WIDTH, HEIGHT, load_icon, load_tile
from ski_common import (INK, LEFT_EDGE, RIGHT_EDGE, draw_hud, draw_panel,
                        draw_slope, make_slope, steer)

# Level 2 slalom race developed with Claude.
GATE_COUNT = 16        # gates on the course
GAP = 150              # pixels between the two flags of a gate
GATE_SPACING = 250     # pixels down the hill from one gate to the next
GATE_POINTS = 100      # points for skiing through a gate
MAX_MISSES = 4         # missing this many gates loses the race
START_SPEED = 165      # skiing speed at the top of the course, in pixels per second
TOP_SPEED = 300        # skiing speed at the bottom of the course
SKIER_Y = 170          # the skier stays this far down the window
RED = (222, 68, 58)
BLUE = (0, 140, 214)
GREEN = (36, 150, 84)


def build_course():
    """Place the gates down the hill, swinging left and right like a real slalom."""
    gates = []
    x = WIDTH // 2
    side = random.choice((-1, 1))
    lowest = LEFT_EDGE + GAP // 2 + 30
    highest = RIGHT_EDGE - GAP // 2 - 30
    for number in range(GATE_COUNT):
        gates.append({"x": x, "distance": 520 + number * GATE_SPACING,
                      "red": number % 2 == 0, "state": "ahead"})
        # Later gates arrive faster, so they swing a little less from side to side.
        swing = random.randint(100, 190 - 2 * number)
        x = max(lowest, min(highest, x + side * swing))
        side = -side
    return gates


def draw_gate(screen, gate, flags, y):
    """Draw one gate: a flag on each side and a dotted line to ski across."""
    left = gate["x"] - GAP // 2
    right = gate["x"] + GAP // 2
    if gate["state"] == "passed":
        color = GREEN
    elif gate["state"] == "missed":
        color = (150, 160, 170)
    else:
        color = RED if gate["red"] else BLUE
    for dot in range(left + 14, right - 8, 14):
        pygame.draw.circle(screen, color, (dot, y), 3)
    left_flag, right_flag = flags[gate["red"]]
    # The flag images are 48 pixels wide with the pole 12 pixels in from one side.
    screen.blit(left_flag, (left - 36, y - 46))
    screen.blit(right_flag, (right - 12, y - 46))


def draw_finish(screen, sign, y):
    """Draw the checkered finish line with the FINISH sign above it."""
    for index, left in enumerate(range(LEFT_EDGE - 16, RIGHT_EDGE + 16, 16)):
        for row in range(2):
            color = INK if (index + row) % 2 == 0 else (255, 255, 255)
            pygame.draw.rect(screen, color, (left, y + row * 8, 16, 8))
    board = sign.get_rect(midbottom=(WIDTH // 2, y - 30))
    pygame.draw.rect(screen, INK, (board.left - 8, board.top + 6, 5, y - board.top - 6))
    pygame.draw.rect(screen, INK, (board.right + 3, board.top + 6, 5, y - board.top - 6))
    screen.blit(sign, board)


def level2():
    """Slalom race: ski through the red and blue gates while the pace picks up."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ski Adventure - Level 2")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 25)
    big_font = pygame.font.SysFont(None, 36)
    skier_right = load_icon("26f7", (40, 40))
    skier_left = pygame.transform.flip(skier_right, True, False)
    red_flag = load_tile(20, (48, 48))      # pole on the right, cloth flying left
    blue_flag = load_tile(21, (48, 48))     # pole on the left, cloth flying right
    start_flag = load_tile(9, (48, 48))
    start_rect = start_flag.get_rect(center=(WIDTH // 2, 85))
    # Each gate has a flag on both sides, with the cloth pointing away from the gap.
    flags = {True: (red_flag, pygame.transform.flip(red_flag, True, False)),
             False: (pygame.transform.flip(blue_flag, True, False), blue_flag)}
    finish_sign = font.render("FINISH", True, INK)
    slope = make_slope(2)
    gates = build_course()
    finish = gates[-1]["distance"] + 330

    x = float(WIDTH // 2)
    ready_y = float(SKIER_Y)
    facing = 1
    distance = 0.0        # how far down the hill the skier has gone
    speed = START_SPEED
    score = 0
    passed = 0
    misses = 0
    state = "ready"       # "ready", then "racing", then "done"
    result = False
    running = True

    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                result = False
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and state == "ready" and start_rect.collidepoint(event.pos):
                state = "racing"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if state == "ready":
                    state = "racing"
                elif state == "done":
                    running = False

        if state == "ready":
            x, dx = steer(x, dt)
            keys = pygame.key.get_pressed()
            ready_y = max(20, min(HEIGHT - 20, ready_y +
                          (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 220 * dt))
            if skier_right.get_rect(center=(round(x), round(ready_y))).colliderect(start_rect):
                state = "racing"

        if state == "racing":
            x, dx = steer(x, dt)
            if dx:
                facing = dx
            # The pace picks up steadily from the first gate to the last.
            progress = min(1, distance / gates[-1]["distance"])
            speed = START_SPEED + (TOP_SPEED - START_SPEED) * progress
            distance += speed * dt

            for gate in gates:
                # Touching either flag ends the race, as with Level 1 obstacles.
                if gate["state"] == "ahead" and abs(gate["distance"] - distance) < 20:
                    left = gate["x"] - GAP / 2
                    right = gate["x"] + GAP / 2
                    if abs(x - left) < 20 or abs(x - right) < 20:
                        state = "done"
                        break
                # A gate is judged at the moment its line reaches the skier.
                if gate["state"] == "ahead" and gate["distance"] <= distance:
                    if abs(x - gate["x"]) <= GAP / 2 - 8:
                        gate["state"] = "passed"
                        passed += 1
                        score += GATE_POINTS
                    else:
                        gate["state"] = "missed"
                        misses += 1

            if misses >= MAX_MISSES:
                state = "done"
            elif state == "racing" and distance >= finish:
                result = True
                state = "done"

        # The camera follows the skier, who stays SKIER_Y pixels below the top of the window.
        camera = int(distance) - SKIER_Y
        draw_slope(screen, slope, camera)
        draw_finish(screen, finish_sign, finish - camera)
        for gate in gates:
            y = gate["distance"] - camera
            if -20 < y < HEIGHT + 60:
                draw_gate(screen, gate, flags, y)
        skier = skier_left if facing < 0 else skier_right
        if state == "ready":
            screen.blit(start_flag, start_rect)
        screen.blit(skier, skier.get_rect(center=(round(x), round(ready_y) if state == "ready" else SKIER_Y)))
        draw_hud(screen, font, ["Score: " + str(score),
                                "Gates: " + str(passed) + "/" + str(GATE_COUNT),
                                "Missed: " + str(misses) + "/" + str(MAX_MISSES),
                                "Speed: " + str(round(speed / 4)) + " km/h"])

        if state == "ready":
            draw_panel(screen, big_font, font, "Level 2 - Slalom Race",
                       ["Ski between the flags.",
                        "Each gate is worth 100 points.",
                        "Don't hit a flag or miss " + str(MAX_MISSES) + " gates.",
                        "The race gets faster.",
                        "Use arrows. Touch or click blue to start."], 400)
        elif state == "done" and result:
            draw_panel(screen, big_font, font, "You finished!",
                       ["Score: " + str(score),
                        "You skied through " + str(passed) + " of " + str(GATE_COUNT) + " gates.",
                        "Press SPACE to continue."], 400)
        elif state == "done":
            draw_panel(screen, big_font, font, "Race over",
                       ["Missed gates: " + str(misses),
                        "Score: " + str(score),
                        "Press SPACE to continue."], 400)
        pygame.display.flip()

    pygame.quit()
    return result


if __name__ == "__main__":
    level2()
