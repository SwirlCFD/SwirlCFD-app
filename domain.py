"""A drawing of the rectangle a setup's flow fills: the condition on each side, and any body.

Nothing here imports Streamlit, so the tests check it on its own.
"""

from __future__ import annotations

import model_equations as me

#: Colours that read on the light and the dark theme alike: walls, and what moves the flow.
_WALL, _FLOW = "#8a9a9c", "#1a9aa1"
#: The drawing's size, and the square's sides in it.
SIZE, _LOW, _HIGH = 180, 24, 156
_MIDDLE = SIZE // 2
#: What the drawing writes along each side.
_WORDS = {"no_slip": "at rest", "moving": "moving", "free_slip": "free slip",
          "periodic": "periodic", "inflow": "inflow", "outflow": "outflow"}
#: The turn that takes the south side, along which each condition is drawn, to each side.
_TURNS = {"south": 0, "west": 90, "north": 180, "east": 270}


def _arrow(x1: float, y1: float, x2: float, y2: float) -> str:
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{_FLOW}" stroke-width="2" '
            'marker-end="url(#tip)"/>')


def _side(side: str, condition: str) -> str:
    """The south side with the condition on it, turned to where the side is."""
    dash = {"free_slip": "10 5", "periodic": "2 5"}.get(condition)
    open_side = condition in ("inflow", "outflow")
    colour = _FLOW if condition == "moving" else _WALL
    drawn = (f'<line x1="{_LOW}" y1="{_HIGH}" x2="{_HIGH}" y2="{_HIGH}" stroke="{colour}" '
             f'stroke-width="{1 if open_side else 5}"'
             + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    if condition == "moving":
        # A moving wall slides toward larger x or y; the turn takes the south side's arrow to
        # that direction on the east side, and away from it on the others
        x1, x2 = _MIDDLE - 28, _MIDDLE + 28
        if side in ("north", "west"):
            x1, x2 = x2, x1
        drawn += _arrow(x1, _HIGH + 13, x2, _HIGH + 13)
    if open_side:
        inward = condition == "inflow"
        for x in (_LOW + 26, _MIDDLE, _HIGH - 26):
            drawn += (_arrow(x, _HIGH + 16, x, _HIGH - 6) if inward else
                      _arrow(x, _HIGH - 6, x, _HIGH + 16))
    return f'<g transform="rotate({_TURNS[side]} {_MIDDLE} {_MIDDLE})">{drawn}</g>'


def described(options: me.Options) -> str:
    """The drawing in words."""
    o = me.normalise(options)
    body = {"none": "", "at_rest": ", a cylinder at rest in it",
            "turning": ", a turning cylinder in it"}[o.body]
    return ("The flow's rectangle: " + ", ".join(
        f"{side} side {_WORDS[o.condition(side)]}" for side in me.SIDES) + body)


def drawing(options: me.Options, ink: str = _WALL) -> str:
    """The drawing as SVG, its words in the ink."""
    o = me.normalise(options)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" '
             f'viewBox="0 0 {SIZE} {SIZE}" role="img" aria-label="{described(o)}">',
             '<defs><marker id="tip" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" '
             f'markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{_FLOW}"/>'
             "</marker></defs>"]
    parts += [_side(side, o.condition(side)) for side in me.SIDES]
    places = {"south": (_MIDDLE, _HIGH - 12, 0), "north": (_MIDDLE, _LOW + 20, 0),
              "west": (_LOW + 18, _MIDDLE, -90), "east": (_HIGH - 18, _MIDDLE, 90)}
    for side, (x, y, turn) in places.items():
        parts.append(f'<text x="{x}" y="{y}" transform="rotate({turn} {x} {y})" fill="{ink}" '
                     'font-family="sans-serif" font-size="12" text-anchor="middle" dominant-baseline="middle">'
                     f"{_WORDS[o.condition(side)]}</text>")
    if o.body != "none":
        parts.append(f'<circle cx="{_MIDDLE}" cy="{_MIDDLE}" r="20" fill="{_WALL}"/>')
        if o.body == "turning":
            # Counterclockwise, as a positive rotation is
            parts.append(f'<path d="M{_MIDDLE + 27} {_MIDDLE}A27 27 0 0 0 {_MIDDLE} {_MIDDLE - 27}" '
                         f'fill="none" stroke="{_FLOW}" stroke-width="2" marker-end="url(#tip)"/>')
    return "".join(parts) + "</svg>"
