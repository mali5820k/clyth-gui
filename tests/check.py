#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Muhammad H. Ali
# SPDX-License-Identifier: MIT
"""Compile this checkout and run its example using an installed Clyth SDK."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DEPENDENCIES = []
EXAMPLE = 'examples/studio.clyth'
COMMAND_PACKAGE = False
TITLE = 'studio layout, syntax spans, theme switching and text input'


def checked(*argv, cwd, **kwargs):
    return subprocess.run(list(argv), cwd=cwd, timeout=90, check=True, **kwargs)


def example(args):
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    compiler = str(Path(shutil.which(args.compiler) or args.compiler).absolute())
    manifest = json.loads((ROOT / "package.json").read_bytes())
    name = manifest["name"]
    if DEPENDENCIES:
        if args.sources:
            # Manual source packages work without a package manager or network.
            base = args.sources.resolve()
            packages = {}
            for metadata in base.glob("*/package.json"):
                pkg = json.loads(metadata.read_bytes())
                packages[pkg["name"] + "@" + pkg["version"]] = metadata.parent
        else:
            if args.registry is None:
                raise SystemExit("Supply --registry OFFLINE_MIRROR or --sources SIBLING_CHECKOUTS")
            pm = shutil.which("clythp")
            if pm is None:
                raise SystemExit("Install clythp or supply --sources")
            installed = out / "deps"
            # A registry ZIP cannot carry a lock containing its own content digest.
            # Independent repository checkouts ship release.lock alongside the ZIP.
            lock = ROOT / "release.lock"
            if not lock.is_file():
                lock = out / "release.lock"
                identity = name + "@" + manifest["version"]
                checked(pm, "--registry", args.registry.resolve(), "lock", identity, "-o", lock, cwd=out)
            checked(pm, "--offline", "--registry", args.registry.resolve(), "sync", lock, "--dest", installed, cwd=out)
            packages = {p.name:p for p in (installed / "current").iterdir() if p.is_dir()}
    else:
        packages = {}
    modules = {}
    def bindings(names):
        return [arg for dep in names for arg in ("--module", f"{dep}={modules[dep]}")]
    for full, dependencies in DEPENDENCIES:
        unit = full.split("@")[0]
        if full not in packages:
            raise SystemExit("Missing pinned source dependency " + full)
        modules[unit] = out / (unit + ".cmod")
        checked(compiler, "build-module", packages[full], "--no-packages", "--name", unit, *bindings(dependencies), "-o", modules[unit], cwd=out)
    all_deps = list(modules)
    if not COMMAND_PACKAGE:
        modules[name] = out / (name + ".cmod")
        checked(compiler, "build-module", ROOT, "--no-packages", "--name", name, *bindings(all_deps), "-o", modules[name], cwd=out)
    source = ROOT if COMMAND_PACKAGE else ROOT / EXAMPLE
    exe = out / "application"
    checked(compiler, "build", source, "--no-packages", *bindings(modules), "-o", exe, cwd=out)
    with tempfile.TemporaryDirectory(dir=out) as scratch:
        work = Path(scratch)
        test(exe, work, args)
    if not Path(str(exe) + ".licenses.json").is_file():
        raise SystemExit("Expected application license metadata")
    print(TITLE + " passed")
    print(exe)


import struct

def frames(payload):
    offset = 0
    while offset < len(payload):
        length, = struct.unpack_from("<I", payload, offset)
        offset += 4
        if not 4 <= length <= len(payload) - offset:
            raise ValueError("truncated frame")
        yield payload[offset:offset + length]
        offset += length


def widgets(frame, studio):
    magic, = struct.unpack_from("<I", frame)
    if magic != (1128748338 if studio else 0):
        raise ValueError("unexpected frame protocol")
    format = "<8i" if studio else "<6i"
    size = struct.calcsize(format)
    offset = 8 if studio else 4
    rows = []
    while offset < len(frame):
        *fields, n = struct.unpack_from(format, frame, offset)
        offset += size
        if not 0 <= n <= len(frame) - offset:
            raise ValueError("invalid UTF-8 span length")
        rows.append((*fields, frame[offset:offset + n].decode("utf-8")))
        offset += n
    return rows


def studio(executable):
    events = [(2, 0, 0), (1, 1, 0), (1, 2, 0), (4, 2, 65), (5, 2, 1), (0, 0, 0)]
    wire = b"".join(struct.pack("<7i", *ev, 0, 0, 860, 580) for ev in events)
    output = subprocess.run([executable], input=wire, capture_output=True, check=True, timeout=10)
    scene = list(frames(output.stdout))
    assert len(scene) == 6
    assert [struct.unpack_from("<I", s, 4)[0] for s in scene] == [0, 0, 1, 1, 1, 1]
    rows = [widgets(s, True) for s in scene]
    colors = {w[-1]: w[1] for w in rows[0] if w[0] == 26}
    assert [colors[text] for text in ['string', 'calculate', '4', '"Receipt"', '// selected']] == [1, 2, 3, 4, 5]
    assert rows[1][0][5] == 820
    assert [next(w[-1] for w in s if w[0] == 17) for s in rows[-2:]] == ["A", ""]
    return "studio client used native syntax spans, theme switch, resize, text entry/backspace and clean exit"


def test(exe, work, args):
    studio(exe)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", default="clythc")
    parser.add_argument("--registry", type=Path, help="extracted official offline source registry")
    parser.add_argument("--sources", type=Path, help="directory of independently checked-out dependency sources")
    parser.add_argument("--out", type=Path, default=ROOT / ".build/check")

    example(parser.parse_args())
