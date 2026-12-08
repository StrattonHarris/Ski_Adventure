import math
from pathlib import Path

import pygame


# Level 1 setup and ski-course code developed with ChatGPT.
ASSET_DIR = Path(__file__).resolve().parent / "assets" / "tiny_ski" / "Tiles"
WIDTH, HEIGHT = 800, 600


def load_tile(number, size):
    """Load a pixel-art tile and enlarge it without smoothing its edges."""
    path = ASSET_DIR / f"tile_{number:04}.png"
    image = pygame.image.load(str(path)).convert_alpha()
    return pygame.transform.scale(image, size)


def load_icon(name, size):
    """Load a smooth emoji image used on the ski course."""
    path = ASSET_DIR.parent.parent / "twemoji" / (name + ".png")
    return pygame.transform.smoothscale(pygame.image.load(str(path)).convert_alpha(), size)


def level1():
    """Ski from the start flag to the finish without hitting a tree or rock."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ski Adventure - Level 1")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 25)
    skier = load_icon("26f7", (40, 40))
    snowboarder = load_icon("1f3c2", (42, 42))
    tree = load_icon("1f332", (48, 48))
    rock = load_icon("1faa8", (40, 40))
    start_flag = load_tile(9, (48, 48))
    finish_flag = load_tile(8, (48, 48))

    player = skier.get_rect(center=(72, 300))
    start = pygame.Rect(130, 276, 48, 48)
    finish = pygame.Rect(710, 276, 48, 48)
    # The alternating barriers force a long slalom through the course.
    obstacles = [
    ]
    # Each column has one gap: high, low, high, then low.
    styles = [(tree, 48), (rock, 40)]
    for column, gap in [(225, 110), (355, 470), (485, 110), (615, 470)]:
        for row in range(-13, 612, 48):
            if abs(row + 24 - gap) < 86:
                continue
            image, _ = styles[(column // 5 + row // 48) % len(styles)]
            # Collision rectangles overlap to prevent squeezing between objects.
            obstacles.append((pygame.transform.smoothscale(image, (52, 52)),
                              pygame.Rect(column, row, 52, 52)))
    started = False
    x, y = float(player.centerx), float(player.centery)
    result = False
    running = True
    elapsed = 0.0

    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        if started:
            elapsed += dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()
        dx = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        dy = keys[pygame.K_DOWN] - keys[pygame.K_UP]
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        x = max(20, min(WIDTH - 20, x + dx * 220 * dt))
        y = max(20, min(HEIGHT - 20, y + dy * 220 * dt))
        player.center = (round(x), round(y))
        hitbox = player.inflate(-14, -12)
        riders = [snowboarder.get_rect(center=(round(xpos + 65 * math.sin(elapsed * speed + phase)), ypos))
                  for xpos, ypos, speed, phase in [(315, 250, 1.0, 0.0),
                                                   (445, 350, 0.8, 2.0),
                                                   (575, 250, 1.1, 4.0)]]

        if hitbox.colliderect(start):
            started = True
        if started:
            if any(hitbox.colliderect(rider.inflate(-12, -12)) for rider in riders):
                running = False
            for _, obstacle in obstacles:
                if hitbox.colliderect(obstacle.inflate(-14, -12)):
                    running = False
                    break
            else:
                if running and hitbox.colliderect(finish):
                    result = True
                    running = False

        screen.fill((226, 241, 249))
        screen.blit(start_flag, start)
        screen.blit(finish_flag, finish)
        for image, rect in obstacles:
            screen.blit(image, rect)
        for rider in riders:
            screen.blit(snowboarder, rider)
        screen.blit(skier, player)
        message = ("Arrow keys: touch blue to start, red to finish"
                   if not started else "Wind through the gaps; avoid snowboarders!")
        label = font.render(message, True, (27, 54, 78))
        screen.blit(label, (18, 12))
        pygame.display.flip()

    pygame.quit()
    return result


if __name__ == "__main__":
    passed = level1()
    # Standalone testing: show the outcome until the window is closed.
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Level 1 result")
    font = pygame.font.SysFont(None, 42)
    message = "Course complete!" if passed else "Course ended - try again!"
    screen.fill((226, 241, 249))
    label = font.render(message, True, (27, 54, 78))
    screen.blit(label, label.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    pygame.display.flip()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN):
                waiting = False
        pygame.time.wait(20)
    pygame.quit()
