from __future__ import annotations

import pygame


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def format_point(point: tuple[int, int]) -> str:
    return f"({point[0]}, {point[1]})"


def lerp_color(
    start: tuple[int, int, int],
    end: tuple[int, int, int],
    amount: float,
) -> tuple[int, int, int]:
    amount = clamp(amount, 0.0, 1.0)
    return tuple(int(start[i] + (end[i] - start[i]) * amount) for i in range(3))


def draw_vertical_gradient(
    surface: pygame.Surface,
    top_color: tuple[int, int, int],
    bottom_color: tuple[int, int, int],
    rect: pygame.Rect | None = None,
) -> None:
    target = rect or surface.get_rect()
    height = max(target.height, 1)
    for y in range(target.height):
        color = lerp_color(top_color, bottom_color, y / height)
        pygame.draw.line(
            surface,
            color,
            (target.left, target.top + y),
            (target.right - 1, target.top + y),
        )


def draw_text(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    position: tuple[int, int],
    color: tuple[int, int, int],
    *,
    anchor: str = "topleft",
    shadow: bool = False,
    shadow_color: tuple[int, int, int] = (0, 0, 0),
) -> pygame.Rect:
    rendered = font.render(text, True, color)
    rect = rendered.get_rect()
    setattr(rect, anchor, position)
    if shadow:
        shadow_surface = font.render(text, True, shadow_color)
        shadow_rect = shadow_surface.get_rect()
        setattr(shadow_rect, anchor, (position[0] + 2, position[1] + 2))
        surface.blit(shadow_surface, shadow_rect)
    surface.blit(rendered, rect)
    return rect


def make_panel_rect(x: int, y: int, width: int, height: int) -> pygame.Rect:
    return pygame.Rect(x, y, width, height)


def wrap_text(font: pygame.font.Font, text: str, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]

    lines: list[str] = []
    current_line = words[0]

    for word in words[1:]:
        candidate = f"{current_line} {word}"
        if font.size(candidate)[0] <= max_width:
            current_line = candidate
        else:
            lines.append(current_line)
            current_line = word

    lines.append(current_line)
    return lines


def load_ui_font(size: int, *, bold: bool = False) -> pygame.font.Font:
    preferred = (
        "Bahnschrift",
        "Segoe UI",
        "Trebuchet MS",
        "Verdana",
        "Arial",
    )
    available = {name.lower() for name in pygame.font.get_fonts()}
    for name in preferred:
        if name.replace(" ", "").lower() in available:
            return pygame.font.SysFont(name, size, bold=bold)
    return pygame.font.Font(None, size)
