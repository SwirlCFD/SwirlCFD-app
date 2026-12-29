"""The two-phase flows of the validation gallery, opening with surface tension: a drop at rest,
its pressure jump against Laplace's law and its spurious currents, with a phase field, a volume
fraction and a conservative level set, and a capillary wave's amplitude against Prosperetti's
(1981) solution; then Hysing et al.'s (2009) two rising bubbles against the benchmark's groups,
the Rayleigh–Taylor instability, a small wave's growth rate against linear theory and the
fingers it ends in, Martin & Moyce's (1952) collapsing water column against their measurements,
and two shapes carried by flows that bring them back.

The results come from data/, through validation, which the tests check without Streamlit.
"""

import math

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import validation as va
from charts import (GREY, ORANGE, PAPER, TEAL, VIOLET, compare, described, movable, played,
                    provenance, styles, visible)

DROP_EXAMPLE = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/static_drop"
WAVE_EXAMPLE = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/capillary_wave"
BUBBLE_EXAMPLE = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/rising_bubble"
TAYLOR_EXAMPLE = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/rayleigh_taylor"
ADVECTION_EXAMPLE = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/interface_advection"
DAM_EXAMPLE = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/dam_break"
FEATFLOW = ("https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/"
            "bubble.html")
#: The bubbles' charts: each quantity's column in the history, its title, and the benchmark's
#: points on it, as the columns of its value and of its time, or the time itself.
BUBBLE_CHARTS = (("v", "Rise velocity", (("v_1", "t_v1"), ("v_2", "t_v2"))),
                 ("circularity", "Circularity", (("c_min", "t_c"),)),
                 ("y", "Centre of mass", (("y_3", 3.0),)))
#: How the fluids are told apart, as the drop's tables name it, and as the page does.
METHODS = {"phase field": "Phase field", "volume of fluid": "Volume of fluid",
           "level set": "Conservative level set"}
#: The drop's fluids, by the density around the drop.
FLUIDS = {1.0: "1 and 1", 0.1: "1 and 0.1"}


def lines(frame: pd.DataFrame, x: str, y: str, title: str, summary: str,
          curves: dict[str, tuple[str, list[int]]], guide: float | None = None) -> None:
    """The curves of frame's column "Curve" against x, each in its colour and its dashes, and a
    horizontal guide."""
    names = list(curves)
    scale = alt.Scale(domain=names, range=[colour for colour, _ in curves.values()])
    dashes = alt.Scale(domain=names, range=[dash for _, dash in curves.values()])
    legend = alt.Legend(orient="bottom", columns=3)
    chart = visible(alt.Chart(frame).mark_line().encode(
        x=alt.X(f"{x}:Q", title=x), y=alt.Y(f"{y}:Q", title=y),
        color=alt.Color("Curve:N", title=None, sort=names, scale=scale, legend=legend),
        strokeDash=alt.StrokeDash("Curve:N", title=None, sort=names, scale=dashes, legend=legend),
        order=f"{x}:Q",
        tooltip=["Curve", alt.Tooltip(f"{x}:Q", format=".4g"), alt.Tooltip(f"{y}:Q", format=".4g")]))
    if guide is not None:
        chart += alt.Chart(pd.DataFrame({y: [guide]})).mark_rule(
            strokeDash=[2, 3], color=GREY).encode(y=f"{y}:Q")
    described(movable(chart, "Curve").properties(title=title), summary, frame)


def static_drop() -> None:
    """The drop at rest: the pressure through it, its jump and its currents."""
    runs = va.read("static_drop.csv")
    pressure = va.read("static_drop_pressure.csv")
    st.header("Static drop")
    st.markdown(
        "A circular drop of radius 0.25 at rest in a unit box with no-slip walls, its surface "
        "tension $\\sigma = 1$ and both fluids' kinematic viscosity 0.1. Nothing should move, "
        "and the pressure inside the drop should exceed the pressure outside it by "
        "$\\sigma/R$, Laplace's law. A discretization whose surface tension no pressure "
        "gradient balances keeps the drop stirring instead: its spurious currents. MAC2 with "
        f"RK3CN on N × N cells, as the package's [static_drop]({DROP_EXAMPLE}) example runs it: "
        "the phase field, its interface $2\\varepsilon$ wide for $\\varepsilon = 2h$, to a "
        "residual of $10^{-10}$, and the volume fraction and the level set to $t = 2$. The "
        "pressure along the line through the drop's centre on 128 × 128 cells:")
    frame = pd.DataFrame({"x": pressure.column("x"), "p − p(corner)": pressure.column("p"),
                          "Curve": [METHODS[m] for m in pressure.column("method")]})
    lines(frame, "x", "p − p(corner)", "Pressure through the drop's centre",
          "The pressure along y = 0.5, less the corner's, with a phase field, a volume fraction "
          "and a conservative level set on 128 × 128 cells: near 0 outside the drop and near "
          "4 = σ/R inside it, 0.25 < x < 0.75. The dotted guide is Laplace's 4.",
          dict(zip(METHODS.values(), ((TEAL, [1, 0]), (ORANGE, [1, 0]), (GREY, [6, 3])))),
          guide=4.0)
    table = []
    for method, density in dict.fromkeys(zip(runs.column("method"), runs.column("density"))):
        found = va.rows(runs, method=method, density=density)
        errors = [va.laplace_error(row) for row in found]
        for row, error, order in zip(found, errors,
                                     [None] + va.observed([r["N"] for r in found], errors)):
            table.append({"Method": METHODS[method], "Densities": FLUIDS[density], "N": row["N"],
                          "R": f"{row['radius']:.4f}", "Δp": f"{row['jump']:.4f}",
                          "σ/R": f"{row['laplace']:.4f}", "Error": f"{100 * error:.4f}%",
                          "Order": "–" if order is None else f"{order:.2f}",
                          "max |u|, end": va.shown_error(row["velocity_end"]),
                          "max |u|, run": va.shown_error(row["velocity_run"])})
    st.dataframe(pd.DataFrame(table), hide_index=True, height="content")
    st.caption("Densities of the drop and of the fluid around it; max |u| is the largest velocity "
               "component, at the end of the run and over all of it.")

    def finest(method, density=1.0):
        return va.rows(runs, method=method, density=density, N=128)[0]
    field, fraction, level = (finest(method) for method in METHODS)
    st.markdown(
        "Every method's pressure jump converges to Laplace's at about second order or faster. "
        "On 128 × 128 cells, with fluids of the same density, it is off by "
        f"{100 * va.laplace_error(field):.3f}% with the phase field, "
        f"{100 * va.laplace_error(fraction):.3f}% with the volume fraction and "
        f"{100 * va.laplace_error(level):.4f}% with the level set, and a density ratio of 10 "
        "changes the last two little.\n\n"
        "- **The phase field** ends as a smaller drop: near a curved interface $\\phi$ shifts "
        "off ±1 on both sides, and the drop gives up the volume that takes, so its jump is "
        f"compared with $\\sigma/R$ at the radius it settles at, {field['radius']:.4f} on the "
        "finest grid. Its currents end at rounding: at rest its capillary force is a discrete "
        "gradient, which the pressure cancels.\n"
        "- **The volume fraction** keeps the drop's volume, and its currents die to rounding "
        "too, once the interface has moved to where its height functions give one curvature "
        "all round.\n"
        "- **The level set** comes nearest to Laplace's jump, but its currents do not vanish: "
        "its curvature is uniform across the interface's band only to second order. By "
        f"$t = 2$ they are down to {va.shown_error(level['velocity_end'])} on 128 × 128 cells, "
        f"and on 32 × 32, where the drop is 8 cells in radius, to "
        f"{va.shown_error(va.rows(runs, method='level set', density=1.0, N=32)[0]['velocity_end'])}.")
    provenance("static_drop.csv")


def capillary_wave() -> None:
    """The capillary wave: its amplitude against Prosperetti's, on four grids."""
    runs = va.read("capillary_wave.csv")
    history = va.read("capillary_wave_history.csv")
    exact = va.read("prosperetti1981.csv")
    st.header("Capillary wave")
    st.markdown(
        "A wave of wavelength 1 and amplitude $a_0 = 0.01$ on the interface between two fluids "
        "of density 1 and kinematic viscosity $1/\\sqrt{3000}$, without gravity, in a box 3 "
        "high, periodic along $x$. Surface tension, $\\sigma = 1$, pulls the wave flat, it "
        "overshoots, and it oscillates while the viscosity damps it. Prosperetti (1981) solved "
        "the small wave between two unbounded fluids; $\\omega_0 = \\sqrt{\\sigma k^3/2}$ is "
        "its frequency without viscosity. A phase field, its interface $2\\varepsilon$ wide "
        "for $\\varepsilon = 2h$, with the mobility $10^{-4}$, on N × 3N cells with MAC2 and "
        f"RK3CN, as the package's [capillary_wave]({WAVE_EXAMPLE}) example runs it:")
    grids = runs.column("N")
    names = {n: f"{n} × {3 * n} cells" for n in grids}
    look = styles(names.values())
    picked = compare("Grids to compare", names, "wave_grid", grids[-1])
    frame = pd.concat([
        pd.DataFrame({"ω₀t": exact.column("tau"), "a/a₀": exact.column("amplitude"),
                      "Curve": "Prosperetti (1981)"}),
        *(pd.DataFrame({"ω₀t": [row["tau"] for row in va.rows(history, N=n)],
                        "a/a₀": [row["amplitude"] for row in va.rows(history, N=n)],
                        "Curve": names[n]}) for n in picked)])
    lines(frame, "ω₀t", "a/a₀", "Amplitude of the wave",
          "The wave's amplitude against ω₀t, from 0 to 25, some four periods: Prosperetti's "
          "(1981) solution, and a phase field on "
          + ", on ".join(f"{names[n]}, which differs from it by at most "
                         f"{va.value(runs, 'error', N=n):.4f} a₀" for n in picked) + ".",
          {"Prosperetti (1981)": (ORANGE, [1, 0])} | {names[n]: look[names[n]] for n in picked})
    errors = runs.column("error")
    st.dataframe(pd.DataFrame([
        {"Cells": f"{row['N']} × {3 * row['N']}", "ε": f"{row['epsilon']:.5f}",
         "Steps": row["steps"], "Largest difference / a₀": f"{e:.4f}",
         "Order": "–" if order is None else f"{order:.2f}"}
        for row, e, order in zip(va.rows(runs), errors, [None] + va.observed(grids, errors))]),
        hide_index=True)
    st.markdown(
        f"The largest difference falls from {errors[0]:.3f} $a_0$ on the coarsest grid to "
        f"{errors[-1]:.4f} $a_0$ on the finest. It is mostly one of phase: on a coarse grid the "
        "wave oscillates too slowly, and falls behind. Most of it comes from the interface's "
        "width rather than from the cells, and both halve together here.")
    provenance("capillary_wave.csv")


def bubble_chart(case: int, column: str, title: str, points: tuple) -> None:
    """A quantity of the bubble of case against time, by each method on the finest grid, and
    the benchmark groups' values of it at the times they take them."""
    history = va.read("rising_bubble_history.csv")
    groups = [row for row in va.rows(va.read("rising_bubble_references.csv"), case=case)
              if row["source"] in va.BUBBLE_GROUPS]
    frame = pd.concat([pd.DataFrame(
        {"t": [row["t"] for row in found], title: [row[column] for row in found], "Curve": name})
        for method, name in METHODS.items()
        for found in [va.rows(history, case=case, method=method, N=256)]])
    marks = pd.DataFrame([
        {"t": when if isinstance(when, float) else row[when], title: row[name],
         "Curve": "Hysing et al. (2009)", "Group": row["source"]}
        for name, when in points for row in groups if row[name] == row[name]])
    names = [*METHODS.values(), "Hysing et al. (2009)"]
    legend = alt.Legend(orient="bottom", columns=1, symbolType="stroke", symbolSize=300)
    colour = alt.Color("Curve:N", title=None, sort=names, legend=legend,
                       scale=alt.Scale(domain=names, range=[TEAL, ORANGE, GREY, VIOLET]))
    # Dashes, as the curves run over one another; the points' own is a dot in the legend
    dash = alt.StrokeDash("Curve:N", title=None, sort=names, legend=legend,
                          scale=alt.Scale(domain=names, range=[[1, 0], [6, 3], [2, 2], [3, 30]]))
    x = alt.X("t:Q", title="t")
    y = alt.Y(f"{title}:Q", title=title, scale=alt.Scale(zero=False))
    shown = [alt.Tooltip("t:Q", format=".4g"), alt.Tooltip(f"{title}:Q", format=".4g")]
    chart = alt.Chart(frame).mark_line().encode(
        x=x, y=y, color=colour, strokeDash=dash, order="t:Q", tooltip=["Curve", *shown])
    chart += alt.Chart(marks).mark_point(filled=True, size=60, opacity=1).encode(
        x=x, y=y, color=colour, tooltip=["Group", *shown])
    described(chart.properties(title=f"{title}, case {case}"),
              f"{title} of the bubble of case {case} from t = 0 to 3 with a phase field, a volume "
              f"fraction and a conservative level set on 256 × 512 cells, and {len(marks)} points "
              "of the benchmark's three groups.", pd.concat([frame, marks]))


def interfaces(flows: dict[str, str], key: str, width: float, height: float, size: int,
               summary: str) -> None:
    """The interfaces of flows, each named by its title, side by side and played in time, in
    boxes of this width and height, size pixels wide."""
    table = va.read("unsteady_interfaces.csv")
    found = {title: va.rows(table, flow=flow) for flow, title in flows.items()}
    times = sorted({row["t"] for rows in found.values() for row in rows})
    frame = pd.DataFrame([{"Flow": title, "t": row["t"], "x": row["x1"], "y": row["y1"],
                           "x2": row["x2"], "y2": row["y2"]}
                          for title, rows in found.items() for row in rows])

    def draw(k: int) -> None:
        chart = alt.Chart(frame[frame["t"] == times[k]]).mark_rule(
            clip=True, strokeWidth=2, color=TEAL).encode(
            x=alt.X("x:Q", title="x", scale=alt.Scale(domain=[0, width], nice=False),
                    axis=alt.Axis(tickCount=5)), x2="x2:Q",
            y=alt.Y("y:Q", title="y", scale=alt.Scale(domain=[0, height], nice=False),
                    axis=alt.Axis(tickCount=5)), y2="y2:Q",
            tooltip=[alt.Tooltip("x:Q", format=".3f"), alt.Tooltip("y:Q", format=".3f")])
        if len(flows) > 1:
            chart = chart.encode(column=alt.Column("Flow:N", title=None, sort=list(found)))
        else:
            chart = chart.properties(autosize=alt.AutoSizeParams(type="pad"))
        st.altair_chart(chart.properties(width=size, height=round(size * height / width),
                                         description=summary),
                        width="content", key=f"chart_{key}")

    played(key, "t", times, draw)
    st.caption(summary)
    provenance("unsteady_interfaces.csv")


def bubble_table(case: int) -> None:
    """The benchmark's quantities of the bubble of case: the groups', and each run's."""
    def shown(row, name, decimals=4):
        return "–" if row[name] != row[name] else f"{row[name]:.{decimals}f}"
    table = []
    for row in (va.rows(va.read("rising_bubble_references.csv"), case=case)
                + va.rows(va.read("rising_bubble.csv"), case=case)):
        ours = "method" in row
        table.append({"": METHODS[row["method"]] if ours else row["source"],
                      "N": str(row["N"]) if ours else "–", "c_min": shown(row, "c_min"),
                      "at t": shown(row, "t_c", 3), "v_max": shown(row, "v_1"),
                      "at t ": shown(row, "t_v1", 3)})
        if case == 2:
            table[-1] |= {"v_max,2": shown(row, "v_2"), "at t  ": shown(row, "t_v2", 3),
                          "c(2)": shown(row, "c_2"), "y_c(2)": shown(row, "y_2")}
        table[-1]["y_c(3)"] = shown(row, "y_3")
    st.dataframe(pd.DataFrame(table), hide_index=True, height="content")


def rising_bubbles() -> None:
    """Hysing et al.'s two rising bubbles against the benchmark's groups."""
    st.header("Rising bubbles")
    st.markdown(
        "The benchmark of Hysing et al. (2009): a bubble of radius 0.25 rises from rest through "
        "a heavier fluid, under the gravity 0.98, in a box 1 wide and 2 high, no-slip at the "
        "bottom and the top and free-slip at the sides. In case 1 the fluid around is 10 times "
        "as dense and as viscous as the bubble, and the bubble settles into an ellipse; in "
        "case 2 it is 1000 times as dense and 100 times as viscous, with less surface tension, "
        "and the bubble spreads into a skirt that trails two thin filaments. MAC2 with RK3CN "
        f"on N × 2N cells to $t = 3$, as the package's [rising_bubble]({BUBBLE_EXAMPLE}) "
        "example runs it, the phase field's interface $2\\varepsilon$ wide for "
        "$\\varepsilon = 2h$, with the mobility $10^{-5}$.")
    st.markdown(
        "The benchmark follows the bubble's centre of mass $y_c$, its rise velocity $v_c$ and its "
        "circularity, the perimeter of the circle of its area over its own perimeter. The "
        f"points are the values that its three groups, TP2D, FreeLIFE and MooNMD, [publish]"
        f"({FEATFLOW}) for their finest meshes. Their time series state no licence, so the "
        "page does not reproduce them.")
    interfaces({"bubble 1": "Case 1", "bubble 2": "Case 2"}, "bubbles", 1, 2, 150,
               "The interfaces of the two bubbles from t = 0 to 3, 0.1 apart, with a volume "
               "fraction on 64 × 128 cells: case 1's settles into an ellipse, and case 2's "
               "spreads into a skirt.")
    for tab, case in zip(st.tabs(["Case 1: density ratio 10", "Case 2: density ratio 1000"]),
                         (1, 2)):
        with tab:
            for place, chart in zip(st.columns(3), BUBBLE_CHARTS):
                with place:
                    bubble_chart(case, *chart)
            bubble_table(case)
            if case == 1:
                off = {method: 100 * va.bubble_deviation(1, method, 256) for method in METHODS}
                coarse = {method: 100 * va.bubble_deviation(1, method, 64) for method in METHODS}
                st.markdown(
                    "$c_{min}$ is the least circularity, $v_{max}$ the peak rise velocity and "
                    "$y_c(3)$ the centre of mass's height at $t = 3$. On 64 × 128 cells the "
                    f"volume fraction is within {coarse['volume of fluid']:.2f}% of TP2D's in all "
                    f"three, the level set within {coarse['level set']:.1f}% and the phase field "
                    f"within {coarse['phase field']:.0f}%; on 256 × 512 they are within "
                    f"{off['volume of fluid']:.2f}%, {off['level set']:.2f}% and "
                    f"{off['phase field']:.1f}%. The phase field's error shrinks with its "
                    "interface's width: Aland & Voigt's (2012) phase field, whose interface is "
                    "0.64 times as wide as the one on 256 × 512 cells, lies between it and the "
                    "groups.")
            else:
                st.markdown(
                    "$v_{max,2}$ is the largest rise velocity after $t = 1.5$, and $c(2)$ and "
                    "$y_c(2)$ are the circularity and the height at $t = 2$. Up to about then "
                    "the groups agree; later, as the filaments thin, they part, and their least "
                    "circularities range from 0.46 to 0.59, so there is no one answer to come "
                    "near. The volume fraction and the level set find the second peak on every "
                    "grid, the level set's nearing the groups' as its profile thins. The phase "
                    "field's bubble only slows down after $t = 1.5$ on the two coarser grids, "
                    "where its $v_{max,2}$ is no peak, and speeds up a little on 256 × 512 "
                    "cells.")
    provenance("rising_bubble.csv")


def growth_rates() -> None:
    """A small wave's amplitude on each grid, and its growth rates against linear theory."""
    runs, wave = va.read("rayleigh_taylor_growth.csv"), va.read("rayleigh_taylor_wave.csv")
    sharp = runs.column("sharp")[0]
    grids = [row["N"] for row in va.rows(runs, width="2h")]
    st.subheader("A small wave")
    st.markdown(
        "A wave of amplitude $a_0 = 10^{-3}$, nearly without viscosity (Re = 10⁶) and surface "
        "tension ($\\sigma = 10^{-5}$), grows from rest as $a_0\\cosh(nt)$ while it is small. "
        f"For a sharp interface $n = \\sqrt{{Agk}} = {sharp:.4f}$; for one as smooth as the phase "
        "field's, Rayleigh's equation gives a lower $n$, which nears the sharp one's as "
        "$\\varepsilon$ falls. The runs' $n$ is fitted over $0.5 \\le t \\le 2$.")
    times = sorted({row["t"] for row in va.rows(wave, N=grids[-1])})
    curves = {f"{n} × {4 * n} cells": (colour, dash) for n, colour, dash in zip(
        grids, (GREY, ORANGE, TEAL), ([2, 2], [6, 3], [1, 0]))}
    frame = pd.concat([pd.DataFrame(
        {"t": [row["t"] for row in found], "a/a₀": [row["amplitude"] for row in found],
         "Curve": name}) for n, name in zip(grids, curves) for found in [va.rows(wave, N=n)]]
        + [pd.DataFrame({"t": times, "a/a₀": np.cosh(sharp * np.array(times)),
                         "Curve": "Sharp interface"})])
    lines(frame, "t", "a/a₀", "Amplitude of the small wave, ε = 2h",
          f"The small wave's amplitude against t, from 0 to 2: on {len(grids)} grids with the "
          "interface's ε = 2h, and a sharp interface's cosh(nt), which grows faster and which the "
          "runs near as the grid is refined.",
          curves | {"Sharp interface": (VIOLET, [8, 2, 2, 2])})
    st.dataframe(pd.DataFrame([
        {"ε": f"{'2h = ' if row['width'] == '2h' else ''}{row['epsilon']:.5f}",
         "Cells": f"{row['N']} × {4 * row['N']}", "Steps": row["steps"], "n": f"{row['n']:.4f}",
         "Its profile's n": f"{row['profile']:.4f}",
         "Off it": f"{100 * va.relative(row['n'], row['profile']):+.2f}%",
         "Off the sharp one's": f"{100 * va.relative(row['n'], row['sharp']):+.2f}%"}
        for row in va.rows(runs)]), hide_index=True, height="content")
    fixed = va.rows(runs, width="fixed", N=grids[-1])[0]
    finest = va.rows(runs, width="2h", N=grids[-1])[0]
    st.markdown(
        f"With $\\varepsilon = {fixed['epsilon']}$ on every grid, the growth rate settles "
        f"{100 * va.relative(fixed['n'], fixed['profile']):.1f}% above its own profile's. With "
        "$\\varepsilon = 2h$ it nears the sharp interface's, and is "
        f"{-100 * va.relative(finest['n'], sharp):.1f}% below it on the finest grid, where the "
        f"profile's own is {-100 * va.relative(finest['profile'], sharp):.1f}% below: the "
        "interface's width makes most of the gap.")
    provenance("rayleigh_taylor_growth.csv")


def fingers() -> None:
    """The instability at Re = 3000: the finest grid's phase field, and each grid's fronts."""
    found = pd.DataFrame(va.rows(va.read("rayleigh_taylor_field.csv")))
    fronts = va.read("rayleigh_taylor_fronts.csv")
    grids = sorted(set(fronts.column("N")))
    end = max(fronts.column("t"))
    st.subheader("The bubble and the spike")
    st.markdown(
        "The same fluids at Re = 3000 with $\\sigma = 10^{-3}$, from a wave of amplitude 0.1: the "
        "light fluid rises at $x = 0$ as a bubble, and the heavy one falls at $x = 1/2$ as a "
        "spike, which rolls up at its sides. No published table of the fronts in this setup "
        "was found, so the grids are compared with one another only.")
    left, right = st.columns([2, 3])
    with left:
        bottom, top = found["y"].min() - 1 / 128, found["y"].max() + 1 / 128
        # Each block is 3 pixels wide, on the pixels' edges, to leave no seams
        size = 3 * 64
        drawn = found.assign(x1=found["x"] - 1 / 128, x2=found["x"] + 1 / 128,
                             y1=found["y"] - 1 / 128, y2=found["y"] + 1 / 128)
        chart = alt.Chart(drawn).mark_rect().encode(
            x=alt.X("x1:Q", title="x", scale=alt.Scale(domain=[0, 1], nice=False),
                    axis=alt.Axis(values=[0, 0.5, 1])), x2="x2:Q",
            y=alt.Y("y1:Q", title="y", scale=alt.Scale(domain=[bottom, top], nice=False)),
            y2="y2:Q",
            color=alt.Color("phi:Q", title="φ", legend=alt.Legend(
                orient="bottom", direction="horizontal", titleOrient="left", gradientLength=120,
                values=[-1, 0, 1]),
                scale=alt.Scale(domain=[-1, 0, 1], range=[TEAL, PAPER, ORANGE], clamp=True)),
            tooltip=[alt.Tooltip("x:Q", format=".3f"), alt.Tooltip("y:Q", format=".3f"),
                     alt.Tooltip("phi:Q", title="φ", format=".3f")])
        described(chart.properties(title=f"Phase field at t* = {end:g}", width=size,
                                   height=size * (top - bottom),
                                   autosize=alt.AutoSizeParams(type="pad")),
                  f"The phase field at t* = {end:g} on {grids[-1]} × {4 * grids[-1]} cells, "
                  f"averaged over blocks of 4 × 4, from y = {bottom:g} to {top:g}: the heavy "
                  "fluid, φ = 1, falls in the middle as a spike that rolls up at its sides, and "
                  "the light one, φ = −1, rises on either side of it.",
                  found.rename(columns={"phi": "φ"}), width="content")
    with right:
        frame = pd.concat([pd.DataFrame(
            {"t*": [row["t"] for row in rows], "Height": [row[name] for row in rows],
             "Curve": f"{n} × {4 * n} cells", "Front": name})
            for n in grids for rows in [va.rows(fronts, N=n)] for name in ("bubble", "spike")])
        names = [f"{n} × {4 * n} cells" for n in grids]
        legend = alt.Legend(orient="bottom", columns=1, symbolType="stroke", symbolSize=300)
        chart = alt.Chart(frame).mark_line(point=True).encode(
            x=alt.X("t*:Q"), y=alt.Y("Height:Q", title="Height above the interface at rest"),
            detail="Front:N",
            color=alt.Color("Curve:N", title=None, sort=names, legend=legend,
                            scale=alt.Scale(domain=names, range=[GREY, ORANGE, TEAL])),
            strokeDash=alt.StrokeDash("Curve:N", title=None, sort=names, legend=legend,
                                      scale=alt.Scale(domain=names,
                                                      range=[[2, 2], [6, 3], [1, 0]])),
            tooltip=["Curve", "Front", alt.Tooltip("t*:Q"), alt.Tooltip("Height:Q", format=".4f")])
        described(chart.properties(title="The bubble's front and the spike's tip", height=560),
                  f"The heights of the bubble's front, which rises, and of the spike's tip, which "
                  f"falls, above the undisturbed interface from t* = 0.5 to {end:g} on "
                  f"{len(grids)} grids.", frame)
    st.dataframe(pd.DataFrame([
        {"Cells": f"{n} × {4 * n}", "Steps": va.value(fronts, "steps", N=n, t=end)}
        | {f"{name.capitalize()}, t* = {t:g}": f"{va.value(fronts, name, N=n, t=t):.4f}"
           for name in ("bubble", "spike") for t in (1, 2, 3)} for n in grids]), hide_index=True)
    moves = {name: [abs(va.value(fronts, name, N=b, t=end) - va.value(fronts, name, N=a, t=end))
                    for a, b in zip(grids, grids[1:])] for name in ("bubble", "spike")}
    st.markdown(
        f"$t^* = t\\sqrt{{Ag}}$. At $t^* = {end:g}$ the bubble's front moves by "
        f"{moves['bubble'][0]:.3f} and then {moves['bubble'][1]:.3f} from grid to grid. The spike's "
        f"tip, which the roll-up thins, moves by {moves['spike'][0]:.3f} and then "
        f"{moves['spike'][1]:.3f}, about first order.")
    provenance("rayleigh_taylor_fronts.csv")


def rayleigh_taylor() -> None:
    """A heavier fluid over a lighter one: a small wave's growth, and the fingers it ends in."""
    st.header("Rayleigh–Taylor instability")
    st.markdown(
        "A heavier fluid lies over a lighter one, three times as dense for the Atwood number "
        "$A = (\\rho_1 - \\rho_2)/(\\rho_1 + \\rho_2) = 0.5$, and gravity pulls it through. The "
        "box is 1 wide and 4 high, periodic across and no-slip at the bottom and the top, the "
        "interface at $y = 2 + a_0\\cos(2\\pi x)$ and both fluids at rest at first. A phase "
        "field with the mobility $10^{-4}$ on N × 4N cells with MAC2 and RK3CN, as the package's "
        f"[rayleigh_taylor]({TAYLOR_EXAMPLE}) example runs it.")
    growth_rates()
    fingers()


def interface_map(method: str, shape: str, time: float, title: str, summary: str,
                  exact: list[tuple[float, float]], left: float, bottom: float,
                  side: float) -> None:
    """The interfaces of a shape at a time, by a method on each grid drawn, over the exact one,
    in the square of this side from (left, bottom)."""
    table = va.rows(va.read("interface_advection_segments.csv"), method=method, shape=shape,
                    time=time)
    grids = sorted({row["N"] for row in table})
    colours = dict(zip(grids, (GREY, ORANGE, TEAL) if len(grids) == 3 else (TEAL,)))
    names = [*(["Exact"] if exact else []), *(f"{n} × {n} cells" for n in grids)]
    frame = pd.DataFrame([{"x": row["x1"], "y": row["y1"], "x2": row["x2"], "y2": row["y2"],
                           "Curve": f"{row['N']} × {row['N']} cells"} for row in table]
                         + [{"x": a[0], "y": a[1], "x2": b[0], "y2": b[1], "Curve": "Exact"}
                            for a, b in zip(exact, exact[1:])])
    def axis(first):
        step = 0.2 if side > 0.5 else 0.1
        return alt.Axis(format=".1f", values=[round(k * step, 1) for k in range(11)
                                              if first <= k * step + 1e-9 <= first + side + 1e-6])
    chart = alt.Chart(frame).mark_rule(clip=True, strokeWidth=1.5).encode(
        x=alt.X("x:Q", title="x", scale=alt.Scale(domain=[left, left + side], nice=False),
                axis=axis(left)), x2="x2:Q",
        y=alt.Y("y:Q", title="y", scale=alt.Scale(domain=[bottom, bottom + side], nice=False),
                axis=axis(bottom)), y2="y2:Q",
        color=alt.Color("Curve:N", title=None, sort=names, scale=alt.Scale(
            domain=names, range=[*([VIOLET] if exact else []), *colours.values()]),
            legend=alt.Legend(orient="bottom", columns=1, symbolType="stroke", symbolSize=300)),
        tooltip=["Curve", alt.Tooltip("x:Q", format=".4f"), alt.Tooltip("y:Q", format=".4f")])
    described(chart.properties(title=title, width=200, height=200,
                               autosize=alt.AutoSizeParams(type="pad")), summary,
              frame.rename(columns={"x": "x₁", "y": "y₁", "x2": "x₂", "y2": "y₂"}),
              width="content")


def interface_advection() -> None:
    """Two shapes carried by flows that bring them back, against where they started."""
    runs = va.read("interface_advection.csv")
    st.header("Interface advection")
    st.markdown(
        "The interface on its own, carried by a prescribed flow that brings it back, so that its "
        "end can be set against its start. Rider & Kothe's (1998) **single vortex** winds a disk "
        "of radius 0.15 into a thin spiral until $t = T/2$ and unwinds it again by $T = 8$. "
        "Zalesak's (1979) **slotted disk** turns once about the box's centre. No momentum "
        "equation is solved: this tests the methods that move the interface, as the package's "
        f"[interface_advection]({ADVECTION_EXAMPLE}) example does.")
    for tab, method in zip(st.tabs(["Volume of fluid", "Conservative level set"]),
                           ("volume of fluid", "level set")):
        with tab:
            name = {"volume of fluid": "volume fraction"}.get(method, METHODS[method].lower())
            spiral, back, slotted = st.columns(3)
            with spiral:
                interface_map(method, "vortex", 0.5, "Single vortex at T/2",
                              "The disk wound into a spiral at T/2, on 128 × 128 cells, as a "
                              f"{name}.", [], 0, 0, 1)
            with back:
                interface_map(method, "vortex", 1, "Single vortex at T",
                              "The disk come back at T, on three grids, over the circle it "
                              f"started from, as a {name}.", va.circle(), 0.3, 0.35, 0.6)
            with slotted:
                interface_map(method, "slotted disk", 1, "Slotted disk after one turn",
                              "The slotted disk after one turn, on three grids, over its exact "
                              f"boundary, as a {name}.", va.slotted_disk(), 0.3, 0.55, 0.4)
            table = []
            for shape, title in (("vortex", "Single vortex"), ("slotted disk", "Slotted disk")):
                found = va.rows(runs, method=method, shape=shape)
                orders = va.observed([row["N"] for row in found],
                                     [row["error_end"] for row in found])
                table += [{"Shape": title, "Cells": f"{row['N']} × {row['N']}",
                           "Error, start": va.shown_error(row["error_start"]),
                           "Error, end": va.shown_error(row["error_end"]),
                           "Order": "–" if order is None else f"{order:.2f}",
                           "Change in volume": f"{row['volume_change']:.0e}"}
                          for row, order in zip(found, [None, *orders])]
            st.dataframe(pd.DataFrame(table), hide_index=True, height="content")
    volume = max(abs(change) for change in runs.column("volume_change"))
    ratios = {shape: [b["error_end"] / a["error_end"] for a, b in zip(
        va.rows(runs, method="volume of fluid", shape=shape),
        va.rows(runs, method="level set", shape=shape))] for shape in ("vortex", "slotted disk")}
    lost = va.rows(runs, method="level set", shape="vortex", N=32)[0]["c_max"]
    st.markdown(
        "The error is the interface's largest distance from the exact one. Both methods keep the "
        f"disk's volume to rounding, within {volume:.0e} of it, and the fraction between 0 and "
        "1. On the vortex's coarsest grid the spiral's arm is thinner than the cells, and the "
        f"disk does not come back whole: the level set's fraction peaks at {lost:.2f} there. On "
        "the slotted disk the error is that of the slot's corners, which round off as they go, "
        "so it falls more slowly. The level set's error is "
        f"{min(ratios['vortex']):.1f} to {max(ratios['vortex']):.1f} times the volume fraction's "
        f"on the vortex, and {min(ratios['slotted disk']):.1f} to "
        f"{max(ratios['slotted disk']):.1f} times on the slotted disk.")
    provenance("interface_advection.csv")


def dam_chart(method: str, y: str, title: str, axis: str, scale: float, measured: str,
              times: str) -> None:
    """The surge front or the residual column on each grid by a method against time, t times
    scale, and Martin & Moyce's points."""
    history, found = va.read("dam_break_history.csv"), va.read(measured)
    grids = sorted(set(history.column("N")))
    across = "T = √2 t" if scale != 1 else "t"
    curves = [f"{2 * n} × {n} cells" for n in grids]
    names = [*curves, "Martin & Moyce (1952)"]
    frame = pd.concat([pd.DataFrame(
        {across: [scale * row["t"] for row in rows], axis: [row[y] for row in rows], "Curve": name})
        for n, name in zip(grids, curves) for rows in [va.rows(history, method=method, N=n)]])
    marks = pd.DataFrame({across: found.column(times), axis: found.column(y),
                          "Curve": names[-1]})
    legend = alt.Legend(orient="bottom", columns=2, symbolType="stroke", symbolSize=300)
    colour = alt.Color("Curve:N", title=None, sort=names, legend=legend, scale=alt.Scale(
        domain=names, range=[GREY, ORANGE, TEAL, VIOLET]))
    # Dashes, as the curves run over one another; the points' own is a dot in the legend
    dash = alt.StrokeDash("Curve:N", title=None, sort=names, legend=legend, scale=alt.Scale(
        domain=names, range=[[2, 2], [6, 3], [1, 0], [3, 30]]))
    x, y = alt.X(f"{across}:Q", title=across), alt.Y(f"{axis}:Q", title=axis)
    shown = [alt.Tooltip(f"{across}:Q", format=".3g"), alt.Tooltip(f"{axis}:Q", format=".3f")]
    chart = alt.Chart(frame).mark_line().encode(
        x=x, y=y, color=colour, strokeDash=dash, order=f"{across}:Q", tooltip=["Curve", *shown])
    chart += alt.Chart(marks).mark_point(filled=True, size=45, opacity=1).encode(
        x=x, y=y, color=colour, tooltip=["Curve", *shown])
    described(chart.properties(title=title),
              f"{title}, {axis}, against {across} on {len(grids)} grids, with the {len(marks)} "
              "points of Martin & Moyce (1952).", pd.concat([frame, marks]))


def dam_table(method: str, name: str, at: str, found: str, measured: str) -> None:
    """The runs' values at each of Martin & Moyce's points."""
    runs, reference = va.read(name), va.read(measured)
    st.dataframe(pd.DataFrame([
        {at: f"{row[at]:.2f}", "Martin & Moyce": f"{row[found]:.2f}"}
        | {f"{2 * n} × {n}": f"{va.value(runs, found, method=method, N=n, **{at: row[at]}):.3f}"
           for n in sorted(set(runs.column("N")))}
        for row in va.rows(reference)]), hide_index=True, height="content")


def dam_break() -> None:
    """Martin & Moyce's collapsing column: its surge front and its height at the wall."""
    st.header("Dam break")
    st.markdown(
        "Martin & Moyce (1952) filmed a column of water, $a$ = 2¼ inches wide and twice as high, "
        "as it collapsed in air. Here it stands against the left wall of a tank 5 wide and 2.5 "
        "high in units of $a$, no-slip all round, with the densities, viscosities and surface "
        "tension of water and air at 20 °C: a density ratio of 829, and a Reynolds number "
        "$\\sqrt{ga}\\,a/\\nu$ of about 42 600. MAC2 with RK3CN and van Leer's limiter, as the "
        f"package's [dam_break]({DAM_EXAMPLE}) example runs it, to $t = 2.5$ in units of "
        "$\\sqrt{a/g}$, just before the water reaches the far wall.")
    st.markdown(
        "$Z$ is how far the water has spread along the floor, from its left wall, in units of "
        "$a$, and $H$ the height of what is left of the column at that wall, over its first.")
    interfaces({"dam break": "Dam break"}, "dam", 5, 2.5, 320,
               "The water's surface from t = 0 to 2.5, 0.1 apart, with a volume fraction on "
               "160 × 80 cells: the column collapses, and its front runs along the floor to the "
               "right.")
    for tab, method in zip(st.tabs(["Volume of fluid", "Conservative level set"]),
                           ("volume of fluid", "level set")):
        with tab:
            front, column = st.columns(2)
            with front:
                dam_chart(method, "Z", "Surge front", "Z", math.sqrt(2),
                          "martin_moyce_front.csv", "T")
                st.markdown("When the front reaches each $Z$, as $T = \\sqrt2\\,t$:")
                dam_table(method, "dam_break_front.csv", "Z", "T", "martin_moyce_front.csv")
            with column:
                dam_chart(method, "H", "Residual column", "H", 1, "martin_moyce_column.csv", "t")
                st.markdown("The column's height $H$ at each $t$:")
                dam_table(method, "dam_break_column.csv", "t", "H", "martin_moyce_column.csv")
    height = max(abs(off) for method in ("volume of fluid", "level set")
                 for n in (40, 80, 160) for off in va.dam_differences("column", method, n))
    early = [-off for method in ("volume of fluid", "level set")
             for off in va.dam_differences("front", method, 160)[1:]]
    st.markdown(
        f"The residual column follows Martin & Moyce's to within {height:.3f} at every time they "
        "give, by both methods on every grid. The front runs ahead of theirs: on the finest grid "
        f"it reaches each position from $Z = 1.22$ on earlier by {min(early):.2f} to "
        f"{max(early):.2f} in $T$. Part of that may lie in the clock. They could not record when "
        "the motion began, and set every record of the front to the same time, $T = 1.19$, at "
        "$Z = 1.44$.")
    provenance("dam_break_history.csv")


st.title("Two-phase flows")
st.markdown(
    "Two immiscible fluids, told apart by a phase field, a volume fraction or a conservative "
    "level set, whose equations the **Model equations** page sets out. First, what surface "
    "tension does on its own: hold a drop at rest, and make a wave oscillate. Then, with "
    "gravity and fluids of different densities, a bubble that rises, and a heavier fluid that "
    "falls through a lighter one and a column of water that collapses in air. "
    "Last, the interface alone, carried by a flow.")
static_drop()
st.divider()
capillary_wave()
st.divider()
rising_bubbles()
st.divider()
rayleigh_taylor()
st.divider()
dam_break()
st.divider()
interface_advection()
