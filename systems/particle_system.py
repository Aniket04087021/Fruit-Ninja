from __future__ import annotations

import random

import pygame

from entities.particle import Particle
from game.settings import GameSettings


class ParticleSystem:
    def __init__(self, settings: GameSettings) -> None:
        self.settings = settings
        self.particles: list[Particle] = []

    def _push(self, particle: Particle) -> None:
        if len(self.particles) >= self.settings.effects.particle_max_count:
            self.particles.pop(0)
        self.particles.append(particle)

    def spawn_slice_burst(self, position: pygame.Vector2, direction: pygame.Vector2, color: tuple[int, int, int], intensity: float = 1.0) -> None:
        direction = direction.normalize() if direction.length_squared() > 0 else pygame.Vector2(0, -1)
        for _ in range(12):
            velocity = direction.rotate(random.uniform(-50, 50)) * random.uniform(180, 340)
            velocity += pygame.Vector2(random.uniform(-80, 80), random.uniform(-160, 30))
            self._push(Particle(position=pygame.Vector2(position), velocity=velocity, color=color, radius=random.uniform(2.4, 4.6), life=random.uniform(0.28, 0.52), gravity=self.settings.gravity * 0.55, drag=0.18, rotation=random.uniform(0, 360), rotation_speed=random.uniform(-340, 340), kind="juice"))

        for _ in range(6):
            velocity = direction.rotate(random.uniform(-115, 115)) * random.uniform(100, 190)
            velocity += pygame.Vector2(random.uniform(-50, 50), random.uniform(-120, 80))
            self._push(Particle(position=pygame.Vector2(position), velocity=velocity, color=tuple(max(0, c - 20) for c in color), radius=random.uniform(1.6, 2.8), life=random.uniform(0.40, 0.70), gravity=self.settings.gravity * 0.6, drag=0.06, rotation=random.uniform(0, 360), rotation_speed=random.uniform(-500, 500), kind="fragment"))

    def spawn_bomb_explosion(self, position: pygame.Vector2) -> None:
        for _ in range(34):
            velocity = pygame.Vector2(1, 0).rotate(random.uniform(0, 360)) * random.uniform(160, 420)
            velocity.y -= random.uniform(20, 180)
            color = random.choice([(255, 184, 143), (255, 102, 80), (255, 242, 135), (200, 70, 70)])
            self._push(Particle(position=pygame.Vector2(position), velocity=velocity, color=color, radius=random.uniform(2.0, 5.4), life=random.uniform(0.32, 0.82), gravity=self.settings.gravity * 0.7, drag=0.08, rotation=random.uniform(0, 360), rotation_speed=random.uniform(-360, 360), kind="spark"))

    def spawn_impact(self, position: pygame.Vector2, color: tuple[int, int, int]) -> None:
        for _ in range(4):
            velocity = pygame.Vector2(1, 0).rotate(random.uniform(-40, 40)) * random.uniform(80, 160)
            self._push(Particle(position=pygame.Vector2(position), velocity=velocity, color=color, radius=random.uniform(3.0, 5.0), life=random.uniform(0.10, 0.18), gravity=0.0, drag=0.0, rotation=0.0, rotation_speed=0.0, kind="spark"))

    def update(self, delta_time: float) -> None:
        alive: list[Particle] = []
        for particle in self.particles:
            particle.age += delta_time
            if particle.age >= particle.life:
                continue
            particle.velocity.y += particle.gravity * delta_time
            if particle.drag > 0:
                particle.velocity *= max(0.0, 1.0 - particle.drag * delta_time)
            particle.position += particle.velocity * delta_time
            particle.rotation += particle.rotation_speed * delta_time
            alive.append(particle)
        self.particles = alive

    def draw(self, surface: pygame.Surface, offset: tuple[float, float] = (0.0, 0.0)) -> None:
        if not self.particles:
            return

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        ox, oy = offset
        for particle in self.particles:
            remaining = max(0.0, 1.0 - particle.age / max(particle.life, 1e-6))
            alpha = int(255 * remaining)
            x = int(particle.position.x + ox)
            y = int(particle.position.y + oy)
            color = (*particle.color, alpha)

            if particle.kind == "spark":
                end = (x + int(particle.velocity.x * 0.03), y + int(particle.velocity.y * 0.03))
                pygame.draw.line(overlay, color, (x, y), end, 2)
                pygame.draw.circle(overlay, color, (x, y), max(1, int(particle.radius)))
            elif particle.kind == "fragment":
                fragment = pygame.Surface((max(2, int(particle.radius * 2.2)), max(2, int(particle.radius * 1.1))), pygame.SRCALPHA)
                pygame.draw.ellipse(fragment, color, fragment.get_rect())
                rotated = pygame.transform.rotozoom(fragment, -particle.rotation, 1.0)
                overlay.blit(rotated, rotated.get_rect(center=(x, y)))
            else:
                pygame.draw.circle(overlay, color, (x, y), max(1, int(particle.radius)))

        surface.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)