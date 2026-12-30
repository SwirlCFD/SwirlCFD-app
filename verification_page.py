"""Verification: the observed orders of each discretization in space and of each time scheme,
against the package's manufactured solutions, and against the flows whose solutions are known
in closed form.

The errors come from data/, through validation, which the tests check without Streamlit.
"""

import altair as alt
import pandas as pd
import streamlit as st

import validation as va
from charts import described, provenance
from validation import shown_error as error, shown_orders as listed

REPOSITORY = "https://github.com/SwirlCFD/SwirlCFD-Core"
VERIFICATION = f"{REPOSITORY}#verification"
EXACT = "https://github.com/SwirlCFD/SwirlCFD-Verification/tree/main/validation/exact_solutions"
PALETTE = ["#1a9aa1", "#e07b39", "#5b6abf", "#8a9a9c", "#b5487a", "#3f8f4f", "#c49a2c"]


def loglog(frame: pd.DataFrame, x: str, y: str, curve: str, title: str, x_title: str,
           summary: str, height: int) -> None:
    """Errors against the size on logarithmic axes, a line for each curve. The height is the
    whole chart's, its legend included."""
    frame = frame[frame[y] > 0]
    chart = alt.Chart(frame).mark_line(point=True).encode(
        x=alt.X(f"{x}:Q", title=x_title, scale=alt.Scale(
            type="log", domain=[frame[x].min() / 1.2, frame[x].max() * 1.2], nice=False)),
        y=alt.Y(f"{y}:Q", title="largest error" if y == "error" else f"largest {y} error",
                scale=alt.Scale(type="log"),
                axis=alt.Axis(format=".0e")),
        color=alt.Color(f"{curve}:N", title=None, sort=list(dict.fromkeys(frame[curve])),
                        scale=alt.Scale(range=PALETTE), legend=alt.Legend(orient="bottom", columns=2)),
        tooltip=[curve, x, alt.Tooltip(f"{y}:Q", format=".3e")])
    described(chart.properties(title=title, height=height), summary, frame)


st.title("Verification")
st.markdown(
    "Validation asks whether the equations describe the flow; verification asks whether the "
    "package solves its equations right. A manufactured solution is a velocity and pressure "
    "chosen in advance, with the forcing that makes them exact, so the error of a run is the "
    "discretization's alone. As the grid is refined it falls as hᵏ, and the observed order "
    "k = log(e₁/e₂)/log(n₂/n₁) between two grids of n₁ and n₂ cells across should reach the "
    "discretization's formal order. The errors are the largest over the unknowns (L∞), the "
    "pressure's with its mean removed, as the package's "
    f"[verification]({VERIFICATION}) finds them.")

st.header("In space")
st.markdown(
    "The steady manufactured flow in the unit square, with no slip on its walls and RK3CN to its "
    "steady state. The default solution, at Re = 100, is even or odd about every wall; the "
    "generic one, at Re = 10, is symmetric about none and has a pressure gradient across the "
    "walls, which a wall treatment exact only for symmetric fields would miss. MAC2 is second "
    "order, MAC4 fourth, and the DGSEM of degree p order p + 1, n being its elements across:")
space = va.read("mms_space.csv")
studies = list(dict.fromkeys((row["solution"], row["flow"]) for row in va.rows(space)))
frame = pd.DataFrame([row | {"study": f"{row['solution']}, {row['flow']}"} for row in va.rows(space)])
left, right = st.columns(2)
for column, quantity in ((left, "velocity"), (right, "pressure")):
    with column:
        loglog(frame, "n", quantity, "study", f"The largest {quantity} error",
               "n, cells or elements across",
               f"The largest {quantity} error of the steady manufactured flow against n, the cells "
               "or elements across, on logarithmic axes, one line for each discretization and "
               "solution: the steeper the line, the higher the order.", height=560)
rows = []
for solution, flow in studies:
    ns, eu = va.series(space, "n", "velocity", solution=solution, flow=flow)
    _, ep = va.series(space, "n", "pressure", solution=solution, flow=flow)
    rows.append({"Discretization": solution, "Solution": flow, "n": ", ".join(map(str, ns)),
                 "Velocity error, finest": error(eu[-1]), "Velocity orders": listed(va.observed(ns, eu)),
                 "Pressure error, finest": error(ep[-1]), "Pressure orders": listed(va.observed(ns, ep)),
                 "Formal order": va.SPACE_ORDERS[solution]})
st.dataframe(pd.DataFrame(rows), hide_index=True)
st.markdown(
    "MAC4 on 16 × 16 cells beats MAC2 on 64 × 64. Its pressure is fourth order because its "
    "divergence closure at the walls is too: a third-order one leaves an O(h³) error in the "
    "normal velocity of the wall cells, whose viscous stress shifts the pressure. Van Leer's "
    "limiter makes MAC2's errors larger, ten times as large on 16 × 16 cells, but they fall "
    "faster than second order on these grids, as the limiter acts on fewer cells the finer the "
    "grid; it has no single formal order, falling back to upwind in flow away from "
    "the walls and at the flow's extrema.")
provenance("mms_space.csv")

st.header("In time")
st.markdown(
    "The transient manufactured flow, whose forcing varies in time, to T = 0.5 in n steps "
    "from each scheme's default step down, against a run in steps 16 times smaller on the same "
    "grid, so that the error in space cancels. In velocity Euler is first order, AB2 second, RK3 "
    "third, and RK3CN, which treats the viscous term by Crank–Nicolson, second; in pressure Euler "
    "is first order and the others second:")
time = va.read("mms_time.csv")
grids = ("MAC2 N=16", "MAC4 N=16", "DGSEM K=4 p=3")
frame = pd.DataFrame(va.rows(time))
FALLS = {"velocity": "Euler's falls with dt, AB2's with dt², RK3's with dt³ and RK3CN's between dt² "
                     "and dt³ on these steps.",
         "pressure": "Euler's falls with dt and the others' with dt²."}
for tab, quantity in zip(st.tabs(["Velocity", "Pressure"]), FALLS):
    with tab:
        for column, grid in zip(st.columns(3), grids):
            with column:
                loglog(frame[frame["solution"] == grid], "dt", quantity, "scheme", grid, "dt",
                       f"The largest error of {'u' if quantity == 'velocity' else 'the pressure'} at "
                       f"T = 0.5 on {grid} against the step dt, on logarithmic axes, one line for "
                       f"each time scheme: {FALLS[quantity]}", height=440)
#: The formal orders in velocity and in pressure.
FORMAL = {"Euler": "1, 1", "AB2": "2, 2", "RK3": "3, 2", "RK3CN": "2, 2"}
rows = []
for solution, scheme in dict.fromkeys((row["solution"], row["scheme"]) for row in va.rows(time)):
    ns, e = va.series(time, "n", "velocity", solution=solution, scheme=scheme)
    _, ep = va.series(time, "n", "pressure", solution=solution, scheme=scheme)
    rows.append({"Discretization": solution, "Scheme": scheme, "Steps": ", ".join(map(str, ns)),
                 "Velocity error": error(e[-1]),
                 "Velocity orders": listed(va.observed(ns, e)),
                 "Pressure error": error(ep[-1]),
                 "Pressure orders": listed(va.observed(ns, ep)),
                 "Formal orders": FORMAL[scheme]})
st.dataframe(pd.DataFrame(rows), hide_index=True, height=36 * (len(rows) + 1) + 3)
st.markdown(
    "The errors in the table are those of the most steps, and its formal orders the velocity's, then "
    "the pressure's. Each scheme keeps its order on every discretization. RK3CN is second order, but in velocity on the "
    "coarsest grids' steps the third-order part of its error, from RK3, still outweighs the "
    "second-order part; on a grid twice as fine, whose default steps are half as large, its "
    "second order shows. The projection finds a step's mean pressure, which `simulate` "
    "extrapolates to the step's end from the last two steps': that makes it second order, with "
    "RK3 too.")
provenance("mms_time.csv")

st.header("Flows with exact solutions")
st.markdown(
    "Seven flows of the Navier–Stokes equations known in closed form, which between them put to "
    "work every kind of side: walls at rest, sliding or oscillating, free-slip walls, periodic "
    "sides, inflow and outflow. Each starts from its exact solution and runs to a fixed time, or "
    "to the discretization's own steady state, as the package's "
    f"[example]({EXACT}) runs them: n is the cells or elements across a side of length 1 (or "
    "π, or 2π). With an inflow the pressure's error is also taken a quarter of the shorter side "
    "away from every corner. The errors are on the finest grid, the orders between successive "
    "grids:")
exact = va.read("exact_solutions.csv")
solutions = list(dict.fromkeys(exact.column("solution")))
for tab, solution in zip(st.tabs(solutions), solutions):
    with tab:
        rows = []
        for flow in dict.fromkeys(row["flow"] for row in va.rows(exact, solution=solution)):
            ns, eu = va.series(exact, "n", "velocity", solution=solution, flow=flow)
            _, ep = va.series(exact, "n", "pressure", solution=solution, flow=flow)
            _, ea = va.series(exact, "n", "pressure_away", solution=solution, flow=flow)
            rows.append({"Flow": flow, "n": ", ".join(map(str, ns)),
                         "Velocity": error(eu[-1]), "Orders": listed(va.observed(ns, eu)),
                         "Pressure": error(ep[-1]), "Orders ": listed(va.observed(ns, ep)),
                         "Pressure, away": error(ea[-1]),
                         "Orders away": listed(va.observed(ns, ea))})
        st.dataframe(pd.DataFrame(rows), hide_index=True)
st.markdown(
    "MAC2 converges at second order in velocity on every flow, and in pressure too but within a "
    "few cells of the corners where an inflow meets another side. There its ghost cells leave a "
    "jump of O(h²) in the velocity, which drives a pressure singularity like the lid's at the "
    "cavity's corners and makes the largest pressure error first order; away from the corners "
    "it is second order. Van Leer's limiter keeps its accuracy next to an inflow, beyond which it "
    "continues the velocity by continuity: away from the corners its pressure error in Kovasznay's "
    "flow is below central convection's on every grid. Some errors are exact or nearly so: Couette's, Stokes' and periodic "
    "Poiseuille's pressures stay zero, the velocity having no divergence on the grid. The DGSEM "
    "converges at order p + 1 in velocity and about p in pressure, imposes an inflow through its "
    "fluxes with no corner singularity, and reproduces both Poiseuille flows, polynomials of "
    "degree 2, to rounding.")
provenance("exact_solutions.csv")

st.header("With a turbulence model")
st.markdown(
    "The package's `manufactured_turbulence` adds exact fields for each turbulence model, with "
    "the sources that make them exact along the manufactured flow, whose force balances the "
    "model's eddy viscosity; with a buoyancy it adds a buoyant scalar too, which diffuses with "
    "$\\kappa + \\nu_t/\\sigma_t$, pushes the flow and produces or destroys the turbulence. The "
    "k-ε model's flow is the generic manufactured one, the others' and every one with a "
    "scalar the channel at Re = 100, whose walls the models that resolve the sublayer take. "
    "MAC2 from the exact state to t = 0.5 with RK3CN, on 16, 32 and 64 cells across; MAC2 is "
    "second order for every field:")
turbulence = va.read("mms_turbulence.csv")
models = list(dict.fromkeys(turbulence.column("model")))
for tab, model in zip(st.tabs([va.TURBULENCE_MODELS[m] for m in models]), models):
    with tab:
        found = va.rows(turbulence, model=model)
        frame = pd.DataFrame([{"n": row["n"], "error": row["error"],
                               "field": va.FIELDS[row["field"]]
                               + (", buoyant" if row["scalar"] == "buoyant" else "")}
                              for row in found])
        loglog(frame, "n", "error", "field", va.TURBULENCE_MODELS[model], "n, cells across",
               f"The largest error of each field with {va.TURBULENCE_MODELS[model]} against n, the "
               "cells across, on logarithmic axes, one line for each field without a scalar and "
               "with a buoyant one: lines of slope −2 are second order.", height=440)
        rows = []
        for scalar in ("none", "buoyant"):
            for field in dict.fromkeys(row["field"] for row in va.rows(turbulence, model=model,
                                                                       scalar=scalar)):
                ns, e = va.series(turbulence, "n", "error", model=model, scalar=scalar,
                                  field=field)
                rows.append({"Scalar": "buoyant" if scalar == "buoyant" else "none",
                             "Field": va.FIELDS[field], "Error, finest": error(e[-1]),
                             "Orders": listed(va.observed(ns, e))})
        st.dataframe(pd.DataFrame(rows), hide_index=True)
last = []
for model, scalar, field in dict.fromkeys((row["model"], row["scalar"], row["field"])
                                          for row in va.rows(turbulence)):
    ns, e = va.series(turbulence, "n", "error", model=model, scalar=scalar, field=field)
    last.append((va.observed(ns, e)[-1], model, scalar, field))
low = min(last)
st.markdown(
    f"Between 32 and 64 cells every field converges at an order from {low[0]:.2f} to "
    f"{max(last)[0]:.2f}, the lowest {va.FIELDS[low[3]]}'s with "
    f"{va.TURBULENCE_MODELS[low[1]]}" + (" and a buoyant scalar" if low[2] == "buoyant" else "")
    + ". On the coarser grids some orders lie further from 2, Spalart–Allmaras's pressure's "
    "most: there its error is not yet in its asymptotic range.")
provenance("mms_turbulence.csv")

st.header("With a phase field")
st.markdown(
    "The package's `manufactured_phase_field` adds a phase field φ between 0.61 and 0.96, where "
    "the Cahn–Hilliard equation is stable, with the source that makes it exact along the "
    "manufactured flow, whose force balances the capillary one. With two fluids, here of "
    "densities 10 and 1 and viscosities 0.05 and 0.005, the density and the viscosity follow φ, "
    "and the force balances their terms too, the mass flux of the phases' diffusion among them. "
    "The flow between walls is the generic manufactured one, and the one across periodic sides "
    "the Taylor–Green vortex. MAC2 from the exact state to t = 0.5 with RK3CN, on 16 to 128 "
    "cells across; MAC2 is second order for every field:")
phases = va.read("mms_phase_field.csv")
last = []
for tab, ratio in zip(st.tabs(["Equal densities", "Two fluids, density ratio 10"]), (1, 10)):
    with tab:
        found = va.rows(phases, density_ratio=ratio)
        frame = pd.DataFrame([{"n": row["n"], "error": row["error"], "field":
                               f"{va.FIELDS[row['field']]}, {row['flow']}"}
                              for row in found])
        fluids = "fluids of equal densities" if ratio == 1 else "two fluids of density ratio 10"
        loglog(frame, "n", "error", "field", fluids[0].upper() + fluids[1:], "n, cells across",
               f"The largest error of the velocity, the pressure and φ with {fluids} against n, "
               "the cells across, on logarithmic axes, one line for each field between walls and "
               "across periodic sides: lines of slope −2 are second order.", height=420)
        rows = []
        for flow, field in dict.fromkeys((row["flow"], row["field"]) for row in found):
            ns, e = va.series(phases, "n", "error", density_ratio=ratio, flow=flow, field=field)
            orders = va.observed(ns, e)
            last.append(orders[-1])
            rows.append({"Flow": va.PHASE_FLOWS[flow], "Quantity": va.FIELDS[field],
                         "Error, finest": error(e[-1]), "Orders": listed(orders)})
        st.dataframe(pd.DataFrame(rows), hide_index=True)
st.markdown(
    f"Between 64 and 128 cells every field converges at an order from {min(last):.2f} to "
    f"{max(last):.2f}. The runs stop at t = 0.5 rather than at a steady state, as there is none: "
    "MAC2 keeps φ's mean, which the source, taken at the cells, changes at a rate O(h²).")
provenance("mms_phase_field.csv")

st.header("The DGSEM's models")
st.markdown(
    "The DGSEM on K elements across of degree p = 2, 3 and 4, from the exact state to t = 0.5 with "
    "RK3CN: with each turbulence model against `manufactured_turbulence`, the k-ε model without its "
    "wall functions; with a phase field between walls, of equal densities and of two fluids of "
    "densities 10 and 1; and in 3D, against `ManufacturedSolution3D` at Re = 10 in a cube of "
    "no-slip walls and the Beltrami flow at Re = 100 in a periodic one. Its formal order is p + 1:")
models = va.read("mms_dgsem.csv")
met, count = 0, 0
for tab, (study, name) in zip(st.tabs(list(va.DGSEM_STUDIES.values())), va.DGSEM_STUDIES.items()):
    with tab:
        rows = []
        for column, quantity in zip(st.columns(2), ("velocity", "pressure")):
            frame = pd.DataFrame([{"n": row["n"], "error": row["error"], "degree": f"p = {row['p']}"}
                                  for row in va.rows(models, study=study, field=quantity)])
            with column:
                loglog(frame, "n", "error", "degree", f"{name}: {quantity}", "K, elements across",
                       f"The largest error of the {quantity} against K, the elements across, on "
                       "logarithmic axes, one line for each degree: the higher the degree, the "
                       "lower the line.", height=380)
        for field in dict.fromkeys(row["field"] for row in va.rows(models, study=study)):
            found = {"Quantity": va.FIELDS[field]}
            for p in va.DEGREES:
                ns, e = va.series(models, "n", "error", study=study, p=p, field=field)
                orders = va.observed(ns, e)
                met, count = met + (orders[-1] > p + 0.5), count + 1
                found |= {f"Error, p = {p}": error(e[-1]), f"Orders, p = {p}": listed(orders)}
            rows.append(found)
        st.dataframe(pd.DataFrame(rows), hide_index=True)
st.markdown(
    f"Between the two finest grids {met} of the {count} errors fall at an order above p + ½. "
    "Of the others, SST's k and ω fall short at p = 3 and 4, though the velocity and the pressure do "
    "not: the package's verification finds that its blending function F₁ falls from 1 to about half "
    "within one element, which a polynomial does not follow yet. Chien's velocity, and the "
    "pressure with it, level off at an error of the manufactured force, whose differences cross a kink of his y⁺ at the "
    "centreline. The Beltrami flow at Re = 100 has not reached its order on at most 8 elements across, "
    "and at p = 2 the velocity with Spalart–Allmaras and with two fluids, and φ, come only to between "
    "p and p + ½ on these grids.")
provenance("mms_dgsem.csv")

st.header("Around an immersed body")
st.markdown(
    "A cylinder of radius R = 0.2 at the centre of the unit square, at rest or turning at ω = 2, "
    "in a fluid that turns rigidly at A = 1 far from it. The flow "
    "$u_\\theta = A r + B / r$, $B = (\\omega - A) R^2$, is an exact steady solution of the "
    "Navier–Stokes equations at any viscosity, here ν = 0.05, and the torque of the fluid on the "
    "cylinder is $-4 \\pi \\nu B$. The square's sides take the exact velocity, and MAC2, whose "
    "cells the cylinder's surface cuts across, runs with RK3CN to its steady state on 32 to 512 "
    "cells across. The velocity's error is the largest outside the cylinder, the pressure's the "
    "largest in the cells beyond the forcing points next to its surface, and the torque's is "
    "relative:")
bodies = va.read("turning_cylinder.csv")
found_orders = {}
for tab, (omega, name) in zip(st.tabs(["At rest", "Turning"]), va.CYLINDERS.items()):
    with tab:
        found = va.rows(bodies, omega=omega)
        frame = pd.DataFrame([{"n": row["n"], "error": row[quantity], "quantity": quantity}
                              for quantity in va.BODY_QUANTITIES for row in found])
        loglog(frame, "n", "error", "quantity", f"A cylinder {name}", "n, cells across",
               f"The largest errors of the velocity and the pressure around a cylinder {name}, and "
               "the torque's relative error, against n, the cells across, on logarithmic axes: "
               "the velocity's and the torque's lines steepen to a slope of −2, second order, and "
               "the pressure's is shallower.", height=420)
        rows = []
        for quantity in va.BODY_QUANTITIES:
            ns, e = va.series(bodies, "n", quantity, omega=omega)
            found_orders.setdefault(quantity, []).extend(va.observed(ns, e))
            rows.append({"Quantity": quantity, "Error, finest": error(e[-1]),
                         "Orders": listed(va.observed(ns, e))})
        st.dataframe(pd.DataFrame(rows), hide_index=True)
st.markdown(
    "The velocity and the torque reach second order from 128 cells on, whether the cylinder "
    "turns or not; on the coarser grids, where the radius is 6 to 13 cells, they are still short "
    "of it. The pressure converges more slowly, at orders from "
    f"{min(found_orders['pressure']):.1f} to {max(found_orders['pressure']):.1f}, its largest "
    "error in the first cells outside the forcing points.")
provenance("turning_cylinder.csv")
