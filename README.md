# Fruit Cutter

Fruit Cutter is a Fruit Ninja-style 2D game foundation controlled by real-time hand tracking.

The current build focuses on the interaction pipeline and desktop packaging:

- Pygame game loop and UI
- OpenCV webcam capture with fallback handling
- MediaPipe hand tracking for a single hand
- Index fingertip position mapped into game space
- Debug rendering for landmarks and fingertip location
- Windows `.exe` packaging with PyInstaller

## Download

If you want to try the packaged version, download the latest Windows ZIP from the GitHub Releases page and run `FruitCutter.exe` inside the extracted folder.

## Screenshots

Add one or two gameplay screenshots or a short GIF/video here for your portfolio.

## Tech Stack

- Python
- Pygame
- OpenCV
- MediaPipe
- PyInstaller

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

## What It Does

Fruit Cutter demonstrates the core pipeline for a webcam-controlled slicing game:

- Opens a Pygame window and keeps the game loop responsive
- Captures webcam frames through OpenCV
- Detects hand landmarks with MediaPipe
- Converts the index fingertip into screen coordinates
- Uses mouse fallback when the camera is unavailable
- Shows debug feedback for troubleshooting tracking

## Why It Is Structured This Way

The camera logic is separated from the main loop so webcam failures do not freeze the game.

The hand tracker keeps the latest usable fingertip position independent from rendering, which makes the gameplay code easier to grow later.

The game uses a clean 2D render surface instead of drawing the raw camera feed directly. That keeps the foundation simple and leaves room for future fruit, slicing effects, score combos, and HUD work.

## Install on Windows

MediaPipe requires Python 3.10 or newer. For the most reliable setup, use Python 3.11:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The first successful run may download `assets/models/hand_landmarker.task` if it is missing.

## Run Locally

```powershell
.\.venv\Scripts\python.exe main.py
```

Or, after activating the virtual environment:

```powershell
python main.py
```

## Build a Windows Package

Create the distributable `.exe` and ZIP package with:

```powershell
.\build.ps1
```

Or double-click `build.bat`.

The build outputs are:

- `dist\FruitCutter\FruitCutter.exe`
- `release\FruitCutter-Windows.zip`

## Controls

- `ESC` quits the game
- `F` toggles fullscreen
- `D` toggles hand-tracking debug mode
- `P` pauses

## Testing Checklist

1. Launch the game and confirm the window opens at the configured resolution.
2. Verify the game remains responsive with and without a webcam.
3. Move your index finger in view of the camera and confirm the fingertip marker follows it.
4. Press `D` and confirm landmark debug rendering appears and disappears.
5. Press `F` and confirm fullscreen toggles correctly on Windows.
6. Press `ESC` and confirm the app closes cleanly and releases the webcam.

## Portfolio Notes

This project is a good portfolio example because it shows:

- Real-time computer vision integration
- Game loop design and state management
- Defensive handling for missing hardware
- Desktop packaging and release preparation
