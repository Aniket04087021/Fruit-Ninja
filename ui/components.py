from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pygame

from utils.helpers import draw_text


@dataclass
class TextComponent:
    text: str
    font: pygame.font.Font
    color: tuple[int, int, int]
    position: tuple[int, int]
    anchor: str = "topleft"

    def draw(self, surface: pygame.Surface) -> pygame.Rect:
        return draw_text(
            surface,
            self.font,
            self.text,
            self.position,
            self.color,
            anchor=self.anchor,
            shadow=True,
        )


@dataclass
class Button:
    rect: pygame.Rect
    text: str
    font: pygame.font.Font
    fill_color: tuple[int, int, int]
    hover_color: tuple[int, int, int]
    text_color: tuple[int, int, int]
    border_color: tuple[int, int, int]
    border_width: int = 0
    radius: int = 18

    def draw(self, surface: pygame.Surface, mouse_position: tuple[int, int]) -> None:
        hovering = self.rect.collidepoint(mouse_position)
        color = self.hover_color if hovering else self.fill_color

        shadow_rect = self.rect.move(0, 4)
        pygame.draw.rect(surface, (0, 0, 0, 80), shadow_rect, border_radius=self.radius)
        pygame.draw.rect(surface, color, self.rect, border_radius=self.radius)
        if self.border_width > 0:
            pygame.draw.rect(surface, self.border_color, self.rect, width=self.border_width, border_radius=self.radius)

        # Soft top highlight
        highlight = pygame.Surface((self.rect.width, max(8, self.rect.height // 2)), pygame.SRCALPHA)
        pygame.draw.rect(
            highlight,
            (255, 255, 255, 35),
            highlight.get_rect(),
            border_radius=self.radius,
        )
        surface.blit(highlight, self.rect.topleft)

        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


@dataclass
class StatWidget:
    label: str
    value_provider: Callable[[], str]
    position: tuple[int, int]
    font: pygame.font.Font
    label_color: tuple[int, int, int]
    value_color: tuple[int, int, int]

    def draw(self, surface: pygame.Surface) -> None:
        draw_text(
            surface,
            self.font,
            f"{self.label}  {self.value_provider()}",
            self.position,
            self.value_color,
            shadow=True,
        )


class ScoreWidget(StatWidget):
    def __init__(
        self,
        value_provider: Callable[[], str],
        position: tuple[int, int],
        font: pygame.font.Font,
        color: tuple[int, int, int],
    ) -> None:
        super().__init__("SCORE", value_provider, position, font, color, color)


class LivesWidget(StatWidget):
    def __init__(
        self,
        value_provider: Callable[[], str],
        position: tuple[int, int],
        font: pygame.font.Font,
        color: tuple[int, int, int],
    ) -> None:
        super().__init__("LIVES", value_provider, position, font, color, color)


class ComboWidget(StatWidget):
    def __init__(
        self,
        value_provider: Callable[[], str],
        position: tuple[int, int],
        font: pygame.font.Font,
        color: tuple[int, int, int],
    ) -> None:
        super().__init__("COMBO", value_provider, position, font, color, color)
