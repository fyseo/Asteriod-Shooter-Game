import asyncio
import random

import pygame
import pygame.sprite

from asteroids.asteroid import Asteroid
from asteroids.asteroidfield import AsteroidField
from asteroids.background import create_background
from asteroids.constants import *
from asteroids.effects import Explosion
from asteroids.logger import log_event, log_state
from asteroids.player import Player
from asteroids.powerup import PowerUp
from asteroids.shot import Shot


def maybe_drop_powerup(asteroid: Asteroid) -> None:
    if random.random() < POWERUP_DROP_CHANCE:
        PowerUp(
            asteroid.position.x,
            asteroid.position.y,
            random.choice(("shield", "speed")),
        )


async def main() -> None:
    pygame.display.init()
    pygame.font.init()
    clock = pygame.time.Clock()
    dt = 0.0
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    shots = pygame.sprite.Group()
    powerups = pygame.sprite.Group()
    explosions = pygame.sprite.Group()
    background = create_background()
    font = pygame.font.Font(None, 28)
    large_font = pygame.font.Font(None, 64)
    game_over_overlay = pygame.Surface(
        (SCREEN_WIDTH, SCREEN_HEIGHT),
        pygame.SRCALPHA,
    )
    game_over_overlay.fill((0, 0, 0, 180))
    score = 0
    game_over = False

    Player.containers = (updatable, drawable)
    player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
    Asteroid.containers = (asteroids, updatable, drawable)
    Shot.containers = (shots, updatable, drawable)
    PowerUp.containers = (powerups, updatable, drawable)
    Explosion.containers = (explosions, updatable, drawable)
    AsteroidField.containers = updatable
    asteroid_field = AsteroidField()

    while True:
        log_state()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key in (pygame.K_RETURN, pygame.K_r):
                        for sprite in updatable.sprites():
                            sprite.kill()
                        player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
                        asteroid_field = AsteroidField()
                        score = 0
                        game_over = False
                    continue

                if event.key == pygame.K_1:
                    player.select_weapon("standard")
                elif event.key == pygame.K_2:
                    player.select_weapon("rapid")
                elif event.key == pygame.K_3:
                    player.select_weapon("spread")
                elif event.key == pygame.K_b and player.bombs > 0:
                    player.bombs -= 1
                    Explosion(player.position.x, player.position.y, BOMB_RADIUS)
                    for asteroid in asteroids.sprites():
                        if (
                            player.position.distance_to(asteroid.position)
                            <= BOMB_RADIUS + asteroid.radius
                        ):
                            score += int(asteroid.radius * 10)
                            Explosion(
                                asteroid.position.x,
                                asteroid.position.y,
                                asteroid.radius,
                            )
                            maybe_drop_powerup(asteroid)
                            asteroid.split()

        if not game_over:
            updatable.update(dt)

            for asteroid in asteroids.sprites():
                for shot in shots.sprites():
                    if asteroid.collides_with(shot):
                        log_event("asteroid_shot")
                        score += int(asteroid.radius * 10)
                        Explosion(
                            asteroid.position.x,
                            asteroid.position.y,
                            asteroid.radius,
                        )
                        maybe_drop_powerup(asteroid)
                        shot.kill()
                        asteroid.split()
                        break

            for powerup in powerups.sprites():
                if player.collides_with(powerup):
                    player.apply_powerup(powerup.kind)
                    powerup.kill()

            if player.shield_timer <= 0 and player.invulnerability_timer <= 0:
                for asteroid in asteroids.sprites():
                    if player.collides_with(asteroid):
                        log_event("player_hit")
                        Explosion(
                            player.position.x,
                            player.position.y,
                            player.radius * 2,
                        )
                        player.lives -= 1
                        if player.lives <= 0:
                            print("Game over!")
                            game_over = True
                            break
                        player.respawn(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
                        break

        screen.blit(background, (0, 0))
        for sprite in drawable:
            sprite.draw(screen)

        hud = font.render(
            (
                f"Score: {score}   Lives: {player.lives}   "
                f"Weapon: {player.weapon.upper()}   Bombs: {player.bombs}"
            ),
            True,
            "white",
        )
        screen.blit(hud, (16, 16))
        effects = []
        if player.shield_timer > 0:
            effects.append(f"Shield {player.shield_timer:.1f}s")
        if player.speed_boost_timer > 0:
            effects.append(f"Speed {player.speed_boost_timer:.1f}s")
        if effects:
            screen.blit(font.render("   ".join(effects), True, "cyan"), (16, 48))
        if game_over:
            screen.blit(game_over_overlay, (0, 0))
            title = large_font.render("GAME OVER", True, "red")
            prompt = font.render("Press Enter or R to restart", True, "white")
            screen.blit(
                title,
                title.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 24)),
            )
            screen.blit(
                prompt,
                prompt.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 28)),
            )
        pygame.display.flip()
        dt = clock.tick(60) / 1000
        await asyncio.sleep(0)
    print(f"Starting Asteroids with pygame version: {pygame.version.ver}")
    print(f"Screen width: {SCREEN_WIDTH}")
    print(f"Screen height: {SCREEN_HEIGHT}")


if __name__ == "__main__":
    asyncio.run(main())
