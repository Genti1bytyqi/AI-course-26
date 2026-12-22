"""Draws the comparison chart as a plain SVG file (no plotting library).

Four small panels:
    columns = White to move, Black to move
    rows    = nodes explored, execution time (ms)
Each panel has depth (1-4) on the x-axis and a logarithmic y-axis, because
MiniMax grows exponentially: on a log scale exponential growth is a
straight line and small and large values are both readable.
"""

import math

SERIES = [("MiniMax", "#257de0"), ("Alpha-Beta", "#f47230")]
TEXT = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"

PANEL_WIDTH, PANEL_HEIGHT = 300, 190
LEFT, TOP, GAP_X, GAP_Y, RIGHT_LABELS = 60, 70, 150, 80, 130
WIDTH = LEFT + 2 * PANEL_WIDTH + GAP_X + RIGHT_LABELS
HEIGHT = TOP + 2 * PANEL_HEIGHT + GAP_Y + 50


def format_tick(value):
    if value >= 1_000_000:
        return f"{value // 1_000_000:g}M"
    if value >= 1000:
        return f"{value / 1000:g}k"
    return f"{value:g}"


def draw_panel(svg, x0, y0, title, series_values, depths):
    """series_values = {series name: [value for each depth]}"""
    all_values = [v for values in series_values.values() for v in values]
    low = math.floor(math.log10(min(all_values)))
    high = math.ceil(math.log10(max(all_values)))

    def x_of(depth):
        return x0 + (depth - depths[0]) / (depths[-1] - depths[0]) * PANEL_WIDTH

    def y_of(value):
        return y0 + PANEL_HEIGHT - (math.log10(value) - low) / (high - low) * PANEL_HEIGHT

    svg.append(f'<text x="{x0}" y="{y0 - 14}" font-size="14" font-weight="600" '
               f'fill="{TEXT}">{title}</text>')

    # Horizontal grid lines at every power of ten.
    for power in range(low, high + 1):
        y = y_of(10 ** power)
        svg.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0 + PANEL_WIDTH}" '
                   f'y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        svg.append(f'<text x="{x0 - 8}" y="{y + 4:.1f}" font-size="11" '
                   f'text-anchor="end" fill="{TEXT_SECONDARY}">'
                   f'{format_tick(10 ** power)}</text>')

    # x-axis labels.
    for depth in depths:
        svg.append(f'<text x="{x_of(depth):.1f}" y="{y0 + PANEL_HEIGHT + 18}" '
                   f'font-size="11" text-anchor="middle" fill="{TEXT_SECONDARY}">'
                   f'depth {depth}</text>')

    # One line + markers per algorithm, name written at the end of the line.
    for name, color in SERIES:
        values = series_values[name]
        points = " ".join(f"{x_of(d):.1f},{y_of(v):.1f}" for d, v in zip(depths, values))
        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" '
                   f'stroke-width="2" stroke-linejoin="round"/>')
        for depth, value in zip(depths, values):
            svg.append(f'<circle cx="{x_of(depth):.1f}" cy="{y_of(value):.1f}" r="4" '
                       f'fill="{color}" stroke="{SURFACE}" stroke-width="2">'
                       f'<title>{name}, depth {depth}: {value:,.1f}</title></circle>')
        last = values[-1]
        svg.append(f'<text x="{x_of(depths[-1]) + 10:.1f}" y="{y_of(last) + 4:.1f}" '
                   f'font-size="11" fill="{TEXT}">{name} '
                   f'<tspan fill="{TEXT_SECONDARY}">{round(last):,}</tspan>'
                   f'</text>')


def save_chart(rows, path):
    depths = sorted({row["depth"] for row in rows})
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
           f'height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
           f'font-family="Helvetica, Arial, sans-serif">',
           f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{SURFACE}"/>',
           f'<text x="{LEFT}" y="26" font-size="16" font-weight="700" fill="{TEXT}">'
           'MiniMax vs Alpha-Beta Pruning (log scale)</text>']

    # Legend.
    legend_x = LEFT
    for name, color in SERIES:
        svg.append(f'<line x1="{legend_x}" y1="42" x2="{legend_x + 18}" y2="42" '
                   f'stroke="{color}" stroke-width="2"/>')
        svg.append(f'<circle cx="{legend_x + 9}" cy="42" r="4" fill="{color}" '
                   f'stroke="{SURFACE}" stroke-width="2"/>')
        svg.append(f'<text x="{legend_x + 24}" y="46" font-size="12" '
                   f'fill="{TEXT}">{name}</text>')
        legend_x += 110

    metrics = [("nodes", "Nodes explored"), ("time_ms", "Execution time (ms)")]
    for row_index, (key, label) in enumerate(metrics):
        for col_index, side in enumerate(("White", "Black")):
            values = {name: [r[key] for r in rows
                             if r["side"] == side and r["algorithm"] == name]
                      for name, _ in SERIES}
            x0 = LEFT + col_index * (PANEL_WIDTH + GAP_X)
            y0 = TOP + 20 + row_index * (PANEL_HEIGHT + GAP_Y)
            draw_panel(svg, x0, y0, f"{label}: {side} to move", values, depths)

    svg.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(svg))
