from __future__ import annotations

import pygame


def apply_gravity(velocity: pygame.Vector2, gravity: float, delta_time: float) -> None:
    velocity.y += gravity * delta_time


def update_rotation(rotation: float, rotation_speed: float, delta_time: float) -> float:
    return (rotation + rotation_speed * delta_time) % 360.0
