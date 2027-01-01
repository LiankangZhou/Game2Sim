"""Where everything stands, in numbers. Needs no simulator.

The room is our own design. It has what the kitchen of a small restaurant needs: three single stoves along the back
wall, a prep table on each side of them, a fridge in the corner, and across the aisle a partition of posts and glass
with the serving window. What is seen of it is in look.py.
"""

import math
import random

from env.rules import DISHES

STEP, CONTROL = 0.002, 5  # s, physics steps per control step
DT = STEP * CONTROL
TOP = 0.80  # m, top of the prep table, the stoves and the shelf of the serving window
STAND = 0.62  # m from the middle of the base to what it works on
LINE = -STAND  # the robot drives along this line, in the aisle
PASS = 2 * LINE  # y of the pots in the serving window, across the aisle
WALL = 0.36  # y of the back wall
HOLD = STAND - 0.04  # m, the hand holds the near end of the handle, so that the palm stays clear of the pot
BAR = 0.15  # m, middle of the handle above the bottom of a pot
CARRY = TOP + BAR + 0.12  # m, height of the finger pads while driving
TUCK = 0.45  # m, how far the hand is in front of the middle of the base while driving
OPEN, CLOSED = 0, 255  # of the gripper
FORWARD, DOWN = math.radians(100), math.radians(150)  # of the gripper, from straight up: to hold a pot, and to press a button
BUTTON = (-0.14, 0.03)  # m, the button is this much nearer than the pot, and its top this much above the stove
TOUCH = -0.012  # m, how far above the button the place between the pads is when the button is down
SPEED, ACCEL, TURN, TURN_ACCEL = 0.6, 0.6, 1.2, 2.0  # m/s, m/s2, rad/s, rad/s2 of the base
GAP, SLOT = 0.26, 0.26  # m between pots on the prep table, and in the serving window
STOVE = (0.25, 0.26)  # m, half of the width and of the depth of a stove
ROOM = 2.95  # m, the side walls are this far from the middle



def layout(seed, stoves=3, pots=6):
    """Where things stand and which dish is in which pot. The pots cook in two batches, three on each prep table."""
    rng = random.Random(f"kitchen-{seed}")
    names = sorted(DISHES)
    side = rng.choice((-1, 1))  # the kitchen or its mirror image
    xs = [side * 0.7 * (k - (stoves - 1) / 2) for k in range(stoves)]
    prep = [xs[0] - side * (0.75 + GAP * k) for k in range(stoves)]  # pot 0 is nearest to the stoves
    prep2 = [xs[-1] + side * (0.75 + GAP * k) for k in range(pots - stoves)]  # the second batch waits at the other end
    window = [side * SLOT * (k - (pots - 1) / 2) for k in range(pots)]
    dishes = [rng.choice(names) for _ in range(pots)]
    start = rng.choice((prep[1], xs[1], prep2[1]))
    return {"seed": seed, "side": side, "stoves": xs, "dishes": dishes, "prep": prep, "prep2": prep2, "rack": prep + prep2, "counter": window,
            "stove_of": list(range(stoves)) + list(range(stoves - 1, -1, -1)),  # each pot has its stove, the nearest ones first
            "fridge": prep[-1] - side * 0.62, "start": (start, LINE)}


def span(lay, what, more):
    return min(lay[what]) - more, max(lay[what]) + more


def posts(lay):
    """Where the posts of the partition stand: at the ends of the serving window, at the side walls, and about every meter between."""
    lo, hi = span(lay, "counter", .30)
    out = [lo - .04, hi + .04, -ROOM + .04, ROOM - .04]
    for way, x in ((-1, lo - .04), (1, hi + .04)):
        x += way * 1.05
        while abs(x) < ROOM:
            if min(abs(x - q) for q in out) > .5:
                out.append(x)
            x += way * 1.05
    return sorted(out)


def furniture(lay):
    """Every shape that stands still and can be touched, as (name, half sizes, middle). Each is within a few centimeters of what is seen."""
    side, out = lay["side"], []

    def box(name, lo, hi):
        lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
        out.append((name, tuple((h - l) / 2 for l, h in zip(lo, hi)), tuple((l + h) / 2 for l, h in zip(lo, hi))))

    for s, x in enumerate(lay["stoves"]):
        y0, y1 = .04 - STOVE[1], .04 + STOVE[1]
        box(f"stove{s}", (x - STOVE[0], y0, 0), (x + STOVE[0], y1, TOP))
        box(f"guard{s}", (x - STOVE[0], y1 - .03, TOP), (x + STOVE[0], y1, TOP + .24))
        box(f"door_handle{s}", (x - .17, y0 - .045, .625), (x + .17, y0, .645))
    lo, hi = span(lay, "stoves", .42)  # the hood
    box("hood0", (lo, WALL - .62, 1.86), (hi, WALL, 2.02))
    box("hood1", (lo + .1, WALL - .5, 2.02), (hi - .1, WALL, 2.16))
    box("hood2", ((lo + hi) / 2 - .2, WALL - .42, 2.16), ((lo + hi) / 2 + .2, WALL - .02, 2.7))
    for n, what in enumerate(("prep", "prep2")):  # the two prep tables
        lo, hi = span(lay, what, .17)
        box(f"rack{n}", (lo, -.22, TOP - .022), (hi, .30, TOP))
        box(f"rack_back{n}", (lo, .288, TOP), (hi, .30, TOP + .09))
        box(f"rack_low{n}", (lo + .03, -.19, .20), (hi - .03, .27, .214))
        for k, (a, b) in enumerate(((lo + .035, -.185), (lo + .035, .265), (hi - .035, -.185), (hi - .035, .265))):
            box(f"rack_leg{n}{k}", (a - .02, b - .02, 0), (a + .02, b + .02, TOP - .02))
    lo, hi = span(lay, "prep", .17)  # the shelf on the wall above the first one
    box("wall_shelf", (lo, WALL - .24, 1.40), (hi, WALL, 1.425))
    for k, a in enumerate((lo + .08, hi - .08)):
        box(f"bracket{k}", (a - .012, WALL - .20, 1.32), (a + .012, WALL, 1.40))
    lo, hi = span(lay, "prep2", .10)  # the rail with the tools, and the shelf with the jars, above the second table
    box("tools", (lo, WALL - .07, 1.12), (hi, WALL, 1.46))
    box("jar_shelf", (lo - .07, WALL - .17, 1.56), (hi + .07, WALL, 1.76))
    for s, x in enumerate(lay["stoves"][::2]):  # the towels on the handles of the ovens
        box(f"towel{s}", (x - .03, -.275, .30), (x + .13, -.22, .655))
    x, y0 = lay["fridge"], WALL - .69
    box("fridge", (x - .33, y0, 0), (x + .33, WALL - .03, 1.80))
    for k, (a, b) in enumerate(((.75, 1.10), (1.28, 1.58))):
        box(f"fridge_handle{k}", (x - side * .26 - .012, y0 - .047, a), (x - side * .26 + .012, y0, b))
    y = PASS - .04  # the partition with the serving window
    lo, hi = span(lay, "counter", .30)
    box("partition", (-ROOM, y - .065, 0), (ROOM, y + .065, TOP))
    box("counter", (lo, y - .20, TOP - .03), (hi, y + .20, TOP))
    box("rail", (-ROOM, y - .05, 2.0), (ROOM, y + .05, 2.09))
    stand = posts(lay)
    for k, x in enumerate(stand):
        box(f"post{k}", (x - .04, y - .04, TOP), (x + .04, y + .04, 2.0))
    for k, (a, b) in enumerate(zip(stand, stand[1:])):
        if not (a >= lo - .05 and b <= hi + .05):
            box(f"glass{k}", (a + .04, y - .01, TOP), (b - .04, y + .01, 1.98))
    for k, x in enumerate((lo + (hi - lo) * .25, lo + (hi - lo) * .75)):
        box(f"shade{k}", (x - .09, y - .09, 1.88), (x + .09, y + .09, 1.98))
        box(f"cord{k}", (x - .005, y - .005, 1.98), (x + .005, y + .005, 2.0))
    box("wall", (-ROOM - .3, WALL, 0), (ROOM + .3, WALL + .6, 2.7))  # thick on the side that nobody sees
    for k, x in enumerate((-ROOM, ROOM)):
        box(f"side{k}", (x, -2.0, 0), (x + (.6 if x > 0 else -.6), WALL, 2.7))
    return out


def props(lay):
    """The loose things in the kitchen. Each has weight and can be pushed: (name, scan, x, y, what it stands on, turn, size, shape, kg)."""
    rng = random.Random(f"props-{lay['seed']}")
    lo, hi = span(lay, "prep", .17)
    mid, other = (lo + hi) / 2, sum(span(lay, "prep2", .17)) / 2
    spin = lambda: rng.uniform(0, 2 * math.pi)
    return [("board", "wooden_cutting_board", mid + .05, .195, TOP, rng.uniform(-.05, .05), .62, "box", .5),
            ("onion", "yellow_onion", mid - .02, .195, "board", spin(), 1, "ellipsoid", .15),
            ("potato", "sweet_potato", mid + .12, .20, "board", rng.uniform(-.3, .3), 1, "ellipsoid", .2),
            ("spoon", "wooden_spoon", mid - .28, .21, TOP, rng.uniform(-.1, .1), .85, "long", .05),
            ("bowl", "wooden_bowl_01", mid, .04, .214, spin(), .9, "cylinder", .3),
            ("apple0", "food_apple_01", mid - .22, .06, .214, spin(), 1, "ellipsoid", .15),
            ("apple1", "food_apple_01", mid + .24, .02, .214, spin(), 1, "ellipsoid", .15),
            ("jug", "jug_01", mid - .18, WALL - .12, 1.425, spin(), 1, "cylinder", .6),
            ("dish", "wooden_bowl_01", mid + .16, WALL - .125, 1.425, spin(), .62, "cylinder", .15),
            ("basket", "wicker_basket_01", other, .04, .214, rng.uniform(-.2, .2), 1, "box", .4)]
