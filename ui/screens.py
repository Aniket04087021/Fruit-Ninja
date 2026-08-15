from __future__ import annotations

from dataclasses import dataclass

import pygame

from ui.components import Button, TextComponent
from utils.helpers import wrap_text


@dataclass
class MenuScreen:
    title: TextComponent
    high_score: TextComponent
    controls_lines: list[TextComponent]
    status: TextComponent
    start_button: Button
    quit_button: Button

    def draw(self, surface: pygame.Surface, mouse_position: tuple[int, int]) -> None:
        self.title.draw(surface)
        self.high_score.draw(surface)
        for line in self.controls_lines:
            line.draw(surface)
        self.status.draw(surface)
        self.start_button.draw(surface, mouse_position)
        self.quit_button.draw(surface, mouse_position)


@dataclass
class GameOverScreen:
    title: TextComponent
    reason: TextComponent
    stat_lines: list[TextComponent]
    restart_button: Button
    menu_button: Button

    def draw(self, surface: pygame.Surface, mouse_position: tuple[int, int]) -> None:
        self.title.draw(surface)
        self.reason.draw(surface)
        for line in self.stat_lines:
            line.draw(surface)
        self.restart_button.draw(surface, mouse_position)
        self.menu_button.draw(surface, mouse_position)
