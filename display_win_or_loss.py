"""End screens for the ski adventure."""

import pygame


def display_message(title, message, color):
    """Show a result until the player closes the window or presses a key."""
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Ski Adventure")
    heading = pygame.font.SysFont(None, 64)
    font = pygame.font.SysFont(None, 30)
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN):
                running = False
        screen.fill((226, 241, 249))
        for text, y, text_font, text_color in [
            (title, 235, heading, color),
            (message, 310, font, (27, 54, 78)),
            ("Press any key to close", 370, font, (27, 54, 78)),
        ]:
            image = text_font.render(text, True, text_color)
            screen.blit(image, image.get_rect(center=(400, y)))
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


def display_loss_screen():
    """Show the game-over screen."""
    display_message("You lost", "Try again!", (166, 48, 45))


def display_win_screen():
    """Show the screen for completing all three levels."""
    display_message("You win!", "You finished all three levels!", (32, 120, 81))
