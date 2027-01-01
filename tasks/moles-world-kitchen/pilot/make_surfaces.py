"""Makes the worn metal and enamel surfaces of the kitchen, one square meter each: python pilot/make_surfaces.py
Writes <name>_{rgb,normal,orm}.jpg into env/scenery. All are our own, and they repeat without a seam."""
from pathlib import Path

import numpy as np
from PIL import Image

OUT, N = Path(__file__).resolve().parent.parent / "env" / "scenery", 1024
rng = np.random.default_rng(7)
fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)


def noise(size, stretch=(1, 1), rough=1.0):
    """Hills about 1/size of the picture wide, between 0 and 1."""
    f = np.hypot(fx / stretch[0], fy / stretch[1])
    amp = np.where(f > 0, 1 / (1 + (f / size) ** (1 + rough)), 0)
    v = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * amp).real
    lo, hi = np.percentile(v, (1, 99))
    return np.clip((v - lo) / (hi - lo), 0, 1)


def scratches(count, long=(40, 260), slant=.25):
    out = np.zeros((N, N))
    for _ in range(count):
        x, y, a, n = rng.uniform(0, N), rng.uniform(0, N), rng.normal(0, slant) + rng.integers(2) * np.pi / 2, int(rng.uniform(*long))
        t = np.arange(n)
        bend = np.cumsum(rng.normal(0, .002, n))
        out[(y + np.cumsum(np.sin(a + bend))).astype(int) % N, (x + np.cumsum(np.cos(a + bend))).astype(int) % N] = rng.uniform(.3, 1)
    return out


step = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
mix = lambda a, b, k: a + (b - a) * (k[..., None] if np.ndim(k) and np.ndim(a + b) == 3 or np.ndim(k) else k)
flat = lambda *c: np.ones((N, N, 3)) * np.array(c)


def save(name, rgb, rough, metal, height=None, deep=1.0):
    z = np.zeros((N, N)) if height is None else height
    dx, dy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * deep, (np.roll(z, -1, 0) - np.roll(z, 1, 0)) * deep
    n = np.stack([-dx, dy, np.ones_like(z)], 2)
    n = n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
    orm = np.stack([np.ones((N, N)), np.broadcast_to(rough, (N, N)), np.broadcast_to(metal, (N, N))], 2)
    srgb = np.where(rgb <= .0031, rgb * 12.92, 1.055 * np.clip(rgb, 1e-6, 1) ** (1 / 2.4) - .055)
    for kind, v in (("rgb", srgb), ("normal", n), ("orm", orm)):
        Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).save(OUT / f"{name}_{kind}.jpg", quality=90)


def enamel(name, color, chips):
    """Glass on iron: even, a little dull where it was wiped, with brown grease and dark chips."""
    wipe, grease, big = noise(9), step(noise(5), .62, .95) * noise(60), noise(4)
    chip = step(noise(26, rough=.6), chips, chips + .012)
    halo = step(noise(26, rough=.6), 2, 3)
    rgb = mix(flat(*color) * (.92 + .14 * big[..., None]), flat(.16, .085, .03), .16 * grease)
    rgb = mix(rgb, flat(.030, .024, .020), chip)
    rgb = mix(rgb, flat(.35, .33, .30), .12 * scratches(50))
    save(name, rgb, np.clip(.17 + .20 * wipe + .35 * grease + .45 * chip, 0, 1), 0, -chip + .15 * noise(14), 1.2)


brush, smudge = noise(300, (.03, 1), .2), noise(7)
spots = step(noise(40), .86, .97)
steel = flat(.56, .565, .57) * (.90 + .09 * brush + .06 * smudge)[..., None]
save("steel", mix(mix(steel, flat(.30, .27, .22), .10 * step(noise(5), .6, 1)), flat(.75, .75, .75), .18 * scratches(200)),
     np.clip(.24 + .08 * brush + .14 * smudge + .10 * spots, 0, 1), .62, brush * .25 + scratches(200) * .2, .5)
grain, soot = noise(220, rough=.4), noise(6)
save("iron", mix(flat(.028, .027, .027) * (.7 + .6 * grain[..., None]), flat(.13, .065, .03), .06 * step(noise(8), .72, 1)), .48 + .30 * soot, .15, grain, .7)
enamel("red_enamel", (.36, .032, .022), .992)
enamel("dark_enamel", (.24, .022, .016), .994)
enamel("fridge", (.36, .47, .46), .997)
# dark wood from the oak scan: stained, with the same grain
src = np.asarray(Image.open(OUT / "oak_veneer_01_rgb.jpg").convert("RGB"), float) / 255
lin = src ** 2.2
grey = lin.mean(2, keepdims=True)
save("walnut", np.clip((grey / grey.mean()) ** 1.7 * np.array([.120, .052, .024]) * (.8 + .4 * noise(5)[..., None]), 0, 1), np.clip(.36 + .22 * noise(12), 0, 1), 0, grey[..., 0] / grey.max(), 1.0)
print("made", sum(p.stat().st_size for p in OUT.iterdir()) // 10 ** 6, "MB in scenery")
