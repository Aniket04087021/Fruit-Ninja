from __future__ import annotations

from dataclasses import dataclass

import pygame

from entities.fruit import Fruit
from game.settings import GameSettings
from systems.physics import apply_gravity, update_rotation


@dataclass
class FruitHalf:
    settings: GameSettings
    fruit_type: str
    side: str
    position: pygame.Vector2
    velocity: pygame.Vector2
    radius: int
    rotation: float = 0.0
    rotation_speed: float = 0.0
    active: bool = True
    image: pygame.Surface | None = None

    def __post_init__(self) -> None:
        if self.image is None:
            self.image = self._create_placeholder_half()

    @classmethod
    def create_from_fruit(
        cls,
        fruit: Fruit,
        side: str,
        separation_direction: pygame.Vector2,
        forward_direction: pygame.Vector2,
        outward_force: float,
        timestamp_seed: float,
        settings: GameSettings,
    ) -> "FruitHalf":
        base_image = fruit.image
        if base_image is None:
            base_image = fruit._create_placeholder_image()

        separation = separation_direction.copy()
        if separation.length_squared() == 0:
            separation = pygame.Vector2(1, 0)
        else:
            separation = separation.normalize()

        forward = forward_direction.copy()
        if forward.length_squared() == 0:
            forward = pygame.Vector2(0, -1)
        else:
            forward = forward.normalize()

        side_sign = 1.0 if side == "left" else -1.0
        position = pygame.Vector2(fruit.position) + separation * (fruit.radius * 0.18 * side_sign)
        velocity = pygame.Vector2(fruit.velocity)
        velocity += separation * outward_force * side_sign
        velocity += forward * (outward_force * 0.4)

        rotation_speed = fruit.rotation_speed + (90.0 if side == "left" else -90.0)
        image = cls._create_half_image(base_image, side)

        return cls(
            settings=settings,
            fruit_type=fruit.fruit_type,
            side=side,
            position=position,
            velocity=velocity,
            radius=fruit.radius,
            rotation=fruit.rotation + (timestamp_seed * 30.0),
            rotation_speed=rotation_speed,
            active=True,
            image=image,
        )

    def _create_placeholder_half(self) -> pygame.Surface:
        diameter = self.radius * 2
        surface = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        base = Fruit.COLOR_MAP.get(self.fruit_type, (220, 80, 80))
        cut_color = tuple(max(0, channel - 20) for channel in base)
        if self.side == "left":
            pygame.draw.circle(surface, base, (self.radius, self.radius), self.radius)
            pygame.draw.rect(surface, (0, 0, 0, 0), pygame.Rect(self.radius, 0, self.radius, diameter))
            pygame.draw.line(surface, cut_color, (self.radius, 0), (self.radius, diameter), 3)
        else:
            pygame.draw.circle(surface, base, (self.radius, self.radius), self.radius)
            pygame.draw.rect(surface, (0, 0, 0, 0), pygame.Rect(0, 0, self.radius, diameter))
            pygame.draw.line(surface, cut_color, (self.radius, 0), (self.radius, diameter), 3)
        return surface

    @staticmethod
    def _create_half_image(source_image: pygame.Surface, side: str) -> pygame.Surface:
        width, height = source_image.get_size()
        half_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        if side == "left":
            half_surface.blit(source_image, (0, 0), area=pygame.Rect(0, 0, width // 2, height))
            pygame.draw.line(half_surface, (70, 40, 20, 180), (width // 2, 0), (width // 2, height), 3)
        else:
            half_surface.blit(source_image, (width // 2, 0), area=pygame.Rect(width // 2, 0, width - width // 2, height))
            pygame.draw.line(half_surface, (70, 40, 20, 180), (width // 2, 0), (width // 2, height), 3)
        return half_surface

    def update(self, delta_time: float) -> None:
        if not self.active:
            return

        apply_gravity(self.velocity, self.settings.gravity, delta_time)
        self.position += self.velocity * delta_time
        self.rotation = update_rotation(self.rotation, self.rotation_speed, delta_time)

        if self.position.y - self.radius > self.settings.height + self.radius * 2:
            self.active = False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active or self.image is None:
            return

        rotated_image = pygame.transform.rotozoom(self.image, -self.rotation, 1.0)
        rect = rotated_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        surface.blit(rotated_image, rect)
