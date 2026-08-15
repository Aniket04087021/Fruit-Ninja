from __future__ import annotations

import random

import pygame

from entities.floating_text import FloatingText
from entities.fruit import Fruit
from game.settings import GameSettings
from systems.particle_system import ParticleSystem


class EffectsManager:
    def __init__(self, settings: GameSettings, font: pygame.font.Font, combo_font: pygame.font.Font) -> None:
        self.settings = settings
        self.font = font
        self.combo_font = combo_font
        self.particles = ParticleSystem(settings)
        self.floating_texts: list[FloatingText] = []
        self.shake_time = 0.0
        self.shake_magnitude = 0.0
        self.flash_time = 0.0
        self.flash_color = (255, 255, 255)
        self.flash_alpha = 0
        self.slash_arcs: list[dict[str, object]] = []

    def reset(self) -> None:
        self.particles.particles.clear()
        self.floating_texts.clear()
        self.slash_arcs.clear()
        self.shake_time = 0.0
        self.shake_magnitude = 0.0
        self.flash_time = 0.0
        self.flash_alpha = 0

    def spawn_slice(self, fruit: Fruit, direction: pygame.Vector2, points: int, combo: int) -> None:
        color = Fruit.COLOR_MAP.get(fruit.fruit_type, self.settings.accent_color)
        self.particles.spawn_slice_burst(fruit.position, direction, color)
        self.particles.spawn_impact(fruit.position, self.settings.blade_highlight_color)
        self.floating_texts.append(
            FloatingText(
                text=f"+{points}",
                position=pygame.Vector2(fruit.position.x, fruit.position.y - 20),
                velocity=pygame.Vector2(random.uniform(-20, 20), -120),
                color=self.settings.accent_soft_color,
                life=0.85,
                font=self.font,
            )
        )
        if combo >= 3:
            self.floating_texts.append(
                FloatingText(
                    text=f"COMBO x{combo}",
                    position=pygame.Vector2(fruit.position.x, fruit.position.y - 55),
                    velocity=pygame.Vector2(0, -90),
                    color=self.settings.success_color,
                    life=0.95,
                    font=self.combo_font,
                )
            )
        self.slash_arcs.append(
            {
                "start": pygame.Vector2(fruit.position) - direction * fruit.radius,
                "end": pygame.Vector2(fruit.position) + direction * fruit.radius,
                "age": 0.0,
                "life": 0.18,
            }
        )
        self.trigger_shake(0.08, 4.0)
        self.trigger_flash(self.settings.blade_highlight_color, 0.08, 55)

    def spawn_bomb(self, position: pygame.Vector2) -> None:
        self.particles.spawn_bomb_explosion(position)
        self.trigger_shake(0.45, 16.0)
        self.trigger_flash(self.settings.danger_color, 0.35, 160)

    def spawn_miss(self, position: pygame.Vector2 | None = None) -> None:
        self.trigger_shake(0.16, 7.0)
        self.trigger_flash(self.settings.danger_color, 0.18, 90)
        if position is not None:
            self.floating_texts.append(
                FloatingText(
                    text="MISS",
                    position=pygame.Vector2(position.x, position.y - 10),
                    velocity=pygame.Vector2(0, -70),
                    color=self.settings.danger_color,
                    life=0.7,
                    font=self.font,
                )
            )

    def trigger_shake(self, duration: float, magnitude: float) -> None:
        self.shake_time = max(self.shake_time, duration)
        self.shake_magnitude = max(self.shake_magnitude, magnitude)

    def trigger_flash(self, color: tuple[int, int, int], duration: float, alpha: int) -> None:
        self.flash_color = color
        self.flash_time = max(self.flash_time, duration)
        self.flash_alpha = max(self.flash_alpha, alpha)

    def get_shake_offset(self) -> tuple[float, float]:
        if self.shake_time <= 0:
            return (0.0, 0.0)
        strength = self.shake_magnitude * (self.shake_time / max(self.settings.effects.shake_decay, 1e-6))
        return (random.uniform(-strength, strength), random.uniform(-strength, strength))

    def update(self, delta_time: float) -> None:
        self.particles.update(delta_time)
        for text in self.floating_texts:
            text.update(delta_time)
        self.floating_texts = [text for text in self.floating_texts if text.active]

        alive_arcs: list[dict[str, object]] = []
        for arc in self.slash_arcs:
            arc["age"] = float(arc["age"]) + delta_time
            if float(arc["age"]) < float(arc["life"]):
                alive_arcs.append(arc)
        self.slash_arcs = alive_arcs

        if self.shake_time > 0:
            self.shake_time = max(0.0, self.shake_time - delta_time)
            if self.shake_time <= 0:
                self.shake_magnitude = 0.0

        if self.flash_time > 0:
            self.flash_time = max(0.0, self.flash_time - delta_time)
            if self.flash_time <= 0:
                self.flash_alpha = 0

    def draw(self, surface: pygame.Surface, offset: tuple[float, float] = (0.0, 0.0)) -> None:
        self.particles.draw(surface, offset)

        if self.slash_arcs:
            overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            ox, oy = offset
            for arc in self.slash_arcs:
                age_ratio = 1.0 - float(arc["age"]) / max(float(arc["life"]), 1e-6)
                alpha = int(220 * age_ratio)
                start = arc["start"]
                end = arc["end"]
                assert isinstance(start, pygame.Vector2)
                assert isinstance(end, pygame.Vector2)
                pygame.draw.line(
                    overlay,
                    (*self.settings.blade_highlight_color, alpha),
                    (int(start.x + ox), int(start.y + oy)),
                    (int(end.x + ox), int(end.y + oy)),
                    max(2, int(8 * age_ratio)),
                )
            surface.blit(overlay, (0, 0))

        for text in self.floating_texts:
            text.draw(surface, offset)

        if self.flash_alpha > 0 and self.flash_time > 0:
            flash = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            alpha = int(self.flash_alpha * (self.flash_time / max(self.settings.effects.flash_decay, 1e-6)))
            flash.fill((*self.flash_color, max(0, min(180, alpha))))
            surface.blit(flash, (0, 0))
