# /// script
# dependencies = [
#     "pygame-ce>=2.5.3,<3",
# ]
# ///

import asyncio

from asteroids.game import main


if __name__ == "__main__":
    asyncio.run(main())
