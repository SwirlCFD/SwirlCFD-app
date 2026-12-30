"""The getting started page: what the package solves, and how to install and run it."""

import streamlit as st

REPOSITORY = "https://github.com/SwirlCFD/SwirlCFD-Core"
README = f"{REPOSITORY}#readme"
VERIFICATION = "https://github.com/SwirlCFD/SwirlCFD-Verification"
ROADMAP = f"{REPOSITORY}/blob/master/ROADMAP.md"

st.title("Getting started")
st.markdown(
    "**SwirlCFD** is a Julia package for incompressible flow in two and three "
    "dimensions. It solves the Navier–Stokes equations")
st.latex(r"\nabla\cdot\mathbf{u} = 0, \qquad "
         r"\frac{\partial \mathbf{u}}{\partial t} + (\mathbf{u}\cdot\nabla)\mathbf{u} "
         r"= -\nabla p + \frac{1}{\mathrm{Re}}\,\nabla^2\mathbf{u}")
st.markdown(
    "by a projection method, on a rectangle or a box whose sides each take their own boundary "
    "condition: a no-slip wall, moving or not, a free-slip wall, periodic, an inflow or "
    "an outflow. Its models are checked against exact solutions and published data.")

st.header("What it models")
st.markdown(
    "- **Transported scalars**, such as a temperature or a concentration, each with its "
    "own diffusivity, sources and boundary conditions.\n"
    "- **Boussinesq buoyancy**: a scalar that drives the flow, for natural and mixed "
    "convection.\n"
    "- **Variable viscosity**: prescribed, or with the rate of strain (power-law, Bingham "
    "and Carreau fluids).\n"
    "- **Variable density**: prescribed, or carried by the flow.\n"
    "- **Two fluids**, with surface tension and density ratios up to 1000: phase fields, "
    "volumes of fluid and conservative level sets.\n"
    "- **Turbulence**: k-ε with wall functions, and Launder–Sharma, Chien, k-ω, SST and "
    "Spalart–Allmaras, which resolve the viscous sublayer; in 3D, large-eddy simulation "
    "with the Smagorinsky, WALE, Vreman and dynamic models.\n"
    "- **Bodies in the flow**: solid blocks, and immersed cylinders at rest or turning.\n"
    "- **Stretched grids**, clustered toward the sides.\n"
    "- **Steady states and their stability**: steady flows by Newton–Krylov, and the leading "
    "modes of the flow linearized about them.")

st.header("How it discretizes")
st.markdown(
    "- **MAC2**: second order on a staggered grid, with central, blended or TVD "
    "convection.\n"
    "- **MAC4**: fourth order on the same grid.\n"
    "- **DGSEM**: discontinuous Galerkin spectral elements of any degree p, of order "
    "p + 1.\n\n"
    "MAC2 takes every model. The DGSEM takes most of them, and MAC4 the lid-driven cavity "
    "only. The solver stops with an error that names what a discretization lacks.\n\n"
    "In time: forward Euler, AB2, RK3, and RK3-CN, which takes viscosity implicitly. "
    "Runs take several threads, and MAC2's with constant density a GPU.")

st.header("Install and run")
st.markdown("In Julia, add the package from its repository:")
st.code('using Pkg\nPkg.add(url = "https://github.com/SwirlCFD/SwirlCFD-Core")',
        language="julia")
st.markdown("Then solve the lid-driven cavity at Re = 100:")
st.code("using SwirlCFD\n\n"
        "s = simulate(LidDrivenCavity(Re = 100.0), MAC2(128), RK3CN())\n"
        "s.u_cl    # u along the vertical centreline", language="julia")

st.header("More")
st.markdown("The model equations page sets out the equations of a setup you pick, with the "
            "Julia keyword, field or method that sets each symbol.")
st.page_link("equations_page.py", label="Model equations", icon=":material/function:")
st.markdown(
    f"The package's [README]({README}) has the details, [SwirlCFD-Verification]({VERIFICATION}) "
    f"the validation cases, and its [roadmap]({ROADMAP}) sets out what comes next.")
