from __future__ import annotations

from dataclasses import dataclass

import pygame

from utils.helpers import clamp


@dataclass(frozen=True)
class CollisionHit:
    intersects: bool
    segment_t: float
    closest_point: pygame.Vector2
    distance_sq: float


class CollisionSystem:
    @staticmethod
    def segment_circle_intersection(
        start: pygame.Vector2,
        end: pygame.Vector2,
        center: pygame.Vector2,
        radius: float,
    ) -> CollisionHit | None:
        segment = end - start
        segment_length_sq = segment.length_squared()
        if segment_length_sq == 0:
            distance_sq = (center - start).length_squared()
            if distance_sq <= radius * radius:
                return CollisionHit(True, 0.0, start.copy(), distance_sq)
            return None

        projection = (center - start).dot(segment) / segment_length_sq
        segment_t = clamp(projection, 0.0, 1.0)
        closest_point = start + segment * segment_t
        distance_sq = (center - closest_point).length_squared()
        if distance_sq <= radius * radius:
            return CollisionHit(True, segment_t, closest_point, distance_sq)
        return None
