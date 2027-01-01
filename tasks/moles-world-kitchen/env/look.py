"""What is only seen: a real-looking restaurant kitchen, drawn over the plain shapes of env/world.py.

The room is a second model beside the one that is simulated, so nothing in it can touch, weigh, or block anything.
The pots, the buttons, the lamps of the stoves and the shell of the robot move, so they are drawn inside the
simulated model, without mass or contact. A trial gives the same numbers with and without all of it.

The room is our own design: single red stoves in a row, prep tables and a fridge, square tiles, and a partition of
wooden posts and glass with the serving window, behind which guests can sit at round tables. Surfaces, furniture and
food are scans, see ASSETS.md.
"""

import functools
import math

import mujoco
import numpy as np
from mujoco import mjrf

from env.shapes import FILES, bend, block, join, lathe, pack, put, scans, spin, tube
from env.layout import BAR, BUTTON, LINE, PASS, ROOM, STOVE, TOP, WALL, posts, props

SEEN = 'contype="0" conaffinity="0" group="2" mass="0"'
LIGHT, AIR = 40, 7000  # how bright the lamps and the daylight are
HIGH = 2.7  # m, the ceiling
FRONT = -5.2  # y of the wall behind the guests
SURFACES = ("brown_floor_tiles", "beige_wall_001", "long_white_tiles", "oak_veneer_01", "wood_table_001")
MADE = ("steel", "iron", "red_enamel", "dark_enamel", "fridge", "walnut")  # our own, by pilot/make_surfaces.py
MODELS = ("round_wooden_table_01", "dining_chair_02", "hanging_industrial_lamp", "wooden_cutting_board", "yellow_onion", "sweet_potato", "food_apple_01",
          "wooden_bowl_01", "wicker_basket_01", "wooden_spoon", "jug_01", "wall_clock")
# name: color, roughness, metallic, and what else the material needs
PLAIN = {
         "rubber": (".03 .03 .03 1", .8, 0, ""), "black": (".025 .025 .028 1", .45, 0, ""), "ceiling": (".80 .78 .73 1", .9, 0, ""),
         "glass": (".10 .13 .12 .10", .05, 0, ""), "dark_glass": (".02 .02 .025 1", .08, 0, 'specular=".7"'), "copper": (".72 .40 .24 1", .30, 1, ""),
         "linen": (".62 .58 .50 1", .95, 0, ""), "stripe": (".30 .05 .04 1", .95, 0, ""), "jar": (".72 .78 .76 .28", .06, 0, ""), "flour": (".80 .74 .62 1", .9, 0, ""), "beans": (".20 .07 .035 1", .6, 0, ""), "spice": (".55 .22 .04 1", .9, 0, ""), "herb": (".13 .19 .06 1", .9, 0, ""), "china": (".74 .72 .67 1", .16, 0, ""),
         "bulb": ("1 .86 .62 1", .5, 0, 'emission="6"'), "strip": ("1 .93 .80 1", .5, 0, 'emission="5"'), "brass": (".70 .56 .28 1", .35, 1, "")}
ROBOT = {"bot_black": (".035 .035 .037 1", .6, 0, ""), "bot_gray": (".56 .565 .57 1", .42, .55, ""), "bot_dark_gray": (".16 .165 .17 1", .5, .3, ""), "bot_arm": (".50 .505 .51 1", .38, .1, ""),
         "bot_metal": (".58 .58 .58 1", .35, .8, ""), "bot_silicone": (".06 .06 .06 1", .8, 0, ""), "bot_grip_gray": (".38 .385 .39 1", .4, .7, ""), "bot_grip_black": (".03 .03 .032 1", .42, 0, ""),
         "redpaint": (".55 .05 .04 1", .35, 0, ""), "grip": (".03 .03 .032 1", .5, 0, ""), "wire": (".62 .63 .64 1", .3, 1, "")}
ENAMEL = (".80 .76 .66 1", ".36 .50 .46 1", ".72 .30 .18 1", ".22 .30 .44 1", ".78 .62 .30 1", ".50 .20 .22 1")  # one color for each pot
FOOD = {"bun": ".90 .84 .70 1", "egg": ".92 .74 .22 1", "roast": ".42 .22 .10 1", "mushroom": ".50 .38 .26 1"}
# the camera: soft shadows, dark places where things touch, and the colors of film
CAMERA = {"shadows.type": 2, "ao.enabled": 1, "ao.type": 2, "ao.radius": .3, "ao.power": 1.1, "ao.strength": 1, "ao.quality": 3, "ao.low_pass_filter": 2, "ao.upsampling": 2, "ao.bent_normals": 1,
          "cg.tone_mapping": 4, "cg.exposure": .55, "cg.contrast": 1.0, "cg.saturation": 1.0, "cg.temperature": .02, "bloom.enabled": 1, "bloom.strength": .08, "aa.fxaa": 1}


def plain(table):
    return "".join(f'<material name="{k}" rgba="{c}" roughness="{r}" metallic="{m}" {more}/>' for k, (c, r, m, more) in table.items())


def scanned(names):
    out = []
    for s in names:
        out.append("".join(f'<texture name="{s}_{k}" type="2d" builtin="flat" width="1024" height="1024" colorspace="{"sRGB" if k == "rgb" else "linear"}"/>' for k in ("rgb", "normal", "orm")))
        out.append(f'<material name="{s}"><layer role="rgb" texture="{s}_rgb"/><layer role="normal" texture="{s}_normal"/><layer role="orm" texture="{s}_orm"/></material>')
    return "".join(out)


@functools.cache
def picture(name):
    from PIL import Image
    return np.asarray(Image.open(FILES / f"{name}.jpg").convert("RGB"))


def fill(m):
    """Writes the pictures into a compiled model. MuJoCo itself does not read JPG files."""
    for t in range(m.ntex):
        name = m.texture(t).name
        if not (FILES / f"{name}.jpg").exists() or m.tex_width[t] != 1024:
            continue
        high, wide, deep = m.tex_height[t], m.tex_width[t], m.tex_nchannel[t]
        m.tex_data[m.tex_adr[t]:m.tex_adr[t] + high * wide * deep] = picture(name).ravel()


# --- what moves, drawn inside the simulated model ---------------------------
def geom(kind, size, pos, material, extra=""):
    nums = lambda v: " ".join(f"{float(n):.4f}" for n in v)
    return f'<geom type="{kind}" size="{nums(size)}" pos="{nums(pos)}" material="{material}" {SEEN} {extra}/>'


def rod(a, b, radius, material, kind="capsule"):
    return f'<geom type="{kind}" size="{radius}" fromto="{" ".join(f"{float(n):.4f}" for n in (*a, *b))}" material="{material}" {SEEN}/>'


@functools.cache
def pot_shapes():
    """An enamel pot with a wire handle and a grip on top of it. The grip and the wire are where the plain shapes are, to the millimeter."""
    wall = lathe([(0, 0), (.050, 0), (.059, .003), (.064, .010), (.065, .020), (.065, .072), (.0668, .0765), (.0668, .0795), (.0648, .080), (.0628, .0775), (.0622, .070), (.0622, .058)], 48, 8)
    rim = lathe([(.0650, .0735), (.0672, .0765), (.0672, .0800), (.0644, .0806), (.0625, .0775)], 48, 8)
    food = lathe([(.0622, .0585), (.055, .0600), (.030, .0612), (0, .0605)], 48, 8)
    side = [(0, .0575, .066), (0, .053, .112), (0, .045, .141), (0, .034, BAR)]
    wire = tube(bend(side + [(0, -y, z) for _, y, z in side[::-1]], 6), .0032, 10)
    lugs = join([put(block((.006, .0025, .008), .0015), (0, s * .0625, .068)) for s in (-1, 1)])
    grip = join([put(block((.0108, .040, .0108), .0035, 30), (0, 0, BAR))] + [put(block((.014, .032, .014), .004, 30), (0, 0, BAR))])
    return {"pot_wall": wall, "pot_rim": rim, "pot_food": food, "pot_wire": join([wire, lugs]), "pot_grip": grip}


def pot(i, dish):
    look = {"pot_wall": f"enamel{i}", "pot_rim": "ink", "pot_food": f"food_{dish}", "pot_wire": "wire", "pot_grip": "grip"}
    return "".join(f'<geom type="mesh" mesh="{k}" material="{m}" {SEEN}/>' for k, m in look.items())


def button():
    """The head of the start button of a stove, which can be pushed down."""
    return geom("cylinder", (.029, .006), (0, 0, .004), "redpaint") + geom("ellipsoid", (.029, .029, .006), (0, 0, .0095), "redpaint") + geom("cylinder", (.013, .012), (0, 0, -.012), "wire")


def lamp(s, lay):
    """The light on the back of a stove that shows what the pot is: cooking, done and warm, or cold."""
    x = lay["stoves"][s]
    return (f'<geom name="lamp{s}" type="cylinder" size=".017 .005" pos="{x + .17:.3f} {STOVE[1] - .004:.3f} {TOP + .17}" euler="1.5708 0 0" material="lamp{s}" {SEEN}/>'
            + f'<geom type="cylinder" size=".022 .004" pos="{x + .17:.3f} {STOVE[1] - .001:.3f} {TOP + .17}" euler="1.5708 0 0" material="ink" {SEEN}/>')


def prop(name, scan):
    """What is seen of a loose thing."""
    return "".join(f'<geom type="mesh" mesh="{name}_{k}" material="{scan}" {SEEN}/>' for k in range(len(scans(scan))))


def assets(lay):
    out = plain(ROBOT) + plain({"ink": PLAIN["black"], "brass": PLAIN["brass"]})
    out += "".join(f'<material name="enamel{i}" rgba="{ENAMEL[i % len(ENAMEL)]}" roughness=".2" metallic="0"/>' for i in range(len(lay["dishes"])))
    out += "".join(f'<material name="food_{d}" rgba="{c}" roughness=".55" metallic="0"/>' for d, c in FOOD.items())
    out += "".join(f'<material name="lamp{s}" rgba=".25 .25 .25 1" roughness=".3" metallic="0" emission="0"/>' for s in range(len(lay["stoves"])))
    out += scanned(sorted({p[1] for p in props(lay)}))
    out += "".join(f'<mesh name="{p[0]}_{k}" file="{p[0]}_{k}.msh" inertia="shell"/>' for p in props(lay) for k in range(len(scans(p[1]))))
    return out + "".join(f'<mesh name="{k}" file="{k}.msh" inertia="shell"/>' for k in pot_shapes())


def files(lay):
    out = {f"{k}.msh": pack(p) for k, p in pot_shapes().items()}
    for name, scan, *_, size, shape, kg in props(lay):
        for k, part in enumerate(scans(scan)):
            out[f"{name}_{k}.msh"] = pack(put(part, (0, 0, 0), size=size))
    return out


# --- the room, which stands still ---------------------------------------------
class Kitchen:
    def __init__(self, lay):
        self.lay, self.shapes, self.lights = lay, {}, []
        rng = np.random.default_rng(lay["seed"] + 11)
        self.room()
        for x in lay["stoves"]:
            self.stove(x)
        self.hood()
        self.prep(rng)
        self.fridge(rng)
        self.partition()
        self.tools(rng)
        self.guests(rng)

    def add(self, material, *parts):
        self.shapes.setdefault(material, []).extend(parts)

    def scan(self, name, pos, turn=0.0, size=1.0, materials=None):
        for k, part in enumerate(scans(name)):
            self.add((materials or {}).get(k, name), put(part, pos, spin(z=turn), size))

    def box(self, material, lo, hi, r=.004, scale=1.0, shift=(0, 0)):
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
        self.add(material, put(block((hi - lo) / 2, r, scale, shift), (lo + hi) / 2))

    def spot(self, pos, power, cutoff=60, color="1 .86 .66", shadow=True):
        self.lights.append(f'<light type="spot" pos="{pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f}" dir="0 0 -1" cutoff="{cutoff}" exponent="1" diffuse="{color}" intensity="{power * LIGHT}" range="8" castshadow="{"true" if shadow else "false"}"/>')

    def room(self):
        self.box("brown_floor_tiles", (-ROOM, FRONT, -.02), (ROOM, WALL, 0), .001, .55)
        self.box("ceiling", (-ROOM, FRONT, HIGH), (ROOM, WALL, HIGH + .02), .001)
        self.box("beige_wall_001", (-ROOM, WALL, 0), (ROOM, WALL + .03, HIGH), .001, .5)
        self.box("beige_wall_001", (-ROOM, FRONT - .03, 0), (ROOM, FRONT, HIGH), .001, .5)
        for s in (-1, 1):
            self.box("beige_wall_001", (min(s * ROOM, s * (ROOM + .03)), FRONT, 0), (max(s * ROOM, s * (ROOM + .03)), WALL, HIGH), .001, .5, (.3, .1))
            self.box("walnut", (min(s * ROOM, s * (ROOM - .014)), FRONT, 0), (max(s * ROOM, s * (ROOM - .014)), WALL, .10), .004, 1.2)
        self.box("long_white_tiles", (-ROOM, WALL - .008, TOP - .02), (ROOM, WALL, 1.72), .002, 1.1)  # tiles behind the stoves
        self.box("walnut", (-ROOM, WALL - .020, 1.72), (ROOM, WALL, 1.76), .006, 1.2)
        self.box("walnut", (-ROOM, WALL - .014, 0), (ROOM, WALL, .10), .004, 1.2)
        self.box("walnut", (-ROOM, FRONT, 0), (ROOM, FRONT + .014, .10), .004, 1.2)
        for x in (-1.5, 0, 1.5):  # flat lamps over the aisle
            self.box("strip", (x - .45, LINE - .10, HIGH - .012), (x + .45, LINE + .10, HIGH - .002), .002)
            self.box("steel", (x - .47, LINE - .12, HIGH - .006), (x + .47, LINE + .12, HIGH), .002)
            self.spot((x, LINE, HIGH - .03), 2600, 80, shadow=x == 0)
        side = self.lay["side"]
        self.scan("wall_clock", (self.lay["prep"][1], WALL, 2.12), 0, 1.0, {4: "jar"})

    def stove(self, x):
        """A single stove of red enamel with a cast top, a rack for the pot, a door, and a guard with the lamp at the back."""
        y0, y1 = .04 - STOVE[1], .04 + STOVE[1]
        for a in (-.20, .20):
            for b in (y0 + .05, y1 - .05):
                self.add("steel", tube([(x + a, b, 0), (x + a, b, .11)], .017, 12))
        self.box("red_enamel", (x - STOVE[0] + .004, y0 + .004, .10), (x + STOVE[0] - .004, y1 - .004, .772), .014)
        self.box("iron", (x - STOVE[0], y0, .768), (x + STOVE[0], y1, .790), .005)
        for k in range(6):  # the rack on which the pot stands, 5 mm of cast iron
            a = math.pi * k / 6
            self.add("iron", put(block((.088, .007, .005), .002), (x, 0, TOP - .005), spin(z=a)))
        self.add("iron", tube([(x + .052 * math.cos(a), .052 * math.sin(a), TOP - .008) for a in np.linspace(0, 2 * math.pi, 33)], .006, 8, closed=False))
        self.add("brass", tube([(x + .030 * math.cos(a), .030 * math.sin(a), TOP - .010) for a in np.linspace(0, 2 * math.pi, 25)], .005, 8, closed=False))
        self.add("steel", put(lathe([(.031, 0), (.040, .002), (.042, .010), (.036, .012), (.031, .012)], 32), (x, BUTTON[0], .790)))  # the collar of the button
        self.box("dark_enamel", (x - .205, y0 - .006, .20), (x + .205, y0 + .004, .60), .006)  # the door
        self.box("dark_glass", (x - .13, y0 - .009, .30), (x + .13, y0 - .004, .50), .003)
        self.add("steel", tube([(x - .16, y0 - .035, .635), (x + .16, y0 - .035, .635)], .009, 14))
        for a in (-.14, .14):
            self.add("steel", tube([(x + a, y0, .635), (x + a, y0 - .035, .635)], .006, 10))
        self.box("steel", (x - STOVE[0] + .01, y0 - .005, .665), (x + STOVE[0] - .01, y0 + .004, .755), .004)  # the panel with the knobs
        for a in (-.15, -.05, .05, .15):
            self.add("black", put(lathe([(0, 0), (.020, 0), (.020, .016), (.016, .022), (0, .022)], 20), (x + a, y0 - .005, .71), spin(x=math.pi / 2)))
        self.box("steel", (x - STOVE[0], y1 - .03, .79), (x + STOVE[0], y1, TOP + .24), .006)  # the guard at the back
        self.box("black", (x - .10, y1 - .034, TOP + .13), (x + .10, y1 - .028, TOP + .21), .003)

    def hood(self):
        xs = self.lay["stoves"]
        lo, hi = min(xs) - .42, max(xs) + .42
        self.box("steel", (lo, WALL - .62, 1.86), (hi, WALL, 2.02), .008)
        self.box("steel", (lo + .1, WALL - .5, 2.02), (hi - .1, WALL, 2.16), .008)
        self.box("steel", ((lo + hi) / 2 - .2, WALL - .42, 2.16), ((lo + hi) / 2 + .2, WALL - .02, HIGH), .006)
        self.box("iron", (lo + .03, WALL - .59, 1.853), (hi - .03, WALL - .03, 1.862), .002)
        for x in xs:  # a lamp under the hood above each stove
            self.box("strip", (x - .16, WALL - .36, 1.846), (x + .16, WALL - .28, 1.856), .002)
            self.spot((x, WALL - .32, 1.84), 1500, 70)

    def prep(self, rng):
        """The two prep tables of sheet steel where the filled pots wait, and a shelf on the wall above the first."""
        for what in ("prep", "prep2"):
            lo, hi = min(self.lay[what]) - .17, max(self.lay[what]) + .17
            self.box("steel", (lo, -.22, TOP - .022), (hi, .30, TOP), .004)
            self.box("steel", (lo, .288, TOP), (hi, .30, TOP + .09), .003)
            self.box("steel", (lo + .03, -.19, .20), (hi - .03, .27, .214), .003)
            for a in (lo + .035, hi - .035):
                for b in (-.185, .265):
                    self.add("steel", tube([(a, b, 0), (a, b, TOP - .02)], .019, 14))
                    self.add("rubber", tube([(a, b, 0), (a, b, .025)], .022, 14))
        lo, hi = min(self.lay["prep"]) - .17, max(self.lay["prep"]) + .17
        self.box("walnut", (lo, WALL - .24, 1.40), (hi, WALL - .008, 1.425), .005, 1.5)  # the shelf on the wall
        for a in (lo + .08, hi - .08):
            self.box("iron", (a - .012, WALL - .20, 1.32), (a + .012, WALL - .008, 1.40), .003)

    def tools(self, rng):
        """What a used kitchen has on its walls: ladles and pans on a rail, jars on a shelf, and towels on the ovens."""
        lo, hi = min(self.lay["prep2"]) - .10, max(self.lay["prep2"]) + .10
        self.add("steel", tube([(lo, WALL - .05, 1.44), (hi, WALL - .05, 1.44)], .006, 12))
        for x in (lo + .02, hi - .02):
            self.add("steel", tube([(x, WALL, 1.44), (x, WALL - .05, 1.44)], .005, 10))
        for k, x in enumerate(np.linspace(lo + .07, hi - .07, 6)):
            long, lean = rng.uniform(.19, .25), rng.normal(0, .010)
            end = (x + lean, WALL - .045, 1.43 - long)
            self.add("steel", tube(bend([(x, WALL - .044, 1.43), (x, WALL - .05, 1.451), (x, WALL - .058, 1.43), (x, WALL - .046, 1.41), end], 5), .0032, 8))
            if k % 3 == 0:  # a ladle
                self.add("steel", put(lathe([(0, 0), (.018, .003), (.030, .014), (.034, .028), (.032, .028), (.028, .015), (.016, .006), (0, .003)], 28), (end[0], end[1] + .004, end[2] - .026)))
            elif k % 3 == 1:  # a turner with a flat blade
                self.add("steel", put(block((.030, .0012, .040), .001), (end[0], end[1], end[2] - .035)))
            else:  # a strainer spoon
                self.add("steel", put(lathe([(0, 0), (.036, .002), (.038, .006), (.036, .006), (0, .003)], 28), (end[0], end[1], end[2] - .034), spin(x=math.pi / 2)))
        self.box("walnut", (lo - .07, WALL - .17, 1.56), (hi + .07, WALL - .008, 1.582), .004, 1.5)
        for x in (lo, hi):
            self.box("iron", (x - .010, WALL - .14, 1.50), (x + .010, WALL - .008, 1.56), .003)
        for x, what in zip(np.linspace(lo - .01, hi + .01, 7), ("flour", "beans", "spice", "herb", "flour", "spice", "beans")):
            r, h, x, y = rng.uniform(.034, .041), rng.uniform(.11, .15), x + rng.normal(0, .005), WALL - .09 + rng.normal(0, .008)
            self.add(what, put(lathe([(0, .003), (r - .004, .003), (r - .004, h * .66), (r * .5, h * .70), (0, h * .71)], 24), (x, y, 1.582)))
            self.add("jar", put(lathe([(0, 0), (r, 0), (r, h - .012), (r - .006, h)], 28), (x, y, 1.582)))
            self.add("walnut", put(lathe([(0, 0), (r - .003, 0), (r - .003, .018), (0, .020)], 28), (x, y, 1.582 + h)))
        for x in self.lay["stoves"][::2]:  # a towel, folded over the handle
            y0 = .04 - STOVE[1] - .035
            wave = lambda u: .003 * math.sin(40 * u + x)
            for material, a, b in (("linen", -.02, .035), ("stripe", .035, .047), ("linen", .047, .060), ("stripe", .060, .072), ("linen", .072, .12)):
                self.add(material, put(block(((b - a) / 2 + .0005, .0022, .15), .002), (x + (a + b) / 2, y0 - .012 + wave(a), .495)))
                self.add(material, put(block(((b - a) / 2 + .0005, .011, .0022), .002), (x + (a + b) / 2, y0 - .002 + wave(a), .646)))

    def fridge(self, rng):
        x, y0, y1 = self.lay["fridge"], WALL - .69, WALL - .03
        self.box("fridge", (x - .33, y0 + .03, .06), (x + .33, y1, 1.80), .03)
        for lo, hi in ((.08, 1.18), (1.20, 1.79)):  # two doors
            self.box("fridge", (x - .325, y0, lo), (x + .325, y0 + .04, hi), .02)
        s = -self.lay["side"]
        for lo, hi in ((.75, 1.10), (1.28, 1.58)):
            self.add("steel", tube([(x + s * .26, y0 - .035, lo), (x + s * .26, y0 - .035, hi)], .011, 14))
            for z in (lo + .03, hi - .03):
                self.add("steel", tube([(x + s * .26, y0, z), (x + s * .26, y0 - .035, z)], .007, 10))
        for a in (-.27, .27):
            for b in (y0 + .08, y1 - .06):
                self.add("rubber", tube([(x + a, b, 0), (x + a, b, .07)], .025, 12))

    def partition(self):
        """The low wall of oak with posts and panes of glass, and in it the serving window with its shelf."""
        y = PASS - .04
        lo, hi = min(self.lay["counter"]) - .30, max(self.lay["counter"]) + .30
        self.box("walnut", (-ROOM, y - .045, 0), (ROOM, y + .045, TOP - .02), .006, 1.3)
        self.box("walnut", (-ROOM, y - .052, 0), (ROOM, y + .052, .10), .005, 1.3, (.4, .2))
        self.box("wood_table_001", (-ROOM, y - .065, TOP - .024), (ROOM, y + .065, TOP), .006, 1.0)
        self.box("wood_table_001", (lo, y - .20, TOP - .03), (hi, y + .20, TOP), .008, 1.0, (.2, .5))  # the shelf of the serving window
        edges = np.linspace(-ROOM + .05, ROOM - .05, 11)
        for a, b in zip(edges, edges[1:]):
            for s in (-1, 1):
                self.box("walnut", (a + .05, y + s * .040, .17), (b - .05, y + s * .050, .68), .008, 1.3, (a, .3))
                self.box("walnut", (a + .10, y + s * .045, .22), (b - .10, y + s * .056, .63), .005, 1.3, (.5, a))
        for x in (lo + .12, (lo + hi) / 2, hi - .12):
            for s in (-1, 1):
                self.box("iron", (x - .012, y + s * .05, TOP - .16), (x + .012, y + s * .19, TOP - .03), .003)
        stand = posts(self.lay)
        for x in stand:
            self.box("walnut", (x - .04, y - .04, TOP), (x + .04, y + .04, 2.0), .008, 1.3, (x, 0))
        self.box("walnut", (-ROOM, y - .05, 2.0), (ROOM, y + .05, 2.09), .008, 1.3, (.1, .6))
        for a, b in zip(stand, stand[1:]):
            if not (a >= lo - .05 and b <= hi + .05):
                self.box("glass", (a + .04, y - .004, TOP + .03), (b - .04, y + .004, 1.98), .002)
                self.box("walnut", (a + .04, y - .02, TOP), (b - .04, y + .02, TOP + .03), .004, 1.3)
        for x in (lo + (hi - lo) * .25, lo + (hi - lo) * .75):  # two copper lamps keep the window warm, high enough that they hide no light of a stove
            self.add("black", tube([(x, y, 2.0), (x, y, 1.97)], .004, 8))
            self.add("copper", put(lathe([(.014, .095), (.026, .08), (.080, .012), (.088, 0), (.092, 0), (.085, .015), (.030, .085), (.018, .10)], 32), (x, y, 1.88)))
            self.add("bulb", put(lathe([(0, 0), (.022, .008), (.028, .03), (.018, .055), (0, .06)], 20), (x, y, 1.895)))
            self.spot((x, y, 1.88), 700, 55, "1 .72 .45")

    def guests(self, rng):
        """Where the guests sit, behind the partition."""
        side = self.lay["side"]
        for tx, ty in ((side * 2.05, -2.55), (-side * 1.95, -2.75), (side * .6, -4.45)):
            self.scan("round_wooden_table_01", (tx, ty, 0), rng.uniform(0, 6), .72, {1: "wood_table_001"})
            start = rng.uniform(0, 6)
            for k in range(3):
                a = start + 2 * math.pi * k / 3 + rng.normal(0, .12)
                self.scan("dining_chair_02", (tx + .78 * math.cos(a), ty + .78 * math.sin(a), 0), a + math.pi / 2 + rng.normal(0, .15))
            self.scan("hanging_industrial_lamp", (tx, ty, HIGH), rng.uniform(0, 6), 1.0, {1: "bulb"})
            self.spot((tx, ty, HIGH - 1.30), 2600, 65)

    def xml(self):
        """The model file and the mesh files in it, as bytes."""
        files, mesh, geoms = {}, [], []
        for name, parts in self.shapes.items():
            files[f"{name}.msh"] = pack(join(parts))
            mesh.append(f'<mesh name="{name}" file="{name}.msh" inertia="shell"/>')
            geoms.append(f'<geom name="{name}" type="mesh" mesh="{name}" material="{name}" contype="0" conaffinity="0"/>')
        numbers = "".join(f'<numeric name="filament.{k}" data="{v}"/>' for k, v in CAMERA.items())
        return f'''<mujoco><statistic center="0 -1 1" extent="8"/><custom>{numbers}</custom>
          <visual><headlight active="0"/><map znear=".004" zfar="30"/><global offwidth="1920" offheight="1080"/><quality shadowsize="4096"/></visual>
          <asset><texture name="sky" type="skybox" builtin="flat" width="1024" height="1024"/>{scanned(SURFACES + MADE + MODELS)}{plain(PLAIN)}{"".join(mesh)}</asset>
          <worldbody><light name="air" type="image" texture="sky" intensity="{AIR}"/>{"".join(self.lights)}{"".join(geoms)}</worldbody></mujoco>''', files


class Stage:
    """Draws a world with the room around it."""

    def __init__(self, world, graphics="OPENGL"):
        self.world = world
        scene, files = Kitchen(world.lay).xml()
        self.m = mujoco.MjModel.from_xml_string(scene, files)
        fill(self.m)
        self.d = mujoco.MjData(self.m)
        mujoco.mj_forward(self.m, self.d)
        config = mjrf.ContextConfig()
        config.graphics_api = getattr(mjrf.GraphicsApi, f"GRAPHICS_API_{graphics}")
        self.ctx = mjrf.Context(config)
        self.scene = self.ctx.create_scene(mjrf.SceneParams())
        self.scene.configure_from_model(self.m)
        self.room = self.parts(self.m)
        self.room_lights = mjrf.ModelLights(self.scene, self.room[0])
        self.robot = self.parts(world.m)
        self.targets, self.see = {}, mujoco.MjvScene(world.m, 4000)

    def parts(self, m):
        held = mjrf.ModelResources(self.ctx, m)
        shown = mjrf.ModelRenderables(self.scene, held)
        if m is not self.m:
            see = mujoco.MjvOption()
            see.geomgroup[:] = (0, 0, 1, 0, 0, 0)
            shown.set_options(see)
        return held, shown

    def target(self, wide, high):
        if (wide, high) not in self.targets:
            config = mjrf.RenderTargetConfig()
            config.color_format = mjrf.PixelFormat.PIXEL_FORMAT_RGB8
            target = self.ctx.create_render_target(config)
            target.resize(wide, high)
            picture = np.zeros((high, wide, 3), np.uint8)
            read = mjrf.ReadRequest(target=target)
            read.set_buffer(picture)
            self.targets[wide, high] = target, read, picture
        return self.targets[wide, high]

    def picture(self, camera, wide=1280, high=720):
        """An image from a camera of the world, by name, or from a free camera."""
        w = self.world
        if isinstance(camera, str):
            free, camera = camera, mujoco.MjvCamera()
            camera.type, camera.fixedcamid = mujoco.mjtCamera.mjCAMERA_FIXED, w.m.camera(free).id
        target, read, out = self.target(wide, high)
        self.room_lights.update(self.d)
        self.room[1].update(self.d)
        self.robot[1].update(w.d)
        mujoco.mjv_updateCamera(w.m, w.d, camera, self.see)
        eye = mujoco.mjv_averageCamera(self.see.camera[0], self.see.camera[1])
        ask = mjrf.RenderRequest()
        ask.scene, ask.target = self.scene, target
        ask.camera = mjrf.Camera(pos=eye.pos, forward=eye.forward, up=eye.up, frustum_bottom=eye.frustum_bottom, frustum_top=eye.frustum_top, frustum_near=eye.frustum_near,
                                 frustum_far=100 * eye.frustum_far, frustum_center=eye.frustum_center, frustum_width=eye.frustum_width, orthographic=eye.orthographic)
        ask.viewport.left = ask.viewport.bottom = 0
        ask.viewport.width, ask.viewport.height = wide, high
        ask.draw_mode, ask.post_processing, ask.reflections, ask.shadows, ask.skybox, ask.haze = mjrf.DrawMode.DRAW_MODE_DEFAULT, True, False, True, False, False
        self.ctx.wait_for_frame(self.ctx.render([ask], [read]))
        return out.copy()
