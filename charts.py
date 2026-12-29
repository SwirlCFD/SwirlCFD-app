"""What the pages' charts share: each comes with what it shows in words."""

from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import validation as va

APP_REPOSITORY = "https://github.com/SwirlCFD/SwirlCFD-equations"

#: The colours of the charts, which read on the light and the dark theme alike: the
#: package's in a teal near the theme's, a reference's or a second curve's in orange, and
#: a guide in grey; and a reference's beside three curves in violet.
TEAL, ORANGE, GREY, VIOLET = "#1a9aa1", "#e07b39", "#8a9a9c", "#b06fe0"
#: The colour and the dashes of each of up to five curves of one kind on a chart, such as the
#: models': apart in either theme, to colour-blind eyes too, with the dashes' help. A reference
#: goes over them as orange points.
SERIES = ((TEAL, [1, 0]), (VIOLET, [8, 3]), ("#3a62c8", [2, 2]), ("#8f8a12", [10, 3, 2, 3]),
          ("#cf3f6a", [5, 2]))
#: What a visitor can do with a chart.
HINT = ("Drag a chart to move it, scroll with Alt held to zoom, and double-click to put it "
        "back; click a name in its legend to hide or show its curve.")
#: A map's lightest colour, at a field's least value, or at zero between two of the colours
#: above; and the ink of what a map draws over its colours.
PAPER, INK = "#f4f1ea", "#1b2a2e"
#: The most blocks a map of a field draws along a direction, a field on more cells being
#: averaged over blocks of them; the most arrows it draws along its longer side, and how
#: long that side is, in pixels.
MAP_BLOCKS, MAP_ARROWS, MAP_SIZE = 64, 16, 320
#: How long a flow that plays stays on each of its snapshots, in seconds.
TICK = 0.4


def authors(source: str) -> str:
    """A reference's authors and year, the first words of its source."""
    return source[:source.index(")") + 1]


def styles(names) -> dict[str, tuple[str, list[int]]]:
    """The colour and the dashes of each of the names, whichever of them a chart shows."""
    return dict(zip(names, SERIES))


def compare(label: str, names: dict, key: str, first) -> list:
    """A menu of what to draw side by side, from names, which gives each its name on the page;
    in their order, and the first alone where the visitor leaves none."""
    picked = st.multiselect(label, list(names), default=[first], format_func=names.get, key=key,
                            help=HINT)
    return [name for name in names if name in picked] or [first]


def encodings(curves: dict[str, tuple[str, list[int]]], points=(), column: str = "curve") -> tuple:
    """The colour, the dashes and the shape of curves, named in the column, each in its look,
    with one legend for all three: a stroke for a line, and a dot for a curve of points."""
    names = list(curves)
    legend = alt.Legend(orient="bottom", columns=2, labelLimit=0, symbolSize=150,
                        symbolStrokeWidth=2.5)
    ranges = ([colour for colour, _ in curves.values()], [dashes for _, dashes in curves.values()],
              ["circle" if name in points else "stroke" for name in names])
    return tuple(channel(f"{column}:N", title=None, sort=names, legend=legend,
                         scale=alt.Scale(domain=names, range=values))
                 for channel, values in zip((alt.Color, alt.StrokeDash, alt.Shape), ranges))


#: The height of a chart of a few curves, whose legend may take several rows.
TALL = 420


#: Leaves the curves hidden by a click in the legend out of a layer.
_VISIBLE = {"not": {"param": "hidden", "empty": False}}


def visible(chart: alt.Chart) -> alt.Chart:
    """A layer whose curves hide with their names in the legend (movable)."""
    return chart.transform_filter(_VISIBLE)


def movable(chart, curve: str):
    """A chart that a visitor can move and zoom, and whose curves, named in the column curve,
    hide at a click in the legend. Scrolling and touches stay the page's. The legend would dim
    the names not clicked, which are the curves still there, so it dims none."""
    return chart.configure_legend(unselectedOpacity=1).add_params(
        alt.selection_interval(
            name="view", bind="scales", zoom="wheel![event.altKey]",
            translate="[mousedown, window:mouseup] > window:mousemove!"),
        alt.selection_point(name="hidden", fields=[curve], bind="legend", toggle="true"))


def described(chart, summary: str, table: pd.DataFrame, width: int | str | None = None) -> None:
    """A chart with what it shows in words, for those who cannot see it: its summary as
    the description a screen reader reads and as a caption, and its data as a table. The
    chart fills the width unless given one in pixels, as a map keeps its own shape, or
    "content", for a chart that sizes itself."""
    st.altair_chart(chart.properties(description=summary), width=width or "stretch")
    st.caption(summary)
    with st.expander("Show the data", icon=":material/table:"):
        st.dataframe(table, hide_index=True, width="stretch")


def tick(slider: str, stay: str, times: list[float]) -> None:
    """Moves a slider to the next of its times, the first after the last, unless the snapshot
    on show is to stay for this once."""
    if not st.session_state.pop(stay, False):
        now = times.index(st.session_state[slider])
        st.session_state[slider] = times[(now + 1) % len(times)]


def played(key: str, label: str, times: list[float], draw) -> None:
    """A flow's snapshots at these times, with a slider that picks one and a switch that plays
    them round and round. draw(k) draws the snapshot k, and alone runs again at each tick."""
    slider, playing, stay = f"time_{key}", f"play_{key}", f"stay_{key}"

    def hold():
        # A snapshot just picked, or on show as the switch is turned, stays for one tick
        st.session_state[stay] = True

    @st.fragment
    def player():
        on = st.toggle("Play", key=playing)
        hold()

        @st.fragment(run_every=TICK if on else None)
        def snapshot():
            if on:
                tick(slider, stay, times)
            draw(times.index(st.select_slider(label, times, key=slider, on_change=hold)))

        snapshot()
        # Only a run of the whole page stops the browser's clock
        if st.session_state.get(f"was_{playing}", False) != on:
            st.session_state[f"was_{playing}"] = on
            if not on:
                st.rerun()

    player()


def provenance(name: str) -> None:
    """Which script worked out data/name beforehand, and with which version of the package."""
    script, version = va.provenance(name)
    st.caption(f"Worked out beforehand by [`{script}`]({APP_REPOSITORY}/blob/main/{script}) "
               f"with SwirlCFD {version}.")


def profile(velocity: str, position: str, solution: tuple, reference: tuple | None,
            label: str, source: str | None, where: str, upright: bool) -> None:
    """A velocity profile: the solution, (positions, values), as a line, and the reference's
    points on it, if it has one. An upright profile, a velocity across a horizontal line
    such as u along x = 0.5, has its positions up the page."""
    compare_profiles(velocity, position, {label: solution}, reference, source, where, upright)


def compare_profiles(velocity: str, position: str, solutions: dict[str, tuple],
                     reference: tuple | None, source: str | None, where: str, upright: bool,
                     look: dict[str, tuple[str, list[int]]] | None = None) -> None:
    """Several solutions' profiles by their labels, each in its look, a colour and dashes, as
    profile draws one."""
    look = look or styles(solutions)
    lines = pd.concat([pd.DataFrame({position: positions, velocity: values, "curve": label})
                       for label, (positions, values) in solutions.items()])
    frames, looks, cited = [lines], {label: look[label] for label in solutions}, None
    if reference is not None:
        cited = authors(source)
        frames.append(pd.DataFrame({position: reference[0], velocity: reference[1],
                                    "curve": cited}))
        looks[cited] = (ORANGE, [1, 0])
    colour, dash, shape = encodings(looks, {cited})
    tooltip = [alt.Tooltip(f"{position}:Q", format=".4g"), alt.Tooltip(f"{velocity}:Q", format=".4g")]
    across, along = alt.X(f"{velocity}:Q", title=velocity), alt.Y(f"{position}:Q", title=position)
    x, y = (across, along) if upright else (alt.X(f"{position}:Q", title=position),
                                            alt.Y(f"{velocity}:Q", title=velocity))
    # The line joins the points in order along the profile
    chart = visible(alt.Chart(lines).mark_line().encode(
        x=x, y=y, color=colour, strokeDash=dash, order=f"{position}:Q",
        tooltip=["curve", *tooltip]))
    summary = f"{velocity} along {where}: " + ", ".join(
        f"{label}, a line through {len(values)} points"
        for label, (_, values) in solutions.items())
    if reference is not None:
        chart += visible(alt.Chart(frames[1]).mark_point(
            filled=True, size=50, opacity=1).encode(x=x, y=y, color=colour, shape=shape,
                                                    tooltip=tooltip))
        summary += f", and the {len(reference[0])} points of {source}"
    table = pd.concat(frames).rename(columns={"curve": "Curve"})
    described(movable(chart, "curve").properties(title=f"{velocity} along {where}",
                                                   height=TALL), f"{summary}.", table)


def blocks(edges: np.ndarray, most: int) -> np.ndarray:
    """The first cell of each block of cells along a direction whose cells have these edges:
    at most `most` blocks of as many cells, the last perhaps of fewer."""
    cells = len(edges) - 1
    return np.arange(0, cells, -(-cells // most))


def on_blocks(x: np.ndarray, y: np.ndarray, solid: np.ndarray, values: dict[str, np.ndarray],
              along_x: np.ndarray, along_y: np.ndarray) -> pd.DataFrame:
    """Values at the centres of cells, whose edges are x and y, averaged over blocks of them,
    those that start at the cells along_x and along_y, each by the areas of its cells that
    are not solid: a row for each block with fluid in it, with its edges x1, x2, y1, y2, its
    centre x, y, and its means of the values."""
    def summed(a):
        return np.add.reduceat(np.add.reduceat(a, along_x, axis=0), along_y, axis=1)
    areas = np.outer(np.diff(x), np.diff(y)) * ~solid
    weights = summed(areas)
    fluid = weights > 0
    ex, ey = x[np.append(along_x, len(x) - 1)], y[np.append(along_y, len(y) - 1)]
    x1, y1 = np.meshgrid(ex[:-1], ey[:-1], indexing="ij")
    x2, y2 = np.meshgrid(ex[1:], ey[1:], indexing="ij")
    columns = {"x1": x1, "x2": x2, "y1": y1, "y2": y2, "x": (x1 + x2) / 2, "y": (y1 + y2) / 2}
    columns |= {name: summed(v * areas) / np.where(fluid, weights, 1)
                for name, v in values.items()}
    return pd.DataFrame({name: column[fluid] for name, column in columns.items()})


def field_map(frame: pd.DataFrame, colour: alt.Color, title: str, summary: str,
              shown: dict[str, str], arrows: pd.DataFrame | None = None) -> None:
    """A map of a field over its rectangle, from (0, 0) to the far edges of frame's blocks
    (on_blocks), drawn to scale: the blocks coloured by their value, and over them arrows of
    equal length that point along (u, v), at the centres of arrows' blocks. The tooltips and
    the table give the columns of shown, under its titles."""
    lx, ly = frame["x2"].max(), frame["y2"].max()
    scale = MAP_SIZE / max(lx, ly)
    # The blocks overlap a little, to leave no seams
    wx, wy = 0.025 * (frame["x2"] - frame["x1"]), 0.025 * (frame["y2"] - frame["y1"])
    drawn = frame.assign(x1=(frame["x1"] - wx).clip(0, lx), x2=(frame["x2"] + wx).clip(0, lx),
                         y1=(frame["y1"] - wy).clip(0, ly), y2=(frame["y2"] + wy).clip(0, ly))
    x = alt.X("x1:Q", title="x", scale=alt.Scale(domain=[0, lx], nice=False))
    y = alt.Y("y1:Q", title="y", scale=alt.Scale(domain=[0, ly], nice=False))
    tooltip = [alt.Tooltip(f"{name}:Q", title=heading, format=".4g")
               for name, heading in shown.items()]
    # The legend goes beneath, so that two maps fit side by side
    colour = colour.legend(orient="bottom", direction="horizontal", titleOrient="left",
                           gradientLength=min(lx * scale, 240))
    chart = alt.Chart(drawn).mark_rect().encode(x=x, x2="x2:Q", y=y, y2="y2:Q", color=colour,
                                                tooltip=tooltip)
    if arrows is not None:
        # The arrow symbol points up, and turns clockwise by its angle in degrees
        pointing = arrows.assign(
            angle=(90 - np.degrees(np.arctan2(arrows["v"], arrows["u"]))) % 360)
        chart += alt.Chart(pointing).mark_point(
            shape="arrow", filled=True, size=196, color=INK, opacity=0.75).encode(
            x=alt.X("x:Q", title="x"), y=alt.Y("y:Q", title="y"),
            angle=alt.Angle("angle:Q", scale=None),
            tooltip=[alt.Tooltip(f"{name}:Q", format=".4g") for name in ("x", "y", "u", "v")])
    # The sizes are the rectangle's, the title, axes and legend coming on top
    chart = chart.properties(title=title, width=lx * scale, height=ly * scale,
                             autosize=alt.AutoSizeParams(type="pad"))
    described(chart, summary, frame[list(shown)].rename(columns=shown), width="content")
