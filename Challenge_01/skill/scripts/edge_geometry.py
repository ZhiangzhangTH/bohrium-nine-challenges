#!/usr/bin/env python3
"""Box-border-aware edge drawing shared by V4 schematic wrappers."""


def draw_edge(ax, x0, y0, x1, y1, style, trim_start, trim_end):
    dx, dy = x1 - x0, y1 - y0
    distance = (dx * dx + dy * dy) ** 0.5
    if distance < 1e-9 or trim_start + trim_end >= distance:
        return
    ux, uy = dx / distance, dy / distance
    sx, sy = x0 + ux * trim_start, y0 + uy * trim_start
    ex, ey = x1 - ux * trim_end, y1 - uy * trim_end
    ax.plot([sx, ex], [sy, ey], color=style["color"], linestyle=style["ls"],
            linewidth=1.8, solid_joinstyle="round", zorder=2)
    head = 0.10
    if style["end"] == "arrow":
        bx, by = ex - ux * head, ey - uy * head
        px, py = -uy, ux
        width = head * 0.55
        ax.plot([ex, bx + px * width, bx - px * width, ex],
                [ey, by + py * width, by - py * width, ey],
                color=style["color"], linewidth=1.4, zorder=3)
    elif style["end"] == "bar":
        px, py = -uy, ux
        height = head * 0.9
        ax.plot([ex + px * height, ex - px * height],
                [ey + py * height, ey - py * height],
                color=style["color"], linewidth=2.6, solid_capstyle="round", zorder=5)
