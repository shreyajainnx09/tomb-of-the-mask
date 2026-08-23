<div align="center">

# 🎭 Tomb of the Mask — Clone

### A sliding-maze puzzle game built with Python & HTML5 Canvas

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
[![Pygame](https://img.shields.io/badge/Pygame-000000?style=for-the-badge&logo=python&logoColor=white)](https://img.shields.io/badge/Pygame-000000?style=for-the-badge&logo=python&logoColor=white)
[![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)

[![Play Now](https://img.shields.io/badge/🎮%20PLAY%20IN%20BROWSER-6C3EB8?style=for-the-badge)](https://shreyajainnx09.github.io/tomb-of-the-mask/)

</div>

---

## 📌 Description

A clone of the mobile game **Tomb of the Mask**. You don't move tile-by-tile — pick a direction and your character **slides** until it hits a wall, just like the original.

- The maze is **procedurally generated** using a recursive-backtracker algorithm — no two runs are the same
- Walls continuously **shift through a color palette** as you move
- Collect **coins** and **gems** while avoiding **spike traps** on your way to the goal

This repo ships **two playable versions**:

| Version | File | How to Play |
|---|---|---|
| 🌐 Browser (HTML5/Canvas) | `index.html` | **[Play it here](https://shreyajainnx09.github.io/tomb-of-the-mask/)** — no install needed, works on desktop & mobile (swipe or on-screen d-pad) |
| 🖥️ Desktop (Python/Pygame) | `main.py` | See [Setup](#️-setup) below |

## 🎮 Controls

| Key | Action |
|---|---|
| Arrow keys / WASD | Slide in a direction |
| `R` | Restart after game over |
| `Esc` | Quit |

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| 🐍 Python | Desktop game logic |
| 🎮 Pygame | Rendering, input, and game loop |
| 🌐 HTML5 / Canvas | Browser-playable version |

## ⚙️ Setup (Desktop Version)

**Requirements**
- Python 3.9+
- Pygame (see `requirements.txt`)

```bash
git clone https://github.com/shreyajainnx09/tomb-of-the-mask.git
cd tomb-of-the-mask

python3 -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## ▶️ Run

```bash
python3 main.py
```

## 🧠 How It Works

- `generate_maze` carves a perfect maze with a recursive-backtracker, then knocks out a few extra walls so sliding feels less cramped
- `Player.start_slide` casts from the current cell in the chosen direction until it would hit a wall — that becomes the movement target
- Wall colors cycle through a palette based on how many moves you've made
- **Coins** (+10), **gems** (+50), **spike traps** (game over), and a **goal cell** at the bottom of the maze (win) round out the mechanics

## 📁 Project Structure

```
tomb-of-the-mask/
│
├── index.html         → Browser-playable HTML5/Canvas version
├── main.py             → Python/Pygame desktop version
├── requirements.txt    → Python dependencies
└── .gitignore
```

## 🌟 Ideas for Extending

- Add enemies / moving hazards
- Add level select / multiple hand-crafted mazes
- Add sound effects and music
- Persist high scores to a local file

## 👩🏻‍💻 Author

**Shreya Jain**
BCA | Data Analytics | Python | SQL | Tableau
