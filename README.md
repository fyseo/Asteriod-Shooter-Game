# Asteroids

A classic arcade-style asteroid shooter built with Python and Pygame. Rotate and
thrust through a field of spinning, irregular asteroids, destroy them for points,
and survive as long as you can.

## Play in your browser

**[Play Asteroids](https://fyseo.github.io/Asteriod-Shooter-Game/)**

The browser version is built with [Pygbag](https://pygame-web.github.io/wiki/pygbag/)
and published to GitHub Pages when changes are pushed to `main`. The first load
may take a little while; click the game canvas when the loader finishes.

## Features

- Asteroids split into smaller, faster pieces when hit.
- Three lives with respawning and temporary invulnerability.
- Score display and particle explosions.
- Accelerating ship movement, screen wrapping, and a triangular ship hitbox.
- Standard, rapid, and spread-shot weapons.
- Shield and speed power-ups.
- Limited-use bombs that clear nearby asteroids.
- Procedurally generated starfield and irregular, rotating asteroids.

## Controls

| Key | Action |
| --- | --- |
| `W` | Thrust forward |
| `S` | Thrust backward |
| `A` / `D` | Rotate left / right |
| `Space` | Fire |
| `1` | Select standard fire |
| `2` | Select rapid fire |
| `3` | Select spread fire |
| `B` | Use a bomb |

Collect the occasional shield or speed power-up by flying into it. The current
score, lives, weapon, bomb count, and active power-ups are shown on screen.
When the game ends, press `Enter` or `R` to start a new round.

## Run locally

Requirements: Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run main.py
```

To run the browser build locally, install Pygbag and start its test server:

```bash
uvx pygbag .
```

Then open [http://localhost:8000](http://localhost:8000) and click the canvas
after the loader completes.

## Project layout

- `asteroids/` contains the game modules.
- `main.py` is the desktop and browser entry point.
- `tests/` contains automated game behavior checks.
- `.github/workflows/pages.yml` builds and deploys the browser version.
- `pyproject.toml` and `uv.lock` define the Python environment.

## Browser deployment

The GitHub Actions workflow in `.github/workflows/pages.yml` builds the game
with Pygbag and deploys the static browser build to GitHub Pages. Enable GitHub
Pages for the repository with **Settings → Pages → Build and deployment →
Source: GitHub Actions**. The workflow runs on pushes to `main` and can also be
started manually from the Actions tab.

## Technology

- Python
- [Pygame CE](https://pyga.me/)
- [Pygbag](https://pygame-web.github.io/wiki/pygbag/) for the WebAssembly build
