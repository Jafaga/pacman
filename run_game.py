"""Create a local virtual environment when needed, then launch the game.

This file intentionally uses only Python's standard library. New players can
run it without installing Pygame themselves first.
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import venv


PROJECT_DIR = Path(__file__).resolve().parent
VENV_DIR = PROJECT_DIR / ".venv"


def venv_python() -> Path:
    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def pygame_is_installed(python: Path) -> bool:
    result = subprocess.run(
        [str(python), "-c", "import pygame"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return result.returncode == 0


def main() -> None:
    python = venv_python()
    if not python.exists():
        print("Creating the local Python environment in .venv ...")
        venv.EnvBuilder(with_pip=True).create(VENV_DIR)

    if not pygame_is_installed(python):
        print("Installing the game dependency ...")
        subprocess.run(
            [str(python), "-m", "pip", "install", "-r", str(PROJECT_DIR / "requirements.txt")],
            check=True,
        )

    print("Starting Python Pac-Man ...")
    subprocess.run([str(python), str(PROJECT_DIR / "main.py")], check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        print(f"Could not start the game (exit code {error.returncode}).", file=sys.stderr)
        raise SystemExit(error.returncode) from error
