from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass
class FloatingText:
    text: str
    position: pygame.Vector2
    velocity: pygame.Vector2
    color: tuple[int, int, int]
    life: float
    font: pygame.font.Font
    bold: bool = True
    age: float = 0.0
    scale: float = 1.0
    active: bool = True

    def update(self, delta_time: float) -> None:
        if not self.active:
            return

        self.age += delta_time
        self.position += self.velocity * delta_time
        self.velocity *= 0.985
        self.scale = max(0.75, 1.0 - self.age * 0.22)
        if self.age >= self.life:
            self.active = False

    def draw(self, surface: pygame.Surface, offset: tuple[float, float] = (0.0, 0.0)) -> None:
        if not self.active:
            return

        remaining = max(0.0, 1.0 - self.age / max(self.life, 1e-6))
        alpha = int(255 * remaining)
        rendered = self.font.render(self.text, True, self.color).convert_alpha()
        rendered.set_alpha(alpha)
        if self.scale != 1.0:
            width = max(1, int(rendered.get_width() * self.scale))
            height = max(1, int(rendered.get_height() * self.scale))
            rendered = pygame.transform.smoothscale(rendered, (width, height))
        rect = rendered.get_rect(center=(int(self.position.x + offset[0]), int(self.position.y + offset[1])))
        surface.blit(rendered, rect)