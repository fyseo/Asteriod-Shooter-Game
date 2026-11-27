import random

import pygame
from asteroids.constants import SCREEN_HEIGHT, SCREEN_WIDTH


def create_background() -> pygame.Surface:
    background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    background.fill((5, 8, 24))
    randomizer = random.Random(42)

    for _ in range(240):
        x = randomizer.randrange(SCREEN_WIDTH)
        y = randomizer.randrange(SCREEN_HEIGHT)
        brightness = randomizer.randrange(110, 256)
        radius = randomizer.choice((1, 1, 1, 2))
        pygame.draw.circle(
            background,
            (brightness, brightness, brightness),
            (x, y),
            radius,
        )

    return background
