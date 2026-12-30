"""The model equations page: pick a flow setup in the sidebar and read its equations.

The content comes from model_equations, which the tests check without Streamlit. The
PDF takes matplotlib, which takes a while to install and load in the browser: the site
leaves it out, and the page installs it, and builds the PDF, only when the visitor asks
for one. A download button cannot build its file when clicked on the site, where stlite
has no server to fetch it from: one button builds the PDF, and a second downloads it.
"""

from dataclasses import asdict
from urllib.parse import urlencode

import streamlit as st

import api
import domain
import julia_script as js
import model_equations as me

# The sidebar's sections in view, and those folded away, each by its heading. A section shows
# only where one of its options applies.
IN_VIEW = (
    ("Problem", ("inlet", "periodic", "ends", "two_fluids", "interface", "case",
                 "regularized", "subgrid")),
    ("Fluid", ("viscosity", "limiter", "density")),
)
FOLDED = (
    ("Lid and body", ("ramp", "body")),
    ("Scalars", ("scalar", "source", "initial", "buoyancy",
                 "second_scalar", "second_scalar_buoyancy")),
    ("Discretization", ("discretization", "convection", "time_scheme", "steady", "device")),
    ("Grid", ("x_spacing", "y_spacing")),
)
LABELS = {
    "inlet": "Inlet channel ahead of the step",
    "periodic": "Periodic sides",
    "ends": "Floor and ceiling",
    "two_fluids": "Two fluids of their own density and viscosity",
    "interface": "Interface",
    "case": "Case",
    "regularized": "Slow the lid to rest at its edges",
    "subgrid": "Model of the small eddies",
    "south": "South side, y = 0",
    "east": "East side, x = Lx",
    "north": "North side, y = Ly",
    "west": "West side, x = 0",
    "ramp": "Speed the lid up from rest",
    "viscosity": "Viscosity",
    "limiter": "Limit the eddy viscosity by",
    "density": "Density",
    "body": "Body in the flow",
    "discretization": "Discretization",
    "convection": "Convection",
    "time_scheme": "Time scheme",
    "steady": "Find the steady state and its modes",
    "device": "Run on",
    "x_spacing": "Cells along x",
    "y_spacing": "Cells along y",
    "scalar": "Carry a scalar",
    "scalar_south": "Scalar on the south side",
    "scalar_east": "Scalar on the east side",
    "scalar_north": "Scalar on the north side",
    "scalar_west": "Scalar on the west side",
    "source": "Source of the scalar",
    "initial": "Initial value of the scalar",
    "buoyancy": "Buoyancy of the scalar",
    "second_scalar": "Carry a second scalar, T",
    "second_scalar_south": "T on the south side",
    "second_scalar_east": "T on the east side",
    "second_scalar_north": "T on the north side",
    "second_scalar_west": "T on the west side",
    "second_scalar_buoyancy": "Buoyancy of T",
}
HELP = {
    "kind": "The kind of flow, whose problems the next menu lists. Picking one starts from the "
            "first of them.",
    "flow": "One of the package's own problems, or the cavity, whose sides, scalars and fluid "
            "you pick below. Picking a problem starts the setup afresh.",
    "inlet": "An inlet channel ahead of the step, its floor a solid block, as Erturk (2008) has "
             "it, rather than the inflow at the step, as Gartling (1990) has it.",
    "periodic": "Rayleigh–Bénard convection in a layer periodic along x, rather than a box "
                "with insulated walls on its east and west sides; the static drop in a box "
                "periodic along x and y, rather than one of no-slip walls.",
    "two_fluids": "A drop ten times as dense and as viscous as the fluid around it, as "
                  "TwoFluids gives them, rather than of the same density and viscosity.",
    "interface": "How the two fluids are told apart: by a phase field, whose diffuse interface "
                 "the Cahn–Hilliard equation carries; by a volume fraction, whose sharp "
                 "interface MAC2 reconstructs in each cell and moves geometrically; or by a "
                 "conservative level set, a volume fraction smoothed across the interface, "
                 "which a reinitialization keeps a cell or so wide. The last two take uniform "
                 "square cells.",
    "case": "Schäfer & Turek's (1996) three cases: a steady flow; one that sheds vortices "
            "periodically; and one whose inflow rises and falls over 0 ≤ t ≤ 8.",
    "ends": "Insulated floor and ceiling, as de Vahl Davis (1983) has them, or conducting ones, "
            "at a temperature linear between the hot wall and the cold one, as nearly as "
            "Betts & Bokhari's (2000) partially conducting ones are.",
    "north": "A moving north wall is the cavity's lid. Periodic sides come in opposite pairs: "
             "the north side is periodic when the south side is, and only then.",
    "west": "Periodic sides come in opposite pairs: the west side is periodic when the east "
            "side is, and only then.",
    "subgrid": "The model of large-eddy simulation, whose eddy viscosity stands for the eddies "
               "smaller than the cells. MAC2 alone takes one, in 3D, with RK3 or RK3CN.",
    "regularized": "Let the lid's speed fall smoothly to zero at its four edges, as Bouffanais, "
                   "Deville & Leriche (2007) have it, rather than jump there.",
    "ramp": "Speed the lid up smoothly over the time tramp, rather than start it at full speed.",
    "limiter": "What limits SST's eddy viscosity in boundary layers: the vorticity, as Menter "
               "(1994) has it, or the strain rate, as Menter, Kuntz & Langtry (2003) do. With an "
               "inflow it is the strain rate, as the flow may never settle by the vorticity.",
    "viscosity": "A constant viscosity, or one that varies: prescribed in space and time, or "
                 "with the strain rate, as in a power-law fluid, a Bingham plastic or a Carreau "
                 "fluid; or, in a flow without a scalar, a model of turbulence, whose eddy "
                 "viscosity joins the fluid's: the k-ε model with wall functions, or a model that "
                 "resolves the viscous sublayer: Launder & Sharma's or Chien's low-Reynolds-number "
                 "k-ε model, Wilcox's k-ω, Menter's SST or Spalart–Allmaras. A model that "
                 "resolves the viscous sublayer makes the differentially heated cavity Betts & "
                 "Bokhari's turbulent tall cavity.",
    "density": "A constant density, or one that varies: prescribed in space and time, or a "
               "function of the scalar, which carries it. The density stays constant where "
               "the scalar's buoyancy pushes the flow, as the Boussinesq approximation has it, "
               "and in a turbulent flow.",
    "body": "A cylinder in the flow, at rest or turning about its axis, whose surface the "
            "grid's lines need not follow: an immersed body. MAC2 alone takes one, on uniform "
            "cells, in a fluid of constant viscosity and density without a scalar.",
    "discretization": "How the package discretizes the equations in space. MAC4 and the "
                      "DGSEM take fewer setups than MAC2: the page says when one is beyond "
                      "them.",
    "convection": "How MAC2 takes the values of the convected velocity, and scalar, on "
                  "the faces of the cells. MAC4 convects by central differences and the "
                  "DGSEM with an upwind flux.",
    "time_scheme": "How the package steps the equations in time. `simulate` takes AB2 "
                   "unless told otherwise; the page and its script take RK3CN, as the "
                   "package's README does.",
    "steady": "Solve for the flow that does not change with time by a Newton–Krylov method, "
              "rather than step to it, and find the least stable modes about it, which tell "
              "whether it is stable. For a fluid of constant viscosity and density, without solid "
              "blocks, with RK3 or RK3CN.",
    "device": "Where the script runs MAC2: on the CPU, or on a GPU through KernelAbstractions.jl, "
              "which pays off on many cells. A GPU takes a fluid of constant density, in 2D also "
              "of constant viscosity, without solid blocks or bodies; it takes neither MAC4, the "
              "DGSEM nor the search for a steady state.",
    "x_spacing": "How MAC2 lays out its cells, or the DGSEM its elements, along x: uniform, or "
                 "stretched to resolve a thin layer with fewer of them. The equations do not change; the page adds the map "
                 "of the faces.",
    "y_spacing": "How MAC2 lays out its cells, or the DGSEM its elements, along y: uniform, or "
                 "stretched to resolve a thin layer with fewer of them.",
    "scalar": "A passive scalar, such as a temperature or a concentration, that the flow "
              "carries and that diffuses.",
    "scalar_south": "The scalar is periodic on a side where the flow is, and only there.",
    "source": "A source s(x, y, t) of the scalar, rather than none.",
    "initial": "An initial value c₀(x, y) of the scalar, rather than zero.",
    "buoyancy": "Let the scalar push the flow by its buoyancy, as a temperature does in "
                "natural convection (the Boussinesq approximation), rather than ride on it.",
    "second_scalar": "A second scalar T beside the first, c, such as a temperature beside a "
                     "concentration, with conditions, a diffusivity and a buoyancy of its own.",
    "second_scalar_south": "T is periodic on a side where the flow is, and only there.",
    "second_scalar_buoyancy": "Let T push the flow by its buoyancy too, rather than ride on it. "
                              "Where both scalars push it, their forces add up.",
}


def _remember(name: str) -> None:
    """Keep the visitor's choice, so that it comes back when a choice that rules it out goes."""
    st.session_state["setup"][name] = st.session_state[f"option_{name}"]


def _option(name: str, allowed: dict, value) -> None:
    """The widget of an option, at its value in the setup; or, where the setup leaves it one
    choice, a line that says which."""
    if len(allowed) == 1:
        st.markdown(f"{LABELS[name]}: **{allowed[value]}**", help=HELP.get(name))
        return
    key = f"option_{name}"
    st.session_state[key] = value
    common = dict(key=key, help=HELP.get(name), on_change=_remember, args=(name,))
    if allowed is me.BOOLEAN:
        st.toggle(LABELS[name], **common)
    else:
        st.selectbox(LABELS[name], list(allowed), format_func=allowed.get, **common)


def _options(names: tuple[str, ...], options: me.Options) -> None:
    """The widgets of those of the options that apply to the setup."""
    for name in names:
        if (allowed := me.choices(name, options)) is not None:
            _option(name, allowed, getattr(options, name))


def _remember_number(name: str) -> None:
    st.session_state["numbers"][name] = st.session_state[f"number_{name}"]


def _numbers(options: me.Options) -> None:
    """The widgets of the numbers the setup's script takes."""
    given = me.set_numbers(options, st.session_state["numbers"])
    for name, number in me.numbers(options).items():
        key = f"number_{name}"
        st.session_state[key] = given.get(name, number.default)
        common = dict(key=key, on_change=_remember_number, args=(name,))
        if name == "cells":
            st.select_slider("Cells along each direction", me.CELL_CHOICES, **common,
                             help="On the cavity; the package's problems take their grids from "
                                  "it, by their shapes, and the DGSEM an eighth as many "
                                  "elements, of degree 4.")
        else:
            st.number_input(number.label, number.low, number.high,
                            step=max(number.default / 10, 0.1), format="%g", **common,
                            help=f"From {number.low:g} to {number.high:g}. A flow at a large "
                                 "one may never settle, or need finer cells.")


def _start_afresh() -> None:
    """Leave no setup to compare the next with: one started from is not a change to the last."""
    st.session_state.pop("shown_setup", None)
    st.session_state.pop("setup_before", None)


def what_changed(options: me.Options) -> me.Changes | None:
    """What the visitor's last choice changed in the equations, until the next one."""
    shown = st.session_state.get("shown_setup")
    if shown is not None and shown != options:
        st.session_state["setup_before"] = shown
    st.session_state["shown_setup"] = options
    before = st.session_state.get("setup_before")
    return None if before is None else me.changes(before, options)


def _load_kind() -> None:
    """Start from the first flow of the kind picked."""
    st.session_state["flow"] = me.KINDS[st.session_state["kind"]][0]
    _load_flow()


def _load_flow() -> None:
    """Start from the flow picked. Clearing the menu changes nothing."""
    if (picked := st.session_state["flow"]) is not None:
        st.session_state["setup"] = asdict(me.FLOWS[picked])
        st.session_state["numbers"] = {}
        st.session_state.pop("file_error", None)
        _start_afresh()


def _open_file(key: str) -> None:
    """Start from the setup a file names, or say what is wrong with it. A new key for the
    uploader then clears it: it names no setup the visitor has since changed."""
    upload = st.session_state[key]
    if upload is None:
        return
    try:
        opened = me.from_config(upload.getvalue())
        st.session_state["numbers"] = me.config_numbers(upload.getvalue())
        st.session_state["setup"] = asdict(opened)
        _start_afresh()
        st.session_state.pop("file_error", None)
    except ValueError as error:
        st.session_state["file_error"] = f"{upload.name}: {error}"
    st.session_state["uploads"] = st.session_state.get("uploads", 0) + 1


def _reset() -> None:
    _start_afresh()
    st.session_state["setup"] = {}
    st.session_state["numbers"] = {}
    st.session_state.pop("file_error", None)


def pick_flow() -> None:
    """The top of the sidebar: a flow to start from, by its kind and its problem."""
    # The menus name the flow on show, and no problem once the visitor makes the cavity another
    options = me.Options(**st.session_state["setup"])
    st.session_state["kind"] = me.kind(options)
    st.session_state["flow"] = me.flow(options)
    st.sidebar.selectbox("Flow", list(me.KINDS), key="kind", on_change=_load_kind,
                         help=HELP["kind"])
    st.sidebar.selectbox("Problem", me.KINDS[st.session_state["kind"]], index=None, key="flow",
                         format_func=lambda name: name.split(": ")[1],
                         placeholder="One of your own", on_change=_load_flow, help=HELP["flow"])


def setup() -> me.Options:
    """The setup the sidebar picks, with an option shown only where it applies. A visit
    starts at the setup its address names, and the address follows the sidebar."""
    if "setup" not in st.session_state:
        st.session_state["setup"] = me.from_query(st.query_params.to_dict())
        # The setup takes those that are its numbers, whatever else the address holds
        st.session_state["numbers"] = st.query_params.to_dict()
    pick_flow()
    # Filled at the end, once the setup is known
    below_menus = st.sidebar.container()
    options = me.normalise(me.Options(**st.session_state["setup"]))
    chosen = me.outline(options)
    with st.sidebar:
        for heading, names in IN_VIEW:
            if any(me.choices(name, options) is not None for name in names):
                st.subheader(heading)
                _options(names, options)
        for heading, names in FOLDED:
            if any(me.choices(name, options) is not None for name in names):
                # The choice goes under the section rather than in its label: Streamlit takes
                # one with a new label for another, and would fold it at each choice
                with st.container(gap="xsmall"):
                    with st.expander(heading, key=f"fold_{heading}"):
                        _options(names, options)
                    st.caption(chosen[heading])
        if me.numbers(options):
            with st.container(gap="xsmall"):
                with st.expander("Numbers", key="fold_Numbers"):
                    _numbers(options)
                st.caption(me.numbers_outline(options, st.session_state["numbers"]))
    query = me.to_query(options, st.session_state["numbers"])
    below_menus.button("Reset", icon=":material/restart_alt:", key="reset_setup", on_click=_reset,
                       disabled=not query, width="stretch",
                       help="Back to the lid-driven cavity, with every option and number at its "
                            "default.")
    if st.query_params.to_dict() != query:
        st.query_params.from_dict(query)
    return options


def domain_picker(options: me.Options) -> None:
    """The cavity drawn, with a button at each side that opens the conditions on it."""
    def side(name: str) -> None:
        with st.popover(name.capitalize(), key=f"side_{name}"):
            _options((name, f"scalar_{name}", f"second_scalar_{name}"), options)

    with st.container(key="domain", horizontal_alignment="center", gap="xsmall"):
        side("north")
        with st.container(horizontal=True, horizontal_alignment="center",
                          vertical_alignment="center", gap="xsmall"):
            side("west")
            # An image does not take the page's colours, so the words get the theme's
            ink = {"light": "#1b2a2e", "dark": "#e2ecec"}.get(st.context.theme.type)
            st.image(domain.drawing(options, *([ink] if ink else [])), width=domain.SIZE)
            side("east")
        side("south")
        st.caption("Open a side to set the conditions on it.", width="content")


def page_link(options: me.Options) -> str:
    """The address of the page at this setup."""
    query = me.to_query(options, st.session_state["numbers"])
    return (st.context.url or "") + (f"?{urlencode(query)}" if query else "")


def setup_menu(options: me.Options, numbers: dict) -> None:
    """What a visitor does with the setup as a whole: share it, save it or open
    another."""
    with st.popover("Setup", icon=":material/tune:"):
        st.caption("This link opens the page at the setup it shows now, as the page's own "
                   "address does.")
        st.code(page_link(options), language=None)
        st.download_button("Save as a file", me.to_config(options, numbers), file_name="setup.json",
                           mime="application/json", icon=":material/download:",
                           key="download_json", width="stretch")
        key = f"setup_file_{st.session_state.get('uploads', 0)}"
        st.file_uploader("Open a setup file", type="json", key=key,
                         on_change=_open_file, args=(key,),
                         help="A setup saved from this menu with \"Save as a file\".")


@st.cache_data(show_spinner="Making the PDF…")
def pdf(options: me.Options) -> bytes:
    return me.pdf_document(options)


def _ask_for_pdf(options: me.Options) -> None:
    st.session_state["pdf_for"] = options


@st.fragment(run_every=1.0)
def installing_matplotlib() -> None:
    """Installs matplotlib, which the site leaves out until a PDF is asked for, looking
    each second whether it is in; then the page runs again, and makes the PDF."""
    task = st.session_state.get("matplotlib_install")
    if task is None:
        task = st.session_state["matplotlib_install"] = me.install_matplotlib()
    if not task.done():
        st.button("Installing matplotlib…", icon=":material/hourglass_top:", disabled=True,
                  key="installing_matplotlib",
                  help="matplotlib makes the PDF: the site installs it when one is first "
                       "asked for.")
        return
    if (failure := task.exception()) is not None or not me.matplotlib_installed():
        why = f": {failure}" if failure is not None else ""
        st.error(f"matplotlib, which makes the PDF, did not install{why}. Loading the page "
                 "again tries again.", icon=":material/error:")
        return
    st.rerun()


def pdf_download(options: me.Options) -> None:
    """A button that makes the PDF of the setup, which a second button then downloads; on
    the site, matplotlib installs in between, the first time.

    Changing the setup brings back the first."""
    if st.session_state.get("pdf_for") != options:
        st.button("Equations as PDF", icon=":material/picture_as_pdf:", key="make_pdf",
                  on_click=_ask_for_pdf, args=(options,),
                  help="Makes the PDF in the browser, which takes a few seconds, and the "
                       "first time some more, to install matplotlib.")
        return
    if not me.matplotlib_installed():
        # A fragment's block takes all the width the row leaves: this one, only its button's
        with st.container(width="content"):
            installing_matplotlib()
        return
    st.download_button("Download the PDF", pdf(options), file_name="model_equations.pdf",
                       mime="application/pdf", icon=":material/download:", key="download_pdf",
                       type="primary")


#: Marks what the last choice changed, in words and an icon, not by its colour alone.
MARK = ":green-badge[:material/edit: Changed]"

options = setup()
changed = what_changed(options)
numbers = me.set_numbers(options, st.session_state["numbers"])
script = js.script(options, numbers=numbers)
# The sidebar's bug report names the setup on show
st.session_state["report_setup"] = page_link(options)

st.title("Model equations")
st.caption("Pick a setup in the sidebar, and the cavity's sides on its drawing. The page sets out the equations the package solves "
           "for it, and the symbols with the Julia keyword, field or method that sets each.")
st.markdown(me.summary(options))
if reasons := me.unsupported(options):
    st.warning("This setup is beyond the discretization: " + " ".join(reasons),
               icon=":material/warning:")

# What a visitor takes away, at the top rather than at the end of a long page. A row
# that wraps, rather than columns, which squash on a narrow screen.
with st.container(horizontal=True, vertical_alignment="center"):
    setup_menu(options, numbers)
    st.download_button("Equations as LaTeX", me.latex_document(options),
                       file_name="model_equations.tex", mime="application/x-tex",
                       icon=":material/download:", key="download_tex")
    pdf_download(options)
    st.download_button("Julia script", script, file_name="setup.jl",
                       mime="text/x-julia", icon=":material/code:", key="download_jl")
if "file_error" in st.session_state:
    st.error(st.session_state["file_error"], icon=":material/error:")

if options.problem == "cavity":
    domain_picker(options)

equations_tab, symbols_tab, script_tab = st.tabs(
    [":material/function: Equations", ":material/table: Symbols", ":material/code: Julia script"])

with equations_tab:
    with st.container(horizontal=True, gap="medium"):
        describe = st.toggle("Show equation description", value=True, key="show_description")
        show_assumptions = st.toggle("Show model assumptions", value=False,
                                     key="show_assumptions")
        show_source = st.toggle("Show LaTeX source", value=False, key="show_source",
                                help="Put the LaTeX of each equation under it, to copy.")

        show_changes = st.toggle("Mark what changed", value=True, key="show_changes",
                                 help="Mark the equations and symbols that your last choice "
                                      "in the sidebar brought or changed.")
    marked = changed if changed is not None and show_changes else None
    if marked is not None:
        st.caption(f"Your last choice: {marked}.")

    if show_assumptions:
        st.subheader("Assumptions")
        st.markdown("\n".join(f"- {text}" for text in me.assumptions(options)))

    for section, equation_numbers in me.numbered(options):
        st.subheader(section.title)
        if describe and section.text:
            st.markdown(section.text)
        for equation, number in zip(section.equations, equation_numbers):
            if marked and equation in marked.equations:
                st.markdown(MARK)
            st.latex(me.tagged(equation, number))
            if show_source:
                st.code(equation, language="latex")
        if describe and section.after:
            st.markdown(section.after)

with symbols_tab:
    st.caption("Each symbol of the equations, with the Julia keyword, field or method that "
               "sets it; each exported name opens its entry in the API reference.")
    st.markdown(me.symbol_table(options, link=api.link, mark=MARK,
                                marked=marked.symbols if marked else frozenset()))

with script_tab:
    st.caption("The setup as SwirlCFD builds and runs it. The values are examples "
               "to change; the script runs in the app's Julia project, or wherever the package "
               "is installed.")
    st.code(script, language="julia")
