"""Reference image tools for the blender-pro-modeling skill.

Works inside Blender (image IO through bpy, numpy is bundled) or from a normal Python
with numpy + Pillow. Arrays are float32 HxWx4, sRGB 0-1, top-left origin.

Inside Blender (via BlenderMCP execute_blender_code):
    ns = {}; exec(open(r"<skill>/scripts/ref_tools.py").read(), ns)
    ns["grid"](r"C:/ref.jpg"); ns["palette"](r"C:/ref.jpg", k=6, region=(0.2, 0.3, 0.6, 0.8))
Shell:
    python ref_tools.py grid|crop|palette|tile|pbr|selftest <image> [args]
"""
import os
import sys
import numpy as np

try:
    import bpy
except ImportError:
    bpy = None


# ---------- IO ----------
def load(path):
    if bpy:
        img = bpy.data.images.load(path, check_existing=False)
        w, h = img.size
        a = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        return a.reshape(h, w, 4)[::-1].copy()
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGBA"), np.float32) / 255.0


def save(a, path):
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.dstack([a, a, a])
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones(a.shape[:2], np.float32)])
    h, w = a.shape[:2]
    if bpy:
        img = bpy.data.images.new("_ref_tools_out", w, h, alpha=True)
        img.pixels.foreach_set(a[::-1].ravel())
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)
    else:
        from PIL import Image
        Image.fromarray((a * 255 + 0.5).astype(np.uint8), "RGBA").save(path)
    print("wrote", path)
    return path


def _out(path, suffix, out=None):
    stem = os.path.splitext(os.path.basename(path))[0]
    return os.path.join(out or os.path.dirname(os.path.abspath(path)), f"{stem}_{suffix}.png")


def _region(a, region):
    if not region:
        return a
    h, w = a.shape[:2]
    x0, y0, x1, y1 = region
    return a[int(y0 * h):max(int(y1 * h), int(y0 * h) + 1), int(x0 * w):max(int(x1 * w), int(x0 * w) + 1)]


# ---------- color ----------
def to_linear(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(np.asarray(c, np.float32), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def _lum(lin_rgb):
    return lin_rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)


# ---------- filters (wrap-around, so tiles stay seamless) ----------
def _box(a, r, axis):
    n = a.shape[axis]
    r = int(min(r, (n - 1) // 2))
    if r < 1:
        return a
    pw = [(0, 0)] * a.ndim
    pw[axis] = (r + 1, r)
    c = np.cumsum(np.pad(a, pw, mode="wrap"), axis=axis, dtype=np.float64)
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis)
    lo = np.take(c, np.arange(0, n), axis)
    return ((hi - lo) / (2 * r + 1)).astype(np.float32)


def blur(a, r):
    """Approximate gaussian: 3 box passes per axis."""
    for _ in range(3):
        a = _box(_box(a, r, 0), r, 1)
    return a


# ---------- tools ----------
def _draw_grid(a, div=10):
    a = a.copy()
    h, w = a.shape[:2]
    t = max(1, max(h, w) // 500)
    for i in range(1, div):
        thick = t * 3 if (i * 2 == div) else t
        col = (0.0, 1.0, 1.0, 1.0) if (i * 2 == div) else (1.0, 0.0, 1.0, 1.0)
        x, y = round(i * w / div), round(i * h / div)
        a[:, max(0, x - thick // 2):x + (thick + 1) // 2] = col
        a[max(0, y - thick // 2):y + (thick + 1) // 2, :] = col
    return a


def grid(path, div=10, out=None):
    """Overlay measuring grid: magenta line every 1/div, cyan at 50%."""
    a = load(path)
    h, w = a.shape[:2]
    print(f"{os.path.basename(path)}: {w}x{h}px, grid lines every {100 / div:g}% "
          f"({w / div:.0f}px x {h / div:.0f}px cells), cyan = 50%")
    return save(_draw_grid(a, div), _out(path, "grid", out))


def crop(path, x0, y0, x1, y1, max_side=1024, with_grid=True, out=None):
    """Zoomed crop, region in 0-1 fractions (top-left origin). Grid lines every 10% of the crop."""
    c = _region(load(path), (x0, y0, x1, y1))
    f = max(1, int(max_side / max(c.shape[:2])))
    c = np.repeat(np.repeat(c, f, 0), f, 1)
    if with_grid:
        c = _draw_grid(c, 10)
    tag = f"crop_{int(x0*100)}_{int(y0*100)}_{int(x1*100)}_{int(y1*100)}"
    print(f"crop {x0:g},{y0:g} -> {x1:g},{y1:g}  upscaled x{f}")
    return save(c, _out(path, tag, out))


def palette(path, k=6, region=None, samples=20000, seed=0, iters=20):
    """k-means colors of a region. Prints share, sRGB hex, linear RGB for Blender sockets."""
    a = _region(load(path), region)
    px = a[..., :3][a[..., 3] > 0.5].reshape(-1, 3)
    rng = np.random.default_rng(seed)
    if len(px) > samples:
        px = px[rng.choice(len(px), samples, replace=False)]
    k = min(k, len(px))
    # init: spread over luminance order so results are stable
    order = np.argsort(px @ np.array([0.3, 0.59, 0.11], np.float32))
    cent = px[order[np.linspace(0, len(px) - 1, k).astype(int)]].copy()
    for _ in range(iters):
        lab = np.argmin(((px[:, None, :] - cent[None]) ** 2).sum(-1), 1)
        for j in range(k):
            m = lab == j
            if m.any():
                cent[j] = px[m].mean(0)
    share = np.bincount(lab, minlength=k) / len(px)
    res = []
    for j in np.argsort(-share):
        if share[j] == 0:
            continue
        s = cent[j]
        lin = to_linear(s)
        hx = "#" + "".join(f"{int(round(v * 255)):02x}" for v in s)
        res.append({"share": float(share[j]), "hex": hx, "srgb": tuple(map(float, s)),
                    "linear": tuple(round(float(v), 4) for v in lin)})
        print(f"  {share[j] * 100:5.1f}%  {hx}  linear ({lin[0]:.4f}, {lin[1]:.4f}, {lin[2]:.4f}, 1.0)")
    return res


def make_tileable(a):
    """Blend the image with its half-offset copy; borders come from the offset copy, which wraps cleanly."""
    h, w = a.shape[:2]
    rolled = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
    wx = 1 - np.abs(np.linspace(-1, 1, w, dtype=np.float32))
    wy = 1 - np.abs(np.linspace(-1, 1, h, dtype=np.float32))
    m = np.clip(np.minimum(wx[None, :], wy[:, None]) * 2.5, 0, 1)
    m = (m * m * (3 - 2 * m))[..., None]
    return m * a + (1 - m) * rolled


def tile(path, region=None, out=None):
    """Seamless tile from a (flat, evenly lit) region of the image."""
    a = _region(load(path), region)
    return save(make_tileable(a), _out(path, "tile", out))


def pbr_maps(a, normal_strength=2.0, rough_range=(0.4, 0.85)):
    """albedo (delit, sRGB), height, normal (OpenGL / green up), roughness from an sRGB tile."""
    h, w = a.shape[:2]
    lin = to_linear(a[..., :3])
    lum = _lum(lin)
    big = blur(lum, max(h, w) // 8)
    albedo_lin = lin * (lum.mean() / (big + 1e-4))[..., None]
    albedo = to_srgb(albedo_lin)

    hp = lum - blur(lum, max(2, max(h, w) // 32))
    p1, p99 = np.percentile(hp, [1, 99])
    height = blur(np.clip((hp - p1) / max(p99 - p1, 1e-6), 0, 1), 1)

    s = normal_strength * max(h, w) / 512.0
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 0.5
    dr = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 0.5
    n = np.dstack([-dx * s, dr * s, np.ones_like(height)])  # +row is down, so +dh/drow points green up
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    normal = n * 0.5 + 0.5

    rmin, rmax = rough_range
    rough = rmax - height * (rmax - rmin)
    return albedo, height, normal, rough


def pbr(path, normal_strength=2.0, rough_range=(0.4, 0.85), out=None):
    """Writes _albedo (sRGB), _height, _normal, _rough (Non-Color) next to the tile."""
    maps = pbr_maps(load(path), normal_strength, rough_range)
    return [save(m, _out(path, s, out)) for m, s in zip(maps, ("albedo", "height", "normal", "rough"))]


# ---------- self-check ----------
def selftest(tmpdir=None):
    import tempfile
    d = tmpdir or tempfile.mkdtemp()
    rng = np.random.default_rng(1)
    h, w = 96, 128
    # two-color image: left red-ish, right blue-ish
    img = np.ones((h, w, 4), np.float32)
    img[:, : w // 2, :3] = (0.8, 0.2, 0.1)
    img[:, w // 2:, :3] = (0.1, 0.3, 0.9)
    p = save(img, os.path.join(d, "t.png"))
    back = load(p)
    assert np.abs(back - img).max() < 1 / 255 + 1e-4, "load/save round trip"
    assert np.allclose(back[0, 0, :3], (0.8, 0.2, 0.1), atol=0.01), "top-left orientation"
    pal = palette(p, k=2)
    hexes = sorted(c["hex"] for c in pal)
    assert hexes == ["#1a4de6", "#cc331a"], hexes

    # tileable: wrap seam gets much smaller on a gradient + noise image
    g = np.linspace(0, 1, w, dtype=np.float32)[None, :, None] * np.ones((h, 1, 4), np.float32)
    g[..., :3] += rng.random((h, w, 3)).astype(np.float32) * 0.05
    t = make_tileable(g)
    seam = lambda x: np.abs(x[:, 0] - x[:, -1]).mean()
    assert seam(t) < seam(g) * 0.2, (seam(t), seam(g))

    # normal map: bump in the middle -> above the bump faces up (green > 0.5), left faces left
    yy, xx = np.mgrid[0:h, 0:w]
    bump = np.exp(-(((xx - w / 2) / 10) ** 2 + ((yy - h / 2) / 10) ** 2)).astype(np.float32)
    _, height, normal, rough = pbr_maps(np.dstack([to_srgb(bump)] * 3 + [np.ones_like(bump)]))
    assert normal[h // 2 - 6, w // 2, 1] > 0.51, "upper side of bump should point up (green)"
    assert normal[h // 2, w // 2 - 6, 0] < 0.49, "left side of bump should point left (red low)"
    assert rough.min() >= 0.4 - 1e-5 and rough.max() <= 0.85 + 1e-5
    print("ref_tools selftest OK", "(bpy)" if bpy else "(PIL)")
    return True


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    nums = [float(x) for x in args[1:]]
    if cmd == "selftest":
        selftest()
    elif cmd == "grid":
        grid(args[0], int(nums[0]) if nums else 10)
    elif cmd == "crop":
        crop(args[0], *nums[:4])
    elif cmd == "palette":
        palette(args[0], int(nums[0]) if nums else 6, tuple(nums[1:5]) if len(nums) >= 5 else None)
    elif cmd == "tile":
        tile(args[0], tuple(nums[:4]) if len(nums) >= 4 else None)
    elif cmd == "pbr":
        pbr(args[0], *(nums[:1]))
    else:
        sys.exit(__doc__)
