"""Writes the Julia scripts that CI runs on a coarse grid, to the folder given:

    python julia/write_scripts.py scripts

Each script defines a problem type of its own, so Julia compiles the solver anew for each,
about a second apiece: the thousands of distinct scripts would take an hour. CI runs
instead the scripts of the page's examples, and enough others that between them they hold
every line any script of the page has.
"""

import sys
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

import julia_script as js
import model_equations as me

#: A coarse grid, run for a few steps.
CELLS = 16
TEND = 0.05


@lru_cache(maxsize=None)
def candidates() -> tuple[me.Options, ...]:
    """Setups whose scripts hold every line of the page's scripts: every flow, with and
    without a scalar of each kind, a second scalar, and each model, spacing and
    discretization that takes it; each turbulence model in flows of each kind of side and with each
    time scheme; and each of the package's problems on each discretization that takes it,
    and on stretched cells, the turbulent ones and those of a phase field with each time scheme
    they take, the channel with each turbulence model and the step with the VanLeer limiter, as
    the package's example convects it."""
    flows = list(me.all_options(problem="cavity", scalar=False, viscosity="constant",
                                density="constant", body="none", x_spacing="uniform",
                                y_spacing="uniform", steady=False,
                                device="cpu"))
    neumann = {f"scalar_{side}": "neumann" for side in me.SIDES}
    mixed = {"scalar_east": "neumann", "scalar_west": "neumann"}
    scalars = [{"source": True, "initial": True}, neumann | {"buoyancy": True}, mixed,
               {"source": True, "buoyancy": True}]
    found = [replace(flow, scalar=True, **scalar) for flow in flows for scalar in scalars]
    found += flows
    # A second scalar beside the first in a flow of each kind of periodic sides, as
    # tests/test_model_equations.py's second_scalar_setups() has it
    periodic = [{}, {"east": "periodic", "west": "periodic"},
                {"south": "periodic", "north": "periodic"}, dict.fromkeys(me.SIDES, "periodic")]
    seconds = [{"source": True, "initial": True},
               {f"second_scalar_{side}": "neumann" for side in me.SIDES}
               | {"second_scalar_buoyancy": True},
               {"second_scalar_east": "neumann", "second_scalar_west": "neumann",
                "buoyancy": True},
               {"buoyancy": True, "second_scalar_buoyancy": True}]
    found += [me.Options(scalar=True, second_scalar=True, **flow, **second)
              for flow in periodic for second in seconds]
    found += [me.Options(scalar=True, second_scalar=True, density=model)
              for model in me.DENSITIES]
    found += [me.Options(viscosity=model) for model in me.VISCOSITIES]
    # A cylinder in a flow of each kind of side, as tests/test_model_equations.py's
    # body_setups() has it
    found += [me.Options(body=body, time_scheme=scheme) for body in me.BODIES
              for scheme in me.TIME_SCHEMES]
    found += [me.Options(body=body, **flow) for body in me.BODIES for flow in (
        {"east": "outflow", "north": "no_slip", "west": "inflow"},
        dict.fromkeys(me.SIDES, "periodic"))]
    found += [me.Options(scalar=True, density=model) for model in me.DENSITIES]
    found += [me.Options(x_spacing=x, y_spacing=y) for x in me.SPACINGS["x"]
              for y in me.SPACINGS["y"]]
    # The DGSEM with each model of the fluid and on unequal elements
    found += [me.Options(discretization="dgsem", viscosity=model) for model in me.VISCOSITIES]
    found += [me.Options(discretization="dgsem", scalar=True, density=model)
              for model in me.DENSITIES]
    found += [me.Options(discretization="dgsem", x_spacing=x, y_spacing=y)
              for x in me.SPACINGS["x"] for y in me.SPACINGS["y"]]
    # The problems in 3D, as tests/test_model_equations.py's spatial_setups() has them
    found += [me.Options(discretization=name, **problem) for problem in (
                  *({"problem": problem} for problem in me.SPATIAL_PROBLEMS[:3]),
                  {"problem": "cube", "regularized": True}) for name in me.DISCRETIZATIONS]
    found += [me.Options(problem=problem, subgrid=model, time_scheme=scheme)
              for problem in ("cube", "les_channel") for model in me.SUBGRID_TYPES
              for scheme in ("rk3cn", "rk3")]
    found += [me.Options(problem="cube", time_scheme=scheme) for scheme in me.TIME_SCHEMES]
    # The steady states, as tests/test_model_equations.py's steady_setups() has them
    found += [me.Options(steady=True, **changes) for changes in (
        {}, {"time_scheme": "rk3"}, {"discretization": "mac4"}, {"discretization": "dgsem"},
        {"scalar": True, "buoyancy": True}, {"body": "turning"}, {"problem": "heated_cavity"},
        {"problem": "step"},
        {"problem": "rayleigh_benard"})]
    found += [me.Options(convection=scheme, **changes) for scheme in me.CONVECTIONS
              for changes in ({}, {"scalar": True}, {"x_spacing": "both"})]
    found += [me.Options(time_scheme=scheme, **changes) for scheme in me.TIME_SCHEMES
              for changes in ({}, {"scalar": True}, {"discretization": "dgsem"})]
    found += [me.Options(discretization=name, **changes) for name in me.DISCRETIZATIONS
              for changes in ({}, {"scalar": True, "buoyancy": True},
                              {"east": "periodic", "west": "periodic", "north": "free_slip"})]
    # The turbulence models, as tests/test_model_equations.py's turbulence_setups() has them
    turbulent = [{}, {"ramp": True}, {"east": "outflow", "north": "no_slip", "west": "inflow"},
                 {"west": "inflow"},
                 {"south": "moving", "east": "periodic", "north": "free_slip", "west": "periodic"},
                 dict.fromkeys(me.SIDES, "periodic")]
    found += [me.Options(viscosity="k_epsilon", **flow) for flow in turbulent]
    found += [me.Options(viscosity="k_epsilon", time_scheme=scheme, **flow)
              for scheme in me.TIME_SCHEMES for flow in turbulent[:3]]
    found += [me.Options(viscosity="k_epsilon", convection="van_leer", x_spacing="both",
                         y_spacing="south")]
    found += [me.Options(viscosity=model, **flow) for model in me.RESOLVING_MODELS
              for flow in turbulent]
    found += [me.Options(viscosity="sst", limiter="strain", **flow) for flow in turbulent]
    found += [me.Options(viscosity=model, time_scheme=scheme, discretization=name)
              for model in me.RESOLVING_MODELS for scheme in me.TIME_SCHEMES
              for name in ("mac2", "dgsem")]
    # The package's problems, as tests/test_model_equations.py's problem_setups() has them
    problems = [{"problem": "step"}, {"problem": "step", "inlet": True},
                *({"problem": "cylinder_channel", "case": case} for case in me.CASES),
                {"problem": "heated_cavity"}, {"problem": "rayleigh_benard"},
                {"problem": "rayleigh_benard", "periodic": True},
                {"problem": "turbulent_channel"}, {"problem": "turbulent_step"},
                {"problem": "turbulent_channel", "viscosity": "sst", "limiter": "strain"},
                *({"problem": "turbulent_channel", "viscosity": model}
                  for model in me.RESOLVING_MODELS),
                {"problem": "heated_cavity", "ends": "conducting"},
                *({"problem": "heated_cavity", "viscosity": model, "ends": ends}
                  for model in me.RESOLVING_MODELS for ends in me.ENDS),
                *({"problem": "static_drop", "periodic": periodic, "two_fluids": two,
                   "interface": interface}
                  for periodic in (False, True) for two in (False, True)
                  for interface in me.INTERFACES),
                *({"problem": problem} for problem in me.PHASE_PROBLEMS[1:]),
                {"problem": "rising_bubble", "interface": "vof"},
                {"problem": "rising_bubble", "interface": "level_set"},
                {"problem": "dam_break", "interface": "level_set"}]
    found += [me.Options(discretization=name, **problem) for problem in problems
              for name in me.DISCRETIZATIONS]
    found += [me.Options(x_spacing="both", y_spacing="mapped", **problem) for problem in problems]
    found += [me.Options(problem=problem, time_scheme=scheme) for problem in me.TURBULENT_PROBLEMS
              for scheme in me.TIME_SCHEMES]
    found += [me.Options(problem="turbulent_channel", viscosity=model, time_scheme=scheme,
                         discretization=name)
              for model in me.RESOLVING_MODELS for scheme in me.TIME_SCHEMES
              for name in ("mac2", "dgsem")]
    found += [me.Options(problem="turbulent_step", convection="van_leer")]
    found += [me.Options(problem=problem, time_scheme=scheme, discretization=name)
              for problem in me.PHASE_PROBLEMS for scheme in me.TIME_SCHEMES
              for name in ("mac2", "dgsem")]
    found += [me.Options(problem=problem, interface=interface, time_scheme=scheme)
              for problem in ("static_drop", "rising_bubble") for interface in ("vof", "level_set")
              for scheme in me.TIME_SCHEMES]
    # simulate refuses a setup beyond its discretization
    return tuple(me.normalise(options) for options in found if not me.unsupported(options))


def lines(options: me.Options) -> set[str]:
    """The lines of a setup's script that run: not its comments."""
    return {line for line in js.script(options).splitlines()
            if line.strip() and not line.lstrip().startswith("#")}


@lru_cache(maxsize=None)
def selected() -> tuple[me.Options, ...]:
    """The examples, then, greedily, the candidate that adds the most lines not yet run, the
    first of those that add as many, until no candidate adds one."""
    chosen = list(me.FLOWS.values())
    covered = set().union(*map(lines, chosen))
    # The candidates that add the same lines do so to the end: the first stands for them
    first: dict[frozenset, me.Options] = {}
    for options in candidates():
        first.setdefault(frozenset(lines(options) - covered), options)
    left = {options: set(found) for found, options in first.items()}
    while True:
        best = max(left, key=lambda options: len(left[options]), default=None)
        if best is None or not left[best]:
            return tuple(chosen)
        chosen.append(best)
        added = left.pop(best)
        for found in left.values():
            found -= added


def main(folder: str) -> None:
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    chosen = selected()
    for number, options in enumerate(chosen):
        (out / f"{number:03}.jl").write_text(js.script(options, cells=CELLS, tend=TEND))
    print(f"Wrote {len(chosen)} scripts to {out}")


if __name__ == "__main__":
    main(sys.argv[1])
