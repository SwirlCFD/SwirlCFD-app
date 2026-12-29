"""The drawing of a setup's rectangle, on its own: no Streamlit is needed."""

import re
import sys
from pathlib import Path
from xml.etree import ElementTree

import pytest

APP = Path(__file__).resolve().parent.parent
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))

import domain
import model_equations as me

SVG = "{http://www.w3.org/2000/svg}"


def turned(side, x, y):
    """Where the turn that takes the south side to a side takes a point of the drawing."""
    x, y = x - domain.SIZE / 2, y - domain.SIZE / 2
    for _ in range(domain._TURNS[side] // 90):
        x, y = -y, x
    return x, y


def arrows(options, side):
    """The directions of the arrows on a side, y pointing up."""
    group = ElementTree.fromstring(domain.drawing(options)).findall(f"{SVG}g")[me.SIDES.index(side)]
    found = []
    for line in group.findall(f"{SVG}line"):
        if "marker-end" in line.attrib:
            (x1, y1), (x2, y2) = (turned(side, float(line.get(f"x{k}")), float(line.get(f"y{k}")))
                                  for k in (1, 2))
            found.append((x2 - x1, y1 - y2))
    return found


@pytest.mark.parametrize("side", me.SIDES)
def test_a_moving_wall_s_arrow_points_the_way_it_slides(side):
    (x, y), = arrows(me.Options(**{side: "moving"}), side)
    assert (x > 0 and y == 0) if side in ("south", "north") else (y > 0 and x == 0)


@pytest.mark.parametrize("side, inward", [("south", (0, 1)), ("north", (0, -1)),
                                          ("west", (1, 0)), ("east", (-1, 0))])
def test_the_arrows_of_an_inflow_point_in_and_an_outflow_s_out(side, inward):
    for condition, sign in (("inflow", 1), ("outflow", -1)):
        found = arrows(me.Options(**{side: condition}), side)
        assert len(found) == 3
        assert all(x * inward[0] * sign + y * inward[1] * sign > 0 for x, y in found)


def test_the_drawing_says_each_condition_and_the_body():
    options = me.Options(west="inflow", east="outflow", north="free_slip", body="turning")
    picture = ElementTree.fromstring(domain.drawing(options))
    assert {text.text for text in picture.findall(f"{SVG}text")} == {
        "at rest", "outflow", "free slip", "inflow"}
    assert len(picture.findall(f"{SVG}circle")) == 1
    assert "a turning cylinder" in picture.get("aria-label")
    assert not re.search("<circle", domain.drawing(me.Options()))
