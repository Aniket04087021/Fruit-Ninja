# Fruit Cutter

Fruit Cutter is a Fruit Ninja-style 2D game foundation controlled by real-time hand tracking.

This Day 1 build focuses on the infrastructure you need before slicing gameplay exists:

- Pygame window and game loop
- Configurable resolution and fullscreen toggle
- OpenCV webcam capture with graceful failure handling
- MediaPipe Hands tracking for a single hand
- Index fingertip coordinate conversion into game space
- Debug rendering for landmarks and fingertip position
- Keyboard controls for quit, fullscreen, and debug mode

## Project Structure

```text
fruit_cutter/
├── main.py
├── requirements.txt
├── README.md
├── game/
│   ├── __init__.py
│   ├── game.py
│   ├── settings.py
│   └── state.py
├── hand_tracking/
│   ├── __init__.py
│   └── hand_tracker.py
├── entities/
│   └── __init__.py
├── systems/
│   └── __init__.py
├── ui/
│   └── __init__.py
├── assets/
│   ├── images/
│   ├── sounds/
│   └── fonts/
└── utils/
    ├── __init__.py
    └── helpers.py
```

## Architecture

The codebase is split by responsibility so the game stays maintainable as features grow.

`game/settings.py` holds all configurable constants in a dataclass instead of scattering magic numbers through the code.

`game/state.py` defines the app state enum so the main loop can stay explicit and readable.

`game/game.py` owns the Pygame lifecycle, event handling, rendering, FPS control, and high-level application flow.

`hand_tracking/hand_tracker.py` isolates OpenCV and MediaPipe setup, frame capture, landmark extraction, and debug landmark drawing.

`utils/helpers.py` contains small reusable helpers such as clamping, range mapping, and text rendering.

The `entities/`, `systems/`, and `ui/` packages are intentionally present now even though Day 1 does not need them yet. That gives the project a clean landing zone for future fruit entities, spawning logic, collision systems, and HUD components without forcing a later refactor.

## Why the foundation looks this way

The camera logic is separated from the game loop so webcam failures can be handled without freezing the Pygame window.

The hand tracker keeps the latest usable fingertip position and landmark data independent from rendering so the game can continue to run even if a frame read fails.

The game uses a plain 2D render surface rather than trying to draw the raw camera feed immediately. That keeps Day 1 focused on the interaction pipeline and makes the visual layer easy to replace later with actual gameplay elements.

## Install on Windows

MediaPipe requires **Python 3.10+**. If `python --version` shows 3.8.x, camera/hand tracking will stay unavailable. Use Python 3.11 (or newer) via the Windows `py` launcher:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The first successful start downloads `assets/models/hand_landmarker.task` if it is missing (only needed for MediaPipe Tasks fallback).

Show your open hand / index finger clearly to the webcam. HUD `Control: HAND` means tracking is locked; `Control: MOUSE` means it fell back to the mouse.

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

Or after activating the venv:

```powershell
python main.py
```

## Deploy (Windows .exe)

Build a shareable Windows package with PyInstaller:

```powershell
.\build.ps1
```

Or double-click `build.bat`.

Output:

- Run folder: `dist\FruitCutter\FruitCutter.exe`
- Zip to share: `release\FruitCutter-Windows.zip`

Players unzip and run `FruitCutter.exe`. A webcam is recommended for hand slicing; mouse works if the camera is unavailable.

## Controls

- `ESC` quits the game
- `F` toggles fullscreen
- `D` toggles hand-tracking debug mode
- `P` pauses

## Testing Checklist

1. Launch the game and confirm the window opens at the configured resolution.
2. Verify the window stays responsive when the webcam is connected and when it is disconnected.
3. Move your index finger in view of the camera and confirm the fingertip marker follows it.
4. Press `D` and confirm landmark debug rendering appears and disappears.
5. Press `F` and confirm fullscreen toggles correctly on Windows.
6. Press `ESC` and confirm the app closes cleanly and releases the webcam.