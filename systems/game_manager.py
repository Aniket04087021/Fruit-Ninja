from __future__ import annotations

from dataclasses import dataclass, field

from game.settings import GameSettings
from game.state import GameState
from systems.difficulty_manager import DifficultyManager, DifficultyProfile
from systems.score_manager import ScoreManager


@dataclass
class GameManager:
    settings: GameSettings
    score_manager: ScoreManager
    difficulty_manager: DifficultyManager
    state: GameState = GameState.MENU
    lives: int = field(init=False)
    level: int = 1
    game_over_reason: str = ""
    play_start_time: float = 0.0
    current_profile: DifficultyProfile = field(init=False)

    def __post_init__(self) -> None:
        self.lives = self.settings.starting_lives
        self.current_profile = self.difficulty_manager.get_profile(0.0, 0)

    def start_game(self, current_time: float) -> None:
        self.score_manager.start_new_game()
        self.lives = self.settings.starting_lives
        self.level = 1
        self.game_over_reason = ""
        self.play_start_time = current_time
        self.current_profile = self.difficulty_manager.get_profile(0.0, 0)
        self.state = GameState.PLAYING

    def restart_game(self, current_time: float) -> None:
        self.start_game(current_time)

    def return_to_menu(self) -> None:
        self.state = GameState.MENU
        self.game_over_reason = ""
        self.lives = self.settings.starting_lives
        self.level = 1
        self.current_profile = self.difficulty_manager.get_profile(0.0, 0)

    def toggle_pause(self) -> None:
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.PLAYING

    def update(self, current_time: float) -> DifficultyProfile:
        if self.state == GameState.PLAYING:
            elapsed = max(0.0, current_time - self.play_start_time)
            self.score_manager.update(current_time)
            self.current_profile = self.difficulty_manager.get_profile(elapsed, self.score_manager.score)
            self.level = self.current_profile.level
        return self.current_profile

    def register_slice(self, current_time: float) -> int:
        return self.score_manager.register_slice(current_time)

    def lose_life(self) -> bool:
        if self.state != GameState.PLAYING:
            return False

        self.lives -= 1
        if self.lives <= 0:
            self.end_game("GAME OVER")
            return True
        return False

    def bomb_hit(self) -> None:
        if self.state == GameState.PLAYING:
            self.end_game("GAME OVER — BOMB HIT")

    def end_game(self, reason: str) -> None:
        self.game_over_reason = reason
        self.score_manager.finalize_run()
        self.state = GameState.GAME_OVER
