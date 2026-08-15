from __future__ import annotations

import os
import sys


def main() -> None:
    if getattr(sys, "frozen", False):
        # Keep working directory next to the executable for writable files.
        os.chdir(os.path.dirname(sys.executable))

    if sys.version_info < (3, 10) and not getattr(sys, "frozen", False):
        print(
            "Fruit Cutter needs Python 3.10+ for MediaPipe hand tracking.\n"
            f"Current interpreter: {sys.version.split()[0]} ({sys.executable})\n\n"
            "Use the project virtualenv instead:\n"
            "  .\\.venv\\Scripts\\python.exe main.py\n"
            "Or create one with:\n"
            "  py -3.11 -m venv .venv\n"
            "  .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt"
        )
        raise SystemExit(1)

    from game.game import Game

    game = Game()
    game.run()


if __name__ == "__main__":
    main()
