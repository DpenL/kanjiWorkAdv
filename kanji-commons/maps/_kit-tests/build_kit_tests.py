#!/usr/bin/env python3
"""Builds the three kit test rooms (also a worked example of the kckit API).

    python3 -I maps/_kit-tests/build_kit_tests.py [meeting|seminar|corridor ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(K, "tools"))
import kckit as kc  # noqa: E402

OUT = HERE
RENDER = os.path.join(K, "renders")


def finish(r, name):
    r.save(out_dir=OUT, name=name)
    problems = r.check()
    r.render(os.path.join(RENDER, f"_kit-tests__{name}"))
    return problems


def meeting():
    """12x10 meeting room, one door (south), table for 10."""
    r = kc.Room("kit-meeting", 12, 10, title="Kit test - meeting room",
                description="12x10 meeting room built with tools/kckit.py")
    s = r.walls((0, 0, 12, 10), "linen", floor="planks-pale", doors=[("S", 5)],
                windows=[("N", 1, "wood-light"), ("N", 9, "wood-light")])
    r.wall_item("Whiteboard", 5, s, color="#D8D2DE")
    r.against_wall("Potted ficus", 3, s)
    r.against_wall("Potted ficus", 8, s)
    t = r.table_set("Table 224x96", 2.5, 4, "Conference Chair", north=4, south=4, west=1, east=1,
                    chair_color="#cde8f0")
    r.against_wall("Water dispenser", 10, s)
    r.place("Wall Clock (Rectangular)", "#A4BBD5", "Down", 1 * 32 + 0, 0 + 18, px=True)
    r.arrival((5, 8, 2, 1))
    r.meeting("table", (1, 3, 10, 5))
    r.fallback("table", (1, 8, 2, 1))
    r.board("main", (5, 2, 2, 1))
    return finish(r, "meeting")


if __name__ == "__main__":
    which = sys.argv[1:] or ["meeting", "seminar", "corridor"]
    for w in which:
        print(f"== {w}")
        globals()[w]()
