# PyxelPush

**PyxelPush** is a puzzle game made in one week using **Pyxel**, a Python library designed for retro pixel art games. Inspired by *Sokoban* (created by Hiroyuki Imabayashi in 1982), you play as a worker who must push boxes onto target spots across increasingly challenging level layouts.

## Installation and How to Run

### Prerequisites
* **Python 3** installed on your system.
* **Pyxel** library (`pip install pyxel`).
* A **`levels.txt`** file placed in the same directory as the script, with levels separated by a blank line, using standard Sokoban characters (`#` for walls, `.` for targets, `$` for boxes, `*` for a box on a target, `@` for the player, and `+` for the player on a target).

### Running the Game
Open a terminal in the project folder and run:

    python game.py

## Controls

* **Move player:** `Z` / `Q` / `S` / `D` or **Arrow keys** (Up, Down, Left, Right).
* **Restart current level:** `R`.
* **Quit game:** `ESC`.

## Internal Level Representation

Levels are parsed from `levels.txt` into blocks of strings and loaded into a static grid (`carte_test`, a list of strings) that only stores fixed terrain: `#` (wall), `.` (target), and `" "` (empty floor). Dynamic entities are kept separate from the static map: the player's position is stored as `(player_x, player_y)` coordinates and boxes are tracked in `boxLists` as a list of `(x, y)` tuples: making movement, collision checks, rendering, and win detection (all boxes on a `.` tile) straightforward.
