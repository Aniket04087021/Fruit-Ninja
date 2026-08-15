from __future__ import annotations

from dataclasses import dataclass

from game.settings import GameSettings


@dataclass(frozen=True)
class DifficultyProfile:
    level: int
    spawn_interval_seconds: float
    fruit_speed_multiplier: float
    bomb_probability: float
    max_active_fruits: int
    max_active_bombs: int


class DifficultyManager:
    def __init__(self, settings: GameSettings) -> None:
        self.settings = settings

    def get_profile(self, elapsed_time: float, score: int) -> DifficultyProfile:
        time_level = int(elapsed_time // self.settings.difficulty_level_interval_seconds)
        score_level = int(score // self.settings.difficulty_score_interval)
        level = min(self.settings.max_difficulty_level, 1 + max(time_level, score_level))

        spawn_interval = max(
            self.settings.spawn_interval_min_seconds,
            self.settings.spawn_interval_seconds - (level - 1) * self.settings.spawn_interval_decay_per_level,
        )
        fruit_speed_multiplier = 1.0 + (level - 1) * self.settings.fruit_speed_multiplier_step
        bomb_probability = min(
            self.settings.bomb_spawn_probability_max,
            self.settings.bomb_spawn_probability_base + (level - 1) * self.settings.bomb_spawn_probability_step,
        )
        max_active_fruits = min(self.settings.max_active_fruits_cap, self.settings.max_active_fruits + (level - 1) // 2)
        max_active_bombs = min(self.settings.max_active_bombs, 1 + (level - 1) // 3)

        return DifficultyProfile(
            level=level,
            spawn_interval_seconds=spawn_interval,
            fruit_speed_multiplier=fruit_speed_multiplier,
            bomb_probability=bomb_probability,
            max_active_fruits=max_active_fruits,
            max_active_bombs=max_active_bombs,
        )
