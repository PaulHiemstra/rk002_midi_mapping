"""
Unit tests for the .map file parser in generate_sketch.py.
Run with: python -m pytest tests/test_parser.py
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from generate_sketch import parse_map_file


def parse(content):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".map", delete=False) as f:
        f.write(content)
        f.flush()
        return parse_map_file(f.name)["mappings"]


# --- Program Change ---

def test_pc_fixed():
    m = parse("PC(0,5) -> PC(1,0), PC(2,1)")[0]
    assert m["type"] == "program_change"
    assert m["in_channel"] == 0
    assert m["program"] == 5
    assert m["out"] == [{"channel": 1, "program": 0}, {"channel": 2, "program": 1}]

def test_pc_wildcard_in():
    m = parse("PC(0,*) -> PC(1,0)")[0]
    assert m["program"] is None

def test_pc_wildcard_out():
    m = parse("PC(0,5) -> PC(1,*)")[0]
    assert m["out"][0]["program"] is None

def test_pc_all_wildcards():
    m = parse("PC(0,*) -> PC(1,*), PC(2,*)")[0]
    assert m["program"] is None
    assert all(o["program"] is None for o in m["out"])


# --- Control Change ---

def test_cc_fixed():
    m = parse("CC(0,7,64) -> CC(1,11,100)")[0]
    assert m["type"] == "control_change"
    assert m["cc"] == 7
    assert m["out"][0] == {"channel": 1, "cc": 11, "value": 100}

def test_cc_wildcard_nr():
    m = parse("CC(0,*,64) -> CC(1,7,*)")[0]
    assert m["cc"] is None
    assert m["out"][0]["value"] is None


# --- Note ---

def test_note_fixed():
    m = parse("Note(0,60,100) -> Note(1,64,80)")[0]
    assert m["type"] == "note"
    assert m["note"] == 60
    assert m["velocity"] == 100
    assert m["out"][0] == {"channel": 1, "note": 64, "velocity": 80}

def test_note_wildcards():
    m = parse("Note(0,*,*) -> Note(1,*,*)")[0]
    assert m["note"] is None
    assert m["velocity"] is None
    assert m["out"][0]["note"] is None
    assert m["out"][0]["velocity"] is None


# --- Comments and blank lines ---

def test_comments_and_blanks():
    mappings = parse("""
# this is a comment
PC(0,1) -> PC(1,0)

# another comment
CC(0,7,*) -> CC(1,7,64)
""")
    assert len(mappings) == 2


# --- Errors ---

def test_error_channel_wildcard_in():
    with pytest.raises(SyntaxError, match="channel cannot be"):
        parse("PC(*,0) -> PC(1,0)")

def test_error_channel_wildcard_out():
    with pytest.raises(SyntaxError, match="channel cannot be"):
        parse("PC(0,0) -> PC(*,0)")

def test_error_unknown_type():
    with pytest.raises(SyntaxError, match="unknown type"):
        parse("NoteOff(0,60,100) -> PC(1,0)")

def test_error_mismatched_types():
    with pytest.raises(SyntaxError, match="output type must match"):
        parse("PC(0,0) -> CC(1,7,64)")

def test_error_missing_arrow():
    with pytest.raises(SyntaxError, match="missing"):
        parse("PC(0,0) PC(1,0)")

def test_error_wrong_arg_count():
    with pytest.raises(SyntaxError, match="expects"):
        parse("PC(0,1,2) -> PC(1,0)")
