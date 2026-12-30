"""The lid-driven cavity of the validation gallery: the package's centreline profiles
against Ghia, Ghia & Shin (1982) at Re = 100 and Botella & Peyret (1998) at Re = 1000,
with their errors in L∞, and the Reynolds number at which the steady flow loses its stability.

The results come from data/, through validation, which the tests check without
Streamlit.
"""

import altair as alt
import pandas as pd
import streamlit as st

import validation as va
from charts import APP_REPOSITORY, GREY, ORANGE, TEAL, VIOLET, described, profile, provenance

EXAMPLE = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/lid_driven_cavity"
HOPF = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/cavity_hopf"

#: The deviation from a reference at Re = 100, which no grid brings lower: the
#: accuracy of Ghia et al.'s table itself, as the package's example finds it.
GHIA_PLATEAU = (5e-3, 9e-3)


def profiles(re: int, label: str) -> None:
    found = va.cavity_profiles(re)
    left, right = st.columns(2)
    with left:
        profile("u", "y", (found.y, found.u), (found.reference_y, found.reference_u), label,
                found.source, f"x = 0.5 at Re = {re}", upright=True)
    with right:
        profile("v", "x", (found.x, found.v), (found.reference_x, found.reference_v), label,
                found.source, f"y = 0.5 at Re = {re}", upright=False)


st.title("Lid-driven cavity")
st.markdown(
    "The unit square, its lid ($y = 1$) sliding at $u = 1$, with no slip on the other three "
    "walls, at the Reynolds number $\\mathrm{Re} = UL/\\nu$. It is the standard first test of "
    "an incompressible solver. The package's flow is scored by its velocity on the two "
    "centrelines, $u$ along $x = 0.5$ and $v$ along $y = 0.5$, against a published table at "
    "its points $y_i$ and $x_i$:")
st.latex(r"e_u = \max_i \left|u_h(0.5, y_i) - u_{\mathrm{ref}}(y_i)\right|, \qquad "
         r"e_v = \max_i \left|v_h(x_i, 0.5) - v_{\mathrm{ref}}(x_i)\right|")
st.markdown(
    "the errors in $L^\\infty$ over the table's points. MAC2's and MAC4's profiles are "
    "interpolated between the faces where they hold the velocity, linearly and cubically, and "
    f"the DGSEM's are its polynomials. The package's [example]({EXAMPLE}) runs these cases.")

st.header("Re = 100, against Ghia, Ghia & Shin (1982)")
st.markdown(
    "Each solution is run to a steady state, MAC2 with central convection. The table below "
    "gives the largest deviation of each from Ghia et al.'s table of 17 points.")
profiles(100, "MAC2, 128 × 128 cells")
table = va.read("cavity_re100_deviations.csv")
st.dataframe(pd.DataFrame({"Solution": table.column("solution"),
                           "e_u": table.column("u"), "e_v": table.column("v")}),
             hide_index=True, column_config={
                 "e_u": st.column_config.NumberColumn("e_u, u along x = 0.5", format="%.2e"),
                 "e_v": st.column_config.NumberColumn("e_v, v along y = 0.5", format="%.2e")})
st.markdown(
    f"From 32 cells a side on, the deviation no longer falls: it settles near "
    f"{GHIA_PLATEAU[0]:.0e} in $u$ and {GHIA_PLATEAU[1]:.0e} in $v$, as MAC4 and the DGSEM, "
    "which agree with each other far closer than that, find too. That is the accuracy of the "
    "table itself: Ghia et al.'s data are good for a plot, but cannot measure the error of a "
    "solution. At Re = 1000, Botella & Peyret's can.")
provenance("cavity_re100_deviations.csv")

st.header("Re = 1000, against Botella & Peyret (1998)")
st.markdown(
    "Botella & Peyret's Chebyshev solution, with the singularity at the lid's corners "
    "subtracted, is accurate to about seven digits, so its deviation is the error of the "
    "discretization. MAC2 runs with van Leer convection to a steady state.")
profiles(1000, "MAC2, 256 × 256 cells")
errors = va.read("cavity_re1000_errors.csv")
sizes, eu, ev = errors.column("N"), errors.column("u"), errors.column("v")
ou, ov = va.orders(sizes, eu), va.orders(sizes, ev)
def shown(order):
    return "–" if order is None else f"{order:.2f}"


st.dataframe(pd.DataFrame({"N": sizes, "e_u": eu, "order_u": [shown(o) for o in ou], "e_v": ev,
                           "order_v": [shown(o) for o in ov]}),
             hide_index=True, column_config={
                 "N": st.column_config.NumberColumn("Cells a side"),
                 "e_u": st.column_config.NumberColumn("e_u", format="%.2e"),
                 "order_u": st.column_config.TextColumn("Order in u"),
                 "e_v": st.column_config.NumberColumn("e_v", format="%.2e"),
                 "order_v": st.column_config.TextColumn("Order in v")})
rows = pd.DataFrame({"N": sizes * 2, "error": eu + ev,
                     "centreline": ["e_u"] * len(sizes) + ["e_v"] * len(sizes)})
# A guide of second order, below the errors so as not to hide them
start = min(eu[0], ev[0]) / 2
line = pd.DataFrame({"N": [sizes[0], sizes[-1]],
                     "error": [start, start * (sizes[0] / sizes[-1]) ** 2],
                     "centreline": "second order"})
curves = ["e_u", "e_v", "second order"]
colour = alt.Color("centreline:N", title=None, legend=alt.Legend(orient="bottom"), sort=curves,
                   scale=alt.Scale(domain=curves, range=[TEAL, ORANGE, GREY]))
log_x = alt.X("N:Q", title="Cells a side", axis=alt.Axis(values=sizes),
              scale=alt.Scale(type="log", domain=[sizes[0] / 1.25, sizes[-1] * 1.25], nice=False))
log_y = alt.Y("error:Q", title="Error in L∞", scale=alt.Scale(type="log"))
chart = (alt.Chart(rows).mark_line(point=True).encode(
             x=log_x, y=log_y, color=colour,
             tooltip=["centreline", "N", alt.Tooltip("error:Q", format=".3e")])
         + alt.Chart(line).mark_line(strokeDash=[4, 4]).encode(x=log_x, y=log_y, color=colour))
low, high = min(ou[1:] + ov[1:]), max(ou[1:] + ov[1:])
described(chart.properties(title="Error against the cells a side"),
          f"The errors e_u and e_v on {', '.join(map(str, sizes))} cells a side, on logarithmic "
          f"axes: they fall at orders between {low:.2f} and {high:.2f}, as the dashed guide of "
          "second order does.",
          rows.rename(columns={"N": "Cells a side", "error": "Error", "centreline": "Centreline"}))

st.subheader("Extrema of the centrelines")
st.markdown(
    "The smallest $u$ along $x = 0.5$ and the largest and smallest $v$ along $y = 0.5$, with "
    "where each lies, against Papadopoulos's independent benchmark, which agrees with "
    "Botella & Peyret to about $10^{-7}$.")
reference = va.read("cavity_re1000_extrema.csv")
names = ["umin", "umin_y", "vmax", "vmax_x", "vmin", "vmin_x"]
extrema = pd.DataFrame([[f"MAC2, {N} × {N}", *row[3:]] for N, row in zip(sizes, errors.rows)]
                       + [["Papadopoulos", *reference.rows[0]]], columns=["Solution", *names])
st.dataframe(extrema, hide_index=True, column_config={
    name: st.column_config.NumberColumn(label, format="%.5f") for name, label in zip(names, [
        "min u", "at y", "max v", "at x", "min v", "at x"])})
provenance("cavity_re1000_errors.csv")

st.header("Re ≈ 8000, where the flow starts to oscillate")
st.markdown(
    "From a Reynolds number of about 8000 on the steady flow still exists, but it is "
    "unstable: a small disturbance grows as $e^{\\sigma t}\\cos \\omega t$, and the flow settles into "
    "an oscillation, a Hopf bifurcation. It comes at the critical Reynolds number "
    "$\\mathrm{Re}_c$, where the growth rate $\\sigma$ of the least stable oscillation vanishes, "
    f"with the angular frequency $\\omega_c$. The package's [study]({HOPF}) finds it on MAC2's uniform "
    "cells in two ways: from runs in time, whose oscillation decays below $\\mathrm{Re}_c$ at the "
    "rate $\\sigma$, and from the eigenvalues of the flow linearized about the steady one, by the "
    "package's `steady_state` and `leading_modes`.")
rates, critical = va.read("cavity_hopf_rates.csv"), va.read("cavity_hopf_critical.csv")
HOPF_COLOURS = {"Runs, 256 × 256 cells": TEAL, "Runs, 512 × 512 cells": ORANGE,
                "Eigenvalues, 256 × 256 cells": VIOLET, "King et al. (2026)": GREY}


def computed(method: str, cells) -> str:
    return f"{method.capitalize()}, {cells} × {cells} cells"


# Each pair of runs' line goes on to where it crosses zero, at Re_c
found = [{"curve": computed(row["method"], row["N"]), "re": row["re"], "sigma": 1e3 * row["sigma"]}
         for row in va.rows(rates)]
found += [{"curve": computed("runs", row["N"]), "re": row["re_low"], "sigma": 0.0}
          for row in va.rows(critical, solution="runs")]
growth = pd.DataFrame(found)
published = pd.DataFrame([{"curve": "King et al. (2026)",
                           "re": va.value(critical, "re_low", solution="King et al. (2026)")}])
hopf_colour = alt.Color("curve:N", title=None, sort=list(HOPF_COLOURS),
                        legend=alt.Legend(orient="bottom", columns=2, labelLimit=300),
                        scale=alt.Scale(domain=list(HOPF_COLOURS), range=list(HOPF_COLOURS.values())))
hopf_x = alt.X("re:Q", title="Re", scale=alt.Scale(domain=[7980, 8250], nice=False),
               axis=alt.Axis(format="d"))
hopf_y = alt.Y("sigma:Q", title="Growth rate σ, 10⁻³ U/L")
tips = ["curve", alt.Tooltip("re:Q", title="Re", format=".1f"),
        alt.Tooltip("sigma:Q", title="σ, 10⁻³ U/L", format=".3f")]
runs = growth[growth["curve"].str.startswith("Runs")]
modes = growth[growth["curve"].str.startswith("Eigenvalues")]
described((alt.Chart(published).mark_rule(strokeDash=[4, 4], strokeWidth=2).encode(
               x=hopf_x, color=hopf_colour, tooltip=tips[:2])
           + alt.Chart(runs).mark_line(point=alt.OverlayMarkDef(size=50)).encode(
               x=hopf_x, y=hopf_y, color=hopf_colour, tooltip=tips)
           + alt.Chart(modes).mark_point(shape="diamond", size=170, strokeWidth=2).encode(
               x=hopf_x, y=hopf_y, color=hopf_colour, tooltip=tips)
           ).properties(title="Growth rate of the least stable oscillation", height=460),
          "The growth rate σ against Re, below zero where the oscillation decays: the line through "
          "each grid's two runs goes on to where it vanishes, at Re_c, which on the finer grid lies "
          "closer to King et al.'s, the dashed line. The eigenvalues fall on the runs' line.",
          growth.rename(columns={"curve": "Curve", "re": "Re", "sigma": "σ, 10⁻³ U/L"}))


def spanned(low: float, high: float) -> str:
    return f"{low:.1f}" if low == high else f"{low:.1f} to {high:.1f}"


st.dataframe(pd.DataFrame([{
    "Source": (computed(row["solution"], row["N"]) if row["solution"] in ("runs", "eigenvalues")
               else "Runs, extrapolated" if row["solution"] == "extrapolated" else row["solution"]),
    "Re_c": spanned(row["re_low"], row["re_high"]),
    "ω_c": "–" if row["omega"] != row["omega"] else f"{row['omega']:.4g}"}
    for row in va.rows(critical)]), hide_index=True, width="stretch")
st.markdown(
    "On 256 cells a side the bifurcation comes 2.6% late and on 512 0.7%, an error that falls "
    "about fourfold, as at second order. The extrapolation at that order lies within 0.1% of "
    "King et al.'s and Auteri et al.'s Reynolds numbers and 0.2% of King et al.'s frequency. "
    "The eigenvalues give the runs' $\\mathrm{Re}_c$ and $\\omega_c$ on the same grid to 0.04%.")
[recorded] = {row["version"] for row in va.rows(rates)}
script, _ = va.provenance("cavity_hopf_critical.csv")
st.caption(f"Worked out beforehand by the package's [study]({HOPF}) with SwirlCFD {recorded}, whose "
           f"recorded results [`{script}`]({APP_REPOSITORY}/blob/main/{script}) reads.")
