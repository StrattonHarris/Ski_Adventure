import math
import random

import pygame

from level1 import WIDTH, HEIGHT, load_icon, load_tile
from ski_common import (LEFT_EDGE, RIGHT_EDGE, collides, draw_hud, draw_panel,
                        draw_slope, make_slope, steer)

# Level 3 avalanche escape developed with Claude.
LODGE_DISTANCE = 8000    # pixels the skier must travel to reach the lodge
SKI_SPEED = 240          # normal skiing speed, in pixels per second
BOOST_SPEED = 150        # extra speed while a boost lasts
BOOST_TIME = 2.0         # seconds that one boost lasts
AVALANCHE_SPEED = 240    # the avalanche starts as fast as the skier...
AVALANCHE_GAIN = 0.9     # ...and gains this much speed every second
START_LEAD = 300         # the skier's head start over the avalanche, in pixels
MAX_LEAD = 420           # the avalanche never falls further behind than this
AVALANCHE_Y = 96         # where the avalanche's front edge is drawn while it is close
SKIER_LOW_Y = 330        # the lowest the skier is drawn in the window
LANES = 6                # obstacles are placed in six lanes across the slope
ROW_SPACING = 230        # pixels down the hill from one row of obstacles to the next
BOOST_EVERY = 3          # a speed boost follows every third row of obstacles
GOLD = (255, 205, 40)
RED = (222, 68, 58)


def build_hill(tree, rock):
    """Lay out the trees, rocks and speed boosts between the start and the lodge."""
    obstacles = []    # (image, rectangle) pairs; a rectangle's y is its distance down the hill
    boosts = []       # rectangles of the speed boosts that are still on the hill
    lane_width = (RIGHT_EDGE - LEFT_EDGE) // LANES
    first_lane = LEFT_EDGE + lane_width // 2
    boost_lane = None     # the lane of a boost placed just above the row being built
    for number, distance in enumerate(range(650, LODGE_DISTANCE - 380, ROW_SPACING)):
        # Two obstacles per row near the top; sometimes three further down.
        count = 2 if distance < 3000 else random.choice((2, 3))
        # The lane below a boost stays clear, so grabbing a boost never causes a crash.
        free = [lane for lane in range(LANES) if lane != boost_lane]
        blocked = random.sample(free, count)
        for lane in blocked:
            image = random.choice((tree, rock))
            center = first_lane + lane * lane_width + random.randint(-24, 24)
            obstacles.append((image, image.get_rect(center=(center, distance))))
        boost_lane = None
        if number % BOOST_EVERY == 1:
            # Put a boost in a clear lane, halfway to the next row.
            boost_lane = random.choice([lane for lane in range(LANES) if lane not in blocked])
            boost = pygame.Rect(0, 0, 40, 40)
            boost.center = (first_lane + boost_lane * lane_width, distance + ROW_SPACING // 2)
            boosts.append(boost)
    return obstacles, boosts


def build_riders(images):
    """Create the other skiers. They are slower than you, so you catch them up."""
    riders = []
    for number, start in enumerate((900, 1900, 2800, 3700, 4500)):
        riders.append({"image": images[number % len(images)],
                       "x": random.randint(LEFT_EDGE + 90, RIGHT_EDGE - 90),
                       "start": start, "pace": 110,
                       "sway": random.uniform(0.8, 1.2), "phase": random.uniform(0, 6)})
    return riders


def rider_rect(rider, elapsed):
    """Work out where another skier is now. They weave from side to side as in Level 1."""
    center_x = rider["x"] + 65 * math.sin(elapsed * rider["sway"] + rider["phase"])
    distance = rider["start"] + rider["pace"] * elapsed
    return rider["image"].get_rect(center=(round(center_x), round(distance)))


def make_boost():
    """Draw a yellow circle for a speed boost."""
    icon = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(icon, GOLD, (20, 20), 19)
    return icon


def make_lodge():
    """Draw the lodge using a few simple shapes."""
    lodge = pygame.Surface((260, 190), pygame.SRCALPHA)
    pygame.draw.rect(lodge, (171, 113, 72), (30, 92, 200, 92))
    pygame.draw.polygon(lodge, (150, 55, 50), [(130, 6), (254, 98), (6, 98)])
    pygame.draw.rect(lodge, (98, 60, 40), (112, 128, 36, 56))
    for left in (50, 172):
        pygame.draw.rect(lodge, (255, 226, 132), (left, 116, 38, 32))
    sign = pygame.font.SysFont(None, 20).render("LODGE", True, (40, 40, 40))
    lodge.blit(sign, sign.get_rect(center=(130, 80)))
    return lodge


def draw_avalanche(screen, front, snowball, elapsed):
    """Draw rows using the same side-to-side motion as Level 1's riders."""
    if front > 0:
        pygame.draw.rect(screen, (184, 203, 221), (0, 0, WIDTH, front))
    edge = max(135, min(195, round(160 + front * 0.35)))
    motions = [(1.0, 0.0), (0.8, 2.0), (1.1, 4.0)]
    for row in range(4):
        speed, phase = motions[row % len(motions)]
        sway = round(65 * math.sin(elapsed * speed + phase))
        for index in range(-3, WIDTH // 46 + 4):
            x = index * 46 + (row % 2) * 23 + ((index * 11 + row * 7) % 9 - 4) + sway
            y = edge - 40 - row * 44 + ((index * 7 + row * 3) % 5 - 2)
            screen.blit(snowball, (x, y))


def level3():
    """Avalanche escape: dodge obstacles, grab boosts and reach the lodge first."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ski Adventure - Level 3")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 25)
    big_font = pygame.font.SysFont(None, 36)
    skier_right = load_icon("26f7", (40, 40))
    skier_left = pygame.transform.flip(skier_right, True, False)
    tree = load_icon("1f332", (48, 48))
    rock = load_icon("1faa8", (40, 40))
    boost_icon = make_boost()
    lodge = make_lodge()
    net = load_tile(10, (48, 48))
    start_flag = load_tile(9, (48, 48))
    start_rect = start_flag.get_rect(center=(WIDTH // 2, 85))
    slope = make_slope(3)
    obstacles, boosts = build_hill(tree, rock)
    riders = build_riders([load_icon("1f3c2", (42, 42))])

    x = float(WIDTH // 2)
    ready_y = float(SKIER_LOW_Y)
    facing = 1
    distance = 0.0          # how far down the hill the skier has gone
    lead = float(START_LEAD)   # how far the skier is ahead of the avalanche
    speed = SKI_SPEED
    elapsed = 0.0           # seconds spent skiing
    collected = 0           # boosts picked up so far
    boost_left = 0.0        # seconds of boost remaining
    state = "ready"         # "ready", then "skiing", then "done"
    result = False
    running = True

    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                result = False
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and state == "ready" and start_rect.collidepoint(event.pos):
                state = "skiing"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if state == "ready":
                    state = "skiing"
                elif state == "done":
                    running = False

        if state == "ready":
            x, dx = steer(x, dt)
            keys = pygame.key.get_pressed()
            ready_y = max(20, min(HEIGHT - 20, ready_y +
                          (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 220 * dt))
            if skier_right.get_rect(center=(round(x), round(ready_y))).colliderect(start_rect):
                state = "skiing"
        if state == "skiing":
            elapsed += dt
            x, dx = steer(x, dt)
            if dx:
                facing = dx
            boost_left = max(0, boost_left - dt)
            if boost_left > 0:
                speed = SKI_SPEED + BOOST_SPEED
            else:
                speed = SKI_SPEED
            distance += speed * dt
            # The avalanche gains on the skier unless boosts keep the skier ahead.
            avalanche_speed = AVALANCHE_SPEED + AVALANCHE_GAIN * elapsed
            lead = min(MAX_LEAD, lead + (speed - avalanche_speed) * dt)

            # Collisions use rectangles measured down the hill, as the obstacles are.
            player = skier_right.get_rect(center=(round(x), round(distance)))
            for boost in boosts[:]:
                if player.colliderect(boost):
                    boosts.remove(boost)
                    collected += 1
                    boost_left = BOOST_TIME
            crashed = False
            for image, rect in obstacles:
                if collides(player, rect):
                    crashed = True
            for rider in riders:
                if collides(player, rider_rect(rider, elapsed)):
                    crashed = True
            if crashed:
                state = "done"

            if state == "done" or lead <= 0:
                state = "done"
            elif distance >= LODGE_DISTANCE:
                result = True
                state = "done"

        # While the avalanche is close its front edge stays at AVALANCHE_Y and the
        # skier is drawn `lead` pixels below it. Further ahead, the skier stays at
        # SKIER_LOW_Y and the avalanche drops back off the top of the window.
        skier_y = round(min(AVALANCHE_Y + lead, SKIER_LOW_Y))
        camera = int(distance) - skier_y
        front = skier_y - lead
        draw_slope(screen, slope, camera)
        lodge_y = LODGE_DISTANCE - camera
        if lodge_y < HEIGHT + 20:
            lodge_rect = lodge.get_rect(midtop=(WIDTH // 2, lodge_y + 8))
            for left in range(LEFT_EDGE - 32, RIGHT_EDGE + 32, 48):
                if left + 48 <= lodge_rect.left + 30 or left >= lodge_rect.right - 30:
                    screen.blit(net, (left, lodge_y + 130))
            screen.blit(lodge, lodge_rect)
        for boost in boosts:
            if -50 < boost.y - camera < HEIGHT:
                screen.blit(boost_icon, boost.move(0, -camera))
        for image, rect in obstacles:
            if -60 < rect.y - camera < HEIGHT:
                screen.blit(image, rect.move(0, -camera))
        for rider in riders:
            rect = rider_rect(rider, elapsed)
            if -60 < rect.y - camera < HEIGHT:
                screen.blit(rider["image"], rect.move(0, -camera))
        if boost_left > 0:
            # Speed lines behind the skier while a boost lasts.
            for side in (-12, 0, 12):
                pygame.draw.line(screen, GOLD, (x + side, skier_y - 26),
                                 (x + side, skier_y - 48 - abs(side)), 3)
        draw_avalanche(screen, front, rock, elapsed)
        if state == "ready":
            screen.blit(start_flag, start_rect)
        skier = skier_left if facing < 0 else skier_right
        screen.blit(skier, skier.get_rect(center=(round(x), round(ready_y) if state == "ready" else skier_y)))
        draw_hud(screen, font,
                 ["Lodge: " + str(max(0, round((LODGE_DISTANCE - distance) / 10))) + " m",
                  "Avalanche: " + str(max(0, round(lead / 10))) + " m behind",
                  "Speed: " + str(round(speed / 4)) + " km/h",
                  "BOOST!" if boost_left > 0 else "Boosts: " + str(collected)])

        if state == "ready":
            draw_panel(screen, big_font, font, "Level 3 - Avalanche Escape",
                       ["The snow is chasing you!",
                        "Don't hit trees, rocks or snowboarders.",
                        "Get the gold boosts to go faster.",
                        "Get to the lodge to win.",
                        "Use arrows. Touch or click blue to start."], 470)
        elif state == "done" and result:
            draw_panel(screen, big_font, font, "You reached the lodge!",
                       ["You got away!",
                        "Press SPACE to continue."], 240)
        elif state == "done":
            draw_panel(screen, big_font, font, "Run over!",
                       ["Try again!",
                        "Press SPACE to continue."], 420)
        pygame.display.flip()

    pygame.quit()
    return result


if __name__ == "__main__":
    level3()
