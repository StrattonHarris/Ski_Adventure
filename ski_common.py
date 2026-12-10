"""Shared pieces for the scrolling ski levels (Level 2 and Level 3).

Levels 2 and 3 reuse the skier, the snow background, the arrow-key movement
and the collision test from Level 1. That shared code lives here so both
levels use exactly the same thing.
"""
import random
from pathlib import Path

import pygame

from level1 import WIDTH, HEIGHT, load_icon, load_tile

# Shared code for Levels 2 and 3 developed with Claude.
SNOW = (226, 241, 249)    # Level 1's background colour
INK = (27, 54, 78)        # Level 1's text colour
STEER_SPEED = 220         # pixels per second, the same as Level 1
LEFT_EDGE = 80            # the skier stays between the two lines of trees
RIGHT_EDGE = WIDTH - 80
SCENERY_LOOP = 696        # the scenery repeats after this many pixels


def steer(x, dt):
    """Move the skier left or right with the arrow keys, as in Level 1.

    Returns the new x position and the direction steered (-1, 0 or 1).
    """
    keys = pygame.key.get_pressed()
    dx = 0
    if keys[pygame.K_RIGHT]:
        dx += 1
    if keys[pygame.K_LEFT]:
        dx -= 1
    x = max(LEFT_EDGE, min(RIGHT_EDGE, x + dx * STEER_SPEED * dt))
    return x, dx


def collides(player, other):
    """Level 1's collision test: shrink both rectangles a little, then compare."""
    return player.inflate(-14, -12).colliderect(other.inflate(-14, -12))


def make_slope(level):
    """Build the line of trees that scrolls past on each side."""
    trees = []
    for y in range(0, SCENERY_LOOP, 58):
        trees.append((random.randint(-20, 4), y + random.randint(-8, 8)))
        trees.append((WIDTH - 52 - random.randint(-20, 4), y + random.randint(-8, 8)))
    path = Path(__file__).resolve().parent / "assets" / "backgrounds" / f"level{level}.png"
    return {"trees": trees, "tree": load_icon("1f332", (52, 52)),
            "background": pygame.image.load(str(path)).convert()}


def draw_slope(screen, slope, camera):
    """Draw the snow and scenery. `camera` is how far down the hill the top of the window is."""
    screen.blit(slope["background"], (0, 0))
    for x, y in slope["trees"]:
        screen.blit(slope["tree"], (x, (y - camera) % SCENERY_LOOP - 60))


def draw_text(screen, font, text, x, y, color=INK, centered=False):
    """Write one line of text. With centered=True, (x, y) is the middle of the text."""
    label = font.render(text, True, color)
    if centered:
        screen.blit(label, label.get_rect(center=(x, y)))
    else:
        screen.blit(label, (x, y))


def draw_hud(screen, font, items):
    """Draw the status bar across the top of the window, one item per column."""
    pygame.draw.rect(screen, (255, 255, 255), (0, 0, WIDTH, 34))
    column = WIDTH // len(items)
    for index, text in enumerate(items):
        draw_text(screen, font, text, index * column + column // 2, 17, centered=True)


def draw_panel(screen, big_font, font, title, lines, center_y=HEIGHT // 2):
    """Show a message box with a title and some lines of text (rules or the result)."""
    width = max([big_font.size(title)[0]] + [font.size(line)[0] for line in lines]) + 60
    box = pygame.Rect(0, 0, width, 76 + 28 * len(lines))
    box.center = (WIDTH // 2, center_y)
    pygame.draw.rect(screen, (255, 255, 255), box)
    pygame.draw.rect(screen, INK, box, 2)
    draw_text(screen, big_font, title, box.centerx, box.top + 36, centered=True)
    for index, line in enumerate(lines):
        draw_text(screen, font, line, box.centerx, box.top + 78 + 28 * index, centered=True)
