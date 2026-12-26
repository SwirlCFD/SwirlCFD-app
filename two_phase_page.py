"""The two-phase flows of the validation gallery, opening with surface tension: a drop at rest,
its pressure jump against Laplace's law and its spurious currents, with a phase field, a volume
fraction and a conservative level set, and a capillary wave's amplitude against Prosperetti's
(1981) solution; then Hysing et al.'s (2009) two rising bubbles against the benchmark's groups.

The results come from data/, through validation, which the tests check without Streamlit.
"""

import altair as alt
import pandas as pd
import streamlit as st

import validation as va
from charts import GREY, ORANGE, TEAL, VIOLET, described, provenance

REPOSITORY = "https://github.com/Yuvraj2710/IncompressibleCFD"
DROP_EXAMPLE = f"{REPOSITORY}/tree/master/examples/static_drop"
WAVE_EXAMPLE = f"{REPOSITORY}/tree/master/examples/capillary_wave"
BUBBLE_EXAMPLE = f"{REPOSITORY}/tree/master/examples/rising_bubble"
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
    chart = alt.Chart(frame).mark_line().encode(
        x=alt.X(f"{x}:Q", title=x), y=alt.Y(f"{y}:Q", title=y),
        color=alt.Color("Curve:N", title=None, sort=names, scale=scale, legend=legend),
        strokeDash=alt.StrokeDash("Curve:N", title=None, sort=names, scale=dashes, legend=legend),
        order=f"{x}:Q",
        tooltip=["Curve", alt.Tooltip(f"{x}:Q", format=".4g"), alt.Tooltip(f"{y}:Q", format=".4g")])
    if guide is not None:
        chart += alt.Chart(pd.DataFrame({y: [guide]})).mark_rule(
            strokeDash=[2, 3], color=GREY).encode(y=f"{y}:Q")
    described(chart.properties(title=title), summary, frame)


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
    shown = st.selectbox("Cells along the wave", grids, index=len(grids) - 1, key="wave_grid",
                         format_func=lambda n: f"{n} × {3 * n}")
    found = va.rows(history, N=shown)
    label = f"Phase field, {shown} × {3 * shown} cells"
    frame = pd.concat([
        pd.DataFrame({"ω₀t": exact.column("tau"), "a/a₀": exact.column("amplitude"),
                      "Curve": "Prosperetti (1981)"}),
        pd.DataFrame({"ω₀t": [row["tau"] for row in found],
                      "a/a₀": [row["amplitude"] for row in found], "Curve": label})])
    error = va.value(runs, "error", N=shown)
    lines(frame, "ω₀t", "a/a₀", f"Amplitude of the wave, {shown} × {3 * shown} cells",
          f"The wave's amplitude against ω₀t, from 0 to 25, some four periods: a phase field on "
          f"{shown} × {3 * shown} cells and Prosperetti's (1981) solution, which differ by at most "
          f"{error:.4f} a₀.",
          {"Prosperetti (1981)": (ORANGE, [1, 0]), label: (TEAL, [6, 3])})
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


st.title("Two-phase flows")
st.markdown(
    "Two immiscible fluids, told apart by a phase field, a volume fraction or a conservative "
    "level set, whose equations the **Model equations** page sets out. First, what surface "
    "tension does on its own: hold a drop at rest, and make a wave oscillate. Then, with "
    "gravity and fluids of different densities, a bubble that rises.")
static_drop()
st.divider()
capillary_wave()
st.divider()
rising_bubbles()
