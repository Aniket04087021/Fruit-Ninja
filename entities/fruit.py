from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

import pygame

from game.settings import GameSettings
from systems.physics import apply_gravity, update_rotation


@dataclass
class Fruit:
    settings: GameSettings
    fruit_type: str
    position: pygame.Vector2
    velocity: pygame.Vector2
    radius: int
    rotation: float = 0.0
    rotation_speed: float = 0.0
    active: bool = True
    sliced: bool = False
    slice_cooldown_until: float = 0.0
    escaped: bool = False
    escape_counted: bool = False
    image: pygame.Surface | None = None
    age: float = 0.0
    screen_image: pygame.Surface | None = field(default=None, init=False, repr=False)

    COLOR_MAP: ClassVar[dict[str, tuple[int, int, int]]] = {
        "Apple": (220, 70, 70),
        "Banana": (245, 213, 88),
        "Watermelon": (95, 186, 94),
        "Orange": (244, 148, 48),
        "Pineapple": (236, 199, 79),
    }

    def __post_init__(self) -> None:
        if self.image is None:
            self.image = self._create_placeholder_image()

    @classmethod
    def create_random(
        cls,
        settings: GameSettings,
        fruit_type: str,
        x_position: float,
        launch_speed: float,
        launch_angle_radians: float,
        rotation_speed: float,
        image: pygame.Surface | None = None,
    ) -> "Fruit":
        velocity = pygame.Vector2(
            launch_speed * pygame.math.Vector2(1, 0).rotate_rad(launch_angle_radians).x,
            -abs(launch_speed * pygame.math.Vector2(1, 0).rotate_rad(launch_angle_radians).y),
        )
        return cls(
            settings=settings,
            fruit_type=fruit_type,
            position=pygame.Vector2(x_position, settings.height + settings.fruit_size),
            velocity=velocity,
            radius=settings.fruit_size // 2,
            rotation=0.0,
            rotation_speed=rotation_speed,
            active=True,
            sliced=False,
            slice_cooldown_until=0.0,
            escaped=False,
            escape_counted=False,
            image=image,
        )

    def _create_placeholder_image(self) -> pygame.Surface:
        diameter = self.radius * 2
        surface = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        color = self.COLOR_MAP.get(self.fruit_type, (220, 80, 80))
        dark = tuple(max(0, channel - 45) for channel in color)
        light = tuple(min(255, channel + 55) for channel in color)
        center = (self.radius, self.radius)

        # Soft shadow disc
        pygame.draw.circle(surface, (*dark, 70), (self.radius + 2, self.radius + 4), self.radius)

        # Body with simple radial shading rings
        for step in range(self.radius, 0, -2):
            mix = step / max(self.radius, 1)
            shade = tuple(int(dark[i] * mix + light[i] * (1.0 - mix)) for i in range(3))
            pygame.draw.circle(surface, shade, center, step)

        # Highlight and rim
        pygame.draw.circle(
            surface,
            (255, 255, 255, 90),
            (self.radius - self.radius // 3, self.radius - self.radius // 3),
            max(4, self.radius // 3),
        )
        pygame.draw.circle(surface, (255, 255, 255, 40), center, self.radius, 3)

        if self.fruit_type == "Banana":
            pygame.draw.arc(surface, dark, pygame.Rect(6, 8, diameter - 12, diameter - 10), 0.4, 2.6, 5)
        elif self.fruit_type == "Watermelon":
            for offset in (-18, -6, 6, 18):
                pygame.draw.line(
                    surface,
                    dark,
                    (self.radius + offset, 8),
                    (self.radius + offset, diameter - 8),
                    2,
                )
        elif self.fruit_type in ("Apple", "Orange"):
            pygame.draw.rect(surface, (70, 120, 60), pygame.Rect(self.radius - 2, 4, 4, 10), border_radius=2)
            pygame.draw.ellipse(surface, (80, 160, 80), pygame.Rect(self.radius, 4, 14, 8))

        return surface

    def update(self, delta_time: float) -> None:
        if not self.active:
            return

        self.age += delta_time
        apply_gravity(self.velocity, self.settings.gravity, delta_time)
        self.position += self.velocity * delta_time
        self.rotation = update_rotation(self.rotation, self.rotation_speed, delta_time)

        if self.position.y - self.radius > self.settings.height + self.radius * 2:
            if not self.sliced:
                self.escaped = True
            self.active = False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.active:
            return

        image = self.image
        if image is None:
            return

        # Soft pop-in as fruit enters the playfield.
        scale = 0.72 + min(0.28, self.age * 2.2)
        rotated_image = pygame.transform.rotozoom(image, -self.rotation, scale)
        rect = rotated_image.get_rect(center=(int(self.position.x), int(self.position.y)))
        surface.blit(rotated_image, rect)

    def is_off_screen(self) -> bool:
        return self.position.y - self.radius > self.settings.height + self.radius * 2
