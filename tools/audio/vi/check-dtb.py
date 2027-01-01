#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Construct the permitted VI delta independently on the packaged EL2 DTB."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def get(tree, path, prop, kind="s"):
    return subprocess.check_output(
        ["fdtget", "-t", kind, tree, path, prop], text=True
    ).strip()


def canonical(tree):
    return subprocess.check_output(["dtc", "-qs", "-I", "dtb", "-O", "dts", tree])


def check(stock, test, expected):
    shutil.copyfile(stock, expected)

    def put(path, prop, *values, kind="i"):
        subprocess.run(["fdtput", "-t", kind, expected, path, prop,
                        *map(str, values)], check=True)

    def node(label):
        return get(stock, "/__symbols__", label)

    def handle(label):
        return int(get(stock, node(label), "phandle", "i"))

    if get(stock, "/soc@0/gpu@3d00000/zap-shader", "status") != "disabled":
        sys.exit("Expected the EL2 overlay")
    playback = []
    capture = {}
    for side, bus, macro in (("left", "swr0", "lpass_wsamacro"),
                             ("right", "swr3", "lpass_wsa2macro")):
        capture[side] = []
        for amp, address, ports in (("spkr", 2, [1, 2, 3, 10]),
                                    ("tweeter", 1, [4, 5, 6, 11])):
            label = f"{side}_{amp}"
            if node(label) != f"{node(bus)}/speaker@0,{address}":
                sys.exit(f"Unexpected {label} wiring")
            put(node(label), "#sound-dai-cells", 1)
            put(node(label), "qcom,port-mapping", *ports)
            playback.extend([handle(label), 0])
            capture[side].extend([handle(label), 1])
        playback.extend([handle(bus), 0, handle(macro), 0])
        capture[side].extend([handle(bus), 9, handle(bus), 10, handle(macro), 2])

    put("/sound/wsa-dai-link/codec", "sound-dai", *playback)
    for link, name, cpu_dai, side in (
        ("/sound/vi-feedback-dai-link", "CODEC_DMA-LPAIF_WSA-TX-0", 106, "left"),
        ("/sound/vi-feedback-right-dai-link", "CODEC_DMA-LPAIF_WSA-TX-1", 108, "right"),
    ):
        subprocess.run(["fdtput", "-c", expected, link], check=True)
        put(link, "link-name", name, kind="s")
        for child, dais in (("cpu", [handle("q6apmbedai"), cpu_dai]),
                            ("codec", capture[side]),
                            ("platform", [handle("q6apm")])):
            path = f"{link}/{child}"
            subprocess.run(["fdtput", "-c", expected, path], check=True)
            put(path, "sound-dai", *dais)
    if canonical(expected) != canonical(test):
        sys.exit("VI EL2 DTB differs from the permitted audio changes")
    print("Verified both buses (TX0 left, TX1 right), four VI ports, playback order and all non-audio EL2 nodes")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        check(sys.argv[1], sys.argv[2], Path(work) / "expected.dtb")
