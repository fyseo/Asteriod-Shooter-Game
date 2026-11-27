import random

import pygame
import pygame.sprite

from asteroids.constants import EXPLOSION_DURATION_SECONDS


class Explosion(pygame.sprite.Sprite):
    containers: tuple[pygame.sprite.Group, ...]

    def __init__(self, x: float, y: float, size: float) -> None:
        super().__init__(*self.containers)
        self.position = pygame.Vector2(x, y)
        self.size = max(8, size)
        self.timer = 0.0
        self.particles: list[tuple[pygame.Vector2, pygame.Vector2]] = []
        for _ in range(14):
            angle = random.uniform(0, 360)
            speed = random.uniform(self.size * 1.5, self.size * 3)
            self.particles.append(
                (pygame.Vector2(0, 0), pygame.Vector2(0, -speed).rotate(angle))
            )

    def update(self, dt: float) -> None:
        self.timer += dt
        if self.timer >= EXPLOSION_DURATION_SECONDS:
            self.kill()
            return
        for position, velocity in self.particles:
            position += velocity * dt

    def draw(self, screen: pygame.Surface) -> None:
        progress = self.timer / EXPLOSION_DURATION_SECONDS
        colors = ((255, 235, 120), (255, 150, 45), (255, 70, 30))
        color = colors[min(int(progress * len(colors)), len(colors) - 1)]
        radius = max(1, int(4 * (1 - progress)))
        for position, _ in self.particles:
            pygame.draw.circle(screen, color, self.position + position, radius)
