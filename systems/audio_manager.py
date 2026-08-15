from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pygame

from game.settings import GameSettings


@dataclass(frozen=True)
class GeneratedTone:
    name: str
    samples: np.ndarray


class AudioManager:
    def __init__(self, settings: GameSettings) -> None:
        self.settings = settings
        self.enabled = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self._sample_rate = 22050
        self._channels = 1
        self._initialize()

    def _initialize(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=self._sample_rate, size=-16, channels=1, buffer=512)
            init_info = pygame.mixer.get_init()
            if init_info is not None:
                self._sample_rate = init_info[0]
                self._channels = init_info[2]
            self.enabled = True
        except pygame.error:
            self.enabled = False
            return

        sound_dir = self.settings.audio.sound_directory
        sound_dir.mkdir(parents=True, exist_ok=True)

        generators = {
            "slice": self._generate_slice,
            "combo": self._generate_combo,
            "bomb": self._generate_bomb,
            "miss": self._generate_miss,
            "button": self._generate_button,
            "game_over": self._generate_game_over,
            "start": self._generate_start,
        }

        for key, generator in generators.items():
            path = sound_dir / f"{key}.wav"
            sound = self._load_sound(path)
            if sound is None:
                samples = generator()
                sound = self._sound_from_samples(samples)
                self._save_wav(path, samples)
            if sound is not None:
                self.sounds[key] = sound

    def _load_sound(self, path: Path) -> pygame.mixer.Sound | None:
        if not path.exists() or not self.enabled:
            return None
        try:
            return pygame.mixer.Sound(str(path))
        except pygame.error:
            return None

    def _to_mixer_array(self, samples: np.ndarray) -> np.ndarray:
        clipped = np.clip(samples, -1.0, 1.0)
        mono = (clipped * 32767.0).astype(np.int16)
        if getattr(self, "_channels", 1) <= 1:
            return mono
        return np.column_stack((mono, mono))

    def _sound_from_samples(self, samples: np.ndarray) -> pygame.mixer.Sound | None:
        if not self.enabled:
            return None
        try:
            return pygame.sndarray.make_sound(self._to_mixer_array(samples))
        except pygame.error:
            return None

    def _save_wav(self, path: Path, samples: np.ndarray) -> None:
        try:
            import wave

            clipped = np.clip(samples, -1.0, 1.0)
            audio = (clipped * 32767.0).astype(np.int16)
            with wave.open(str(path), "wb") as handle:
                handle.setnchannels(1)
                handle.setsampwidth(2)
                handle.setframerate(self._sample_rate)
                handle.writeframes(audio.tobytes())
        except OSError:
            pass

    def _envelope(self, length: int, attack: float = 0.01, release: float = 0.08) -> np.ndarray:
        env = np.ones(length, dtype=np.float32)
        attack_samples = max(1, int(self._sample_rate * attack))
        release_samples = max(1, int(self._sample_rate * release))
        env[:attack_samples] = np.linspace(0.0, 1.0, attack_samples, dtype=np.float32)
        if release_samples < length:
            env[-release_samples:] = np.linspace(1.0, 0.0, release_samples, dtype=np.float32)
        return env

    def _tone(self, frequency: float, duration: float, volume: float = 0.4) -> np.ndarray:
        sample_count = max(1, int(self._sample_rate * duration))
        t = np.linspace(0.0, duration, sample_count, endpoint=False, dtype=np.float32)
        wave = np.sin(2.0 * np.pi * frequency * t) * volume
        return wave * self._envelope(sample_count, attack=0.005, release=max(0.04, duration * 0.45))

    def _noise(self, duration: float, volume: float = 0.25) -> np.ndarray:
        sample_count = max(1, int(self._sample_rate * duration))
        noise = np.random.uniform(-1.0, 1.0, sample_count).astype(np.float32) * volume
        return noise * self._envelope(sample_count, attack=0.001, release=duration * 0.7)

    def _mix(self, *parts: tuple[np.ndarray, int]) -> np.ndarray:
        if not parts:
            return np.zeros(1, dtype=np.float32)
        total = max(offset + len(samples) for samples, offset in parts)
        out = np.zeros(total, dtype=np.float32)
        for samples, offset in parts:
            out[offset : offset + len(samples)] += samples
        peak = float(np.max(np.abs(out))) if total else 1.0
        if peak > 1.0:
            out /= peak
        return out

    def _generate_slice(self) -> np.ndarray:
        return self._mix(
            (self._noise(0.08, volume=0.22), 0),
            (self._tone(920.0, 0.05, volume=0.35), 0),
            (self._tone(1480.0, 0.04, volume=0.22), int(0.01 * self._sample_rate)),
        )

    def _generate_combo(self) -> np.ndarray:
        return self._mix(
            (self._tone(660.0, 0.07, volume=0.28), 0),
            (self._tone(880.0, 0.08, volume=0.32), int(0.05 * self._sample_rate)),
            (self._tone(1175.0, 0.10, volume=0.28), int(0.10 * self._sample_rate)),
        )

    def _generate_bomb(self) -> np.ndarray:
        return self._mix(
            (self._tone(70.0, 0.28, volume=0.55), 0),
            (self._tone(110.0, 0.18, volume=0.3), 0),
            (self._noise(0.18, volume=0.35), 0),
        )

    def _generate_miss(self) -> np.ndarray:
        return self._mix(
            (self._tone(420.0, 0.12, volume=0.28), 0),
            (self._tone(260.0, 0.16, volume=0.24), int(0.08 * self._sample_rate)),
        )

    def _generate_button(self) -> np.ndarray:
        return self._mix(
            (self._tone(740.0, 0.04, volume=0.22), 0),
            (self._tone(980.0, 0.03, volume=0.16), int(0.015 * self._sample_rate)),
        )

    def _generate_game_over(self) -> np.ndarray:
        return self._mix(
            (self._tone(392.0, 0.16, volume=0.3), 0),
            (self._tone(311.0, 0.18, volume=0.28), int(0.12 * self._sample_rate)),
            (self._tone(220.0, 0.28, volume=0.32), int(0.26 * self._sample_rate)),
        )

    def _generate_start(self) -> np.ndarray:
        return self._mix(
            (self._tone(523.0, 0.08, volume=0.24), 0),
            (self._tone(659.0, 0.08, volume=0.26), int(0.07 * self._sample_rate)),
            (self._tone(784.0, 0.12, volume=0.28), int(0.14 * self._sample_rate)),
        )

    def play(self, name: str, volume: float = 1.0) -> None:
        if not self.enabled:
            return
        sound = self.sounds.get(name)
        if sound is None:
            return
        channel = sound.play()
        if channel is not None:
            channel.set_volume(max(0.0, min(1.0, volume * self.settings.audio.master_volume)))

    def play_slice(self, combo: int = 1) -> None:
        self.play("slice", 0.7 + min(0.25, combo * 0.03))
        if combo >= 3:
            self.play("combo", 0.55 + min(0.35, combo * 0.04))

    def play_bomb(self) -> None:
        self.play("bomb", 0.95)

    def play_miss(self) -> None:
        self.play("miss", 0.7)

    def play_button(self) -> None:
        self.play("button", 0.55)

    def play_game_over(self) -> None:
        self.play("game_over", 0.85)

    def play_start(self) -> None:
        self.play("start", 0.7)

    def shutdown(self) -> None:
        if self.enabled:
            try:
                pygame.mixer.stop()
            except pygame.error:
                pass
