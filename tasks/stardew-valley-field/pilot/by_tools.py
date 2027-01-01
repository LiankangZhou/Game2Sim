"""Plays whole days through the tools for a model only, to show that they are enough to win: python -m pilot.by_tools 100-115

It points where a careful person would: at the plants, the red button, and the floor of the bin, each with a random error
of up to 2 pixels. Where these things are in the picture comes from the layout, so this tests the tools and not the eyes.
"""
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from env.tools import HEIGHT, WIDTH, Session


def pixel(s, rng, x, y, z, off=2.0):
    cam = s.world.d.camera("farm")
    v = cam.xmat.reshape(3, 3).T @ (np.array([x, y, z]) - cam.xpos)
    scale = 2 * math.tan(math.radians(s.world.m.camera("farm").fovy[0]) / 2) / HEIGHT
    return {"picture": "farm", "x": WIDTH / 2 - v[0] / v[2] / scale + rng.uniform(-off, off), "y": HEIGHT / 2 + v[1] / v[2] / scale + rng.uniform(-off, off)}


def day(seed):
    from env.layout import BIN
    from env.world import PRESS_TOP, SOIL, STEM, World
    w = World(seed)
    s, rng, lay = Session(w, pictures=False), random.Random(seed), w.lay
    told = []

    def use(name, *at):
        told.append((name, s.call(name, pixel(s, rng, *at) if at else {})["text"]))

    use("take_can")
    for plot in lay["dry"]:
        if s.answer()["data"]["water"] == 0:
            use("press_pump", *lay["pump"], PRESS_TOP)
        x, y = lay["plots"][plot]
        use("water", x, y, SOIL)
    use("put_can_back")
    for slot, crop in enumerate(lay["ripe"]):
        use("pick", *lay["crops"][crop][:2], SOIL + STEM)
        use("drop", lay["bin"][0] + (slot - 1) * .1 - .03, lay["bin"][1] + .15, BIN[3])
    return seed, w.game.completed, round(w.game.seconds, 1), round(w.game.done()), w.bumps, [t for t in told if t[1] != "Done."]


if __name__ == "__main__":
    first, _, last = sys.argv[1].partition("-")
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(day, range(int(first), int(last or first) + 1)))
    for row in rows:
        print(*row)
    print("won", sum(r[1] for r in rows), "of", len(rows))
    with open("pilot/by_tools.json", "w") as f:
        json.dump(rows, f)
