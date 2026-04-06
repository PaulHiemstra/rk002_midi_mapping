"""
Generate an RK-002 Arduino sketch from a .map file.

Usage: python generate_sketch.py <input.map> <output.ino>

.map format:
  PC(channel, program) -> PC(channel, program), ...
  CC(channel, nr, value) -> CC(channel, nr, value), ...
  Note(channel, note, velocity) -> Note(channel, note, velocity), ...

  Use * as wildcard:
  - Input side: * matches all values
  - Output side: * mirrors the incoming value
  - channel is mandatory and cannot be *

  Lines starting with # are comments. Blank lines are ignored.
"""

import re
import sys
from collections import defaultdict


TYPES = {
    "PC":   ("program_change", ["program"]),
    "CC":   ("control_change", ["cc", "value"]),
    "Note": ("note",           ["note", "velocity"]),
}

TOKEN_RE = re.compile(r"(\w+)\(([^)]+)\)")


def parse_val(s):
    s = s.strip()
    return None if s == "*" else int(s)


def parse_token(token, line_nr):
    m = TOKEN_RE.fullmatch(token.strip())
    if not m:
        raise SyntaxError(f"line {line_nr}: cannot parse '{token.strip()}'")
    tag, args_str = m.group(1), m.group(2)
    if tag not in TYPES:
        raise SyntaxError(f"line {line_nr}: unknown type '{tag}'")
    msg_type, fields = TYPES[tag]
    args = [a.strip() for a in args_str.split(",")]
    if len(args) != len(fields) + 1:
        raise SyntaxError(f"line {line_nr}: {tag} expects {len(fields) + 1} args, got {len(args)}")
    return msg_type, fields, args


def parse_map_file(path):
    mappings = []
    with open(path) as f:
        for line_nr, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            if "->" not in line:
                raise SyntaxError(f"line {line_nr}: missing '->'")

            lhs, rhs = line.split("->", 1)
            msg_type, fields, in_args = parse_token(lhs, line_nr)

            channel = parse_val(in_args[0])
            if channel is None:
                raise SyntaxError(f"line {line_nr}: channel cannot be *")

            mapping = {"type": msg_type, "in_channel": channel}
            for field, val in zip(fields, in_args[1:]):
                mapping[field] = parse_val(val)

            mapping["out"] = []
            for out_match in TOKEN_RE.finditer(rhs):
                out_type, out_fields, out_args = parse_token(out_match.group(0), line_nr)
                if out_type != msg_type:
                    raise SyntaxError(f"line {line_nr}: output type must match input type")
                out_channel = parse_val(out_args[0])
                if out_channel is None:
                    raise SyntaxError(f"line {line_nr}: output channel cannot be *")
                out = {"channel": out_channel}
                for field, val in zip(out_fields, out_args[1:]):
                    out[field] = parse_val(val)
                mapping["out"].append(out)

            mappings.append(mapping)

    return {"mappings": mappings}


def render_program_change(mappings):
    lines = ["bool RK002_onProgramChange(byte channel, byte nr) {"]
    for m in mappings:
        ch = m["in_channel"]
        condition = f"channel == {ch} && nr == {m['program']}" if m.get("program") is not None else f"channel == {ch}"
        lines.append(f"  if ({condition}) {{")
        for out in m["out"]:
            program = f"{out['program']}" if out.get("program") is not None else "nr"
            lines.append(f"    RK002_sendProgramChange({out['channel']}, {program});")
        lines.append( "    return false;")
        lines.append( "  }")
    lines.append("  return true;")
    lines.append("}")
    return lines


def render_control_change(mappings):
    lines = ["bool RK002_onControlChange(byte channel, byte nr, byte value) {"]
    for m in mappings:
        ch = m["in_channel"]
        condition = f"channel == {ch} && nr == {m['cc']}" if m.get("cc") is not None else f"channel == {ch}"
        lines.append(f"  if ({condition}) {{")
        for out in m["out"]:
            cc    = f"{out['cc']}"    if out.get("cc")    is not None else "nr"
            value = f"{out['value']}" if out.get("value") is not None else "value"
            lines.append(f"    RK002_sendControlChange({out['channel']}, {cc}, {value});")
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
            ch = m["in_channel"]
            condition = f"channel == {ch} && key == {m['note']}" if m.get("note") is not None else f"channel == {ch}"
            lines.append(f"  if ({condition}) {{")
            for out in m["out"]:
                note     = f"{out['note']}"     if out.get("note")     is not None else "key"
                velocity = f"{out['velocity']}" if out.get("velocity") is not None else "velocity"
                lines.append(f"    {send_fn}({out['channel']}, {note}, {velocity});")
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
        print(f"Usage: python {sys.argv[0]} <input.map> <output.ino>")
        sys.exit(1)

    try:
        config = parse_map_file(sys.argv[1])
    except SyntaxError as e:
        print(f"Error: {e}")
        sys.exit(1)

    sketch = generate(config)

    with open(sys.argv[2], "w") as f:
        f.write(sketch)

    print(f"Generated {sys.argv[2]}")


if __name__ == "__main__":
    main()
