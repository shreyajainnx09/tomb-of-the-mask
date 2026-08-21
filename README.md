# Tomb of the Mask - Clone

A clone of the mobile game *Tomb of the Mask*. You don't move tile-by-tile
— pick a direction and your character slides until it hits a wall, just
like the original. The maze is procedurally generated with a
recursive-backtracker algorithm, walls continuously shift through a color
palette as you move, and you can collect coins and gems while avoiding
spike traps on your way to the goal.

This repo has two versions:

- **`index.html`** — an HTML5/Canvas browser version, playable instantly,
  no install needed. **[Play it here](https://shreyajainnx09.github.io/tomb-of-the-mask/)**
  (works on desktop and mobile — swipe or use the on-screen d-pad).
- **`main.py`** — the original Python/Pygame desktop version.

## Requirements

- Python 3.9+
- Pygame (see `requirements.txt`)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python3 main.py
```

## Controls

| Key            | Action            |
|----------------|-------------------|
| Arrow keys / WASD | Slide in a direction |
| R              | Restart after game over |
| Esc            | Quit |

## How it works

- `generate_maze` carves a perfect maze with a recursive-backtracker, then
  knocks out a few extra walls so sliding feels less cramped.
- `Player.start_slide` casts from the current cell in the chosen direction
  until it would hit a wall, and that becomes the movement target.
- Wall colors cycle through a palette based on how many moves you've made.
- Coins (+10), gems (+50), spike traps (game over), and a goal cell at the
  bottom of the maze (win) round out the mechanics.

## Ideas for extending it

- Add enemies/moving hazards
- Add level select / multiple hand-crafted mazes
- Add sound effects and music
- Persist high scores to a local file
