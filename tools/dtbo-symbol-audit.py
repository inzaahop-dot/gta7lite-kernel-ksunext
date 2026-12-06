#!/usr/bin/env python3
"""Read-only comparison of a decompiled base DTS and decompiled overlay DTS."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def extract_block(text: str, marker: str) -> str:
    """Return a brace-balanced block, ignoring braces inside quoted strings."""
    match = re.search(r"(?m)^\s*" + re.escape(marker) + r"\s*\{", text)
    if not match:
        raise ValueError(f"missing block: {marker}")
    start = text.find("{", match.start())
    depth = 0
    quoted = escaped = False
    for pos in range(start, len(text)):
        ch = text[pos]
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
            continue
        if ch == '"':
            quoted = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:pos]
    raise ValueError(f"unbalanced braces in block: {marker}")


def property_names(block: str) -> list[str]:
    return sorted(set(re.findall(r"(?m)^\s*([A-Za-z0-9,._+?#-]+)\s*=", block)))


def extract_nodes(text: str) -> set[str]:
    """Collect node paths from DTS node-opening lines."""
    nodes: set[str] = {"/"}
    stack: list[str] = []
    pending: str | None = None
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.endswith("{") and "=" not in stripped:
            name = stripped[:-1].strip()
            if name == "/":
                pending = ""
            elif name:
                pending = name
        if "{" in stripped and pending is not None:
            stack.append(pending)
            path = "/" + "/".join(x for x in stack if x)
            nodes.add(path or "/")
            pending = None
        if stripped.startswith("}"):
            if stack:
                stack.pop()
    return nodes


def analyze(base_text: str, overlay_text: str) -> dict:
    symbols = set(property_names(extract_block(base_text, "__symbols__")))
    fixups = set(property_names(extract_block(overlay_text, "__fixups__")))
    targets = sorted(set(re.findall(
        r"(?m)^\s*target\s*=\s*<&([A-Za-z0-9_]+)>\s*;", overlay_text
    )))
    target_paths = sorted(set(re.findall(
        r'(?m)^\s*target-path\s*=\s*"([^"]+)"\s*;', overlay_text
    )))
    fragments = sorted(set(re.findall(
        r"(?m)^\s*(fragment@[A-Za-z0-9,_+-]+)\s*\{", overlay_text
    )))
    base_nodes = extract_nodes(base_text)
    return {
        "base_symbol_count": len(symbols),
        "overlay_external_fixup_count": len(fixups),
        "resolved_fixups": sorted(fixups & symbols),
        "missing_fixups": sorted(fixups - symbols),
        "fragment_target_labels": targets,
        "fragment_target_labels_missing_from_fixups": sorted(set(targets) - fixups),
        "fragment_count": len(fragments),
        "fragment_names": fragments,
        "target_paths": [
            {"path": p, "exists_in_base_dts": p in base_nodes} for p in target_paths
        ],
        "limitations": [
            "Textual symbol-name comparison only; this tool does not apply the overlay.",
            "A resolved label does not prove phandle, cell, driver, or runtime compatibility.",
            "target-path checks depend on complete, correctly decompiled base DTS.",
            "Local fixup offsets are not semantically applied by this tool.",
        ],
    }


def markdown(data: dict) -> str:
    lines = [
        "# Read-only DTBO symbol/fixup comparison", "",
        f"- Base symbols: **{data['base_symbol_count']}**",
        f"- Overlay external fixups: **{data['overlay_external_fixup_count']}**",
        f"- Overlay fragments: **{data['fragment_count']}**",
        f"- Resolved fixup labels: **{len(data['resolved_fixups'])}**",
        f"- Missing fixup labels: **{len(data['missing_fixups'])}**", "",
        "## Missing external symbols", "",
    ]
    lines.extend([f"- {x}" for x in data["missing_fixups"]] or ["- None in textual comparison"])
    lines += ["", "## Resolved external symbols", ""]
    lines.extend([f"- {x}" for x in data["resolved_fixups"]] or ["- None"])
    lines += ["", "## target-path checks", ""]
    lines.extend(
        f"- {x['path']}: {'FOUND' if x['exists_in_base_dts'] else 'NOT FOUND'}"
        for x in data["target_paths"]
    )
    lines += ["", "## Limitations", ""]
    lines.extend(f"- {x}" for x in data["limitations"])
    lines += ["", "**This is not a device-compatibility or bootability verdict.**", ""]
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True, type=Path)
    p.add_argument("--overlay", required=True, type=Path)
    p.add_argument("--format", choices=("json", "markdown"), default="markdown")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    try:
        data = analyze(args.base.read_text(errors="replace"),
                       args.overlay.read_text(errors="replace"))
    except (OSError, ValueError) as exc:
        print(f"dtbo-symbol-audit: {exc}", file=sys.stderr)
        return 2
    result = json.dumps(data, indent=2) + "\n" if args.format == "json" else markdown(data)
    if args.output:
        args.output.write_text(result)
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
