from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from game.settings import GameSettings


@dataclass
class ScoreManager:
    settings: GameSettings
    high_score_path: Path = field(init=False)
    score: int = 0
    high_score: int = 0
    fruits_sliced: int = 0
    best_combo: int = 0
    current_combo: int = 0
    current_multiplier: float = 1.0
    _last_slice_time: float | None = None

    def __post_init__(self) -> None:
        self.high_score_path = self.settings.high_score_file
        self.high_score = self._load_high_score()

    def _load_high_score(self) -> int:
        if not self.high_score_path.exists():
            return 0

        try:
            return int(self.high_score_path.read_text(encoding="utf-8").strip() or "0")
        except (OSError, ValueError):
            return 0

    def _save_high_score(self) -> None:
        try:
            self.high_score_path.write_text(f"{self.high_score}\n", encoding="utf-8")
        except OSError:
            pass

    def start_new_game(self) -> None:
        self.score = 0
        self.fruits_sliced = 0
        self.best_combo = 0
        self.current_combo = 0
        self.current_multiplier = 1.0
        self._last_slice_time = None

    def update(self, current_time: float) -> None:
        if self.current_combo > 0 and self._last_slice_time is not None:
            if current_time - self._last_slice_time > self.settings.combo_window_seconds:
                self.current_combo = 0
                self.current_multiplier = 1.0

    def register_slice(self, current_time: float) -> int:
        if self._last_slice_time is None or current_time - self._last_slice_time > self.settings.combo_window_seconds:
            self.current_combo = 0

        self.current_combo += 1
        self.fruits_sliced += 1
        self.best_combo = max(self.best_combo, self.current_combo)
        self.current_multiplier = min(
            self.settings.max_combo_multiplier,
            1.0 + (self.current_combo - 1) * self.settings.combo_multiplier_step,
        )
        points = int(round(self.settings.combo_base_points * self.current_multiplier))
        self.score += points
        self._last_slice_time = current_time
        return points

    def finalize_run(self) -> None:
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()
