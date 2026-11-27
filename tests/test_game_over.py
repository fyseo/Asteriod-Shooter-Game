import asyncio
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from asteroids import game
from asteroids.asteroid import Asteroid
from asteroids.player import Player


class GameOverTests(unittest.TestCase):
    def test_game_over_can_restart(self) -> None:
        self.addCleanup(pygame.quit)

        event_batches = [
            [],
            [],
            [],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        players: list[Player] = []
        flips: list[int] = []

        class FastClock:
            def tick(self, fps: int) -> int:
                return 3000

        class TestAsteroidField(pygame.sprite.Sprite):
            containers: pygame.sprite.Group
            creations = 0

            def __init__(self) -> None:
                pygame.sprite.Sprite.__init__(self, self.containers)
                type(self).creations += 1
                if type(self).creations == 1:
                    asteroid = Asteroid(
                        game.SCREEN_WIDTH / 2,
                        game.SCREEN_HEIGHT / 2,
                        20,
                    )
                    asteroid.velocity = pygame.Vector2()

            def update(self, dt: float) -> None:
                pass

        class TrackingPlayer(Player):
            def __init__(self, x: float, y: float) -> None:
                super().__init__(x, y)
                players.append(self)

        with (
            patch.object(game, "Player", TrackingPlayer),
            patch.object(game, "AsteroidField", TestAsteroidField),
            patch.object(pygame.event, "get", side_effect=lambda: event_batches.pop(0)),
            patch.object(pygame.time, "Clock", FastClock),
            patch.object(game, "log_state"),
            patch.object(game, "log_event"),
            patch.object(pygame.display, "flip", side_effect=lambda: flips.append(1)),
        ):
            asyncio.run(game.main())

        self.assertIsNone(pygame.mixer.get_init())
        self.assertEqual(players[0].lives, 0)
        self.assertEqual(players[1].lives, 3)
        self.assertEqual(len(flips), 4)
        self.assertEqual(event_batches, [])


if __name__ == "__main__":
    unittest.main()
