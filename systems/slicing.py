from __future__ import annotations

from dataclasses import dataclass

import pygame

from entities.blade import Blade
from entities.fruit import Fruit
from entities.fruit_half import FruitHalf
from game.settings import GameSettings
from systems.collision import CollisionHit, CollisionSystem


@dataclass(frozen=True)
class SliceResult:
    fruit: Fruit
    hit: CollisionHit
    left_half: FruitHalf
    right_half: FruitHalf


class SlicingSystem:
    def __init__(self, settings: GameSettings) -> None:
        self.settings = settings

    def process(self, blade: Blade, fruits: list[Fruit], current_time: float) -> list[SliceResult]:
        segment = blade.get_latest_segment()
        if segment is None:
            return []

        start = segment.start
        end = segment.end
        segment_direction = end - start
        if segment_direction.length_squared() == 0:
            return []

        normalized_direction = segment_direction.normalize()
        perpendicular = pygame.Vector2(-normalized_direction.y, normalized_direction.x)
        if perpendicular.length_squared() == 0:
            perpendicular = pygame.Vector2(1, 0)

        collisions: list[tuple[float, Fruit, CollisionHit]] = []
        for fruit in fruits:
            if not fruit.active or fruit.sliced:
                continue
            hit = CollisionSystem.segment_circle_intersection(start, end, fruit.position, fruit.radius)
            if hit is not None:
                collisions.append((hit.segment_t, fruit, hit))

        collisions.sort(key=lambda item: item[0])

        results: list[SliceResult] = []
        for _, fruit, hit in collisions:
            if not fruit.active or fruit.sliced:
                continue

            fruit.sliced = True
            fruit.active = False
            fruit.slice_cooldown_until = current_time + self.settings.slice_cooldown_seconds

            collision_normal = fruit.position - hit.closest_point
            if collision_normal.length_squared() == 0:
                collision_normal = perpendicular.copy()
            elif collision_normal.length_squared() != 0:
                collision_normal = collision_normal.normalize()

            outward_force = max(160.0, segment_direction.length() * 0.35)
            forward_force = max(80.0, segment.speed * 0.12)

            left_half = FruitHalf.create_from_fruit(
                fruit=fruit,
                side="left",
                separation_direction=perpendicular,
                forward_direction=normalized_direction,
                outward_force=outward_force,
                timestamp_seed=current_time,
                settings=self.settings,
            )
            right_half = FruitHalf.create_from_fruit(
                fruit=fruit,
                side="right",
                separation_direction=perpendicular,
                forward_direction=normalized_direction,
                outward_force=outward_force,
                timestamp_seed=current_time,
                settings=self.settings,
            )

            left_half.velocity += collision_normal * forward_force
            right_half.velocity += collision_normal * forward_force
            results.append(SliceResult(fruit=fruit, hit=hit, left_half=left_half, right_half=right_half))

        return results
