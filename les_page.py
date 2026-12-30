"""Large-eddy simulation of the validation gallery: the turbulent channel at Re_τ = 178 and the
lid-driven cube at Re = 12 000 with each model of the small eddies and without one, against
direct numerical simulations.

The results come from data/, through validation, which the tests check without Streamlit.
"""

import altair as alt
import pandas as pd
import streamlit as st

import validation as va
from charts import APP_REPOSITORY, GREY, ORANGE, TEAL, described

EXAMPLES = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation"
BOUFFANAIS = "https://arxiv.org/abs/0709.0222"

channel = va.read("les_channel.csv")
cube = va.read("les_cube.csv")


def deviations(rows: list[dict], name: str, reference: float, colours: dict[str, str],
               title: str, summary: str) -> None:
    """How far a quantity lies from the direct simulation's with each model, a dot for each grid,
    on a line that stands for the direct simulation."""
    frame = pd.DataFrame([{"Model": va.LES_MODELS[row["model"]], "Cells": va.cells(row["grid"]),
                           "difference": va.relative(row[name], reference)} for row in rows])
    models = [label for label in va.LES_MODELS.values() if label in set(frame["Model"])]
    cells = [va.cells(grid) for grid in colours]
    chart = alt.Chart(pd.DataFrame({"zero": [0]})).mark_rule(strokeDash=[4, 4], strokeWidth=2, color=GREY).encode(
        x="zero:Q") + alt.Chart(frame).mark_point(filled=True, size=110, opacity=1).encode(
        x=alt.X("difference:Q", title="difference from the direct simulation",
                axis=alt.Axis(format="+.0%")),
        y=alt.Y("Model:N", title=None, sort=models,
                axis=alt.Axis(labelLimit=200, labelOverlap=False, grid=True)),
        color=alt.Color("Cells:N", sort=cells, legend=alt.Legend(orient="bottom"),
                        scale=alt.Scale(domain=cells, range=list(colours.values()))),
        shape=alt.Shape("Cells:N", sort=cells, legend=alt.Legend(orient="bottom")),
        tooltip=["Model", "Cells", alt.Tooltip("difference:Q", format="+.1%")])
    described(chart.properties(title=title, height=360), summary,
              frame.assign(difference=[va.percent(d) for d in frame["difference"]]).rename(
                  columns={"difference": "Difference"}))


def recorded(table: va.Table, example: str) -> None:
    """Who worked the results out, and with which version of the package."""
    [version] = {row["version"] for row in va.rows(table)} - {"reference"}
    st.caption(f"Recorded by [SwirlCFD-Verification]({EXAMPLES}/{example}) with SwirlCFD {version}, "
               f"and read by [`julia/results/slow/large_eddies.jl`]({APP_REPOSITORY}/blob/main/"
               "julia/results/slow/large_eddies.jl).")


st.title("Large-eddy simulation")
st.markdown(
    "A large-eddy simulation follows the large eddies of a turbulent flow in 3D and in time, and a "
    "model gives an eddy viscosity to stand for those smaller than the cells. MAC2 takes four "
    "models, whose equations are on the **Model equations** page. Here each runs beside no model at "
    "all, against direct numerical simulations, which resolve every eddy. On cells as coarse as "
    "these, the errors of the discretization and of the model mix, and may offset each other.")

st.header("Channel at Re_τ = 178, against Moser, Kim & Mansour (1999)")
st.markdown(
    "The flow between two walls, driven by a pressure gradient and periodic along $x$ and $z$, in "
    "a box $2\\pi$ long, 2 high and $\\pi$ deep, averaged over $t$ = 50 to 200 in units of the half "
    "height over the friction velocity. The cells cluster at the walls, where the first centres lie "
    "at $y^+$ = 0.59. The coarser grid's are $\\Delta x^+$ = 35 long and $\\Delta z^+$ = 17.5 deep, "
    "and the finer's half of each:")
[dns] = va.rows(channel, model="DNS")
runs = [row for row in va.rows(channel) if row["model"] != "DNS"]
COLOURS = {"32x48x32": ORANGE, "64x48x64": TEAL}
left, right = st.columns(2)
with left:
    deviations(runs, "ub", dns["ub"], COLOURS, "Bulk velocity",
               "How far each run's bulk velocity lies from the direct simulation's: below it "
               "without a model and with Smagorinsky's, above it with the others, and closer on "
               "the finer grid.")
with right:
    deviations(runs, "k_peak", dns["k_peak"], COLOURS, "Peak of the turbulent kinetic energy",
               "How far the peak of each run's turbulent kinetic energy lies from the direct "
               "simulation's: closest without a model on the finer grid, and furthest above with "
               "the dynamic model on the coarser one.")
st.dataframe(pd.DataFrame([{
    "Cells": va.cells(row["grid"]), "Model": va.LES_MODELS[row["model"]],
    "U_b⁺": f"{row['ub']:.2f} ({va.percent(va.relative(row['ub'], dns['ub']))})",
    "U_c⁺": f"{row['uc']:.2f} ({va.percent(va.relative(row['uc'], dns['uc']))})",
    "τ_w": f"{row['tau_w']:.3f}",
    "k⁺ peak": f"{row['k_peak']:.2f} ({va.percent(va.relative(row['k_peak'], dns['k_peak']))})",
    "at y⁺": f"{row['k_peak_y']:.1f}"} for row in runs] + [{
        "Cells": "–", "Model": "Direct simulation", "U_b⁺": f"{dns['ub']:.2f}",
        "U_c⁺": f"{dns['uc']:.2f}", "τ_w": "1", "k⁺ peak": f"{dns['k_peak']:.2f}",
        "at y⁺": f"{dns['k_peak_y']:.1f}"}]), hide_index=True)
st.markdown(
    "$U_b^+$ and $U_c^+$ are the bulk and centreline velocities, and $\\tau_w$ the viscous stress on "
    "the walls, which carries the whole load, 1, where the eddy viscosity vanishes there. "
    "Smagorinsky's does not, undamped as here, with a constant of 0.1: it takes over a third of the "
    "load, and pushes the peak of $k$ away from the walls. WALE, Vreman's and the dynamic model "
    "keep the stress on the walls right, but the flow runs too fast and its $k$ peaks too high. "
    "Here running without a model comes closest in the bulk velocity and in the peak of $k$, "
    "and on the finer grid within 2% of the direct simulation.")
recorded(channel, "les_channel")

st.header("Lid-driven cube at Re = 12 000, against Leriche & Gavrilakis (2000)")
st.markdown(
    "A cube whose lid slides along $x$, slowing to rest at its edges, where turbulence near the "
    "downstream walls meets a core almost laminar. $\\langle K \\rangle$ is the kinetic energy in "
    "the cube, averaged in time, and $\\langle \\kappa \\rangle$ the part of it in the "
    f"fluctuations, as [Bouffanais, Deville & Leriche (2007)]({BOUFFANAIS}) give them for the direct "
    "simulation and for their own large-eddy simulations. Averages over $t$ = 200 to 600, in units "
    "of half the side over the lid's speed:")
references = {row["model"]: row for row in va.rows(cube, grid="reference")}
direct = references["DNS"]
averaged = va.rows(cube, start=200)
COLOURS = {"32x32x32": ORANGE, "48x48x48": TEAL}
left, right = st.columns(2)
with left:
    deviations(averaged, "energy", direct["energy"], COLOURS, "Kinetic energy ⟨K⟩",
               "How far each run's mean kinetic energy lies from the direct simulation's: below it "
               "in every run, least without a model and with the dynamic one on the finer grid.")
with right:
    deviations(averaged, "fluctuations", direct["fluctuations"], COLOURS,
               "Energy of the fluctuations ⟨κ⟩",
               "How far each run's energy of the fluctuations lies from the direct simulation's: "
               "above it without a model, and below it with each on the coarser grid.")
rows = []
for row in averaged:
    windows = va.rows(cube, grid=row["grid"], model=row["model"])
    spread = [va.relative(w["fluctuations"], direct["fluctuations"]) for w in windows]
    rows.append({"Simulation": f"MAC2, {va.cells(row['grid'])}", "Model": va.LES_MODELS[row["model"]],
                 "⟨K⟩": f"{row['energy']:.5f} ({va.percent(va.relative(row['energy'], direct['energy']))})",
                 "⟨κ⟩": f"{row['fluctuations']:.5f} ({va.percent(spread[0])})",
                 "⟨κ⟩ from t = 300 and 400": ", ".join(map(va.percent, spread[1:])),
                 "⟨κ⟩/⟨K⟩": f"{row['fluctuations'] / row['energy']:.4f}"})
for name, model in (("DSM", "Dynamic Smagorinsky"), ("DMM", "Dynamic mixed"), ("DNS", "–")):
    row, own = references[name], name == "DNS"
    rows.append({"Simulation": "Direct simulation" if own else "Bouffanais et al.", "Model": model,
                 "⟨K⟩": f"{row['energy']:.5f}" + ("" if own else
                        f" ({va.percent(va.relative(row['energy'], direct['energy']))})"),
                 "⟨κ⟩": f"{row['fluctuations']:.5f}" + ("" if own else
                        f" ({va.percent(va.relative(row['fluctuations'], direct['fluctuations']))})"),
                 "⟨κ⟩ from t = 300 and 400": "–",
                 "⟨κ⟩/⟨K⟩": f"{row['fluctuations'] / row['energy']:.4f}"})
st.dataframe(pd.DataFrame(rows), hide_index=True)
st.markdown(
    "Without a model the coarser grid's fluctuations hold too much energy, and each model takes "
    "some of it away, WALE and the dynamic one too much. On the finer grid the dynamic model comes "
    "within 5% of both. The flow is chaotic and the averages short: taken over the last 300 or 200 "
    "units of time instead, $\\langle \\kappa \\rangle$ moves by as much as 13 points, so smaller "
    "differences between the models mean little.")
recorded(cube, "cubic_cavity")
