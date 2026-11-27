import random

import pygame
import pygame.sprite

from asteroids.circleshape import CircleShape
from asteroids.constants import LINE_WIDTH, POWERUP_RADIUS, SCREEN_HEIGHT, SCREEN_WIDTH


class PowerUp(CircleShape):
    containers: tuple[pygame.sprite.Group, ...]

    def __init__(self, x: float, y: float, kind: str) -> None:
        super().__init__(x, y, POWERUP_RADIUS)
        if kind not in ("shield", "speed"):
            raise ValueError(f"Unknown power-up: {kind}")
        self.kind = kind
        self.lifetime = 12.0
        direction = pygame.Vector2(0, -1).rotate(random.uniform(0, 360))
        self.velocity = direction * 35

    def draw(self, screen: pygame.Surface) -> None:
        color = (0, 220, 255) if self.kind == "shield" else (255, 220, 0)
        pygame.draw.circle(screen, color, self.position, self.radius, LINE_WIDTH)
        if self.kind == "shield":
            pygame.draw.circle(
                screen,
                color,
                self.position,
                self.radius // 2,
                LINE_WIDTH,
            )
        else:
            left = self.position + pygame.Vector2(-4, 3)
            center = self.position + pygame.Vector2(0, -3)
            right = self.position + pygame.Vector2(4, 3)
            pygame.draw.lines(screen, color, False, (left, center, right), LINE_WIDTH)

    def update(self, dt: float) -> None:
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
            return
        self.position += self.velocity * dt
        if self.position.x < 0:
            self.position.x = SCREEN_WIDTH
        elif self.position.x > SCREEN_WIDTH:
            self.position.x = 0
        if self.position.y < 0:
            self.position.y = SCREEN_HEIGHT
        elif self.position.y > SCREEN_HEIGHT:
            self.position.y = 0
