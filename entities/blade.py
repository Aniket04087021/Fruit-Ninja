from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import pygame

from game.settings import GameSettings
from utils.helpers import clamp


@dataclass(frozen=True)
class BladePoint:
    position: pygame.Vector2
    timestamp: float


@dataclass(frozen=True)
class BladeSegment:
    start: pygame.Vector2
    end: pygame.Vector2
    timestamp: float
    distance: float
    speed: float


class Blade:
    def __init__(self, settings: GameSettings) -> None:
        self.settings = settings
        self._points: deque[BladePoint] = deque(maxlen=settings.blade_max_points)
        self._latest_segment: BladeSegment | None = None
        self._current_position: pygame.Vector2 | None = None
        self._moving_fast = False

    def update(self, fingertip_position: tuple[int, int] | None, timestamp: float) -> None:
        self._latest_segment = None
        self._moving_fast = False

        if fingertip_position is None:
            return

        current_position = pygame.Vector2(fingertip_position)

        if not self._points:
            self._points.append(BladePoint(current_position, timestamp))
            self._current_position = current_position
            return

        previous_point = self._points[-1]
        movement = current_position - previous_point.position
        distance = movement.length()
        delta_time = max(timestamp - previous_point.timestamp, 1e-6)
        speed = distance / delta_time

        if distance >= self.settings.blade_point_spacing:
            self._points.append(BladePoint(current_position, timestamp))
        else:
            self._points[-1] = BladePoint(current_position, timestamp)

        self._current_position = current_position

        if distance >= self.settings.blade_min_segment_length and speed >= self.settings.blade_min_slice_speed:
            self._latest_segment = BladeSegment(
                start=previous_point.position,
                end=current_position,
                timestamp=timestamp,
                distance=distance,
                speed=speed,
            )
            self._moving_fast = True

    def get_current_position(self) -> tuple[int, int] | None:
        if self._current_position is None:
            return None
        return int(self._current_position.x), int(self._current_position.y)

    def get_trail_points(self) -> list[BladePoint]:
        return list(self._points)

    def get_latest_segment(self) -> BladeSegment | None:
        return self._latest_segment

    def is_moving_fast(self) -> bool:
        return self._moving_fast

    def reset(self) -> None:
        self._points.clear()
        self._latest_segment = None
        self._current_position = None
        self._moving_fast = False

    def draw(self, surface: pygame.Surface, current_time: float) -> None:
        if not self._points:
            return

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        points = list(self._points)
        fade_window = max(self.settings.blade_trail_fade_seconds, 1e-6)

        for index in range(1, len(points)):
            start_point = points[index - 1]
            end_point = points[index]
            age = current_time - end_point.timestamp
            if age > fade_window:
                continue

            age_ratio = 1.0 - clamp(age / fade_window, 0.0, 1.0)
            alpha = int(40 + 215 * age_ratio)
            width = max(2, int(self.settings.blade_trail_thickness * (0.6 + 0.4 * age_ratio)))
            color = (*self.settings.blade_trail_color, alpha)
            pygame.draw.line(overlay, color, start_point.position, end_point.position, width)

        tip_position = self._current_position or points[-1].position
        tip_alpha = 255
        pygame.draw.circle(overlay, (*self.settings.blade_highlight_color, tip_alpha), (int(tip_position.x), int(tip_position.y)), 6)
        pygame.draw.circle(overlay, (*self.settings.blade_trail_color, tip_alpha), (int(tip_position.x), int(tip_position.y)), self.settings.blade_trail_thickness // 2 + 5, 2)

        surface.blit(overlay, (0, 0))
