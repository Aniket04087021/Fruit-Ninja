from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pygame

from game.settings import GameSettings


class SpriteFactory:
    def __init__(self, settings: GameSettings) -> None:
        self.settings = settings

    def _load_external(self, image_path: Path, target_size: tuple[int, int]) -> pygame.Surface | None:
        if not image_path.exists():
            return None
        try:
            image = pygame.image.load(str(image_path)).convert_alpha()
            return pygame.transform.smoothscale(image, target_size)
        except pygame.error:
            return None

    @lru_cache(maxsize=32)
    def fruit_sprite(self, fruit_type: str) -> pygame.Surface:
        size = self.settings.fruit_sprite_size
        target = (size, size)
        external = self._load_external(self.settings.asset_image_directory / f"{fruit_type.lower()}.png", target)
        if external is not None:
            return external
        return self._create_procedural_fruit(fruit_type, size)

    @lru_cache(maxsize=4)
    def bomb_sprite(self) -> pygame.Surface:
        size = self.settings.bomb_sprite_size
        target = (size, size)
        external = self._load_external(self.settings.asset_image_directory / "bomb.png", target)
        if external is not None:
            return external
        return self._create_procedural_bomb(size)

    def _base_surface(self, size: int) -> pygame.Surface:
        return pygame.Surface((size, size), pygame.SRCALPHA)

    def _create_procedural_fruit(self, fruit_type: str, size: int) -> pygame.Surface:
        surface = self._base_surface(size)
        if fruit_type == "Banana":
            self._draw_banana(surface)
        elif fruit_type == "Watermelon":
            self._draw_watermelon(surface)
        elif fruit_type == "Pineapple":
            self._draw_pineapple(surface)
        elif fruit_type == "Orange":
            self._draw_orange(surface)
        else:
            self._draw_apple(surface)
        pygame.draw.circle(surface, (255, 255, 255, 50), (int(size * 0.36), int(size * 0.32)), int(size * 0.13))
        return surface

    def _draw_apple(self, surface: pygame.Surface) -> None:
        size = surface.get_width()
        center = (size // 2, size // 2 + 2)
        radius = int(size * 0.28)
        pygame.draw.circle(surface, (180, 40, 40), center, radius + 2)
        pygame.draw.circle(surface, (226, 70, 70), center, radius)
        pygame.draw.rect(surface, (90, 60, 30), pygame.Rect(center[0] - 2, center[1] - radius - 10, 4, 14), border_radius=2)
        pygame.draw.ellipse(surface, (72, 143, 66), pygame.Rect(center[0] + 6, center[1] - radius - 8, 16, 10), angle=20)

    def _draw_orange(self, surface: pygame.Surface) -> None:
        size = surface.get_width()
        center = (size // 2, size // 2)
        radius = int(size * 0.29)
        pygame.draw.circle(surface, (184, 96, 18), (center[0] + 2, center[1] + 3), radius)
        pygame.draw.circle(surface, (244, 148, 50), center, radius)
        for angle in range(0, 360, 30):
            vec = pygame.Vector2(1, 0).rotate(angle)
            pygame.draw.line(surface, (255, 196, 96), center, (center[0] + int(vec.x * radius * 0.85), center[1] + int(vec.y * radius * 0.85)), 1)

    def _draw_watermelon(self, surface: pygame.Surface) -> None:
        size = surface.get_width()
        rect = pygame.Rect(size * 0.18, size * 0.18, size * 0.64, size * 0.54)
        pygame.draw.ellipse(surface, (66, 132, 54), rect.move(3, 4))
        pygame.draw.ellipse(surface, (95, 186, 94), rect)
        inner = rect.inflate(-16, -18)
        pygame.draw.ellipse(surface, (236, 79, 95), inner)
        for i in range(7):
            x = inner.x + 12 + i * inner.width // 7
            pygame.draw.circle(surface, (35, 20, 20), (x, inner.centery + (i % 2) * 5 - 3), 2)

    def _draw_pineapple(self, surface: pygame.Surface) -> None:
        size = surface.get_width()
        body = pygame.Rect(size * 0.30, size * 0.22, size * 0.40, size * 0.50)
        pygame.draw.ellipse(surface, (190, 142, 22), body.move(3, 4))
        pygame.draw.ellipse(surface, (236, 199, 74), body)
        for y in range(int(body.top) + 8, int(body.bottom), 10):
            pygame.draw.line(surface, (198, 145, 27), (body.left + 6, y), (body.right - 6, y), 2)
        for x in range(int(body.left) + 4, int(body.right), 10):
            pygame.draw.line(surface, (198, 145, 27), (x, body.top + 8), (x - 10, body.bottom - 8), 1)
            pygame.draw.line(surface, (198, 145, 27), (x, body.bottom - 8), (x + 10, body.top + 8), 1)
        leaves = [(size * 0.45, size * 0.10), (size * 0.50, size * 0.04), (size * 0.56, size * 0.10), (size * 0.51, size * 0.14)]
        pygame.draw.polygon(surface, (69, 155, 76), leaves)

    def _draw_banana(self, surface: pygame.Surface) -> None:
        size = surface.get_width()
        outer = pygame.Rect(size * 0.14, size * 0.24, size * 0.64, size * 0.28)
        inner = pygame.Rect(size * 0.20, size * 0.28, size * 0.54, size * 0.18)
        pygame.draw.arc(surface, (200, 162, 28), outer, 2.72, 5.92, 18)
        pygame.draw.arc(surface, (247, 217, 92), outer, 2.72, 5.92, 13)
        pygame.draw.arc(surface, (255, 240, 150), inner, 2.72, 5.92, 8)
        pygame.draw.circle(surface, (110, 70, 25), (int(size * 0.18), int(size * 0.34)), 4)
        pygame.draw.circle(surface, (110, 70, 25), (int(size * 0.75), int(size * 0.40)), 4)

    def _create_procedural_bomb(self, size: int) -> pygame.Surface:
        surface = self._base_surface(size)
        center = (size // 2, size // 2)
        radius = int(size * 0.34)
        pygame.draw.circle(surface, (15, 15, 18, 210), (center[0] + 2, center[1] + 4), radius)
        pygame.draw.circle(surface, (40, 40, 48), center, radius)
        pygame.draw.circle(surface, (22, 22, 26), (center[0] - 8, center[1] - 8), radius - 6)
        pygame.draw.circle(surface, (255, 95, 95), (center[0] + 6, center[1] - 8), 6)
        pygame.draw.rect(surface, (160, 160, 160), pygame.Rect(center[0] - 2, 4, 4, 14), border_radius=2)
        pygame.draw.line(surface, (255, 184, 143), (center[0] + 8, 8), (center[0] + 18, 0), 2)
        return surface