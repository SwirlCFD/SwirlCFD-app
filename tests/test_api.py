"""The dump of the package's API in data/api.json, checked without Julia.

julia/dump_api.jl writes it from the package as installed, and CI's Julia job checks that it
is current; these tests check its form, and that it holds every name, keyword and field the
model equations page refers to (julia/references.txt).
"""

import json
import re
from pathlib import Path

import pytest

import api

APP = Path(__file__).resolve().parent.parent
API = json.loads((APP / "data" / "api.json").read_text())
ENTRIES = {entry["name"]: entry for entry in API["names"]}
KINDS = {"function", "type", "abstract type", "macro", "module", "constant"}


def test_the_dump_names_the_package_and_its_version():
    assert API["package"] == "SwirlCFD"
    assert re.fullmatch(r"\d+\.\d+\.\d+(-[a-z]+[0-9]*)?", API["version"])


def test_the_names_are_sorted_and_each_once():
    names = [entry["name"] for entry in API["names"]]
    assert names and names == sorted(names) and len(set(names)) == len(names)


@pytest.mark.parametrize("name", sorted(ENTRIES))
def test_each_entry_has_its_kind_documentation_and_methods(name):
    entry = ENTRIES[name]
    assert set(entry) == {"name", "kind", "doc", "supertype", "fields", "methods"}
    assert entry["kind"] in KINDS
    assert isinstance(entry["doc"], str) and entry["doc"] == entry["doc"].strip("\n").rstrip()
    for method in entry["methods"]:
        assert set(method) == {"signature", "keywords", "doc"}
        assert method["signature"].startswith(f"{name}(") and method["signature"].endswith(")")
        assert method["keywords"] == sorted(method["keywords"])
    signatures = [method["signature"] for method in entry["methods"]]
    assert signatures == sorted(signatures)
    if entry["kind"] == "function":
        assert entry["methods"] and not entry["fields"]
    if entry["kind"] == "abstract type":
        assert not entry["fields"]
    for field in entry["fields"]:
        assert set(field) == {"name", "type", "note"} and field["name"] and field["type"]


def test_the_documentation_is_the_docstrings_and_a_field_s_the_note_beside_it():
    for name in ("simulate", "RK3", "MAC2"):            # the signature, then what it does
        signature, text = ENTRIES[name]["doc"].split("\n\n", 1)
        assert signature.startswith(f"    {name}(") and text[0].isupper()
    # and of every name but the module's
    assert [name for name in ENTRIES if not ENTRIES[name]["doc"]] in ([], ["SwirlCFD"])
    nx, = [field for field in ENTRIES["MAC2"]["fields"] if field["name"] == "Nx"]
    assert nx == {"name": "Nx", "type": "Int64", "note": "cells along x"}


def references():
    lines = (APP / "julia" / "references.txt").read_text().splitlines()
    return [line for line in lines if line.strip()]


@pytest.mark.parametrize("reference", references())
def test_each_reference_of_the_model_equations_has_its_entry(reference):
    if ":" in reference:                                # a keyword of a constructor or function
        name, keyword = reference.split(":")
        methods, fields = ENTRIES[name]["methods"], [f["name"] for f in ENTRIES[name]["fields"]]
        # or one that a constructor takes through its kw... to a field of its type
        through = any(k.endswith("...") for method in methods for k in method["keywords"])
        assert any(keyword in method["keywords"] for method in methods) or (
            through and keyword in fields)
    else:
        name, field = reference.split(".")
        if name == "SwirlCFD":                 # a function the package does not export
            return
        assert field in [f["name"] for f in ENTRIES[name]["fields"]]


# ── the reading of it (api.py) ───────────────────────────────────────────────


def test_api_reads_every_entry_by_name():
    assert api.entries() == ENTRIES
    assert api.load()["version"] == API["version"]


def test_the_search_matches_every_word_and_puts_names_first():
    assert len(api.search()) == len(ENTRIES)
    found = [entry["name"] for entry in api.search("mac2")]
    assert found[0] == "MAC2" and all("mac2" in json.dumps(ENTRIES[n]).lower() for n in found)
    assert [entry["name"] for entry in api.search("bingham papanastasiou")] == ["Bingham"]
    assert api.search("no such word anywhere") == []
    kinds = {entry["kind"] for entry in api.search(kinds=("abstract type",))}
    assert kinds == {"abstract type"}


@pytest.mark.parametrize("reference, address", [
    ("Bingham:yield_stress", "api-reference?name=Bingham"), ("Blend.γ", "api-reference?name=Blend"),
    ("SwirlCFD.viscosity", None), ("NoSuchName:x", None)])
def test_a_reference_links_to_the_entry_of_its_exported_name(reference, address):
    assert api.link(reference) == address


def test_a_docstring_becomes_the_page_s_markdown():
    doc = ("    f(x; a = 1)\n\nTakes `a_b < $c` and x < $1, see [`g`](@ref).\n\n- `a`: ~one.\n\n"
           "# Examples\n\n```julia\nf(2)  # costs $2\n```")
    assert api.documentation(doc) == (
        "    f(x; a = 1)\n\nTakes `a_b < $c` and x \\< \\$1, see `g`.\n\n- `a`: \\~one.\n\n"
        "**Examples**\n\n```julia\nf(2)  # costs $2\n```")


def test_every_docstring_keeps_its_code_on_the_page():
    for entry in ENTRIES.values():
        shown = api.documentation(entry["doc"])
        assert shown.count("```") == entry["doc"].count("```") and shown.count("```") % 2 == 0
        assert shown.split("\n")[0] == entry["doc"].split("\n")[0]
        assert "(@ref" not in shown and not any(line.startswith("# ") for line in api._BLOCKS.split(shown)[0::2])


def test_plain_text_escapes_markdown_but_keeps_code():
    assert api.plain("a_b *c* $x$ `ramp_time`") == r"a\_b \*c\* \$x\$ `ramp_time`"
    assert api.plain("[0, Lx] x [0, Ly]") == r"\[0, Lx\] x \[0, Ly\]"
