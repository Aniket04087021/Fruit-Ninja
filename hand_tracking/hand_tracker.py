from __future__ import annotations

import os
import sys
import threading
import time
import urllib.request
from collections.abc import Sequence
from pathlib import Path

import cv2
import numpy as np
import pygame

from game.settings import GameSettings

_HAND_LANDMARKER_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)


class HandTracker:
    def __init__(self, settings: GameSettings) -> None:
        self.settings = settings
        self.cap: cv2.VideoCapture | None = None
        self.hands = None
        self._mp = None
        self._api_mode = "none"
        self._camera_ready = False
        self._debug_mode = False
        self._latest_hand_position: tuple[int, int] | None = None
        self._smoothed_position: tuple[float, float] | None = None
        self._latest_landmarks: list[tuple[int, int]] | None = None
        self._landmark_connections: Sequence[tuple[int, int]] = ()
        self._error_message = ""
        self._last_camera_attempt_time = -self.settings.camera_retry_interval_seconds
        self._video_timestamp_ms = 0
        self._last_seen_time = -1.0
        self._hold_seconds = self.settings.hand_lost_hold_seconds
        self._preview_surface: pygame.Surface | None = None
        self._hand_just_reacquired = False
        self._lock = threading.Lock()
        self._worker: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._preview_frame_counter = 0
        self._pending_preview_rgb: np.ndarray | None = None

    @property
    def is_camera_ready(self) -> bool:
        with self._lock:
            return self._camera_ready

    def set_debug_mode(self, enabled: bool) -> None:
        self._debug_mode = enabled

    def _ensure_model(self) -> Path:
        from utils.paths import writable_path

        model_path = Path(self.settings.hand_landmarker_model_path)
        if model_path.is_file() and model_path.stat().st_size > 0:
            return model_path

        # Bundled path may be read-only when frozen; download beside the exe.
        model_path = writable_path("assets", "models", "hand_landmarker.task")
        if model_path.is_file() and model_path.stat().st_size > 0:
            return model_path

        model_path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(_HAND_LANDMARKER_MODEL_URL, model_path)
        return model_path

    def _create_solutions_hands(self):
        import mediapipe as mp

        connections = tuple(
            (connection[0], connection[1]) for connection in mp.solutions.hands.HAND_CONNECTIONS
        )
        landmarker = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=self.settings.max_hands,
            model_complexity=min(max(self.settings.model_complexity, 0), 1),
            min_detection_confidence=self.settings.detection_confidence,
            min_tracking_confidence=self.settings.tracking_confidence,
        )
        return mp, landmarker, connections, "solutions"

    def _create_tasks_landmarker(self):
        import mediapipe as mp
        from mediapipe.tasks.python import vision

        model_path = self._ensure_model()
        options = vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=self.settings.max_hands,
            min_hand_detection_confidence=self.settings.detection_confidence,
            min_hand_presence_confidence=self.settings.detection_confidence,
            min_tracking_confidence=self.settings.tracking_confidence,
        )
        landmarker = vision.HandLandmarker.create_from_options(options)
        connections = tuple(
            (connection.start, connection.end)
            for connection in vision.HandLandmarksConnections.HAND_CONNECTIONS
        )
        return mp, landmarker, connections, "tasks"

    def _create_hand_landmarker(self):
        import mediapipe as mp

        if hasattr(mp, "solutions") and hasattr(mp.solutions, "hands"):
            return self._create_solutions_hands()
        return self._create_tasks_landmarker()

    def start(self, current_time: float | None = None) -> bool:
        if current_time is not None:
            self._last_camera_attempt_time = current_time

        if sys.version_info < (3, 10):
            self._camera_ready = False
            self._error_message = (
                f"Python {sys.version_info.major}.{sys.version_info.minor} is not supported. "
                "Use Python 3.10+ (run: .\\.venv\\Scripts\\python.exe main.py)."
            )
            return False

        if self.hands is None:
            try:
                self._mp, self.hands, self._landmark_connections, self._api_mode = (
                    self._create_hand_landmarker()
                )
            except Exception as exc:
                self._camera_ready = False
                self._error_message = f"MediaPipe unavailable: {exc}"
                self.hands = None
                self._mp = None
                self._api_mode = "none"
                return False

        if self.cap is not None and self.cap.isOpened():
            self._ensure_worker()
            return self._camera_ready

        candidate_backends: list[int] = [cv2.CAP_ANY]
        if os.name == "nt":
            candidate_backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]

        for backend in candidate_backends:
            cap = cv2.VideoCapture(self.settings.camera_index, backend)
            if cap.isOpened():
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.settings.camera_width)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.settings.camera_height)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                ok, _frame = cap.read()
                if ok:
                    self.cap = cap
                    self._camera_ready = True
                    self._error_message = ""
                    self._video_timestamp_ms = 0
                    self._ensure_worker()
                    return True
                cap.release()
                continue
            cap.release()

        self._camera_ready = False
        self._error_message = "Webcam could not be opened"
        return False

    def _ensure_worker(self) -> None:
        if not self.settings.camera_threaded:
            return
        if self._worker is not None and self._worker.is_alive():
            return
        self._stop_event.clear()
        self._worker = threading.Thread(target=self._worker_loop, name="HandTrackerWorker", daemon=True)
        self._worker.start()

    def _worker_loop(self) -> None:
        while not self._stop_event.is_set():
            started = time.perf_counter()
            self._process_camera_frame(time.time())
            elapsed = time.perf_counter() - started
            # Keep worker from spinning too hot when camera stalls.
            time.sleep(max(0.0, 0.012 - elapsed))

    def _detect_landmarks(self, rgb_frame: np.ndarray, current_time: float | None) -> Sequence[object] | None:
        assert self.hands is not None
        assert self._mp is not None

        if self._api_mode == "solutions":
            results = self.hands.process(rgb_frame)
            if not results.multi_hand_landmarks:
                return None
            return results.multi_hand_landmarks[0].landmark

        if current_time is not None:
            timestamp_ms = max(self._video_timestamp_ms + 1, int(current_time * 1000))
        else:
            timestamp_ms = self._video_timestamp_ms + 33
        self._video_timestamp_ms = timestamp_ms

        mp_image = self._mp.Image(
            image_format=self._mp.ImageFormat.SRGB,
            data=rgb_frame,
        )
        results = self.hands.detect_for_video(mp_image, timestamp_ms)
        if not results.hand_landmarks:
            return None
        return results.hand_landmarks[0]

    def _queue_preview(self, bgr_frame: np.ndarray, landmarks: Sequence[object] | None) -> None:
        self._preview_frame_counter += 1
        if self._preview_frame_counter % max(1, self.settings.camera_preview_every_n_frames) != 0:
            return

        preview_width, preview_height = self.settings.camera_preview_size
        preview = cv2.resize(bgr_frame, (preview_width, preview_height), interpolation=cv2.INTER_AREA)

        if landmarks is not None:
            for start_index, end_index in self._landmark_connections:
                start = landmarks[start_index]
                end = landmarks[end_index]
                start_point = (int(start.x * preview_width), int(start.y * preview_height))
                end_point = (int(end.x * preview_width), int(end.y * preview_height))
                cv2.line(preview, start_point, end_point, (255, 184, 143), 2)

            tip = landmarks[8]
            tip_point = (int(tip.x * preview_width), int(tip.y * preview_height))
            cv2.circle(preview, tip_point, 6, (102, 226, 255), -1)

        rgb_preview = cv2.cvtColor(preview, cv2.COLOR_BGR2RGB)
        with self._lock:
            self._pending_preview_rgb = np.ascontiguousarray(rgb_preview)

    def _publish_preview_surface(self) -> None:
        with self._lock:
            rgb_preview = self._pending_preview_rgb
            self._pending_preview_rgb = None
        if rgb_preview is None:
            return
        height, width = rgb_preview.shape[:2]
        self._preview_surface = pygame.image.frombuffer(rgb_preview.tobytes(), (width, height), "RGB").convert()

    def _smooth_position(self, raw_x: float, raw_y: float) -> tuple[int, int]:
        alpha = self.settings.hand_position_smoothing
        if self._smoothed_position is None:
            self._smoothed_position = (raw_x, raw_y)
        else:
            previous_x, previous_y = self._smoothed_position
            self._smoothed_position = (
                previous_x + (raw_x - previous_x) * alpha,
                previous_y + (raw_y - previous_y) * alpha,
            )

        screen_x = int(self._smoothed_position[0])
        screen_y = int(self._smoothed_position[1])
        screen_x = max(0, min(self.settings.width - 1, screen_x))
        screen_y = max(0, min(self.settings.height - 1, screen_y))
        return screen_x, screen_y

    def _process_camera_frame(self, current_time: float | None) -> None:
        if self.hands is None:
            return

        if self.cap is None or not self.cap.isOpened():
            with self._lock:
                self._camera_ready = False
            return

        success, frame = self.cap.read()
        if not success or frame is None:
            with self._lock:
                self._camera_ready = False
                self._error_message = "Webcam frame read failed"
            return

        if self.settings.mirror_camera:
            frame = cv2.flip(frame, 1)

        process_frame = cv2.resize(
            frame,
            (self.settings.camera_process_width, self.settings.camera_process_height),
            interpolation=cv2.INTER_AREA,
        )
        rgb_frame = cv2.cvtColor(process_frame, cv2.COLOR_BGR2RGB)
        rgb_frame = np.ascontiguousarray(rgb_frame)

        landmarks = self._detect_landmarks(rgb_frame, current_time)
        self._queue_preview(frame, landmarks)

        with self._lock:
            self._camera_ready = True
            self._error_message = ""
            self._hand_just_reacquired = False

            if landmarks is None:
                if (
                    current_time is not None
                    and self._latest_hand_position is not None
                    and current_time - self._last_seen_time <= self._hold_seconds
                ):
                    return
                self._latest_hand_position = None
                self._smoothed_position = None
                self._latest_landmarks = None
                return

            was_lost = self._latest_hand_position is None
            if current_time is not None:
                self._last_seen_time = current_time

            self._latest_landmarks = self._convert_landmarks_to_screen(landmarks)
            index_tip = landmarks[8]
            raw_x = index_tip.x * self.settings.width
            raw_y = index_tip.y * self.settings.height
            screen_x, screen_y = self._smooth_position(raw_x, raw_y)

            if was_lost:
                self._hand_just_reacquired = True
            elif self._latest_hand_position is not None:
                jump = (
                    (screen_x - self._latest_hand_position[0]) ** 2
                    + (screen_y - self._latest_hand_position[1]) ** 2
                ) ** 0.5
                if jump >= self.settings.hand_reacquire_jump_pixels:
                    self._hand_just_reacquired = True

            self._latest_hand_position = (screen_x, screen_y)

    def update(self, current_time: float | None = None) -> None:
        self._publish_preview_surface()

        if self.hands is None:
            self.start(current_time)

        if self.cap is None or not self.cap.isOpened():
            with self._lock:
                self._camera_ready = False
            should_retry = (
                current_time is None
                or current_time - self._last_camera_attempt_time
                >= self.settings.camera_retry_interval_seconds
            )
            if should_retry:
                self.start(current_time)
            return

        if self.settings.camera_threaded:
            self._ensure_worker()
            return

        self._process_camera_frame(current_time)

    def _convert_landmarks_to_screen(
        self,
        landmarks: Sequence[object],
    ) -> list[tuple[int, int]]:
        screen_landmarks: list[tuple[int, int]] = []
        for landmark in landmarks:
            x = int(landmark.x * self.settings.width)
            y = int(landmark.y * self.settings.height)
            x = max(0, min(self.settings.width - 1, x))
            y = max(0, min(self.settings.height - 1, y))
            screen_landmarks.append((x, y))
        return screen_landmarks

    def get_hand_position(self) -> tuple[int, int] | None:
        with self._lock:
            return self._latest_hand_position

    def consume_hand_reacquired(self) -> bool:
        with self._lock:
            reacquired = self._hand_just_reacquired
            self._hand_just_reacquired = False
            return reacquired

    def get_landmarks(self) -> list[tuple[int, int]] | None:
        with self._lock:
            return None if self._latest_landmarks is None else list(self._latest_landmarks)

    def get_preview_surface(self) -> pygame.Surface | None:
        return self._preview_surface

    def get_error_message(self) -> str:
        with self._lock:
            if self._camera_ready:
                return "Webcam active — swipe index finger to slice"
            if self._error_message:
                return f"Webcam unavailable: {self._error_message}"
            return "Webcam unavailable"

    def release_camera_only(self) -> None:
        self._stop_event.set()
        if self._worker is not None:
            self._worker.join(timeout=0.5)
            self._worker = None
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def draw_debug(self, surface: pygame.Surface) -> None:
        landmarks = self.get_landmarks()
        if not self._debug_mode or landmarks is None:
            return

        for start_index, end_index in self._landmark_connections:
            start_point = landmarks[start_index]
            end_point = landmarks[end_index]
            pygame.draw.line(surface, self.settings.debug_color, start_point, end_point, 2)

        for point in landmarks:
            pygame.draw.circle(surface, self.settings.debug_color, point, self.settings.landmark_radius)

    def release(self) -> None:
        self.release_camera_only()

        if self.hands is not None:
            self.hands.close()
            self.hands = None

        self._mp = None
        self._api_mode = "none"
        with self._lock:
            self._camera_ready = False
            self._preview_surface = None
