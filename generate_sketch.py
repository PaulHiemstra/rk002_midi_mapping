"""
Generate an RK-002 Arduino sketch from a MIDI mapper JSON file.

Usage: python generate_sketch.py <input.json> <output.ino>

Mapping rules:
- in_channel is the only mandatory field in every mapping.
- Omitting an input filter field (program, cc, note) matches all values.
- Omitting an output field (program, cc, note, velocity, value) mirrors the incoming value.
"""

import json
import sys
from collections import defaultdict


REQUIRED = {
    "program_change": {"in": ["in_channel"], "out": ["channel"]},
    "control_change": {"in": ["in_channel"], "out": ["channel"]},
    "note":           {"in": ["in_channel"], "out": ["channel"]},
}


def validate(config):
    errors = []
    for i, m in enumerate(config.get("mappings", [])):
        msg_type = m.get("type")
        if msg_type not in REQUIRED:
            errors.append(f"mapping[{i}]: unknown type '{msg_type}'")
            continue

        for field in REQUIRED[msg_type]["in"]:
            if field not in m:
                errors.append(f"mapping[{i}] ({msg_type}): missing '{field}'")

        for j, out in enumerate(m.get("out", [])):
            for field in REQUIRED[msg_type]["out"]:
                if field not in out:
                    errors.append(f"mapping[{i}] ({msg_type}) out[{j}]: missing '{field}'")

    if errors:
        for e in errors:
            print(f"Error: {e}")
        sys.exit(1)


def render_program_change(mappings):
    lines = ["bool RK002_onProgramChange(byte channel, byte nr) {"]
    for m in mappings:
        ch = m["in_channel"] - 1
        condition = f"channel == {ch} && nr == {m['program'] - 1}" if "program" in m else f"channel == {ch}"
        lines.append(f"  if ({condition}) {{")
        for out in m["out"]:
            program = f"{out['program'] - 1}" if "program" in out else "nr"
            lines.append(f"    RK002_sendProgramChange({out['channel'] - 1}, {program});")
        lines.append( "    return false;")
        lines.append( "  }")
    lines.append("  return true;")
    lines.append("}")
    return lines


def render_control_change(mappings):
    lines = ["bool RK002_onControlChange(byte channel, byte nr, byte value) {"]
    for m in mappings:
        ch = m["in_channel"] - 1
        condition = f"channel == {ch} && nr == {m['cc']}" if "cc" in m else f"channel == {ch}"
        lines.append(f"  if ({condition}) {{")
        for out in m["out"]:
            cc    = f"{out['cc']}"    if "cc"    in out else "nr"
            value = f"{out['value']}" if "value" in out else "value"
            lines.append(f"    RK002_sendControlChange({out['channel'] - 1}, {cc}, {value});")
        lines.append( "    return false;")
        lines.append( "  }")
    lines.append("  return true;")
    lines.append("}")
    return lines


def render_note(mappings):
    blocks = []
    for callback, send_fn in [("RK002_onNoteOn",  "RK002_sendNoteOn"),
                               ("RK002_onNoteOff", "RK002_sendNoteOff")]:
        lines = [f"bool {callback}(byte channel, byte key, byte velocity) {{"]
        for m in mappings:
            ch = m["in_channel"] - 1
            condition = f"channel == {ch} && key == {m['note']}" if "note" in m else f"channel == {ch}"
            lines.append(f"  if ({condition}) {{")
            for out in m["out"]:
                note     = f"{out['note']}"     if "note"     in out else "key"
                velocity = f"{out['velocity']}" if "velocity" in out else "velocity"
                lines.append(f"    {send_fn}({out['channel'] - 1}, {note}, {velocity});")
            lines.append( "    return false;")
            lines.append( "  }")
        lines.append("  return true;")
        lines.append("}")
        blocks.extend(lines)
        blocks.append("")
    return blocks


def generate(config):
    by_type = defaultdict(list)
    for m in config["mappings"]:
        by_type[m["type"]].append(m)

    sections = ["#include <RK002.h>", ""]

    renderers = {
        "program_change": render_program_change,
        "control_change": render_control_change,
        "note":           render_note,
    }

    for msg_type, renderer in renderers.items():
        if msg_type in by_type:
            sections.extend(renderer(by_type[msg_type]))
            sections.append("")

    sections += ["void setup() {}", "void loop() {}"]
    return "\n".join(sections) + "\n"


def main():
    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <input.json> <output.ino>")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        config = json.load(f)

    validate(config)
    sketch = generate(config)

    with open(sys.argv[2], "w") as f:
        f.write(sketch)

    print(f"Generated {sys.argv[2]}")


if __name__ == "__main__":
    main()
