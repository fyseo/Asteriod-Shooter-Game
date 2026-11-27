import pygame
from asteroids.circleshape import CircleShape
from asteroids.constants import (
    LINE_WIDTH,
    PLAYER_ACCELERATION,
    PLAYER_BOMB_COUNT,
    PLAYER_FRICTION,
    PLAYER_RADIUS,
    PLAYER_RAPID_SHOOT_COOLDOWN_SECONDS,
    PLAYER_RESPAWN_INVULNERABILITY_SECONDS,
    PLAYER_SHIELD_DURATION_SECONDS,
    PLAYER_SHOOT_COOLDOWN_SECONDS,
    PLAYER_SHOOT_SPEED,
    PLAYER_SPEED,
    PLAYER_SPEED_BOOST_DURATION_SECONDS,
    PLAYER_SPEED_BOOST_MULTIPLIER,
    PLAYER_SPREAD_SHOOT_COOLDOWN_SECONDS,
    PLAYER_STARTING_LIVES,
    PLAYER_TURN_SPEED,
)
from asteroids.shot import Shot


class Player(CircleShape):
    def __init__(self, x, y):
        super().__init__(x, y, PLAYER_RADIUS)
        self.rotation = 0  # Angle in degrees
        self.shoot_timer = 0
        self.velocity = pygame.Vector2(0, 0)
        self.lives = PLAYER_STARTING_LIVES
        self.invulnerability_timer = 0.0
        self.shield_timer = 0.0
        self.speed_boost_timer = 0.0
        self.bombs = PLAYER_BOMB_COUNT
        self.weapon = "standard"

    def rotate(self, dt: float) -> None:
        self.rotation += PLAYER_TURN_SPEED * dt

    def move(self, dt: float) -> None:
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        acceleration = PLAYER_ACCELERATION
        if self.speed_boost_timer > 0:
            acceleration *= PLAYER_SPEED_BOOST_MULTIPLIER
        self.velocity += forward * acceleration * dt

    def shoot(self) -> None:
        if self.shoot_timer > 0:
            return
        cooldown, spread = {
            "standard": (PLAYER_SHOOT_COOLDOWN_SECONDS, (0,)),
            "rapid": (PLAYER_RAPID_SHOOT_COOLDOWN_SECONDS, (0,)),
            "spread": (PLAYER_SPREAD_SHOOT_COOLDOWN_SECONDS, (-14, 0, 14)),
        }[self.weapon]
        self.shoot_timer = cooldown

        for angle in spread:
            shot = Shot(self.position.x, self.position.y)
            shot.velocity = (
                pygame.Vector2(0, 1).rotate(self.rotation + angle)
                * PLAYER_SHOOT_SPEED
            )

    def select_weapon(self, weapon: str) -> None:
        if weapon not in ("standard", "rapid", "spread"):
            raise ValueError(f"Unknown weapon: {weapon}")
        self.weapon = weapon

    def apply_powerup(self, kind: str) -> None:
        if kind == "shield":
            self.shield_timer = PLAYER_SHIELD_DURATION_SECONDS
        elif kind == "speed":
            self.speed_boost_timer = PLAYER_SPEED_BOOST_DURATION_SECONDS
        else:
            raise ValueError(f"Unknown power-up: {kind}")

    def respawn(self, x: float, y: float) -> None:
        self.position.update(x, y)
        self.velocity.update(0, 0)
        self.invulnerability_timer = PLAYER_RESPAWN_INVULNERABILITY_SECONDS

    def update(self, dt: float) -> None:
        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        self.invulnerability_timer = max(0.0, self.invulnerability_timer - dt)
        self.shield_timer = max(0.0, self.shield_timer - dt)
        self.speed_boost_timer = max(0.0, self.speed_boost_timer - dt)
        keys = pygame.key.get_pressed()

        if keys[pygame.K_SPACE]:
            self.shoot()
        if keys[pygame.K_a]:
            self.rotate(-dt)
        if keys[pygame.K_d]:
            self.rotate(dt)

        max_speed = PLAYER_SPEED
        if self.speed_boost_timer > 0:
            max_speed *= PLAYER_SPEED_BOOST_MULTIPLIER
        if keys[pygame.K_w]:
            self.move(dt)
        if keys[pygame.K_s]:
            self.move(-dt)

        if not keys[pygame.K_w] and not keys[pygame.K_s]:
            self.velocity *= max(0.0, 1.0 - PLAYER_FRICTION * dt)
        if self.velocity.length() > max_speed:
            self.velocity.scale_to_length(max_speed)

        self.position += self.velocity * dt
        self.wrap()

    def collides_with(self, other: CircleShape) -> bool:
        vertices = self.triangle()
        center = other.position
        inside = False
        previous = vertices[-1]
        for current in vertices:
            if (current.y > center.y) != (previous.y > center.y):
                crossing_x = (previous.x - current.x) * (center.y - current.y) / (
                    previous.y - current.y
                ) + current.x
                if center.x < crossing_x:
                    inside = not inside
            previous = current
        if inside:
            return True

        radius_squared = other.radius * other.radius
        for index, start in enumerate(vertices):
            end = vertices[(index + 1) % len(vertices)]
            edge = end - start
            projection = max(
                0.0,
                min(1.0, (center - start).dot(edge) / edge.length_squared()),
            )
            closest = start + edge * projection
            if closest.distance_squared_to(center) <= radius_squared:
                return True
        return False

    def triangle(self) -> list[pygame.Vector2]:
        forward = pygame.Vector2(0, 1).rotate(self.rotation)
        right = pygame.Vector2(0, 1).rotate(self.rotation + 90) * self.radius / 1.5
        a = self.position + forward * self.radius
        b = self.position - forward * self.radius - right
        c = self.position - forward * self.radius + right
        return [a, b, c]

    def draw(self, screen):
        visible = (
            self.invulnerability_timer <= 0
            or int(self.invulnerability_timer * 10) % 2 == 0
        )
        if visible:
            pygame.draw.polygon(screen, "white", self.triangle(), LINE_WIDTH)
        if self.shield_timer > 0:
            pygame.draw.circle(
                screen,
                "cyan",
                self.position,
                self.radius + 8,
                LINE_WIDTH,
            )