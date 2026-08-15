from __future__ import annotations

import random

import pygame

from entities.bomb import Bomb
from entities.fruit import Fruit
from systems.difficulty_manager import DifficultyProfile
from game.settings import GameSettings


class FruitSpawner:
    def __init__(self, settings: GameSettings, screen_width: int, screen_height: int) -> None:
        self.settings = settings
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.spawn_timer = 0.0
        self._image_cache: dict[str, pygame.Surface] = {}

    def reset(self) -> None:
        # First fruit arrives shortly after start instead of waiting a full interval.
        self.spawn_timer = self.settings.spawn_interval_seconds * 0.55

    def update(self, delta_time: float, fruits: list[Fruit], bombs: list[Bomb], difficulty: DifficultyProfile) -> None:
        self.spawn_timer += delta_time
        active_fruits = len([fruit for fruit in fruits if fruit.active])
        active_bombs = len([bomb for bomb in bombs if bomb.active])
        if active_fruits >= difficulty.max_active_fruits and active_bombs >= difficulty.max_active_bombs:
            return

        while self.spawn_timer >= difficulty.spawn_interval_seconds:
            self.spawn_timer -= difficulty.spawn_interval_seconds
            if active_fruits >= difficulty.max_active_fruits and active_bombs >= difficulty.max_active_bombs:
                break
            if active_bombs < difficulty.max_active_bombs and random.random() < difficulty.bomb_probability:
                bombs.append(self.spawn_bomb(difficulty))
                active_bombs += 1
            elif active_fruits < difficulty.max_active_fruits:
                fruits.append(self.spawn_fruit(difficulty))
                active_fruits += 1

    def spawn_fruit(self, difficulty: DifficultyProfile) -> Fruit:
        fruit_type = random.choice(self.settings.fruit_types)
        margin = self.settings.fruit_size + 40
        x_position = random.uniform(margin, self.screen_width - margin)
        launch_speed, launch_angle_radians = self._launch_for_center_peak(difficulty.fruit_speed_multiplier)
        rotation_speed = random.uniform(-140.0, 140.0)

        image = self._load_fruit_image(fruit_type)
        return Fruit.create_random(
            settings=self.settings,
            fruit_type=fruit_type,
            x_position=x_position,
            launch_speed=launch_speed,
            launch_angle_radians=launch_angle_radians,
            rotation_speed=rotation_speed,
            image=image,
        )

    def spawn_bomb(self, difficulty: DifficultyProfile) -> Bomb:
        margin = self.settings.fruit_size + 40
        x_position = random.uniform(margin, self.screen_width - margin)
        speed_scale = 0.92 + difficulty.level * 0.02
        launch_speed, launch_angle_radians = self._launch_for_center_peak(speed_scale)
        rotation_speed = random.uniform(-120.0, 120.0)
        return Bomb.create_random(
            settings=self.settings,
            x_position=x_position,
            launch_speed=launch_speed,
            launch_angle_radians=launch_angle_radians,
            rotation_speed=rotation_speed,
        )

    def _launch_for_center_peak(self, speed_multiplier: float) -> tuple[float, float]:
        """Pick launch speed/angle so the arc peaks at center or above center."""
        spawn_y = self.screen_height + self.settings.fruit_size
        peak_y = random.uniform(
            self.screen_height * self.settings.fruit_peak_min_ratio,
            self.screen_height * self.settings.fruit_peak_max_ratio,
        )
        rise = max(180.0, spawn_y - peak_y)
        # Vertical speed needed to reach the target peak under current gravity.
        required_vertical = (2.0 * self.settings.gravity * rise) ** 0.5

        # Keep launches mostly upright so fruit travels through mid/upper screen.
        launch_angle_radians = random.uniform(-1.45, -1.70)
        sin_component = abs(pygame.math.Vector2(1, 0).rotate_rad(launch_angle_radians).y)
        sin_component = max(sin_component, 0.82)

        launch_speed = (required_vertical / sin_component) * speed_multiplier
        launch_speed = max(
            self.settings.minimum_launch_velocity * speed_multiplier,
            min(self.settings.maximum_launch_velocity * speed_multiplier * 1.15, launch_speed),
        )
        return launch_speed, launch_angle_radians

    def _load_fruit_image(self, fruit_type: str) -> pygame.Surface | None:
        if fruit_type in self._image_cache:
            return self._image_cache[fruit_type]

        file_name = f"{fruit_type.lower()}.png"
        image_path = self.settings.asset_image_directory / file_name
        if image_path.exists():
            image = pygame.image.load(str(image_path)).convert_alpha()
            target_size = (self.settings.fruit_size * 2, self.settings.fruit_size * 2)
            image = pygame.transform.smoothscale(image, target_size)
            self._image_cache[fruit_type] = image
            return image

        return None
