# Changelog

All notable changes to the app are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Each pull request adds its changes under Unreleased. A release is a pull request that moves
those entries under a heading for the new version, with the date. Once it is merged and CI
passes on `main`, the Release workflow tags the commit and publishes the section as the
release notes.

## [Unreleased]

### Added

- A **Large-eddy simulation** page in the validation gallery: the turbulent channel and the lid-driven
  cube with each model of the small eddies and without one, against direct numerical simulations.
- The Reynolds number, about 8000, at which the lid-driven cavity's steady flow starts to oscillate,
  and the oscillation's frequency, on the **Lid-driven cavity** page against published values.
- The DGSEM with the turbulence models that resolve the viscous sublayer on the **Model equations**
  page: how it steps ln ω, k, ε̃ and ν̃, continues ν̃ below zero and meets the walls, and their
  scripts.
- The DGSEM with a phase field, of one density or of two fluids, on the **Model equations** page:
  how it takes the Cahn–Hilliard term and the capillary force, and the scripts of its problems.
- SST's limiter by the strain rate on the **Model equations** page, with which SST takes flows with an
  inflow too.
- Scripts that run on a GPU, with CUDA or Metal, for the setups that the package's `OnDevice` takes.
- Large-eddy simulation on the **Model equations** page: the WALE, Smagorinsky, Vreman and dynamic
  models, in the lid-driven cube and in a turbulent channel in 3D.
- Problems in 3D on the **Model equations** page: the lid-driven cube, with a uniform lid or one that
  slows to rest at its edges, the Beltrami flow and the cavity extruded along z, on MAC2 and the
  DGSEM.
- The DGSEM's orders with each turbulence model, a phase field and two fluids, and in 3D, on the
  **Verification** page.
- The pressure's orders in time on the **Verification** page, beside the velocity's.
- Steady states and their stability on the **Model equations** page: the equations of
  `steady_state` and `leading_modes`, and a script that finds a setup's steady flow and its least
  stable modes.
- The default time steps of the solver's newest version on the **Model equations** page: AB2's own
  stability limit, the turbulent channel's step along its flow, and the DGSEM's steps. The scripts
  of the turbulent channel and step take AB2's longer steps, and RK3CN's default in the channel.
- The logo of SwirlCFD, a swirl drawn by the cells of a grid, at the top of every page, and as the
  icon of the browser tab with fewer cells.
- Flows that play in the validation gallery, with a slider for the time: the two rising bubbles
  and the dam break's water on the **Two-phase flows** page, and a cycle of the vortices behind
  the cylinder on the **Cylinder in a channel** page.
- A drawing of the cavity on the **Model equations** page, with its walls, inflows, outflows and
  body, and a button at each side that opens the conditions on it, in place of the menus of the
  sidebar.
- Models and grids side by side on one chart in the validation gallery: the turbulent
  channel's, the free shear flows' and the tall cavity's models, and the turbulent step's and
  the capillary wave's grids. Its profiles can be moved and zoomed, and a click on a name in a
  legend hides its curve.
- Marks on the equations and symbols of the **Model equations** page that the last choice in
  the sidebar brought or changed, with a line that counts them and those gone.
- The numbers of a setup on the **Model equations** page: Re, Ra, Pr and the cells, where the
  setup takes them, which its Julia script, its link and its file follow, and the run page's
  script too. A turbulent flow keeps its own, for which its script's time steps are worked out.
- The DGSEM with a variable viscosity, a variable density and elements of unequal sizes on the
  **Model equations** page: how it builds the stress, splits the pressure term and lays out
  its elements, and their scripts.
- The **Verification** page's orders around an immersed body: MAC2's errors and orders in the
  velocity, the pressure and the torque around a cylinder at rest and turning in a fluid that
  turns rigidly far from it, against the exact solution.
- The **Cylinder in a channel** page of the validation gallery: Schäfer & Turek's (1996) three
  cases, the cylinder an immersed body on 20, 40 and 80 cells across, their drag, lift,
  pressure difference and Strouhal number against FEATFLOW's reference values.
- Immersed bodies on the **Model equations** page: Schäfer & Turek's (1996) cylinder in a
  channel, `CylinderInChannel`, in its three cases, and a cylinder at rest or turning in the
  cavity, given by `WithBodies`; the condition on its surface, the force of the fluid on it,
  how MAC2 holds the flow there, and their scripts.
- The **Verification** page's orders with a phase field: MAC2's errors and orders in the
  velocity, the pressure and φ against the package's manufactured phase field, with fluids of
  equal densities and of densities 10 and 1, between walls and across periodic sides.
- Martin & Moyce's (1952) dam break on the **Two-phase flows** page, a water column collapsing
  in air, as a volume fraction and as a conservative level set on three grids: the surge front
  and the residual column's height against their measurements.
- Interface advection on the **Two-phase flows** page: Rider & Kothe's (1998) single vortex and
  Zalesak's (1979) slotted disk, carried by flows that bring them back, as a volume fraction
  and as a conservative level set: their shapes, their distance from where they started and
  their volume.
- The Rayleigh–Taylor instability on the **Two-phase flows** page, a heavier fluid over a
  lighter one at Atwood number 0.5: a small wave's growth rate against linear theory, for the
  interface's own profile and a sharp one, and the bubble and spike at Re = 3000 on three grids.
- Hysing et al.'s (2009) two rising bubbles on the **Two-phase flows** page, density ratios 10
  and 1000, with a phase field, a volume fraction and a conservative level set on three
  grids: circularity, centre of mass and rise velocity against the values the benchmark's
  three groups publish, whose time series, which state no licence, are not reproduced.
- The **Two-phase flows** page of the validation gallery, opening with surface tension: a drop
  at rest with a phase field, a volume fraction and a conservative level set, its pressure
  jump against Laplace's law and its spurious currents, and a capillary wave's amplitude
  against Prosperetti's (1981) solution on four grids.
- The **Turbulent flows** page of the validation gallery, opening with the turbulent
  channel: U⁺ with the k-ε model's wall functions at Re_τ ≈ 1000 to 5200 against Lee &
  Moser (2015), the log law and Dean's (1978) correlation, and with the models that resolve
  the viscous sublayer at Re_τ ≈ 180 to 590 against Moser, Kim & Mansour (1999) and Lee &
  Moser, with the bulk velocities on three grids.
- The turbulent backward-facing step on the **Turbulent flows** page: Driver &
  Seegmiller's (1985) step with the k-ε model on three grids against their measurements, as
  NASA's Turbulence Modeling Resource gives them: the boundary layer ahead of the step, the
  profiles of u and −u'v', the skin friction and the reattachment.
- The free shear flows on the **Turbulent flows** page: the self-similar plane mixing layer
  and plane jet with the k-ε model, k-ω, SST and Spalart–Allmaras, their spreading rates on
  four grids and with the free streams' eddy viscosity, and their profiles, against the
  rates NASA TM 110446 recommends (Liepmann & Laufer 1947, Bradbury 1965) and its own
  similarity solutions.
- The turbulent tall cavity on the **Turbulent flows** page: Betts & Bokhari's (2000)
  cavity at Ra = 0.86 × 10⁶ and 1.43 × 10⁶ with the models that resolve the sublayer, their
  profiles of v and θ and the hot plate's Nusselt number, with the measured peaks and the
  runs' largest deviations from ERCOFTAC's case 79, whose profiles, licensed CC BY-NC-SA
  4.0, the app does not store.
- The **Verification** page's orders with each turbulence model: MAC2's errors and orders in
  the velocity, the pressure and each of the model's fields against the package's
  manufactured turbulence, without a scalar and with a buoyant one.
- Phase fields on the **Model equations** page: the static drop, walled or periodic, of the
  fluid around it or of two fluids of their own density and viscosity, the capillary wave,
  Hysing et al.'s (2009) rising bubble and the Rayleigh–Taylor instability, with the
  Cahn–Hilliard equation, the capillary force, TwoFluids' density, viscosity and Dong &
  Shen's (2012) mass flux, and their scripts.
- Volumes of fluid on the **Model equations** page: the static drop and the rising bubble
  told apart by a volume fraction rather than a phase field, and Martin & Moyce's (1952)
  dam break, with the sharp interface's PLIC reconstruction and geometric sweeps, the
  balanced-force surface tension from height functions, two fluids' smoothed density and
  harmonic viscosity, and their scripts.
- Conservative level sets on the **Model equations** page: the static drop, the rising bubble
  and the dam break told apart by Olsson & Kreiss's (2005) level set, with its advection in
  flux form, its reinitialization, the curvature of its inverted profile, two fluids' density
  and harmonic viscosity in the clamped level set, and their scripts.
- The run page maps a run's fields: its speed, with arrows along the velocity, its pressure
  and each scalar, on the run's cells, or on equal cells at whose centres the DGSEM's
  polynomials are taken.
- The run page charts a run's residual after each step, with the tolerance a run to a
  steady state stops below.
- The run page runs a convergence study of the verification page on coarser grids, with a
  time scheme to choose, and sets its errors and observed orders beside the page's.
- The run page charts a run's quantities along the sides: each scalar's derivative along
  their outward normal, a Nusselt number in the units of the package's heated cavities,
  with its mean along each side, and the shear stress on the walls, as the package's
  `wall_gradient` and `wall_shear_stress` work them out.
- The run page runs two of the gallery's benchmarks, the differentially heated cavity and
  the backward-facing step, on grids no finer than the gallery's coarsest, by the calls of
  its scripts, and sets their quantities beside the gallery's and the references'.
- A daily workflow writes the API dump and the fast results again where the package's
  newest master has changed them, and opens a pull request with them, with CI run on it.
- The model equations page takes a second scalar, T, beside the first, c, with
  conditions, a diffusivity and a buoyancy of its own, in its equations, its symbols and
  its Julia script, and an example of a cavity heated from the side that carries both.
- The model equations page sets out the package's own problems, the backward-facing step,
  with an inlet channel ahead of it or without, the differentially heated cavity and
  Rayleigh–Bénard convection, in a box or periodic, with the equations, symbols and Julia
  scripts of their types; CI runs their scripts.
- The model equations page takes a turbulent flow in the cavity, without a scalar, closed
  by the package's k-ε model with wall functions: its eddy viscosity in the stress, the
  equations of k and ε, the log law in the cells next to a no-slip wall, the conditions
  and initial values of k and ε, and how MAC2 steps them, with their symbols and Julia
  scripts; CI runs them.
- The model equations page takes the package's turbulent channel and backward-facing step,
  `TurbulentChannel` and `TurbulentBackwardStep`, which the k-ε model with wall functions
  closes, with their equations, symbols and Julia scripts; CI runs their scripts.
- The model equations page takes the package's low-Reynolds-number k-ε models,
  `LaunderSharmaKEpsilon` and `ChienKEpsilon`, in the cavity and the turbulent channel:
  the equations of k and ε̃, zero on a no-slip wall, each model's damping functions and
  near-wall terms, and how MAC2 steps them, with their symbols and Julia scripts; CI runs
  their scripts.
- The model equations page takes the package's k-ω models and Spalart–Allmaras, `KOmega`,
  `KOmegaSST` and `SpalartAllmaras`, in the cavity and the turbulent channel: the equations
  of their fields, ω held at its sublayer value next to a no-slip wall, SST's blending
  functions and Spalart–Allmaras's, which read the distance to the nearest wall, and how
  MAC2 steps them, with their symbols and Julia scripts; CI runs their scripts. An inflow
  leaves SST out, its flow from an inflow to an outflow never settling.
- The model equations page takes turbulent natural convection: the differentially heated
  cavity closed by a model that resolves the viscous sublayer is Betts & Bokhari's tall
  cavity, as the package's example sets it up, where the turbulence carries heat, with
  κ + ν_t/σ_t, and the stratification produces or destroys k, with the matching term in ε's
  or ω's equation; and the cavity's floor and ceiling may conduct heat,
  `DifferentiallyHeatedCavity(ends = :conducting)`. CI runs its scripts.

### Changed

- The exact solutions on the **Verification** page, the turbulent backward-facing step and the turbulent
  tall cavity are rerun with the package's newest limiters, with which van Leer's pressure error
  behind an inflow is far smaller.
- The **Getting started** page names what the solver has gained: three dimensions, turbulence, two
  fluids, bodies in the flow, steady states and their stability, and GPUs.
- The app, the package and its verification are now together in the GitHub organization
  [SwirlCFD](https://github.com/SwirlCFD), as SwirlCFD-equations, SwirlCFD-Core and
  SwirlCFD-Verification. The app runs in the browser at
  https://swirlcfd.github.io/SwirlCFD-equations/. Links to the old repository lead to the new one;
  the old site's address does not.
- The validation cases and the convergence studies are now in
  [SwirlCFD-Verification](https://github.com/SwirlCFD/SwirlCFD-Verification): the pages link
  there, and the scripts of the results and of the run page's benchmarks take their helpers from
  it, at a fixed commit, rather than from the package.
- The pages' links go along the top of the window, the validation gallery's in a menu, so that
  the sidebar holds a setup alone; the links to report a bug or open an issue are a line at the
  foot of each page, and of the sidebar on the **Model equations** page.
- Where a setup leaves an option one choice, the sidebar of the **Model equations** page says it
  in a line, rather than in a menu that cannot be opened.
- A **Setup** menu at the top of the **Model equations** page holds what was spread over the
  sidebar and the page: the setup's link, saving it and opening a file.
- The button that resets a setup to the defaults, **Reset**, is in the sidebar, under the menus
  of flows.
- Two menus, **Flow** and **Problem**, in place of the example and problem menus of the **Model
  equations** page: the kind of flow, laminar, with heat or a scalar, turbulent or two-phase,
  and then the package's problems and setups of the cavity of that kind. They name the flow on
  show, and picking one starts the setup afresh. Links and setup files still open.
- The sidebar of the **Model equations** page keeps the problem and the fluid in view, and folds
  the lid and the body, the scalars, the discretization and the grid away, each with a line
  that says what it holds.
- The package is called SwirlCFD now, not IncompressibleCFD, and the app follows it: its
  scripts load it with `using SwirlCFD`, and setup files saved under the old name still open.
- The **API reference** shows the package's docstrings, which every exported name now has,
  with their signatures, lists and examples; before, it showed the comments in the source.
- A slow result keeps the package's version it ran while its script does not change: CI holds
  only the fast results to the package's current version, so that a release no longer asks
  for hours of slow runs before a pull request can pass.
- CI runs the tests in parallel, a worker for each of the runner's cores, and measures
  their coverage through Python's sys.monitoring, which takes the Tests job from over an
  hour and a half to minutes.
- The API reference lists the names the package's k-ε models add, `KEpsilon`,
  `ChienKEpsilon`, `LaunderSharmaKEpsilon`, `TurbulenceModel`, `TurbulentChannel`,
  `TurbulentBackwardStep`, `manufactured_turbulence` and `wall_shear_stress`, those of its
  solid blocks, `SolidBlock`, `WithSolids` and `solids`, those of its k-ω models and
  Spalart–Allmaras, `KOmega`, `KOmegaSST` and `SpalartAllmaras`, those of its phase
  fields, `PhaseField`, `CahnHilliard`, `chemical_potential`, `manufactured_phase_field`,
  `StaticDrop` and `CapillaryWave`, those of its two fluids, `TwoFluids`, `RisingBubble`
  and `RayleighTaylor`, those of its volumes of fluid and level sets, `VolumeOfFluid`,
  `ConservativeLevelSet`, `VolumeTracking`, `PLIC`, `LevelSet`, `DamBreak`,
  `advect_fraction`, `interface_segments` and `interface_curvature`, and those of its
  immersed bodies, `ImmersedBody`, `Cylinder`, `WithBodies`, `CylinderInChannel`, `bodies`
  and `body_force`: 107 names in all.
- CI's Julia job installs juliacall and runs the run page's tests in Julia, which ran only
  locally.
- The site starts without matplotlib, which the model equations page installs when a PDF
  is first asked for: a first visit fetches 8 MB less, a quarter of what it did.
- The model equations page calls the DGSEM's polynomial degree q rather than k, the letter
  of the turbulent kinetic energy.

### Fixed

- The TVD limiters on the **Model equations** page: how they continue the velocity beyond an inflow and
  a free-slip wall, and compare slopes on stretched cells, as the solver now does.
- A run takes the package's newest master, as the scripts and the API reference do: the
  first run after the app starts updates the package where juliacall's environment holds
  an older commit, on which a script that used a name added since failed.
- The meaning of the convected value on side f, in the symbol table, names θ, which read
  "heta" on the page, in the LaTeX and in the PDF.
- Runs work with the package's newest master, whose state now also holds its immersed
  bodies' forces: the run page rebuilt the state from the fields it knew, and every run
  failed.

## [0.1.0] - 2026-12-21

First release: the app of IncompressibleCFD.jl 0.6.0, which runs in the browser at
https://yuvraj2710.github.io/IncompressibleCFD-app/. It sets out the equations the package
solves for a setup of one's own, with the Julia script that runs it, the package's API, its
verification and its validation; where the app runs locally, it runs the setup too.

### Added

- The **Getting started** page: what the package solves, and how to install and run it.
- The **Model equations** page: the equations the package solves for a setup picked in the
  sidebar, a lid-driven cavity with a condition on each side (a wall at rest, moving or
  free-slip, periodic, an inflow or an outflow), of a constant viscosity or one prescribed, of
  a power-law fluid, a Bingham plastic or a Carreau fluid, of a constant density, one prescribed
  or one the scalar carries, that may carry a scalar, passive or buoyant, on uniform or
  stretched cells, discretized by MAC2, with central, blended or TVD-limited convection, by MAC4
  or by the DGSEM, and stepped in time by Euler, AB2, RK3 or RK3CN. Each symbol comes with its
  Julia keyword, field or method. The page starts from an example setup, the setup of its
  address, which it shares as a link, or a JSON file it saves; it downloads the equations as
  LaTeX or as a PDF that the browser makes, and the Julia script that runs the setup.
- The **API reference**: each name the package exports, with its documentation, the signatures
  and keywords of its methods and a type's fields, which it searches; each Julia name of the
  model equations' symbols opens its entry.
- The **Verification** page: the observed orders of MAC2, MAC4 and the DGSEM in space, and of
  each time scheme on each of them, against the package's manufactured solutions, and of MAC2
  and the DGSEM on seven flows with exact solutions, with the errors in L∞.
- The validation gallery. The **Lid-driven cavity** against Ghia, Ghia & Shin (1982) at
  Re = 100 and Botella & Peyret (1998) at Re = 1000; the **Backward-facing step** of Gartling
  (1990) at Re = 800, on MAC2 and the DGSEM, against his and three independent studies and
  Erturk's (2008) profiles; **Natural and mixed convection**: the differentially heated cavity
  against de Vahl Davis (1983), Hortmann et al. (1990) and Le Quéré (1991), the onset of
  Rayleigh–Bénard convection against the linear theory, the box heated from below against
  Ouertatani et al. (2008), the cavity with a hot lid against Iwatsu et al. (1993) and two later
  studies, and the 8:1 tall cavity against Christon, Gresho & Sutton (2002); **Non-Newtonian
  fluids**: a Bingham plastic against Syrakos, Georgiou & Alexandrou (2013, 2014), and power-law
  fluids against Neofytou (2005) and Li et al. (2014).
- The **Run a simulation** page, where the app runs locally: it runs the setup of the model
  equations page with the package through juliacall (`requirements-local.txt`), on a coarse
  grid, and sets the cavity's centreline profiles against their references. The site leaves it
  out.
- A bug report or a new issue from the sidebar of every page; the bug report names the page,
  the app's commit and the setup.
- The site, which `build_site.py` builds to run the app in the browser with stlite, and which
  a push to `main` publishes to GitHub Pages.
- The precomputed results the gallery and the verification show, worked out by the app's Julia
  project (`julia/`) with the package and recorded in `data/manifest.toml`. CI runs the fast
  ones again and checks that every one is current. It checks too that each symbol's Julia
  reference names something in the package, that the scripts of the example setups, and
  enough others to hold every line a script may have, run on a coarse grid, and that the dump
  of the package's API (`data/api.json`) is current.

[Unreleased]: https://github.com/SwirlCFD/SwirlCFD-equations/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/SwirlCFD/SwirlCFD-equations/releases/tag/v0.1.0
