# Python Pac-Man

Python Pac-Man is a small, self-contained arcade game built with Python and [Pygame](https://www.pygame.org/). All graphics and sounds are generated in code, so the repository does not need separate image, font, map, or audio files.

## Features

- Smooth tile-based movement with arrow keys or WASD
- A complete maze with pellets, power pellets, and side tunnels
- Four colored ghosts with different targeting behavior
- Original retro sound effects synthesized directly in Python
- Frightened ghosts that can be eaten after collecting a power pellet
- Scoring, a session high score, three lives, and collision detection
- Ready, victory, game-over, and restart states
- Cross-platform setup launcher
- Visual Studio Code run and debug configuration

## Requirements

Before running the game, make sure you have:

- Python 3.9 or newer
- An internet connection during the first setup
- Windows, macOS, or Linux with a graphical desktop

You do not need to commit or share your `.venv` folder. Each player creates their own local environment using `requirements.txt`.

## Quick Start

Clone or download the repository, open a terminal inside the project folder, and run one command.

### macOS or Linux

```bash
python3 run_game.py
```

### Windows

```powershell
py run_game.py
```

The `run_game.py` launcher will automatically:

1. Create a local `.venv` Python environment.
2. Install Pygame if it is missing.
3. Start the game.

After the first setup, the same command starts the game immediately.

## Running the Game in Visual Studio Code

1. Install [Python](https://www.python.org/downloads/).
2. Install [Visual Studio Code](https://code.visualstudio.com/).
3. Open Visual Studio Code.
4. Select **File > Open Folder**.
5. Open the complete Pacman repository folder, not only `main.py`.
6. Install Microsoft's **Python** extension if Visual Studio Code recommends it.
7. Open **Run and Debug** from the sidebar.
8. Select **Run Python Pac-Man**.
9. Press the green play button.

You can also use the included VS Code build task:

- macOS: press `Cmd+Shift+B`
- Windows or Linux: press `Ctrl+Shift+B`

## Manual Installation

Use these instructions if you would rather create and manage the Python environment yourself.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If PowerShell prevents environment activation, you can run the virtual environment's Python executable directly:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

## Controls

| Key | Action |
| --- | --- |
| Arrow keys | Move Pac-Man |
| W, A, S, D | Move Pac-Man |
| Enter or Space | Start a new game after winning or losing |
| Escape or Q | Quit the game |

If the movement keys do not respond, click the game window once. The window must have keyboard focus to receive controls.

## How to Play

Move Pac-Man around the maze and collect every pellet while avoiding the ghosts.

- A small pellet is worth 10 points.
- A large power pellet is worth 50 points.
- Power pellets frighten every ghost for seven seconds.
- A frightened ghost is worth 200 points.
- Touching a normal ghost costs one life.
- The player begins with three lives.
- Collecting every pellet wins the game.
- Losing all three lives ends the game.

## Sound Effects

The game includes original retro-style sound effects for:

- Starting a round
- Eating normal pellets
- Eating power pellets
- Eating frightened ghosts
- Losing a life
- Winning
- Game over

The sounds are synthesized at runtime using Python. They are not recordings taken from the original Pac-Man arcade game.

No external sound files are required.

Sound pitches, effect lengths, note sequences, and volume can be customized in `sounds.py`.

If the computer has no working audio device, the game will continue running without sound.

## Project Structure

```text
Pacman/
├── main.py
├── sounds.py
├── run_game.py
├── requirements.txt
├── README.md
├── .gitignore
└── .vscode/
    ├── launch.json
    └── tasks.json
```

## Project Files

| File | Purpose |
| --- | --- |
| `main.py` | Contains the game loop, maze, movement, ghost AI, collision detection, scoring, lives, and graphics |
| `sounds.py` | Generates pellet, power-up, ghost, life-loss, victory, game-over, and intro sounds |
| `run_game.py` | Creates the virtual environment, installs dependencies, and launches the game |
| `requirements.txt` | Lists the required Python packages |
| `README.md` | Contains project installation, gameplay, and development documentation |
| `.gitignore` | Prevents local environments and generated files from being committed |
| `.vscode/launch.json` | Provides the Visual Studio Code Run and Debug configuration |
| `.vscode/tasks.json` | Provides the Visual Studio Code build and run task |

## Sharing the Repository

Commit all project source files, including the `.vscode` directory.

Do not commit the `.venv` folder. Virtual environments are machine-specific, can be large, and are recreated automatically by `run_game.py`.

The included `.gitignore` prevents `.venv` and generated Python files from being committed.

To commit and push the project:

```bash
git add .
git commit -m "Add playable Python Pac-Man game"
git push
```

Anyone who clones the repository can then run:

```bash
python3 run_game.py
```

On Windows:

```powershell
py run_game.py
```

## Troubleshooting

### The game appears frozen

The original movement code had a tile-centering bug that repeatedly snapped characters backward after moving a few pixels. That issue is fixed in the current version.

If the game still does not respond:

1. Click the game window.
2. Press an arrow key or WASD.
3. Make sure the terminal has not reported an error.
4. Quit with Escape or Q and restart the game.

### `python3` or `py` is not found

Install Python from [python.org](https://www.python.org/downloads/).

On Windows, enable **Add Python to PATH** during installation. Close and reopen the terminal after installing Python.

### Pygame cannot be installed

Make sure the computer is connected to the internet, then upgrade pip and try again:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### The game has no sound

Check that:

- The computer volume is turned up.
- The game is not muted by the operating system.
- The correct speakers or headphones are selected.
- Another application is not preventing Pygame from opening the audio device.

The game will continue running silently if an audio device cannot be initialized.

### macOS says the application is not responding

Start the project from Terminal or the Visual Studio Code integrated terminal. Keep the terminal open while playing.

Quit the game normally using Escape or Q.

### PowerShell prevents virtual-environment activation

You can run the environment's Python executable without activating it:

```powershell
.venv\Scripts\python.exe main.py
```

## Customizing the Game

Open `main.py` to change:

- Player speed
- Ghost speed
- Frightened ghost speed
- Tile size
- Colors
- Scoring
- Number of lives
- Frightened duration
- Maze layout

The maze is stored as a text grid.

| Symbol | Meaning |
| --- | --- |
| `#` | Wall |
| `.` | Normal pellet |
| `o` | Power pellet |
| `P` | Player starting position |
| `G` | Ghost-house position |
| Space | Open floor |

Open `sounds.py` to change:

- Sound volume
- Waveforms
- Sound frequencies
- Pitch sweeps
- Note patterns
- Effect durations
- Audio sample rate

## Educational Purpose

This project demonstrates:

- Python classes
- Pygame rendering
- Keyboard input
- Grid-based movement
- Collision detection
- Basic enemy targeting
- Game-state management
- Procedural sound generation
- Virtual environments
- Dependency management
- Visual Studio Code project configuration

## License Note

This is an educational, Pac-Man-inspired project.

Pac-Man and its original characters are trademarks of Bandai Namco Entertainment. The graphics and sounds in this repository are generated specifically for this project and are not copied from the original arcade game.

Use your own branding and artwork before distributing a commercial version.