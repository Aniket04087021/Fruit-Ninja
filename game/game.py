from __future__ import annotations

import math
import random

import pygame

from entities.bomb import Bomb
from entities.blade import Blade
from entities.fruit import Fruit
from entities.fruit_half import FruitHalf
from game.settings import GameSettings
from game.state import GameState
from hand_tracking.hand_tracker import HandTracker
from systems.audio_manager import AudioManager
from systems.collision import CollisionSystem
from systems.difficulty_manager import DifficultyManager
from systems.effects_manager import EffectsManager
from systems.game_manager import GameManager
from systems.fruit_spawner import FruitSpawner
from systems.score_manager import ScoreManager
from systems.slicing import SlicingSystem
from ui.components import Button, ComboWidget, LivesWidget, ScoreWidget, StatWidget, TextComponent
from ui.screens import GameOverScreen, MenuScreen
from utils.helpers import draw_text, draw_vertical_gradient, load_ui_font, make_panel_rect


class Game:
    def __init__(self) -> None:
        pygame.mixer.pre_init(22050, size=-16, channels=1, buffer=512)
        pygame.init()
        pygame.font.init()
        pygame.display.set_caption("Fruit Cutter")

        self.settings = GameSettings()
        self.state = GameState.MENU
        self.running = True
        self.debug_enabled = False
        self.fullscreen_enabled = self.settings.fullscreen

        self.screen = self._create_screen(self.fullscreen_enabled)
        self._world_surface = pygame.Surface((self.settings.width, self.settings.height))
        self.clock = pygame.time.Clock()
        self.font_tiny = load_ui_font(20)
        self.font_small = load_ui_font(24)
        self.font_medium = load_ui_font(30, bold=True)
        self.font_large = load_ui_font(56, bold=True)
        self.font_hero = load_ui_font(72, bold=True)
        self.font_button = load_ui_font(30, bold=True)

        self.audio = AudioManager(self.settings)
        self.effects = EffectsManager(self.settings, self.font_medium, self.font_large)
        self.hand_tracker = HandTracker(self.settings)
        self.blade = Blade(self.settings)
        self.fruits: list[Fruit] = []
        self.bombs: list[Bomb] = []
        self.fruit_halves: list[FruitHalf] = []
        self.fruit_spawner = FruitSpawner(self.settings, self.settings.width, self.settings.height)
        self.score_manager = ScoreManager(self.settings)
        self.difficulty_manager = DifficultyManager(self.settings)
        self.game_manager = GameManager(self.settings, self.score_manager, self.difficulty_manager)
        self.slicing_system = SlicingSystem(self.settings)
        self.current_time = pygame.time.get_ticks() / 1000.0
        self.hand_tracker.start(self.current_time)
        self._fireflies = self._create_fireflies()
        self._background_surface = self._build_background_surface()

        ui = self.settings.ui
        self.score_widget = ScoreWidget(
            lambda: str(self.score_manager.score),
            ui.hud_score_pos,
            self.font_medium,
            self.settings.accent_soft_color,
        )
        self.lives_widget = LivesWidget(
            lambda: str(self.game_manager.lives),
            ui.hud_lives_pos,
            self.font_small,
            self.settings.success_color,
        )
        self.combo_widget = ComboWidget(
            lambda: str(self.score_manager.current_combo),
            ui.hud_combo_pos,
            self.font_medium,
            self.settings.text_color,
        )
        self.level_widget = StatWidget(
            "LEVEL",
            lambda: str(self.game_manager.level),
            ui.hud_level_pos,
            self.font_medium,
            self.settings.muted_text_color,
            self.settings.text_color,
        )

        self.menu_screen = self._create_menu_screen()
        self.game_over_screen = self._create_game_over_screen()
        self.state = GameState.MENU

    def _create_fireflies(self) -> list[dict[str, float]]:
        fireflies: list[dict[str, float]] = []
        for _ in range(28):
            fireflies.append(
                {
                    "x": float(random.randint(0, self.settings.width)),
                    "y": float(random.randint(80, self.settings.height - 80)),
                    "speed": random.uniform(8.0, 22.0),
                    "phase": random.uniform(0.0, math.tau),
                    "size": random.uniform(1.5, 3.5),
                }
            )
        return fireflies

    def _create_menu_screen(self) -> MenuScreen:
        ui = self.settings.ui
        title = TextComponent(
            "FRUIT CUTTER",
            self.font_hero,
            self.settings.accent_soft_color,
            ui.menu_title_pos,
            anchor="center",
        )
        high_score = TextComponent("", self.font_medium, self.settings.text_color, ui.menu_high_score_pos, anchor="center")
        controls = [
            TextComponent(
                "Swipe your index finger to slice",
                self.font_small,
                self.settings.muted_text_color,
                ui.menu_controls_pos,
                anchor="center",
            ),
            TextComponent(
                "P pause   ·   ESC quit   ·   D debug",
                self.font_tiny,
                self.settings.muted_text_color,
                (ui.menu_controls_pos[0], ui.menu_controls_pos[1] + 34),
                anchor="center",
            ),
        ]
        status = TextComponent("", self.font_small, self.settings.accent_soft_color, ui.menu_status_pos, anchor="center")
        start_button = Button(
            pygame.Rect(*ui.menu_start_button_rect),
            "Start Game",
            self.font_button,
            self.settings.button_color,
            self.settings.button_hover_color,
            self.settings.button_text_color,
            self.settings.panel_glow_color,
        )
        quit_button = Button(
            pygame.Rect(*ui.menu_quit_button_rect),
            "Quit",
            self.font_button,
            self.settings.panel_color,
            (34, 48, 58),
            self.settings.text_color,
            self.settings.panel_border_color,
            border_width=2,
        )
        return MenuScreen(title, high_score, controls, status, start_button, quit_button)

    def _create_game_over_screen(self) -> GameOverScreen:
        ui = self.settings.ui
        title = TextComponent("GAME OVER", self.font_large, self.settings.accent_color, ui.game_over_title_pos, anchor="center")
        reason = TextComponent("", self.font_small, self.settings.muted_text_color, ui.game_over_reason_pos, anchor="center")
        stat_lines = [
            TextComponent("", self.font_medium, self.settings.text_color, (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1]), anchor="center"),
            TextComponent("", self.font_small, self.settings.muted_text_color, (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 40), anchor="center"),
            TextComponent("", self.font_small, self.settings.muted_text_color, (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 72), anchor="center"),
            TextComponent("", self.font_small, self.settings.muted_text_color, (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 104), anchor="center"),
            TextComponent("", self.font_small, self.settings.muted_text_color, (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 136), anchor="center"),
        ]
        restart_button = Button(
            pygame.Rect(*ui.game_over_restart_button_rect),
            "Play Again",
            self.font_button,
            self.settings.button_color,
            self.settings.button_hover_color,
            self.settings.button_text_color,
            self.settings.panel_glow_color,
        )
        menu_button = Button(
            pygame.Rect(*ui.game_over_menu_button_rect),
            "Main Menu",
            self.font_button,
            self.settings.panel_color,
            (34, 48, 58),
            self.settings.text_color,
            self.settings.panel_border_color,
            border_width=2,
        )
        return GameOverScreen(title, reason, stat_lines, restart_button, menu_button)

    def _create_screen(self, fullscreen: bool) -> pygame.Surface:
        flags = pygame.DOUBLEBUF | pygame.HWSURFACE
        if fullscreen:
            flags |= pygame.FULLSCREEN
        vsync = 1 if self.settings.use_vsync else 0
        try:
            return pygame.display.set_mode((self.settings.width, self.settings.height), flags, vsync=vsync)
        except TypeError:
            return pygame.display.set_mode((self.settings.width, self.settings.height), flags)

    def _toggle_fullscreen(self) -> None:
        self.fullscreen_enabled = not self.fullscreen_enabled
        self.screen = self._create_screen(self.fullscreen_enabled)
        self._world_surface = pygame.Surface((self.settings.width, self.settings.height))
        self._background_surface = self._build_background_surface()

    def _build_background_surface(self) -> pygame.Surface:
        width, height = self.settings.width, self.settings.height
        surface = pygame.Surface((width, height))
        mid_rect = pygame.Rect(0, 0, width, int(height * 0.62))
        bottom_rect = pygame.Rect(0, mid_rect.bottom - 1, width, height - mid_rect.height + 1)
        draw_vertical_gradient(
            surface,
            self.settings.background_top_color,
            self.settings.background_mid_color,
            mid_rect,
        )
        draw_vertical_gradient(
            surface,
            self.settings.background_mid_color,
            self.settings.background_bottom_color,
            bottom_rect,
        )

        ground_y = height - 54
        pygame.draw.ellipse(surface, self.settings.ground_color, pygame.Rect(-120, ground_y, width + 240, 140))
        pygame.draw.ellipse(surface, (22, 56, 46), pygame.Rect(int(width * 0.15), ground_y + 8, int(width * 0.35), 90))
        pygame.draw.ellipse(surface, (16, 42, 34), pygame.Rect(int(width * 0.55), ground_y + 4, int(width * 0.4), 100))

        glow = pygame.Surface((420, 220), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (*self.settings.accent_soft_color, 28), glow.get_rect())
        surface.blit(glow, (width // 2 - 210, 40))
        return surface

    def _reset_round_entities(self) -> None:
        self.fruits.clear()
        self.bombs.clear()
        self.fruit_halves.clear()
        self.blade.reset()
        self.fruit_spawner.reset()
        self.effects.reset()

    def _start_game(self) -> None:
        self._reset_round_entities()
        self.game_manager.start_game(self.current_time)
        self.state = self.game_manager.state
        self.audio.play_start()

    def _return_to_menu(self) -> None:
        self._reset_round_entities()
        self.game_manager.return_to_menu()
        self.state = self.game_manager.state
        self.audio.play_button()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.state = GameState.QUITTING
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                    self.state = GameState.QUITTING
                elif event.key == pygame.K_f:
                    self._toggle_fullscreen()
                elif event.key == pygame.K_d:
                    self.debug_enabled = not self.debug_enabled
                    self.hand_tracker.set_debug_mode(self.debug_enabled)
                elif event.key == pygame.K_p:
                    if self.state in (GameState.PLAYING, GameState.PAUSED):
                        self.game_manager.toggle_pause()
                        self.state = self.game_manager.state
                elif event.key == pygame.K_RETURN and self.state == GameState.MENU:
                    self._start_game()
                elif event.key == pygame.K_r and self.state == GameState.GAME_OVER:
                    self._start_game()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == GameState.MENU:
                    if self.menu_screen.start_button.is_clicked(event):
                        self.audio.play_button()
                        self._start_game()
                    elif self.menu_screen.quit_button.is_clicked(event):
                        self.audio.play_button()
                        self.running = False
                        self.state = GameState.QUITTING
                elif self.state == GameState.GAME_OVER:
                    if self.game_over_screen.restart_button.is_clicked(event):
                        self.audio.play_button()
                        self._start_game()
                    elif self.game_over_screen.menu_button.is_clicked(event):
                        self._return_to_menu()

    def update(self, delta_time: float) -> None:
        self.current_time = pygame.time.get_ticks() / 1000.0
        self.hand_tracker.update(self.current_time)
        self._update_fireflies(delta_time)
        self.effects.update(delta_time)

        if self.state != GameState.PLAYING:
            return

        self.game_manager.update(self.current_time)
        blade_position = self._resolve_blade_position()
        if self.hand_tracker.consume_hand_reacquired():
            self.blade.reset()
        self.blade.update(blade_position, self.current_time)

        difficulty = self.game_manager.current_profile
        self.fruit_spawner.update(delta_time, self.fruits, self.bombs, difficulty)

        for bomb in self.bombs:
            bomb.update(delta_time)

        for fruit in self.fruits:
            fruit.update(delta_time)

        for fruit_half in self.fruit_halves:
            fruit_half.update(delta_time)

        hit_bomb = self._blade_hits_bomb()
        if hit_bomb is not None:
            self.effects.spawn_bomb(hit_bomb.position)
            self.audio.play_bomb()
            self.game_manager.bomb_hit()
            self.state = self.game_manager.state
            self.audio.play_game_over()
            return

        slice_results = self.slicing_system.process(self.blade, self.fruits, self.current_time)
        for slice_result in slice_results:
            points = self.game_manager.register_slice(self.current_time)
            self.fruit_halves.append(slice_result.left_half)
            self.fruit_halves.append(slice_result.right_half)
            direction = slice_result.hit.closest_point - slice_result.fruit.position
            if direction.length_squared() == 0:
                segment = self.blade.get_latest_segment()
                direction = (segment.end - segment.start) if segment is not None else pygame.Vector2(1, 0)
            self.effects.spawn_slice(
                slice_result.fruit,
                direction,
                points,
                self.score_manager.current_combo,
            )
            self.audio.play_slice(self.score_manager.current_combo)

        for fruit in self.fruits:
            if fruit.escaped and not fruit.escape_counted:
                fruit.escape_counted = True
                self.effects.spawn_miss(fruit.position)
                self.audio.play_miss()
                if self.game_manager.lose_life():
                    self.state = self.game_manager.state
                    self.audio.play_game_over()
                    break

        self.fruits = [fruit for fruit in self.fruits if fruit.active]
        self.bombs = [bomb for bomb in self.bombs if bomb.active]
        self.fruit_halves = [fruit_half for fruit_half in self.fruit_halves if fruit_half.active]

        if self.state != self.game_manager.state:
            self.state = self.game_manager.state

    def _update_fireflies(self, delta_time: float) -> None:
        for firefly in self._fireflies:
            firefly["phase"] += delta_time * 1.4
            firefly["x"] += math.sin(firefly["phase"]) * firefly["speed"] * delta_time
            firefly["y"] += math.cos(firefly["phase"] * 0.7) * firefly["speed"] * 0.45 * delta_time
            if firefly["x"] < -10:
                firefly["x"] = float(self.settings.width + 10)
            elif firefly["x"] > self.settings.width + 10:
                firefly["x"] = -10.0
            if firefly["y"] < 40:
                firefly["y"] = 40.0
            elif firefly["y"] > self.settings.height - 60:
                firefly["y"] = float(self.settings.height - 60)

    def _resolve_blade_position(self) -> tuple[int, int] | None:
        hand_point = self.hand_tracker.get_hand_position()
        if hand_point is not None:
            return hand_point

        if self.settings.prefer_hand_over_mouse and self.hand_tracker.is_camera_ready:
            return None

        return pygame.mouse.get_pos()

    def _draw_camera_preview(self) -> None:
        preview = self.hand_tracker.get_preview_surface()
        if preview is None:
            return

        margin = self.settings.camera_preview_margin
        preview_rect = preview.get_rect()
        preview_rect.bottomright = (
            self.settings.width - margin,
            self.settings.height - margin,
        )
        border_rect = preview_rect.inflate(10, 10)
        pygame.draw.rect(self.screen, self.settings.panel_color, border_rect, border_radius=12)
        pygame.draw.rect(self.screen, self.settings.panel_border_color, border_rect, width=2, border_radius=12)
        self.screen.blit(preview, preview_rect)

        tracking = self.hand_tracker.get_hand_position() is not None
        label = "Hand locked" if tracking else "Show your hand"
        color = self.settings.success_color if tracking else self.settings.accent_soft_color
        draw_text(
            self.screen,
            self.font_tiny,
            label,
            (preview_rect.centerx, preview_rect.top - 16),
            color,
            anchor="center",
            shadow=True,
        )

    def _blade_hits_bomb(self) -> Bomb | None:
        segment = self.blade.get_latest_segment()
        if segment is None:
            return None

        for bomb in self.bombs:
            if not bomb.active:
                continue
            hit = CollisionSystem.segment_circle_intersection(segment.start, segment.end, bomb.position, bomb.radius)
            if hit is not None:
                bomb.active = False
                return bomb
        return None

    def draw_background(self, target: pygame.Surface | None = None) -> None:
        surface = target or self.screen
        surface.blit(self._background_surface, (0, 0))

        for firefly in self._fireflies:
            pulse = 0.45 + 0.55 * abs(math.sin(firefly["phase"]))
            size = max(1, int(firefly["size"] * pulse))
            color = (
                int(255 * pulse),
                int(210 * pulse),
                int(110 * pulse),
            )
            pygame.draw.circle(surface, color, (int(firefly["x"]), int(firefly["y"])), size)

    def _draw_panel(self, rect: pygame.Rect) -> None:
        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(overlay, (*self.settings.panel_color, 210), overlay.get_rect(), border_radius=24)
        pygame.draw.rect(overlay, (*self.settings.panel_border_color, 220), overlay.get_rect(), width=2, border_radius=24)
        self.screen.blit(overlay, rect.topleft)
        # Accent top edge
        pygame.draw.line(
            self.screen,
            self.settings.panel_glow_color,
            (rect.left + 28, rect.top + 3),
            (rect.right - 28, rect.top + 3),
            3,
        )

    def draw_hud(self) -> None:
        ui = self.settings.ui
        bar_rect = pygame.Rect(0, 0, self.settings.width, ui.hud_bar_height)
        bar = pygame.Surface(bar_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(bar, (*self.settings.panel_color, 180), bar.get_rect())
        pygame.draw.line(bar, (*self.settings.panel_border_color, 200), (0, bar_rect.height - 1), (bar_rect.width, bar_rect.height - 1), 2)
        self.screen.blit(bar, (0, 0))

        self.score_widget.draw(self.screen)
        self.lives_widget.draw(self.screen)
        self.combo_widget.draw(self.screen)
        self.level_widget.draw(self.screen)

        hand_point = self.hand_tracker.get_hand_position()
        if hand_point is not None:
            tracking_label = "HAND"
            tracking_color = self.settings.success_color
        elif self.hand_tracker.is_camera_ready:
            tracking_label = "FIND HAND"
            tracking_color = self.settings.accent_soft_color
        else:
            tracking_label = "MOUSE"
            tracking_color = self.settings.muted_text_color

        draw_text(
            self.screen,
            self.font_medium,
            tracking_label,
            ui.hud_control_pos,
            tracking_color,
            shadow=True,
        )

        if self.debug_enabled:
            draw_text(
                self.screen,
                self.font_tiny,
                f"Fruits {len(self.fruits)}  Bombs {len(self.bombs)}  FPS {int(self.clock.get_fps())}",
                (ui.hud_control_pos[0], ui.hud_control_pos[1] + 28),
                self.settings.debug_color,
            )

    def draw_menu(self) -> None:
        ui = self.settings.ui
        panel_rect = make_panel_rect(*ui.menu_panel_rect)
        self._draw_panel(panel_rect)

        draw_text(
            self.screen,
            self.font_small,
            "Slice fruit with hand gestures",
            ui.menu_tagline_pos,
            self.settings.muted_text_color,
            anchor="center",
            shadow=True,
        )

        status_message = (
            self.hand_tracker.get_error_message()
            if not self.hand_tracker.is_camera_ready
            else "Camera ready — raise your hand"
        )
        self.menu_screen.high_score.text = f"Best Score  {self.score_manager.high_score}"
        self.menu_screen.status.text = status_message
        self.menu_screen.draw(self.screen, pygame.mouse.get_pos())
        self._draw_camera_preview()

    def draw_game_over(self) -> None:
        ui = self.settings.ui
        panel_rect = make_panel_rect(*ui.game_over_panel_rect)
        self._draw_panel(panel_rect)

        self.game_over_screen.reason.text = self.game_manager.game_over_reason
        self.game_over_screen.stat_lines = [
            TextComponent(
                f"Score  {self.score_manager.score}",
                self.font_medium,
                self.settings.accent_soft_color,
                (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1]),
                anchor="center",
            ),
            TextComponent(
                f"Best  {self.score_manager.high_score}",
                self.font_small,
                self.settings.muted_text_color,
                (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 40),
                anchor="center",
            ),
            TextComponent(
                f"Fruits sliced  {self.score_manager.fruits_sliced}",
                self.font_small,
                self.settings.muted_text_color,
                (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 72),
                anchor="center",
            ),
            TextComponent(
                f"Best combo  {self.score_manager.best_combo}",
                self.font_small,
                self.settings.muted_text_color,
                (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 104),
                anchor="center",
            ),
            TextComponent(
                f"Level  {self.game_manager.level}",
                self.font_small,
                self.settings.muted_text_color,
                (ui.game_over_stats_pos[0], ui.game_over_stats_pos[1] + 136),
                anchor="center",
            ),
        ]
        self.game_over_screen.draw(self.screen, pygame.mouse.get_pos())

    def draw_debug_overlays(self) -> None:
        segment = self.blade.get_latest_segment()
        if segment is not None:
            pygame.draw.line(self.screen, self.settings.blade_collision_color, segment.start, segment.end, self.settings.blade_collision_thickness)

        for fruit in self.fruits:
            pygame.draw.circle(self.screen, self.settings.blade_collision_color, (int(fruit.position.x), int(fruit.position.y)), fruit.radius, 1)

        for bomb in self.bombs:
            pygame.draw.circle(self.screen, self.settings.blade_collision_color, (int(bomb.position.x), int(bomb.position.y)), bomb.radius, 1)

    def render(self, current_time: float) -> None:
        shake = self.effects.get_shake_offset() if self.settings.effects.enable_screen_shake else (0.0, 0.0)

        if self.state in (GameState.PLAYING, GameState.PAUSED):
            world = self._world_surface
            self.draw_background(world)

            for fruit in self.fruits:
                fruit.draw(world)

            for bomb in self.bombs:
                bomb.draw(world)

            for fruit_half in self.fruit_halves:
                fruit_half.draw(world)

            self.blade.draw(world, current_time)
            self.effects.draw(world)

            fingertip = self.blade.get_current_position()
            if fingertip is not None:
                pygame.draw.circle(world, self.settings.blade_highlight_color, fingertip, 5)
                pygame.draw.circle(
                    world,
                    self.settings.accent_color,
                    fingertip,
                    self.settings.cursor_radius,
                    self.settings.cursor_outline_width,
                )

            if self.debug_enabled:
                segment = self.blade.get_latest_segment()
                if segment is not None:
                    pygame.draw.line(world, self.settings.blade_collision_color, segment.start, segment.end, self.settings.blade_collision_thickness)
                for fruit in self.fruits:
                    pygame.draw.circle(world, self.settings.blade_collision_color, (int(fruit.position.x), int(fruit.position.y)), fruit.radius, 1)
                for bomb in self.bombs:
                    pygame.draw.circle(world, self.settings.blade_collision_color, (int(bomb.position.x), int(bomb.position.y)), bomb.radius, 1)

            self.screen.blit(world, (int(shake[0]), int(shake[1])))
            self.draw_hud()
            self._draw_camera_preview()

            if self.debug_enabled:
                self.hand_tracker.draw_debug(self.screen)

            if self.state == GameState.PAUSED:
                dim = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
                dim.fill((0, 0, 0, 120))
                self.screen.blit(dim, (0, 0))
                draw_text(
                    self.screen,
                    self.font_large,
                    "PAUSED",
                    (self.settings.width // 2, self.settings.height // 2),
                    self.settings.text_color,
                    anchor="center",
                    shadow=True,
                )
        elif self.state == GameState.GAME_OVER:
            self.draw_background()
            self.effects.draw(self.screen, shake)
            self.draw_game_over()
        else:
            self.draw_background()
            self.draw_menu()

        if self.state not in (GameState.GAME_OVER, GameState.MENU) and not self.hand_tracker.is_camera_ready:
            draw_text(
                self.screen,
                self.font_tiny,
                "Webcam unavailable — mouse fallback active",
                (self.settings.hud_padding, self.screen.get_height() - 28),
                self.settings.accent_soft_color,
                shadow=True,
            )

        pygame.display.flip()

    def run(self) -> None:
        try:
            while self.running:
                raw_delta = self.clock.tick(self.settings.target_fps) / 1000.0
                delta_time = min(raw_delta, self.settings.max_frame_delta)
                current_time = pygame.time.get_ticks() / 1000.0
                self.handle_events()
                self.update(delta_time)
                self.render(current_time)
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        self.audio.shutdown()
        self.hand_tracker.release()
        pygame.quit()
