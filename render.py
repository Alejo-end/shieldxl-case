# Small orthographic z-buffer renderer for FreeCAD shapes (headless, numpy only).
import numpy as np, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg


def _basis(az, el):
    a, e = math.radians(az), math.radians(el)
    f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])  # points to the camera
    up0 = np.array([0.0, 0.0, 1.0])
    if abs(f[2]) > 0.999:
        up0 = np.array([0.0, 1.0, 0.0])
    r = np.cross(up0, f); r /= np.linalg.norm(r)
    u = np.cross(f, r)
    return r, u, f


def render(items, path, az=-60, el=30, width=1400, pad=20, tol=0.08, bg=(1, 1, 1), clip=None):
    """items: list of (shape, (r, g, b)). clip: optional (axis, value, keep) to drop triangles past a plane."""
    r, u, f = _basis(az, el)
    tris, cols = [], []
    for it in items:
        shp, col = it[0], it[1]
        vs, fs = shp.tessellate(it[2] if len(it) > 2 else tol)
        if not fs:
            continue
        v = np.array([[p.x, p.y, p.z] for p in vs])
        t = v[np.array(fs)]
        if clip is not None:
            ax, val, keep = clip
            c = t[:, :, ax].mean(axis=1)
            t = t[c < val] if keep == "below" else t[c > val]
        tris.append(t); cols.append(np.tile(np.array(col, float), (len(t), 1)))
    T = np.concatenate(tris); C = np.concatenate(cols)
    P = np.stack([T @ r, T @ u, T @ f], axis=-1)          # n, 3, (x, y, depth)
    lo = P[:, :, :2].reshape(-1, 2).min(axis=0); hi = P[:, :, :2].reshape(-1, 2).max(axis=0)
    s = (width - 2 * pad) / (hi[0] - lo[0])
    height = int((hi[1] - lo[1]) * s + 2 * pad)
    X = (P[:, :, 0] - lo[0]) * s + pad
    Y = height - ((P[:, :, 1] - lo[1]) * s + pad)
    Z = P[:, :, 2]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    ln = np.linalg.norm(n, axis=1); ln[ln == 0] = 1
    n = n / ln[:, None]
    light = (f * 0.75 + u * 0.5 + r * 0.35); light /= np.linalg.norm(light)
    shade = 0.38 + 0.62 * np.abs(n @ light)
    img = np.ones((height, width, 3)) * np.array(bg)
    zb = np.full((height, width), -1e9)
    nb = np.zeros((height, width, 3))
    for i in range(len(T)):
        x, y, z = X[i], Y[i], Z[i]
        x0, x1 = max(int(math.floor(x.min())), 0), min(int(math.ceil(x.max())) + 1, width)
        y0, y1 = max(int(math.floor(y.min())), 0), min(int(math.ceil(y.max())) + 1, height)
        if x1 <= x0 or y1 <= y0:
            continue
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        c = 1 - a - b
        zz = a * z[0] + b * z[1] + c * z[2]
        m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (zz > zb[y0:y1, x0:x1])
        if not m.any():
            continue
        zb[y0:y1, x0:x1][m] = zz[m]
        img[y0:y1, x0:x1][m] = C[i] * shade[i]
        nb[y0:y1, x0:x1][m] = n[i]
    # outlines from depth and normal steps
    zx = np.abs(np.diff(zb, axis=1, prepend=zb[:, :1])); zy = np.abs(np.diff(zb, axis=0, prepend=zb[:1, :]))
    nx = np.abs(np.diff(nb, axis=1, prepend=nb[:, :1])).sum(axis=2); ny = np.abs(np.diff(nb, axis=0, prepend=nb[:1, :])).sum(axis=2)
    edge = ((zx > 0.6) | (zy > 0.6) | (nx > 0.5) | (ny > 0.5))
    img[edge] *= 0.35
    mpimg.imsave(path, np.clip(img, 0, 1))
    return path
