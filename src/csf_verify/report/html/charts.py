"""SVG charts drawn in Python: deterministic, printable and readable without JavaScript.

Colors are from the Okabe-Ito color-blind-safe palette. Severity is always also shown as a
symbol and text, never by color alone. Every label is escaped.
"""

from __future__ import annotations

from markupsafe import Markup, escape

from csf_verify.report.view import (
    SEVERITY_LABEL,
    SEVERITY_SYMBOL,
    FunctionBar,
    MapGroup,
    RuleBar,
)

# Okabe & Ito (2008). Black text on each fill meets WCAG AA (4.5:1 or better).
FILL = {
    "error": "#D55E00",  # vermillion
    "warning": "#E69F00",  # orange
    "info": "#56B4E9",  # sky blue
    None: "#F2F2F2",  # no findings
}
INK = "#1A1A1A"
MUTED = "#4D4D4D"
FONT = "font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"


def _t(value: object) -> str:
    return str(escape(str(value)))


def _rect_class(key: str | None) -> str:
    """Classes let the dark theme restyle the neutral fill and the outline; the severity fills
    keep their colors (dark text on them meets AA in both themes)."""
    return ' class="fill-none line"' if key is None else ' class="line"'


def _legend(x: int, y: int, items: list[tuple[str | None, str]]) -> list[str]:
    out = []
    for key, label in items:
        out.append(
            f'<rect x="{x}" y="{y}" width="14" height="14" fill="{FILL[key]}" stroke="{MUTED}" '
            f'stroke-width="1"{_rect_class(key)}/>'
            f'<text x="{x + 20}" y="{y + 12}" font-size="12" fill="{INK}" class="ink">'
            f"{_t(label)}</text>"
        )
        x += 24 + 7 * len(label) + 16
    return out


def function_bars(bars: list[FunctionBar]) -> Markup:
    """Stacked horizontal bars: rows with errors, warnings only, info only, and no findings."""
    row_h, left, width = 34, 130, 420
    height = 30 + row_h * len(bars) + 40
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" class="chart" role="group" '
        f'aria-labelledby="chart-fn-title" viewBox="0 0 760 {height}" style="{FONT}">',
        '<title id="chart-fn-title">Rows with and without findings, by CSF Function</title>',
    ]
    for i, b in enumerate(bars):
        y = 20 + i * row_h
        total = max(b.rows, 1)
        flagged = b.rows - b.clean
        summary = f"{flagged} of {b.rows} rows have findings"
        # The accessible name starts with the visible text (WCAG 2.5.3, label in name).
        label = f"{b.code} {b.name} {summary}: {b.errors} with errors, {b.warnings} with "
        label += f"warnings only, {b.infos} with info only, {b.clean} with no findings"
        parts.append(
            f'<g class="bar" data-filter-key="function" data-filter-value="{_t(b.code)}" '
            f'aria-label="{_t(label)}">'
        )
        x = left
        for key, n in (
            ("error", b.errors),
            ("warning", b.warnings),
            ("info", b.infos),
            (None, b.clean),
        ):
            if n <= 0:
                continue
            w = round(width * n / total)
            parts.append(
                f'<rect x="{x}" y="{y + 4}" width="{w}" height="20" fill="{FILL[key]}" '
                f'stroke="{MUTED}" stroke-width="0.5"{_rect_class(key)}/>'
            )
            x += w
        # One text element, so the visible text reads "GV Govern 4 of 31 rows have findings".
        parts.append(
            f'<text y="{y + 18}" font-size="13" fill="{INK}" class="ink"><tspan x="0">{_t(b.code)} '
            f"{_t(b.name)}</tspan> "
            f'<tspan x="{left + width + 12}" font-size="12">{_t(summary)}</tspan></text></g>'
        )
    parts += _legend(
        0,
        height - 26,
        [
            ("error", f"{SEVERITY_SYMBOL['error']} Errors"),
            ("warning", f"{SEVERITY_SYMBOL['warning']} Warnings only"),
            ("info", f"{SEVERITY_SYMBOL['info']} Info only"),
            (None, "No findings"),
        ],
    )
    parts.append("</svg>")
    return Markup("".join(parts))


def outcome_map(groups: list[MapGroup]) -> Markup:
    """One cell per outcome row, grouped by Category, shaded by its most severe finding."""
    cell_w, cell_h, gap, left = 62, 26, 4, 70
    widest = max((len(g.cells) for g in groups), default=1)
    width = max(left + widest * (cell_w + gap), 560)
    height = 10 + len(groups) * (cell_h + gap) + 44
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" class="chart" role="group" '
        f'aria-labelledby="chart-map-title" viewBox="0 0 {width} {height}" style="{FONT}">',
        '<title id="chart-map-title">Outcome map: every outcome row, shaded by its most severe '
        "finding</title>",
    ]
    for gi, group in enumerate(groups):
        y = 10 + gi * (cell_h + gap)
        parts.append(
            f'<text x="0" y="{y + 17}" font-size="12" font-weight="600" fill="{INK}" class="ink">'
            f"{_t(group.category)}</text>"
        )
        for ci, c in enumerate(group.cells):
            x = left + ci * (cell_w + gap)
            if c.missing:
                state = "missing from the table"
            elif c.worst:
                noun = "finding" if c.count == 1 else "findings"
                state = f"{c.count} {noun}, worst {SEVERITY_LABEL[c.worst].lower()}"
            else:
                state = "no findings"
            label = f"{c.label} {c.outcome_id}: {state}"
            symbol = SEVERITY_SYMBOL[c.worst] if c.worst else ""
            dash = ' stroke-dasharray="4 3"' if c.missing else ""
            fill = "#FFFFFF" if c.missing else FILL[c.worst]
            neutral = c.missing or not c.worst
            rect_class = ' class="fill-missing line"' if c.missing else _rect_class(c.worst)
            text_class = "ink" if neutral else "on-fill"
            text = f"{c.label} {symbol}".strip() if not c.missing else f"{c.label} ?"
            attrs = (
                f' data-filter-key="outcome" data-filter-value="{_t(c.outcome_id)}"'
                if c.count
                else ""
            )
            parts.append(
                f'<g class="cell"{attrs} aria-label="{_t(label)}"><title>{_t(label)}</title>'
                f'<rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="3" fill="{fill}" '
                f'stroke="{MUTED}" stroke-width="1"{dash}{rect_class}/>'
                f'<text x="{x + cell_w // 2}" y="{y + 17}" font-size="12" text-anchor="middle" '
                f'fill="{INK}" class="{text_class}">{_t(text)}</text></g>'
            )
    parts += _legend(
        0,
        height - 26,
        [
            ("error", f"{SEVERITY_SYMBOL['error']} Error"),
            ("warning", f"{SEVERITY_SYMBOL['warning']} Warning"),
            ("info", f"{SEVERITY_SYMBOL['info']} Info"),
            (None, "No findings"),
        ],
    )
    parts.append(
        f'<text x="{width - 4}" y="{height - 14}" font-size="12" text-anchor="end" '
        f'fill="{INK}" class="ink">Dashed, ? = missing</text>'
    )
    parts.append("</svg>")
    return Markup("".join(parts))


def top_rules(bars: list[RuleBar]) -> Markup:
    """Finding counts for the rules that fired most often."""
    row_h, left, width = 30, 430, 250
    height = 10 + row_h * max(len(bars), 1) + 10
    top = max((b.count for b in bars), default=1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" class="chart" role="group" '
        f'aria-labelledby="chart-rules-title" viewBox="0 0 760 {height}" style="{FONT}">',
        '<title id="chart-rules-title">Rules with the most findings</title>',
    ]
    if not bars:
        parts.append(
            f'<text x="0" y="24" font-size="13" fill="{INK}" class="ink">No findings.</text>'
        )
    for i, b in enumerate(bars):
        y = 10 + i * row_h
        title = b.title if len(b.title) <= 60 else b.title[:57] + "…"
        noun = "finding" if b.count == 1 else "findings"
        # The accessible name holds the visible text (title, symbol, count): the info symbol "i"
        # is a letter, so leaving it out fails axe's label-content-name-mismatch.
        symbol = SEVERITY_SYMBOL[b.severity]
        w = max(round(width * b.count / top), 2)
        parts.append(
            f'<g class="bar" data-filter-key="rule" data-filter-value="{_t(b.rule_id)}" '
            f'aria-label="{_t(title)} {symbol} {b.count} {noun}, rule {_t(b.rule_id)}">'
            f'<text x="0" y="{y + 17}" font-size="12" fill="{INK}" class="ink">{_t(title)}</text>'
            f'<rect x="{left}" y="{y + 4}" width="{w}" height="18" fill="{FILL[b.severity]}" '
            f'stroke="{MUTED}" stroke-width="0.5" class="line"/>'
            f'<text x="{left + w + 8}" y="{y + 17}" font-size="12" fill="{INK}" class="ink">'
            f"{symbol} {b.count}</text></g>"
        )
    parts.append("</svg>")
    return Markup("".join(parts))
