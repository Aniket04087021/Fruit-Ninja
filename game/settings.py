from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from utils.paths import resource_path, writable_path


@dataclass(frozen=True)
class AudioSettings:
    sound_directory: Path = field(default_factory=lambda: resource_path("assets", "sounds"))
    master_volume: float = 0.85
    slice_sound: Path = field(default_factory=lambda: resource_path("assets", "sounds", "slice.wav"))
    combo_sound: Path = field(default_factory=lambda: resource_path("assets", "sounds", "combo.wav"))
    bomb_sound: Path = field(default_factory=lambda: resource_path("assets", "sounds", "bomb.wav"))
    button_click_sound: Path = field(default_factory=lambda: resource_path("assets", "sounds", "button.wav"))
    game_over_sound: Path = field(default_factory=lambda: resource_path("assets", "sounds", "game_over.wav"))
    background_music: Path = field(default_factory=lambda: resource_path("assets", "sounds", "music.ogg"))


@dataclass(frozen=True)
class EffectsSettings:
    particle_max_count: int = 220
    shake_decay: float = 0.45
    flash_decay: float = 0.35
    enable_screen_shake: bool = True


@dataclass(frozen=True)
class UILayout:
    menu_panel_rect: tuple[int, int, int, int] = (340, 70, 600, 580)
    menu_title_pos: tuple[int, int] = (640, 130)
    menu_tagline_pos: tuple[int, int] = (640, 195)
    menu_high_score_pos: tuple[int, int] = (640, 250)
    menu_controls_pos: tuple[int, int] = (640, 310)
    menu_status_pos: tuple[int, int] = (640, 400)
    menu_start_button_rect: tuple[int, int, int, int] = (465, 450, 350, 58)
    menu_quit_button_rect: tuple[int, int, int, int] = (465, 530, 350, 52)

    hud_bar_height: int = 78
    hud_padding: int = 22
    hud_score_pos: tuple[int, int] = (28, 18)
    hud_lives_pos: tuple[int, int] = (28, 48)
    hud_combo_pos: tuple[int, int] = (280, 28)
    hud_level_pos: tuple[int, int] = (480, 28)
    hud_control_pos: tuple[int, int] = (680, 28)

    game_over_panel_rect: tuple[int, int, int, int] = (340, 80, 600, 560)
    game_over_title_pos: tuple[int, int] = (640, 140)
    game_over_reason_pos: tuple[int, int] = (640, 200)
    game_over_stats_pos: tuple[int, int] = (640, 260)
    game_over_restart_button_rect: tuple[int, int, int, int] = (465, 430, 350, 58)
    game_over_menu_button_rect: tuple[int, int, int, int] = (465, 510, 350, 52)


@dataclass(frozen=True)
class GameSettings:
    title: str = "Fruit Cutter"
    width: int = 1280
    height: int = 720
    target_fps: int = 60
    max_frame_delta: float = 0.05
    use_vsync: bool = True
    fullscreen: bool = False
    starting_lives: int = 3
    fruit_sprite_size: int = 156
    bomb_sprite_size: int = 120

    audio: AudioSettings = AudioSettings()
    effects: EffectsSettings = EffectsSettings()

    # Night orchard palette
    background_top_color: tuple[int, int, int] = (12, 18, 32)
    background_mid_color: tuple[int, int, int] = (24, 38, 48)
    background_bottom_color: tuple[int, int, int] = (18, 48, 42)
    ground_color: tuple[int, int, int] = (14, 28, 24)
    panel_color: tuple[int, int, int] = (18, 26, 36)
    panel_border_color: tuple[int, int, int] = (72, 98, 88)
    panel_glow_color: tuple[int, int, int] = (255, 176, 72)
    text_color: tuple[int, int, int] = (245, 240, 230)
    muted_text_color: tuple[int, int, int] = (170, 186, 176)
    accent_color: tuple[int, int, int] = (255, 120, 70)
    accent_soft_color: tuple[int, int, int] = (255, 196, 110)
    success_color: tuple[int, int, int] = (110, 210, 140)
    danger_color: tuple[int, int, int] = (240, 90, 90)
    debug_color: tuple[int, int, int] = (120, 220, 210)
    button_color: tuple[int, int, int] = (255, 132, 62)
    button_hover_color: tuple[int, int, int] = (255, 158, 90)
    button_text_color: tuple[int, int, int] = (28, 18, 12)

    # Back-compat aliases used by older draw paths
    background_color: tuple[int, int, int] = (12, 18, 32)

    camera_index: int = 0
    camera_retry_interval_seconds: float = 2.0
    max_hands: int = 1
    detection_confidence: float = 0.35
    tracking_confidence: float = 0.35
    model_complexity: int = 1
    mirror_camera: bool = True
    camera_width: int = 1280
    camera_height: int = 720
    hand_landmarker_model_path: Path = field(
        default_factory=lambda: resource_path("assets", "models", "hand_landmarker.task")
    )
    hand_position_smoothing: float = 0.62
    hand_lost_hold_seconds: float = 0.45
    hand_reacquire_jump_pixels: float = 220.0
    prefer_hand_over_mouse: bool = True
    camera_preview_size: tuple[int, int] = (220, 124)
    camera_preview_margin: int = 18
    camera_preview_every_n_frames: int = 2
    camera_threaded: bool = True
    camera_process_width: int = 640
    camera_process_height: int = 360

    cursor_radius: int = 16
    cursor_outline_width: int = 3
    landmark_radius: int = 5
    landmark_line_width: int = 2

    hud_padding: int = 16
    ui: UILayout = UILayout()

    # Calmer fruit pacing — arcs peak at center / above-center
    gravity: float = 620.0
    spawn_interval_seconds: float = 1.75
    spawn_interval_min_seconds: float = 0.95
    spawn_interval_decay_per_level: float = 0.07
    minimum_launch_velocity: float = 800.0
    maximum_launch_velocity: float = 940.0
    fruit_speed_multiplier_step: float = 0.05
    fruit_size: int = 78
    fruit_peak_min_ratio: float = 0.18
    fruit_peak_max_ratio: float = 0.42
    max_active_fruits: int = 4
    max_active_fruits_cap: int = 7
    max_active_bombs: int = 2

    difficulty_level_interval_seconds: float = 35.0
    difficulty_score_interval: int = 300
    max_difficulty_level: int = 10
    bomb_spawn_probability_base: float = 0.03
    bomb_spawn_probability_step: float = 0.015
    bomb_spawn_probability_max: float = 0.14

    fruit_types: tuple[str, ...] = ("Apple", "Banana", "Watermelon", "Orange", "Pineapple")
    asset_image_directory: Path = field(default_factory=lambda: resource_path("assets", "images"))
    high_score_file: Path = field(default_factory=lambda: writable_path("high_score.txt"))

    blade_max_points: int = 24
    blade_point_spacing: float = 3.0
    blade_trail_thickness: int = 10
    blade_trail_fade_seconds: float = 0.36
    blade_min_segment_length: float = 8.0
    blade_min_slice_speed: float = 160.0
    blade_collision_thickness: int = 3
    blade_trail_color: tuple[int, int, int] = (255, 214, 120)
    blade_highlight_color: tuple[int, int, int] = (255, 255, 240)
    blade_collision_color: tuple[int, int, int] = (255, 184, 143)

    slice_cooldown_seconds: float = 0.15
    combo_window_seconds: float = 0.75
    combo_base_points: int = 10
    combo_multiplier_step: float = 0.5
    max_combo_multiplier: float = 3.0
