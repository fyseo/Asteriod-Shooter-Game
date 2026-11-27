import random

import pygame
from asteroids.circleshape import CircleShape
from asteroids.constants import ASTEROID_MIN_RADIUS, LINE_WIDTH
from asteroids.logger import log_event


class Asteroid(CircleShape):
    def __init__(self, x: float, y: float, radius: float) -> None:
        super().__init__(x, y, radius)
        self.rotation = 0.0
        self.rotation_speed = random.uniform(-45, 45)
        self.vertices = [
            pygame.Vector2(
                0,
                -self.radius * random.uniform(0.78, 1.18),
            ).rotate(index * 36)
            for index in range(10)
        ]

    def draw(self, screen: pygame.Surface) -> None:
        points = [
            self.position + vertex.rotate(self.rotation) for vertex in self.vertices
        ]
        pygame.draw.polygon(screen, "white", points, LINE_WIDTH)

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt
        self.rotation += self.rotation_speed * dt
        self.wrap()

    def split(self) -> None:
        self.kill()
        if self.radius <= ASTEROID_MIN_RADIUS:
            return

        log_event("asteroid_split")
        angle = random.uniform(20, 50)
        first_velocity = self.velocity.rotate(angle)
        second_velocity = self.velocity.rotate(-angle)
        new_radius = self.radius - ASTEROID_MIN_RADIUS

        first_asteroid = Asteroid(self.position.x, self.position.y, new_radius)
        second_asteroid = Asteroid(self.position.x, self.position.y, new_radius)
        first_asteroid.velocity = first_velocity * 1.2
        second_asteroid.velocity = second_velocity * 1.2
