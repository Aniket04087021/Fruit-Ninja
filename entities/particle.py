from __future__ import annotations

from dataclasses import dataclass

import pygame


@dataclass
class Particle:
    position: pygame.Vector2
    velocity: pygame.Vector2
    color: tuple[int, int, int]
    radius: float
    life: float
    gravity: float = 1200.0
    drag: float = 0.0
    rotation: float = 0.0
    rotation_speed: float = 0.0
    kind: str = "juice"
    age: float = 0.0

    def alive(self) -> bool:
        return self.age < self.life