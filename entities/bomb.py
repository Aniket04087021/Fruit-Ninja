from __future__ import annotations

from dataclasses import dataclass

import pygame

from game.settings import GameSettings
from systems.physics import apply_gravity, update_rotation


@dataclass
class Bomb:
    settings: GameSettings
    position: pygame.Vector2
    velocity: pygame.Vector2
    radius: int
    rotation: float = 0.0
    rotation_speed: float = 0.0
    active: bool = True
    image: pygame.Surface | None = None

    def __post_init__(self) -> None:
        if self.image is None:
            self.image = self._create_placeholder_image()

    @classmethod
    def create_random(
        cls,
        settings: GameSettings,
        x_position: float,
        launch_speed: float,
        launch_angle_radians: float,
        rotation_speed: float,
        image: pygame.Surface | None = None,
    ) -> "Bomb":
        direction = pygame.Vector2(1, 0).rotate_rad(launch_angle_radians)
        velocity = pygame.Vector2(direction.x * launch_speed, -abs(direction.y * launch_speed))
        return cls(
            settings=settings,
            position=pygame.Vector2(x_position, settings.height + settings.fruit_size),
            velocity=velocity,
            radius=max(22, settings.fruit_size // 2 - 10),
            rotation=0.0,
            rotation_speed=rotation_speed,
            active=True,
            image=image,
        )

    def _create_placeholder_image(self) -> pygame.Surface:
        diameter = self.radius * 2
        surface = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        center = (self.radius, self.radius)
        pygame.draw.circle(surface, (20, 18, 22, 90), (self.radius + 2, self.radius + 4), self.radius)
        pygame.draw.circle(surface, (48, 48, 56), center, self.radius)
        pygame.draw.circle(surface, (24, 24, 30), center, self.radius - 5)
        pygame.draw.circle(surface, (70, 70, 78), (self.radius - 8, self.radius - 8), max(4, self.radius // 4))
        pygame.draw.circle(surface, (255, 90, 90), (self.radius + 6, self.radius - 8), 6)
        pygame.draw.rect(surface, (150, 150, 155), pygame.Rect(self.radius - 3, 2, 6, 14), border_radius=2)
        pygame.draw.line(surface, (255, 196, 110), (self.radius, 2), (self.radius + 8, -8), 3)
        return surface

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
