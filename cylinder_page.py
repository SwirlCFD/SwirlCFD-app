"""The cylinder in a channel of the validation gallery: Schäfer & Turek's (1996) three cases,
steady at Re = 20, shedding vortices at Re = 100, and with the inflow rising and falling, the
drag, the lift, the pressure difference across the cylinder and the Strouhal number against
FEATFLOW's reference values.

The results come from data/, through validation, which the tests check without Streamlit.
"""

import math

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import validation as va
from charts import GREY, ORANGE, PAPER, TEAL, VIOLET, described, played, provenance

EXAMPLE = "https://github.com/Yuvraj2710/SwirlCFD-Verification/tree/main/validation/cylinder_channel"
FEATFLOW = ("https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/"
            "flow/dfg_benchmark")
#: Each grid's curve, by its cells across the cylinder: its colour and its dashes.
CURVES = {20: (GREY, [6, 3]), 40: (ORANGE, [1, 0]), 80: (TEAL, [1, 0])}
REFERENCE = "FEATFLOW"

runs = va.read("cylinder_channel.csv")
references = va.read("cylinder_channel_references.csv")
series = va.read("cylinder_channel_series.csv")


def grid(n: int) -> str:
    return f"{n} cells across"


def table(case: int) -> None:
    """A case's quantities on each grid, with their differences from the reference: relative,
    or in time for a time."""
    found = []
    for quantity, (label, decimals) in va.CYLINDER_QUANTITIES.items():
        if not va.rows(references, case=case, quantity=quantity):
            continue
        reference = va.value(references, case=case, quantity=quantity)
        row = {"Quantity": label}
        for n in CURVES:
            value = va.value(runs, case=case, n=n, quantity=quantity)
            difference = (va.signed(value - reference, 4) if quantity.startswith("t_")
                          else va.percent(va.relative(value, reference)))
            row[grid(n)] = f"{value:.{decimals}f} ({difference})"
        found.append(row | {REFERENCE: f"{reference:.{decimals}f}"})
    st.dataframe(pd.DataFrame(found), hide_index=True)


def against_time(case: int, name: str, label: str, grids: tuple, summary: str,
                 points: pd.DataFrame | None = None, levels: tuple = ()) -> None:
    """A quantity of a case against time on the grids given, with the reference's points on it,
    or its extremes as levels."""
    frame = pd.DataFrame([{"t": row["t"], label: row[name], "Curve": grid(row["n"])}
                          for row in va.rows(series, case=case) if row["n"] in grids])
    names = [grid(n) for n in grids] + [REFERENCE]
    scale = alt.Scale(domain=names, range=[CURVES[n][0] for n in grids] + [VIOLET])
    legend = alt.Legend(orient="bottom", columns=2, symbolType="stroke", symbolSize=300)
    colour = alt.Color("Curve:N", title=None, sort=names, scale=scale, legend=legend)
    dashes = alt.StrokeDash("Curve:N", title=None, sort=names, legend=legend, scale=alt.Scale(
        domain=names, range=[CURVES[n][1] for n in grids] + [[2, 2] if levels else [1, 0]]))
    x = alt.X("t:Q", title="t", scale=alt.Scale(domain=[frame["t"].min().round(), frame["t"].max()],
                                                nice=False))
    y = alt.Y(f"{label}:Q", title=label, scale=alt.Scale(zero=False))
    tooltip = ["Curve", alt.Tooltip("t:Q", format=".4f"), alt.Tooltip(f"{label}:Q", format=".4f")]
    chart = alt.Chart(frame).mark_line(strokeWidth=1.5).encode(
        x=x, y=y, color=colour, strokeDash=dashes, order="t:Q", tooltip=tooltip)
    if levels:
        chart += alt.Chart(pd.DataFrame({label: levels, "Curve": REFERENCE})).mark_rule(
            strokeWidth=1.5).encode(y=y, color=colour, strokeDash=dashes)
    if points is not None:
        chart += alt.Chart(points.assign(Curve=REFERENCE)).mark_point(
            filled=True, size=90, opacity=1).encode(x=x, y=y, color=colour, tooltip=tooltip)
    described(chart.properties(title=label, height=320), summary, frame)


def vorticity_map(found: pd.DataFrame, length: float, title: str) -> alt.LayerChart:
    """The vorticity at nodes 0.01 apart in the channel's first length, drawn to scale."""
    # The nodes are 3 pixels apart, and each block reaches 2 either side of its own, on the
    # pixels' edges, to leave no seams
    pixels = 3 / 0.01
    half = 2 / pixels
    drawn = found.assign(x1=found["x"] - half, x2=found["x"] + half,
                         y1=found["y"] - half, y2=found["y"] + half)
    x = alt.X("x1:Q", title="x", scale=alt.Scale(domain=[0, length], nice=False),
              axis=alt.Axis(values=[0, 0.5, 1, 1.5, 2]))
    y = alt.Y("y1:Q", title="y", scale=alt.Scale(domain=[0, 0.41], nice=False),
              axis=alt.Axis(values=[0, 0.2, 0.4]))
    colour = alt.Color("vorticity:Q", title="ω", scale=alt.Scale(
        domain=[-30, 0, 30], range=[TEAL, PAPER, ORANGE], clamp=True), legend=alt.Legend(
            orient="bottom", direction="horizontal", titleOrient="left", gradientLength=240,
            values=[-30, -15, 0, 15, 30]))
    angle = np.linspace(0, 2 * np.pi, 73)
    circle = pd.DataFrame({"x1": 0.2 + 0.05 * np.cos(angle), "y1": 0.2 + 0.05 * np.sin(angle),
                           "k": range(73)})
    chart = (alt.Chart(drawn).mark_rect(clip=True).encode(
                 x=x, x2="x2:Q", y=y, y2="y2:Q", color=colour,
                 tooltip=[alt.Tooltip("x:Q", format=".2f"), alt.Tooltip("y:Q", format=".2f"),
                          alt.Tooltip("vorticity:Q", title="ω", format=".1f")])
             + alt.Chart(circle).mark_line(filled=True, fill=GREY, color=GREY).encode(
                 x=x, y=y, order="k:Q"))
    return chart.properties(title=title, width=length * pixels, height=0.41 * pixels,
                            autosize=alt.AutoSizeParams(type="pad"))


def vortices() -> None:
    """Case 2's vorticity at t = 12."""
    field = va.read("cylinder_channel_vorticity.csv")
    found = pd.DataFrame({name: field.column(name) for name in field.header})
    described(vorticity_map(found, 2.2, "Case 2: the vorticity at t = 12"),
              "The vorticity ω = ∂v/∂x − ∂u/∂y at t = 12, on 40 cells across the cylinder, the "
              "grey disk: vortices of either sign leave its two sides in turn and drift down the "
              "channel. Beyond ±30, next to the cylinder and the walls, the colours stay at "
              "their ends.",
              found.rename(columns={"vorticity": "ω"}), width="content")


def shedding() -> None:
    """A cycle of case 2's vorticity, played in time."""
    field = va.read("unsteady_vorticity.csv")
    found = pd.DataFrame({name: field.column(name) for name in field.header})
    frames = len(field.header) - 2
    summary = (f"The vorticity near the cylinder over one cycle of period T, in {frames} "
               "snapshots, on 20 cells across the cylinder: a vortex leaves its upper side, "
               "and half a cycle later one of the other sign leaves its lower side.")

    def draw(k: int) -> None:
        now = found[["x", "y"]].assign(vorticity=found[f"w{k}"])
        st.altair_chart(vorticity_map(now, 1.5, "Case 2: the vorticity over a cycle")
                        .properties(description=summary), width="content", key="chart_shedding")

    played("shedding", "t/T", [round(k / frames, 2) for k in range(frames)], draw)
    st.caption(summary)
    provenance("unsteady_vorticity.csv")


def reference(case: int, quantity: str) -> float:
    return va.value(references, case=case, quantity=quantity)


def within(case: int, *quantities: str, n: int = 80) -> str:
    """The percentage of the reference that quantities lie within, rounded up to two digits."""
    largest = max(100 * abs(va.relative(va.value(runs, case=case, n=n, quantity=quantity),
                                        reference(case, quantity))) for quantity in quantities)
    unit = 10.0 ** (math.floor(math.log10(largest)) - 1)
    return f"{math.ceil(largest / unit) * unit:.2g}%"


st.title("Cylinder in a channel")
st.markdown(
    "Schäfer & Turek's (1996) benchmark. A cylinder of diameter $D = 0.1$ stands at "
    "$(0.2, 0.2)$, a little below the centreline of the channel $(0, 2.2) \\times (0, 0.41)$, "
    "so that the flow lifts it. A parabola of mean velocity $\\bar{U}$ enters on the left and "
    "leaves through an outflow on the right, and the Reynolds number is "
    "$\\mathrm{Re} = \\bar{U} D / \\nu$ with $\\nu = 10^{-3}$. MAC2 holds the cylinder as an "
    "immersed body, which its square cells do not follow. RK3CN runs at its default step on "
    "20, 40 and 80 cells across the cylinder, up to 1760 × 328 in all, as the package's "
    f"[example]({EXAMPLE}) runs them.")
vortices()
st.markdown(
    "The references are the values on FEATFLOW's benchmark pages, "
    f"[2D-1]({FEATFLOW}1_re20.html), [2D-2]({FEATFLOW}2_re100.html) and "
    f"[2D-3]({FEATFLOW}3_re100.html): Nabh's spectral solution for case 1, and their finest "
    "grid's for cases 2 and 3. The drag and the lift are the coefficients "
    "$C_D = 2 F_x / (\\bar{U}^2 D)$ and $C_L = 2 F_y / (\\bar{U}^2 D)$ of the fluid's force on "
    "the cylinder, and $\\Delta p$ is the pressure at its front less that at its back. In "
    "brackets are the differences from the references, in percent, or in time for a time.")

st.header("Case 1: steady, Re = 20")
table(1)
errors = [abs(va.relative(va.value(runs, case=1, n=n, quantity="cd"), reference(1, "cd")))
          for n in CURVES]
st.markdown(
    "The drag converges at orders "
    + " and ".join(f"{order:.2f}" for order in va.observed(list(CURVES), errors))
    + ". The lift is some 500 times smaller, so the coarsest grid is far off it, but from 40 "
    f"cells across it is within {within(1, 'cl', n=40)}. The pressure difference converges "
    "more slowly, as the pressure next to an immersed body does.")

st.header("Case 2: vortices shed, Re = 100")
st.markdown(
    "From rest, the wake begins to swing and settles into a cycle. The run goes to $t = 12$, and "
    "the extremes and the Strouhal number $\\mathrm{St} = D f / \\bar{U}$, of the frequency $f$, "
    "are those of its last cycle, from one least lift to the next:")
table(2)
left, right = st.columns(2)
for column, name, label in ((left, "cd", "Drag coefficient"), (right, "cl", "Lift coefficient")):
    with column:
        low, high = reference(2, f"{name}_min"), reference(2, f"{name}_max")
        against_time(2, name, label, (80,),
                     f"The {label.lower()} from t = 10 to 12 on 80 cells across the cylinder, with "
                     f"FEATFLOW's extremes, {low:.4f} and {high:.4f}, dashed.".replace("-", "−"),
                     levels=(low, high))
st.markdown(
    f"On 80 cells across, the Strouhal number is within {within(2, 'St')} of FEATFLOW's, the "
    f"drag's extremes within {within(2, 'cd_min', 'cd_max')} and the "
    f"lift's within {within(2, 'cl_min', 'cl_max')}. The drag swings "
    "twice in each cycle, once for the vortex from each side. The lift's swing is what needs the "
    "cells: on 20 across, its maximum is a third short.")
shedding()

st.header("Case 3: the inflow rising and falling")
st.markdown(
    "The inflow of case 2 times $\\sin(\\pi t / 8)$, over $0 \\leq t \\leq 8$: from rest up to "
    "Re = 100 at $t = 4$, and back to rest. The coefficients take the peak's "
    "$\\bar{U} = 1$.")
table(3)
grids = tuple(CURVES)
against_time(3, "cl", "Lift coefficient", grids,
             "The lift coefficient against time on 20, 40 and 80 cells across the cylinder, with "
             f"FEATFLOW's maximum, {reference(3, 'cl_max'):.4f} at t = {reference(3, 't_cl'):.3f}: "
             "it swings only once the inflow is falling, the later and the less the coarser the "
             "grid.",
             points=pd.DataFrame({"t": [reference(3, "t_cl")],
                                  "Lift coefficient": [reference(3, "cl_max")]}))
left, right = st.columns(2)
with left:
    against_time(3, "cd", "Drag coefficient", grids,
                 "The drag coefficient against time on the three grids, with FEATFLOW's maximum, "
                 f"{reference(3, 'cd_max'):.4f} at t = {reference(3, 't_cd'):.3f}: it rises and "
                 "falls with the inflow, and the grids' curves all but coincide.",
                 points=pd.DataFrame({"t": [reference(3, "t_cd")],
                                      "Drag coefficient": [reference(3, "cd_max")]}))
with right:
    against_time(3, "dp", "Pressure difference", grids,
                 "The pressure difference across the cylinder against time on the three grids, "
                 f"with FEATFLOW's at t = 8, −{-reference(3, 'dp8'):.4f}: below zero, as the "
                 "pressure that slows the fluid down rises along the channel.",
                 points=pd.DataFrame({"t": [8.0], "Pressure difference": [reference(3, "dp8")]}))
st.markdown(
    f"On 80 cells across, the drag's maximum is within {within(3, 'cd_max')} of FEATFLOW's, "
    f"the lift's within {within(3, 'cl_max')} and $\\Delta p$ at the end within "
    f"{within(3, 'dp8')}. The lift peaks after the inflow does, as the vortices go on "
    "growing while it slows. On 20 cells across they grow too slowly, and the largest swing is "
    "the next one.")
provenance("cylinder_channel.csv")
