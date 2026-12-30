#!/usr/bin/env python3
"""
INKOI — Dual Tattoo Machine Logo Intro / Outro Generator
=========================================================
Renders smooth 60 fps social-media intros/outros from `images/logo.png`
showing two detailed coil tattoo machines collaboratively drawing the
logo with liquid ink splashes, luminous sparks, and 4-point sparkles
("destellos de tintas").

Brand palette (aligned with landing page):
  - Void Black:      #000000 (pure black for standalone or Screen/Lighten overlay)
  - Off-White Ink:   #F2EFE8
  - Liquid Silver:   #C8C8D0
  - Blood Crimson:   #E11D2E / #B91C28

Outputs:
  - animations/inkoi_intro_9x16.mp4  (1080x1920, 60 fps, 5.5s)
  - animations/inkoi_intro_16x9.mp4  (1920x1080, 60 fps, 5.5s)
  - animations/inkoi_intro_1x1.mp4   (1080x1080, 60 fps, 5.5s)
"""

from __future__ import annotations

import math
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ---------------------------------------------------------------------------
# Configuration & Constants
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = ROOT_DIR / "images" / "logo.png"
OUT_DIR = ROOT_DIR / "animations"
SCRATCH_DIR = Path(
    r"C:\Users\G-FIVE\.gemini\antigravity\brain\eaec616e-ce76-4e9b-966e-25f3b2af5bd7\scratch"
)

FPS = 60
DURATION = 5.50
TOTAL_FRAMES = int(round(FPS * DURATION))  # 330

# Brand colors (RGB float 0..1)
INK_WHITE = np.array([242.0, 239.0, 232.0], dtype=np.float32) / 255.0
INK_SILVER = np.array([200.0, 200.0, 208.0], dtype=np.float32) / 255.0
INK_CRIMSON = np.array([225.0, 29.0, 46.0], dtype=np.float32) / 255.0
INK_CRIMSON_DEEP = np.array([185.0, 28.0, 40.0], dtype=np.float32) / 255.0
INK_HOT = np.array([255.0, 252.0, 246.0], dtype=np.float32) / 255.0

FORMATS = [
    {
        "name": "9x16",
        "filename": "inkoi_intro_9x16.mp4",
        "width": 1080,
        "height": 1920,
        "logo_width_frac": 0.78,
        "machine_len": 248.0,
        "save_debug": True,
    },
    {
        "name": "16x9",
        "filename": "inkoi_intro_16x9.mp4",
        "width": 1920,
        "height": 1080,
        "logo_width_frac": 0.62,
        "machine_len": 295.0,
        "save_debug": False,
    },
    {
        "name": "1x1",
        "filename": "inkoi_intro_1x1.mp4",
        "width": 1080,
        "height": 1080,
        "logo_width_frac": 0.76,
        "machine_len": 240.0,
        "save_debug": False,
    },
]


# ---------------------------------------------------------------------------
# Easing & Math Utilities
# ---------------------------------------------------------------------------
def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


def smoothstep(edge0: float, edge1: float, x: np.ndarray | float):
    t = np.clip((x - edge0) / max(edge1 - edge0, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(t: float) -> float:
    t = clamp(t)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp(t)
    return t * t * t


def catmull_rom_chain(
    points: np.ndarray, samples_per_seg: int = 32, closed: bool = False
) -> np.ndarray:
    """Interpolate a polyline smoothly with a centripetal Catmull-Rom spline."""
    pts = np.asarray(points, dtype=np.float64)
    if len(pts) < 2:
        return pts.copy()
    if len(pts) == 2:
        t = np.linspace(0.0, 1.0, samples_per_seg + 1)[:, None]
        return pts[0] * (1.0 - t) + pts[1] * t

    if closed:
        ext = np.vstack([pts[-1:], pts, pts[:2]])
        n_segs = len(pts)
    else:
        p_first = 2.0 * pts[0] - pts[1]
        p_last = 2.0 * pts[-1] - pts[-2]
        ext = np.vstack([p_first[None, :], pts, p_last[None, :]])
        n_segs = len(pts) - 1

    out: List[np.ndarray] = []
    for i in range(n_segs):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]

        def tj(ti: float, pi: np.ndarray, pj: np.ndarray) -> float:
            d = float(np.linalg.norm(pj - pi))
            return ti + (d ** 0.5 if d > 1e-6 else 1e-3)

        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        end = False if (i < n_segs - 1 or closed) else True
        ts = np.linspace(t1, t2, samples_per_seg, endpoint=end)
        for t in ts:
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            c = (t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2
            out.append(c)
    return np.asarray(out, dtype=np.float32)


def resample_arc_length(pts: np.ndarray, n_samples: int = 180) -> np.ndarray:
    """Resample a 2D polyline to uniform arc-length spacing."""
    pts = np.asarray(pts, dtype=np.float32)
    diffs = np.diff(pts, axis=0)
    seg_lens = np.linalg.norm(diffs, axis=1)
    cum = np.concatenate([[0.0], np.cumsum(seg_lens)])
    total = float(cum[-1])
    if total < 1e-5:
        return np.repeat(pts[:1], n_samples, axis=0)
    targets = np.linspace(0.0, total, n_samples)
    xs = np.interp(targets, cum, pts[:, 0])
    ys = np.interp(targets, cum, pts[:, 1])
    return np.stack([xs, ys], axis=1).astype(np.float32)


def gaussian_smooth_1d(arr: np.ndarray, sigma: float = 2.0, circular: bool = False) -> np.ndarray:
    radius = max(1, int(math.ceil(3.0 * sigma)))
    offsets = np.arange(-radius, radius + 1, dtype=np.float32)
    kernel = np.exp(-0.5 * (offsets / sigma) ** 2)
    kernel /= kernel.sum()
    if circular:
        padded = np.concatenate([arr[-radius:], arr, arr[:radius]], axis=0)
    else:
        padded = np.concatenate(
            [np.repeat(arr[:1], radius, axis=0), arr, np.repeat(arr[-1:], radius, axis=0)],
            axis=0,
        )
    if arr.ndim == 1:
        return np.convolve(padded, kernel, mode="valid")
    out = np.empty_like(arr)
    for d in range(arr.shape[1]):
        out[:, d] = np.convolve(padded[:, d], kernel, mode="valid")
    return out


def eval_polyline(pts: np.ndarray, p: float) -> np.ndarray:
    p = clamp(p, 0.0, 1.0)
    n = len(pts) - 1
    idx_f = p * n
    i0 = min(n - 1, int(math.floor(idx_f)))
    frac = idx_f - i0
    return pts[i0] * (1.0 - frac) + pts[i0 + 1] * frac


def quad_bezier(p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, t: float) -> np.ndarray:
    u = 1.0 - t
    return u * u * p0 + 2.0 * u * t * p1 + t * t * p2


def cubic_bezier_points(
    p0: np.ndarray, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray, n: int = 36
) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)[:, None]
    u = 1.0 - t
    return u**3 * p0 + 3 * u**2 * t * p1 + 3 * u * t**2 * p2 + t**3 * p3


# ---------------------------------------------------------------------------
# Logo Segmentation & Path Generation
# ---------------------------------------------------------------------------
@dataclass
class LogoComponent:
    name: str
    mask: np.ndarray          # float32 (H, W) anti-aliased alpha for this component
    prog: np.ndarray          # float32 (H, W) reveal progress [0..1] (-1 outside)
    paths: List[np.ndarray]   # list of arc-length sampled polylines in logo space
    # Bounding box inside logo space (x0, y0, x1, y1) for fast rendering
    bbox: Tuple[int, int, int, int] = (0, 0, 0, 0)


@dataclass
class LogoData:
    width: int
    height: int
    full_alpha: np.ndarray
    components: Dict[str, LogoComponent]
    star_centroid: np.ndarray


def snap_to_ridge(dist_map: np.ndarray, pt: Tuple[float, float], radius: int = 36) -> np.ndarray:
    """Snap a waypoint onto the local maximum of the distance transform."""
    h, w = dist_map.shape
    cx, cy = int(round(pt[0])), int(round(pt[1]))
    x0, x1 = max(0, cx - radius), min(w, cx + radius + 1)
    y0, y1 = max(0, cy - radius), min(h, cy + radius + 1)
    patch = dist_map[y0:y1, x0:x1]
    if patch.size == 0 or float(patch.max()) <= 0.0:
        return np.array(pt, dtype=np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    # Mild preference for staying close to the waypoint while strongly preferring center
    dist_penalty = 0.06 * np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    score = patch - dist_penalty
    iy, ix = np.unravel_index(int(np.argmax(score)), score.shape)
    return np.array([x0 + ix, y0 + iy], dtype=np.float32)


def assign_nearest_spline_progress(
    mask_bool: np.ndarray,
    spline: np.ndarray,
    p_lo: float = 0.0,
    p_hi: float = 1.0,
    perp_lag: float = 0.075,
) -> Tuple[np.ndarray, np.ndarray]:
    """Return (prog_map, min_dist_map) for pixels in mask_bool relative to spline."""
    ys, xs = np.where(mask_bool)
    n_pix = len(xs)
    n_pts = len(spline)
    best_dist2 = np.full(n_pix, np.inf, dtype=np.float32)
    best_idx = np.zeros(n_pix, dtype=np.float32)

    sx = spline[:, 0]
    sy = spline[:, 1]
    # Chunk to keep memory tiny & cache friendly
    chunk = 4096
    for start in range(0, n_pix, chunk):
        end = min(n_pix, start + chunk)
        dx = xs[start:end, None].astype(np.float32) - sx[None, :]
        dy = ys[start:end, None].astype(np.float32) - sy[None, :]
        d2 = dx * dx + dy * dy
        idx = np.argmin(d2, axis=1)
        best_idx[start:end] = idx.astype(np.float32)
        best_dist2[start:end] = d2[np.arange(end - start), idx]

    dists = np.sqrt(best_dist2)
    max_d = max(float(np.percentile(dists, 98)), 1.0)
    raw = best_idx / max(n_pts - 1, 1) + perp_lag * np.clip(dists / max_d, 0.0, 1.5)
    raw_min = float(raw.min())
    raw_max = max(float(raw.max()), raw_min + 1e-5)
    norm = (raw - raw_min) / (raw_max - raw_min)
    norm = p_lo + norm * (p_hi - p_lo)

    prog_map = np.full(mask_bool.shape, -1.0, dtype=np.float32)
    dist_map = np.full(mask_bool.shape, np.inf, dtype=np.float32)
    prog_map[ys, xs] = norm.astype(np.float32)
    dist_map[ys, xs] = dists.astype(np.float32)
    return prog_map, dist_map


def compute_bbox(mask: np.ndarray, pad: int = 3) -> Tuple[int, int, int, int]:
    ys, xs = np.where(mask > 0.005)
    if len(xs) == 0:
        return (0, 0, 1, 1)
    h, w = mask.shape
    return (
        max(0, int(xs.min()) - pad),
        max(0, int(ys.min()) - pad),
        min(w, int(xs.max()) + pad + 1),
        min(h, int(ys.max()) + pad + 1),
    )


def load_logo_components(path: Path) -> LogoData:
    if not path.exists():
        raise FileNotFoundError(f"Logo not found: {path}")
    raw = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if raw is None:
        raise RuntimeError(f"Failed to read logo image: {path}")

    h, w = raw.shape
    # Clean smooth anti-aliased alpha keeping black background pure #000000
    full_alpha = np.clip((raw.astype(np.float32) - 12.0) / 220.0, 0.0, 1.0)
    _, binary = cv2.threshold(raw, 128, 255, cv2.THRESH_BINARY)

    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary)
    # Filter out any tiny noise specks
    valid_ids = [i for i in range(1, num_labels) if stats[i, cv2.CC_STAT_AREA] > 200]
    if len(valid_ids) != 7:
        raise RuntimeError(
            f"Expected 7 main logo components in logo.png, found {len(valid_ids)}"
        )

    # Identify star (smallest area in upper-right), oval (widest), and 5 letters
    star_id = min(valid_ids, key=lambda i: stats[i, cv2.CC_STAT_AREA])
    oval_id = max(valid_ids, key=lambda i: stats[i, cv2.CC_STAT_WIDTH])
    letter_ids = [i for i in valid_ids if i not in (star_id, oval_id)]
    letter_ids.sort(key=lambda i: centroids[i, 0])
    if len(letter_ids) != 5:
        raise RuntimeError(f"Expected 5 letter components, got {len(letter_ids)}")

    id_to_name = {
        star_id: "star",
        oval_id: "oval",
        letter_ids[0]: "I",
        letter_ids[1]: "N",
        letter_ids[2]: "K",
        letter_ids[3]: "O",
        letter_ids[4]: "i",
    }

    # Propagate component IDs to soft anti-aliased fringe pixels via nearest distance
    comp_owner = labels.copy()
    fringe_unclaimed = (full_alpha > 0.005) & (comp_owner == 0)
    if np.any(fringe_unclaimed):
        best_dist = np.full((h, w), np.inf, dtype=np.float32)
        for cid in valid_ids:
            cmask = (labels == cid).astype(np.uint8)
            inv = (1 - cmask).astype(np.uint8)
            d = cv2.distanceTransform(inv, cv2.DIST_L2, 3)
            take = fringe_unclaimed & (d < best_dist)
            best_dist[take] = d[take]
            comp_owner[take] = cid

    star_centroid = centroids[star_id].astype(np.float32)
    components: Dict[str, LogoComponent] = {}

    def make_dist_map(cid: int) -> np.ndarray:
        cmask = (comp_owner == cid).astype(np.uint8)
        return cv2.distanceTransform(cmask, cv2.DIST_L2, 5)

    # ---- OVAL (split into oval_top [right->left] and oval_bottom [left->right]) ----
    oval_mask_bin = comp_owner == oval_id
    oval_ys, oval_xs = np.where(oval_mask_bin)
    cx_ov, cy_ov = 768.0, 505.0
    theta_gap = math.atan2(float(star_centroid[1]) - cy_ov, float(star_centroid[0]) - cx_ov)
    angles = np.arctan2(oval_ys.astype(np.float32) - cy_ov, oval_xs.astype(np.float32) - cx_ov)
    u = np.mod(theta_gap - angles, 2.0 * np.pi)
    # Find the actual empty gap around u=0 / u=2*pi so unwrap starts cleanly after the gap
    hist, bin_edges = np.histogram(u, bins=360, range=(0.0, 2.0 * np.pi))
    gap_bins = np.where(hist == 0)[0]
    if len(gap_bins) > 0:
        # Take the upper end of the gap near 0/2*pi as the exact start (upper-right, left of star)
        near_zero = gap_bins[(gap_bins < 45) | (gap_bins > 315)]
        if len(near_zero) > 0:
            # Find the lowest non-zero bin just after the gap
            hi_gap = int(near_zero[near_zero < 45].max()) if np.any(near_zero < 45) else 0
            u_start = float(bin_edges[hi_gap + 1])
            u = np.mod(u - u_start, 2.0 * np.pi)

    u_min, u_max = float(u.min()), float(u.max())
    u_norm = (u - u_min) / max(u_max - u_min, 1e-5)

    # Build smooth oval centerline using 120 angular bins
    n_bins = 120
    bin_pts = []
    bin_u = []
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    for b in range(n_bins):
        sel = (u_norm >= edges[b]) & (u_norm < edges[b + 1])
        if np.any(sel):
            bin_pts.append([float(oval_xs[sel].mean()), float(oval_ys[sel].mean())])
            bin_u.append(0.5 * (edges[b] + edges[b + 1]))
    oval_raw = np.asarray(bin_pts, dtype=np.float32)
    oval_u_arr = np.asarray(bin_u, dtype=np.float32)
    oval_smooth = gaussian_smooth_1d(oval_raw, sigma=2.2, circular=False)
    # Keep endpoints anchored precisely on true mask centroids
    oval_smooth[0] = oval_raw[0]
    oval_smooth[-1] = oval_raw[-1]

    # Split at far-left tip (minimum x)
    split_idx = int(np.argmin(oval_smooth[:, 0]))
    u_split = float(oval_u_arr[split_idx])
    print(
        f"[logo] oval split at u={u_split:.3f}, tip=({oval_smooth[split_idx,0]:.1f},{oval_smooth[split_idx,1]:.1f}), "
        f"start=({oval_smooth[0,0]:.1f},{oval_smooth[0,1]:.1f}), end=({oval_smooth[-1,0]:.1f},{oval_smooth[-1,1]:.1f})"
    )

    oval_top_pts = resample_arc_length(oval_smooth[: split_idx + 1], 180)
    oval_bot_pts = resample_arc_length(oval_smooth[split_idx:], 220)

    oval_top_mask = np.zeros((h, w), dtype=np.float32)
    oval_bot_mask = np.zeros((h, w), dtype=np.float32)
    oval_top_prog = np.full((h, w), -1.0, dtype=np.float32)
    oval_bot_prog = np.full((h, w), -1.0, dtype=np.float32)

    # Small soft overlap right around u_split so the baton-pass seam is 100% seamless
    top_sel = u_norm <= u_split + 0.008
    bot_sel = u_norm >= u_split - 0.008
    oval_top_mask[oval_ys[top_sel], oval_xs[top_sel]] = full_alpha[oval_ys[top_sel], oval_xs[top_sel]]
    oval_bot_mask[oval_ys[bot_sel], oval_xs[bot_sel]] = full_alpha[oval_ys[bot_sel], oval_xs[bot_sel]]
    oval_top_prog[oval_ys[top_sel], oval_xs[top_sel]] = np.clip(
        u_norm[top_sel] / max(u_split, 1e-5), 0.0, 1.0
    )
    oval_bot_prog[oval_ys[bot_sel], oval_xs[bot_sel]] = np.clip(
        (u_norm[bot_sel] - u_split) / max(1.0 - u_split, 1e-5), 0.0, 1.0
    )

    components["oval_top"] = LogoComponent(
        "oval_top", oval_top_mask, oval_top_prog, [oval_top_pts], compute_bbox(oval_top_mask)
    )
    components["oval_bottom"] = LogoComponent(
        "oval_bottom", oval_bot_mask, oval_bot_prog, [oval_bot_pts], compute_bbox(oval_bot_mask)
    )

    # ---- LETTER O (polar unwrap around centroid starting at top) ----
    o_id = letter_ids[3]
    o_mask_bin = comp_owner == o_id
    o_ys, o_xs = np.where(o_mask_bin)
    cx_o, cy_o = float(centroids[o_id, 0]), float(centroids[o_id, 1])
    o_ang = np.arctan2(o_ys.astype(np.float32) - cy_o, o_xs.astype(np.float32) - cx_o)
    # Counter-clockwise starting at top (-pi/2)
    o_u = np.mod((-0.5 * np.pi) - o_ang, 2.0 * np.pi) / (2.0 * np.pi)
    o_bins = 64
    o_edges = np.linspace(0.0, 1.0, o_bins + 1)
    o_pts = []
    for b in range(o_bins):
        sel = (o_u >= o_edges[b]) & (o_u < o_edges[b + 1])
        if np.any(sel):
            o_pts.append([float(o_xs[sel].mean()), float(o_ys[sel].mean())])
    o_pts_arr = gaussian_smooth_1d(np.asarray(o_pts, dtype=np.float32), sigma=2.0, circular=True)
    # Close loop cleanly
    o_pts_closed = np.vstack([o_pts_arr, o_pts_arr[:1]])
    o_spline = resample_arc_length(o_pts_closed, 180)
    o_alpha = np.zeros((h, w), dtype=np.float32)
    o_alpha[o_mask_bin] = full_alpha[o_mask_bin]
    o_prog = np.full((h, w), -1.0, dtype=np.float32)
    o_prog[o_ys, o_xs] = o_u
    components["O"] = LogoComponent("O", o_alpha, o_prog, [o_spline], compute_bbox(o_alpha))

    # ---- LETTERS I, N, K, i, star (snapped Catmull-Rom strokes) ----
    stroke_defs: Dict[str, List[List[Tuple[float, float]]]] = {
        "I": [[(420, 382), (355, 452), (322, 555), (305, 668), (370, 718)]],
        "N": [[(448, 695), (448, 535), (470, 370), (548, 515), (632, 682), (645, 510), (638, 330)]],
        "K": [
            [(720, 322), (725, 505), (742, 688)],
            [(908, 286), (805, 462), (985, 635)],
        ],
        "i": [[(1235, 305), (1268, 430), (1285, 552)]],
        "star": [
            [
                (1272, 138),
                (1285, 222),
                (1394, 240),
                (1285, 258),
                (1272, 332),
                (1259, 258),
                (1160, 240),
                (1259, 222),
                (1272, 239),
            ]
        ],
    }

    name_to_id = {v: k for k, v in id_to_name.items()}
    for cname, raw_strokes in stroke_defs.items():
        cid = name_to_id[cname]
        cmask_bin = comp_owner == cid
        dist_in = make_dist_map(cid)
        snap_rad = 18 if cname == "star" else 42

        splines: List[np.ndarray] = []
        for st in raw_strokes:
            if cname == "star":
                snapped = np.asarray(st, dtype=np.float32)
            else:
                snapped = np.asarray(
                    [snap_to_ridge(dist_in, p, radius=snap_rad) for p in st],
                    dtype=np.float32,
                )
            dense = catmull_rom_chain(snapped, samples_per_seg=28, closed=False)
            splines.append(resample_arc_length(dense, 160))

        calpha = np.zeros((h, w), dtype=np.float32)
        calpha[cmask_bin] = full_alpha[cmask_bin]

        if cname == "K":
            p1, d1 = assign_nearest_spline_progress(cmask_bin, splines[0], 0.0, 0.48, perp_lag=0.06)
            p2, d2 = assign_nearest_spline_progress(cmask_bin, splines[1], 0.52, 1.0, perp_lag=0.06)
            use_second = d2 < d1
            cprog = np.where(use_second, p2, p1)
        elif cname == "star":
            # Radial center-out + angular sweep ending right at the star center
            s_ys, s_xs = np.where(cmask_bin)
            scx, scy = float(star_centroid[0]), float(star_centroid[1])
            s_ang = np.arctan2(s_ys.astype(np.float32) - scy, s_xs.astype(np.float32) - scx)
            # Clockwise from top (-pi/2)
            s_u = np.mod(s_ang + 0.5 * np.pi, 2.0 * np.pi) / (2.0 * np.pi)
            s_rad = np.sqrt((s_xs - scx) ** 2 + (s_ys - scy) ** 2)
            s_rad_n = s_rad / max(float(s_rad.max()), 1.0)
            # Sweep outer arms clockwise (0..0.90) while filling core cleanly by 1.0
            cprog = np.full((h, w), -1.0, dtype=np.float32)
            cprog[s_ys, s_xs] = np.clip(0.84 * s_u + 0.16 * (1.0 - s_rad_n), 0.0, 1.0)
        else:
            cprog, _ = assign_nearest_spline_progress(cmask_bin, splines[0], 0.0, 1.0, perp_lag=0.08)

        components[cname] = LogoComponent(cname, calpha, cprog, splines, compute_bbox(calpha))

    return LogoData(
        width=w,
        height=h,
        full_alpha=full_alpha,
        components=components,
        star_centroid=star_centroid,
    )


# ---------------------------------------------------------------------------
# Procedural Tattoo Machine Sprite (4× Supersampled Coil Machine)
# ---------------------------------------------------------------------------
@dataclass
class MachineSprite:
    rgba: np.ndarray            # float32 (H, W, 4) premultiplied? No, straight RGBA 0..1
    pivot: Tuple[float, float]  # exact needle tip coordinate in sprite pixels
    bind_post: Tuple[float, float]  # rear binding post (clip cord anchor) in sprite pixels
    axis_angle: float           # angle (rad) from pivot -> body along needle axis
    is_right: bool


def _draw_capsule(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    width: float,
    fill: Tuple[int, int, int, int],
) -> None:
    draw.line([p0, p1], fill=fill, width=max(1, int(round(width))))
    r = width / 2.0
    for px, py in (p0, p1):
        draw.ellipse([px - r, py - r, px + r, py + r], fill=fill)


def _draw_rot_rect(
    draw: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    fill: Tuple[int, int, int, int],
    outline: Optional[Tuple[int, int, int, int]] = None,
    width: int = 1,
) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)


def build_tattoo_machine_sprite(target_length: float, mirror_x: bool = False) -> MachineSprite:
    """
    Build a crisp 4× supersampled coil tattoo machine sprite pointing LEFT-DOWN
    in local coordinates before rotation: specifically, the needle axis lies along
    local -Y (upward from tip (0,0) to rear body (0, -L)), so rotating the sprite
    easily aims the needle in any direction!

    Wait: even cleaner! We draw the machine vertically in local space:
      - Needle tip strictly at (cx, tip_y)
      - Needle shaft, nozzle, knurled grip, tube clamp go UP along -Y
      - Cast-steel C-frame, twin crimson coils, armature bar, contact screw,
        and rear binding post sit above/to the LEFT of the grip (or right if mirrored).
    Then rotating by `angle` maps the needle axis cleanly to any wrist angle.
    """
    ss = 4
    L = int(round(target_length))
    # Sprite canvas generous enough for coils & frame side offset
    cw = int(round(L * 0.92))
    ch = int(round(L * 1.32))
    W, H = cw * ss, ch * ss

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # Local unit scale based on machine length (tip -> top of rear binding post = ~1.0 * L)
    u = (target_length * ss) / 300.0
    tip_x = cw * ss * 0.56
    tip_y = ch * ss * 0.90

    # --- Colors ---
    steel_dark = (28, 30, 38, 255)
    steel_mid = (58, 62, 74, 255)
    steel_hi = (196, 202, 214, 255)
    chrome = (232, 236, 244, 255)
    chrome_dim = (132, 138, 152, 255)
    crimson_dark = (118, 16, 24, 255)
    crimson_mid = (182, 24, 36, 255)
    crimson_hi = (235, 48, 64, 255)
    black_metal = (18, 19, 24, 255)
    outline_soft = (10, 10, 14, 255)
    silver_rim = (218, 222, 232, 255)

    def px(dx: float) -> float:
        return tip_x + dx * u

    def py(dy: float) -> float:
        return tip_y + dy * u  # dy is negative going up into the machine

    # Helper for rounded vertical cylinder with horizontal metallic shading
    def draw_metal_cyl(
        x_center: float, y_top: float, y_bot: float, half_w: float,
        c_edge: Tuple[int, int, int], c_mid: Tuple[int, int, int], c_spec: Tuple[int, int, int],
        alpha: int = 255,
    ) -> None:
        steps = 12
        for i in range(steps):
            t0 = i / steps
            t1 = (i + 1) / steps
            # Asymmetric specular highlight on the right-ish side
            tc = 0.5 * (t0 + t1)
            if tc < 0.62:
                k = math.sin((tc / 0.62) * math.pi * 0.5)
                col = tuple(int(c_edge[j] * (1 - k) + c_mid[j] * k) for j in range(3))
            else:
                k = (tc - 0.62) / 0.38
                s = math.exp(-((tc - 0.72) / 0.13) ** 2)
                col = tuple(
                    int(
                        min(
                            255,
                            (c_mid[j] * (1 - k) + c_edge[j] * k) * (1 - s) + c_spec[j] * s,
                        )
                    )
                    for j in range(3)
                )
            d.rectangle(
                [px(x_center - half_w + 2 * half_w * t0), py(y_top),
                 px(x_center - half_w + 2 * half_w * t1), py(y_bot)],
                fill=(*col, alpha),
            )
        # Subtle crisp outer rim
        d.rectangle(
            [px(x_center - half_w), py(y_top), px(x_center + half_w), py(y_bot)],
            outline=(*silver_rim[:3], 95),
            width=max(1, int(0.8 * u)),
        )

    # ---- 1. Rear Clip-Cord Binding Post (sits upper-left of frame) ----
    bind_local = (-64.0, -264.0)
    d.rounded_rectangle(
        [px(bind_local[0] - 9), py(bind_local[1] - 18), px(bind_local[0] + 9), py(bind_local[1] + 16)],
        radius=int(4 * u),
        fill=steel_mid,
        outline=silver_rim,
        width=max(1, int(1.4 * u)),
    )
    draw_metal_cyl(bind_local[0], bind_local[1] - 24, bind_local[1] - 15, 7.5, (55, 58, 68), (155, 160, 174), (242, 245, 250))
    # Tiny crimson insulator ring
    d.rectangle(
        [px(bind_local[0] - 9.5), py(bind_local[1] - 8), px(bind_local[0] + 9.5), py(bind_local[1] - 2)],
        fill=crimson_hi,
    )

    # ---- 2. Cast-Steel Coil Frame (classic C-frame silhouette) ----
    # Thick angled frame connecting tube vise -> base plate -> rear post -> upper bridge
    frame_poly = [
        (px(-14), py(-134)),
        (px(22), py(-134)),
        (px(24), py(-166)),
        (px(-94), py(-166)),
        (px(-98), py(-258)),
        (px(-74), py(-262)),
        (px(-66), py(-246)),
        (px(-30), py(-252)),
        (px(-22), py(-244)),
        (px(-24), py(-230)),
        (px(-76), py(-228)),
        (px(-78), py(-186)),
        (px(-18), py(-186)),
        (px(-12), py(-168)),
    ]
    d.polygon(frame_poly, fill=steel_dark, outline=steel_hi)
    # Crisp bevel highlight edges
    d.line(
        [(px(-94), py(-166)), (px(24), py(-166)), (px(22), py(-134))],
        fill=silver_rim,
        width=max(1, int(1.8 * u)),
    )
    d.line(
        [(px(-98), py(-258)), (px(-94), py(-166))],
        fill=chrome_dim,
        width=max(1, int(1.6 * u)),
    )
    # Inner decorative cutout hole (signature coil-frame look)
    d.ellipse(
        [px(-90), py(-248), px(-78), py(-236)],
        fill=(0, 0, 0, 0),
        outline=chrome_dim,
        width=max(1, int(1.3 * u)),
    )

    # ---- 3. Twin Electromagnetic Coils (wrapped in deep crimson wire!) ----
    for coil_x in (-64.0, -28.0):
        # Bottom washer
        draw_metal_cyl(coil_x, -193, -187, 16.5, (48, 50, 58), (150, 155, 168), (242, 245, 252))
        # Crimson wrapped wire body
        draw_metal_cyl(coil_x, -238, -193, 14.5, (92, 10, 18), (178, 22, 34), (248, 86, 98))
        # Wire winding grooves
        for wy in range(-235, -194, 4):
            d.line(
                [(px(coil_x - 14.2), py(wy)), (px(coil_x + 14.2), py(wy))],
                fill=(45, 6, 10, 130),
                width=max(1, int(1.1 * u)),
            )
        # Subtle highlight stripe across wraps
        for wy in range(-234, -194, 8):
            d.line(
                [(px(coil_x + 3.0), py(wy)), (px(coil_x + 9.5), py(wy))],
                fill=(255, 148, 154, 105),
                width=max(1, int(1.0 * u)),
            )
        # Top washer
        draw_metal_cyl(coil_x, -244, -238, 16.5, (48, 50, 58), (165, 170, 184), (248, 250, 255))
        # Top iron core cap
        draw_metal_cyl(coil_x, -248, -244, 8.0, (42, 44, 52), (140, 146, 160), (235, 238, 248))

    # ---- 4. Top Armature Bar & Contact Screw ----
    # Armature bar bridging above coils toward needle drive rod
    arm_poly = [
        (px(-86), py(-259)),
        (px(16), py(-259)),
        (px(18), py(-247)),
        (px(-86), py(-248)),
    ]
    d.polygon(arm_poly, fill=steel_mid, outline=chrome)
    d.line([(px(-84), py(-259)), (px(15), py(-259))], fill=chrome, width=max(1, int(1.9 * u)))
    # Contact screw angled above rear-front spring
    d.line([(px(-38), py(-282)), (px(-22), py(-257))], fill=chrome, width=max(1, int(3.8 * u)))
    # Knurled contact thumbwheel
    d.rounded_rectangle(
        [px(-47), py(-288), px(-31), py(-276)],
        radius=int(2.5 * u),
        fill=crimson_mid,
        outline=chrome,
        width=max(1, int(1.3 * u)),
    )
    # Front spring steel strip
    d.line(
        [(px(-82), py(-259)), (px(-42), py(-272)), (px(-14), py(-260))],
        fill=silver_rim,
        width=max(1, int(1.6 * u)),
    )
    # Drive needle bar (chrome rod from armature straight down into tube!)
    draw_metal_cyl(0.0, -252, -135, 2.8, (88, 92, 104), (195, 200, 212), (255, 255, 255))
    # Rubber grommet at armature eyelet
    d.ellipse([px(-6.5), py(-257), px(6.5), py(-246)], fill=crimson_hi, outline=black_metal, width=max(1, int(1.1 * u)))

    # ---- 5. Tube Vise Clamp & Thumbscrew ----
    draw_metal_cyl(0.0, -162, -136, 17.0, (24, 26, 33), (78, 82, 94), (218, 224, 236))
    # Side thumbscrew
    d.rectangle([px(16), py(-153), px(28), py(-145)], fill=chrome_dim, outline=outline_soft, width=max(1, int(1.0 * u)))
    d.rounded_rectangle(
        [px(26), py(-158), px(36), py(-140)],
        radius=int(3 * u),
        fill=steel_mid,
        outline=chrome,
        width=max(1, int(1.3 * u)),
    )

    # ---- 6. Ergonomic Knurled Grip + Anodized Crimson Band ----
    # Chrome backstem
    draw_metal_cyl(0.0, -137, -116, 7.5, (72, 76, 88), (176, 182, 196), (250, 252, 255))
    # Main gunmetal grip body
    draw_metal_cyl(0.0, -118, -50, 14.5, (18, 19, 24), (58, 62, 74), (190, 196, 212))
    # Knurled diamond / rib texture
    for gy in range(-110, -56, 6):
        d.line(
            [(px(-13.8), py(gy)), (px(13.8), py(gy))],
            fill=(10, 10, 14, 155),
            width=max(1, int(1.2 * u)),
        )
        d.line(
            [(px(2.5), py(gy + 1.5)), (px(11.5), py(gy + 1.5))],
            fill=(220, 226, 238, 95),
            width=max(1, int(0.9 * u)),
        )
    # Crisp crimson anodized grip accent rings
    draw_metal_cyl(0.0, -118, -109, 15.6, (105, 12, 20), (198, 26, 40), (255, 102, 114))
    draw_metal_cyl(0.0, -57, -50, 15.2, (105, 12, 20), (198, 26, 40), (255, 102, 114))

    # ---- 7. Tapered Cartridge / Steel Nozzle Tip ----
    nozzle_poly = [
        (px(-13.0), py(-50)),
        (px(13.0), py(-50)),
        (px(4.8), py(-14)),
        (px(-4.8), py(-14)),
    ]
    d.polygon(nozzle_poly, fill=(44, 48, 58, 255), outline=silver_rim)
    # Specular bevel down right side of nozzle
    d.polygon(
        [(px(2.0), py(-50)), (px(9.5), py(-50)), (px(3.6), py(-14)), (px(0.8), py(-14))],
        fill=(216, 222, 236, 175),
    )
    # Tiny dark ink collar near exit
    d.polygon(
        [(px(-5.2), py(-19)), (px(5.2), py(-19)), (px(3.6), py(-11)), (px(-3.6), py(-11))],
        fill=(22, 22, 28, 255),
    )

    # ---- 8. Tapered Stainless Needle + Shiny Wet-Ink Bead at exact (0, 0) ----
    needle_poly = [
        (px(-1.7), py(-12)),
        (px(1.7), py(-12)),
        (px(0.25), py(0.0)),
        (px(-0.25), py(0.0)),
    ]
    d.polygon(needle_poly, fill=(246, 248, 252, 255))
    # Tiny wet-ink bead just behind tip
    d.ellipse([px(-2.2), py(-4.2), px(2.2), py(0.8)], fill=(245, 242, 236, 245))

    # Add a subtle dark outer drop shadow so the machine always reads cleanly over white ink
    alpha_ch = img.split()[3]
    shadow_alpha = alpha_ch.filter(ImageFilter.GaussianBlur(radius=6.0 * u))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow_fill = Image.new("RGBA", (W, H), (0, 0, 0, 170))
    shadow.paste(shadow_fill, (int(2.5 * u), int(4.0 * u)), mask=shadow_alpha)

    composed = Image.alpha_composite(shadow, img)
    # Downsample 4× to final crisp anti-aliased sprite
    final = composed.resize((cw, ch), resample=Image.Resampling.LANCZOS)

    pivot_x = tip_x / ss
    pivot_y = tip_y / ss
    bp_x = px(bind_local[0]) / ss
    bp_y = py(bind_local[1]) / ss

    if mirror_x:
        final = final.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        pivot_x = (cw - 1) - pivot_x
        bp_x = (cw - 1) - bp_x

    arr = np.asarray(final, dtype=np.float32) / 255.0
    return MachineSprite(
        rgba=arr,
        pivot=(pivot_x, pivot_y),
        bind_post=(bp_x, bp_y),
        axis_angle=-math.pi / 2.0,
        is_right=mirror_x,
    )


def composite_rotated_sprite(
    canvas_rgb: np.ndarray,
    sprite: MachineSprite,
    dst_x: float,
    dst_y: float,
    angle_deg: float,
    scale: float = 1.0,
    opacity: float = 1.0,
) -> Tuple[float, float]:
    """
    Draw `sprite` onto `canvas_rgb` (H, W, 3 float32 0..1) so that `sprite.pivot`
    lands strictly at `(dst_x, dst_y)`, rotated by `angle_deg` (clockwise positive
    in screen space where +y is down).
    Returns the world-space `(x, y)` of the rear binding post (clip cord anchor).
    """
    sh, sw = sprite.rgba.shape[:2]
    px, py = sprite.pivot
    bx, by = sprite.bind_post

    # Angle in OpenCV getRotationMatrix2D is CCW-positive; negate for screen CW-positive
    theta = math.radians(angle_deg)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    # Forward affine mapping sprite (sx, sy) -> canvas (cx, cy):
    #   cx = dst_x + scale * ( cos_t*(sx-px) - sin_t*(sy-py) )
    #   cy = dst_y + scale * ( sin_t*(sx-px) + cos_t*(sy-py) )
    M = np.array(
        [
            [scale * cos_t, -scale * sin_t, dst_x - scale * (cos_t * px - sin_t * py)],
            [scale * sin_t, scale * cos_t, dst_y - scale * (sin_t * px + cos_t * py)],
        ],
        dtype=np.float32,
    )

    # Compute world-space binding post
    bind_wx = float(M[0, 0] * bx + M[0, 1] * by + M[0, 2])
    bind_wy = float(M[1, 0] * bx + M[1, 1] * by + M[1, 2])

    if opacity <= 0.004:
        return bind_wx, bind_wy

    # Compute tight bounding box of the 4 sprite corners in canvas space
    corners = np.array(
        [[0, 0, 1], [sw, 0, 1], [sw, sh, 1], [0, sh, 1]], dtype=np.float32
    ).T
    wc = M @ corners
    ch, cw = canvas_rgb.shape[:2]
    x0 = max(0, int(math.floor(float(wc[0].min()))) - 2)
    x1 = min(cw, int(math.ceil(float(wc[0].max()))) + 3)
    y0 = max(0, int(math.floor(float(wc[1].min()))) - 2)
    y1 = min(ch, int(math.ceil(float(wc[1].max()))) + 3)
    if x1 <= x0 or y1 <= y0:
        return bind_wx, bind_wy

    M_local = M.copy()
    M_local[0, 2] -= x0
    M_local[1, 2] -= y0

    warped = cv2.warpAffine(
        sprite.rgba,
        M_local,
        (x1 - x0, y1 - y0),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0.0, 0.0, 0.0, 0.0),
    )
    a = warped[:, :, 3:4] * float(clamp(opacity))
    patch = canvas_rgb[y0:y1, x0:x1]
    canvas_rgb[y0:y1, x0:x1] = warped[:, :, :3] * a + patch * (1.0 - a)
    return bind_wx, bind_wy


# ---------------------------------------------------------------------------
# Choreography Timeline (Dual Tattoo Machines)
# ---------------------------------------------------------------------------
@dataclass
class MachineState:
    pos: np.ndarray        # needle tip in logo space (1536x1024)
    pen_down: float        # 0..1 smooth contact factor
    opacity: float         # 0..1 fade in/out
    active_comp: Optional[str] = None
    active_prog: float = 0.0
    is_travel: bool = True


@dataclass
class Segment:
    t0: float
    t1: float
    kind: str              # 'enter', 'draw', 'lift', 'exit'
    comp: Optional[str] = None
    path_idx: int = 0
    p_start: np.ndarray = field(default_factory=lambda: np.zeros(2, dtype=np.float32))
    p_end: np.ndarray = field(default_factory=lambda: np.zeros(2, dtype=np.float32))
    arc_lift: float = 38.0
    prog_lo: float = 0.0
    prog_hi: float = 1.0


def build_choreography(logo: LogoData) -> Tuple[List[Segment], List[Segment]]:
    """
    Build synchronized choreography timelines for Machine 1 (left) and Machine 2 (right).
    All coordinates are in logo pixel space (1536x1024).
    """
    comps = logo.components

    def start_of(name: str, pi: int = 0) -> np.ndarray:
        return comps[name].paths[pi][0].copy()

    def end_of(name: str, pi: int = 0) -> np.ndarray:
        return comps[name].paths[pi][-1].copy()

    off_left = np.array([-260.0, -240.0], dtype=np.float32)
    off_right = np.array([1796.0, -240.0], dtype=np.float32)

    # Machine 1 (Left — Liner): I -> N -> K(stem) -> K(arms) -> oval_bottom -> exit
    m1 = [
        Segment(0.00, 0.42, "enter", p_start=off_left, p_end=start_of("I"), arc_lift=45.0),
        Segment(0.42, 0.88, "draw", comp="I", path_idx=0, prog_lo=0.0, prog_hi=1.0),
        Segment(0.88, 0.96, "lift", p_start=end_of("I"), p_end=start_of("N"), arc_lift=48.0),
        Segment(0.96, 1.56, "draw", comp="N", path_idx=0, prog_lo=0.0, prog_hi=1.0),
        Segment(1.56, 1.64, "lift", p_start=end_of("N"), p_end=start_of("K", 0), arc_lift=42.0),
        Segment(1.64, 1.88, "draw", comp="K", path_idx=0, prog_lo=0.0, prog_hi=0.49),
        Segment(1.88, 1.95, "lift", p_start=end_of("K", 0), p_end=start_of("K", 1), arc_lift=46.0),
        Segment(1.95, 2.26, "draw", comp="K", path_idx=1, prog_lo=0.49, prog_hi=1.0),
        Segment(2.26, 2.42, "lift", p_start=end_of("K", 1), p_end=start_of("oval_bottom"), arc_lift=110.0),
        Segment(2.42, 3.38, "draw", comp="oval_bottom", path_idx=0, prog_lo=0.0, prog_hi=1.0),
        Segment(3.38, 4.05, "exit", p_start=end_of("oval_bottom"), p_end=off_left, arc_lift=85.0),
    ]

    # Machine 2 (Right — Liner/Shader): i -> O -> oval_top -> star -> exit
    m2 = [
        Segment(0.05, 0.46, "enter", p_start=off_right, p_end=start_of("i"), arc_lift=45.0),
        Segment(0.46, 0.86, "draw", comp="i", path_idx=0, prog_lo=0.0, prog_hi=1.0),
        Segment(0.86, 0.95, "lift", p_start=end_of("i"), p_end=start_of("O"), arc_lift=52.0),
        Segment(0.95, 1.56, "draw", comp="O", path_idx=0, prog_lo=0.0, prog_hi=1.0),
        Segment(1.56, 1.68, "lift", p_start=end_of("O"), p_end=start_of("oval_top"), arc_lift=56.0),
        Segment(1.68, 2.42, "draw", comp="oval_top", path_idx=0, prog_lo=0.0, prog_hi=1.0),
        Segment(2.42, 2.74, "lift", p_start=end_of("oval_top"), p_end=start_of("star"), arc_lift=150.0),
        Segment(2.74, 3.38, "draw", comp="star", path_idx=0, prog_lo=0.0, prog_hi=1.0),
        Segment(3.38, 4.05, "exit", p_start=end_of("star"), p_end=off_right, arc_lift=75.0),
    ]
    return m1, m2


def eval_machine(
    segs: List[Segment], logo: LogoData, t: float
) -> Tuple[MachineState, Dict[str, float]]:
    """
    Evaluate a machine's position, contact state, opacity, and the cumulative
    reveal progress it has completed on every component it owns at time `t`.
    """
    comp_prog: Dict[str, float] = {}
    state = MachineState(
        pos=segs[0].p_start.copy(), pen_down=0.0, opacity=0.0, is_travel=True
    )

    for seg in segs:
        if t < seg.t0:
            if seg.kind == "draw" and seg.comp is not None:
                comp_prog.setdefault(seg.comp, 0.0)
            continue
        if t >= seg.t1:
            if seg.kind == "draw" and seg.comp is not None:
                comp_prog[seg.comp] = max(comp_prog.get(seg.comp, 0.0), seg.prog_hi)
            if seg.kind == "exit":
                state = MachineState(
                    pos=seg.p_end.copy(), pen_down=0.0, opacity=0.0, is_travel=True
                )
            continue

        # Currently inside this segment
        u = clamp((t - seg.t0) / max(seg.t1 - seg.t0, 1e-6))
        if seg.kind == "enter":
            e = smootherstep(u)
            mid = 0.5 * (seg.p_start + seg.p_end) + np.array([0.0, -seg.arc_lift], dtype=np.float32)
            pos = quad_bezier(seg.p_start, mid, seg.p_end, e)
            opacity = ease_out_cubic(clamp(u / 0.45))
            state = MachineState(pos=pos, pen_down=0.0, opacity=opacity, is_travel=True)
        elif seg.kind == "exit":
            e = ease_in_out_cubic(u)
            mid = 0.5 * (seg.p_start + seg.p_end) + np.array([0.0, -seg.arc_lift], dtype=np.float32)
            pos = quad_bezier(seg.p_start, mid, seg.p_end, e)
            opacity = 1.0 - ease_in_cubic(clamp((u - 0.30) / 0.70))
            state = MachineState(pos=pos, pen_down=0.0, opacity=opacity, is_travel=True)
        elif seg.kind == "lift":
            e = ease_in_out_cubic(u)
            mid = 0.5 * (seg.p_start + seg.p_end) + np.array([0.0, -seg.arc_lift], dtype=np.float32)
            pos = quad_bezier(seg.p_start, mid, seg.p_end, e)
            state = MachineState(pos=pos, pen_down=0.0, opacity=1.0, is_travel=True)
        elif seg.kind == "draw" and seg.comp is not None:
            # Gentle ease at start/end of each stroke while staying silky smooth in middle
            e = 0.65 * ease_in_out_cubic(u) + 0.35 * u
            pts = logo.components[seg.comp].paths[seg.path_idx]
            pos = eval_polyline(pts, e)
            prog = seg.prog_lo + e * (seg.prog_hi - seg.prog_lo)
            comp_prog[seg.comp] = max(comp_prog.get(seg.comp, 0.0), prog)
            # Smooth pen contact ramp
            pen_in = clamp(u / 0.06)
            pen_out = clamp((1.0 - u) / 0.05)
            pen = min(pen_in, pen_out)
            state = MachineState(
                pos=pos,
                pen_down=pen,
                opacity=1.0,
                active_comp=seg.comp,
                active_prog=prog,
                is_travel=False,
            )
        break

    return state, comp_prog


# ---------------------------------------------------------------------------
# Particle System: Ink Droplets, Luminous Sparks & 4-Point Glints ("Destellos")
# ---------------------------------------------------------------------------
@dataclass
class Particle:
    kind: str         # 'ink', 'spark', 'glint', 'mote'
    x: float
    y: float
    vx: float
    vy: float
    age: float
    life: float
    size: float
    color: np.ndarray
    rot: float = 0.0
    vrot: float = 0.0
    drag: float = 2.8
    gravity: float = 0.0


class ParticleSystem:
    def __init__(self, seed: int = 42, scale: float = 1.0) -> None:
        self.rng = np.random.default_rng(seed)
        self.scale = scale
        self.particles: List[Particle] = []
        self._ink_accum = [0.0, 0.0]
        self._spark_accum = [0.0, 0.0]
        self._glint_accum = [0.0, 0.0]

    def _pick_ink_color(self, allow_crimson: bool = True) -> np.ndarray:
        r = float(self.rng.random())
        if allow_crimson and r < 0.22:
            return INK_CRIMSON.copy()
        if r < 0.62:
            return INK_WHITE.copy()
        return INK_SILVER.copy()

    def emit_trail(
        self,
        idx: int,
        x: float,
        y: float,
        vx: float,
        vy: float,
        dt: float,
        pen_down: float,
    ) -> None:
        if pen_down < 0.25:
            return
        s = self.scale
        speed = math.hypot(vx, vy)
        if speed > 1e-3:
            bx, by = -vx / speed, -vy / speed
        else:
            bx, by = 0.0, -1.0
        base_ang = math.atan2(by, bx)

        # Liquid ink droplets
        self._ink_accum[idx] += dt * (44.0 + 0.045 * min(speed, 1400.0)) * pen_down
        while self._ink_accum[idx] >= 1.0:
            self._ink_accum[idx] -= 1.0
            ang = base_ang + float(self.rng.normal(0.0, 0.72))
            spd = float(self.rng.uniform(90.0, 310.0)) * s
            self.particles.append(
                Particle(
                    kind="ink",
                    x=x + float(self.rng.uniform(-3.0, 3.0)) * s,
                    y=y + float(self.rng.uniform(-3.0, 3.0)) * s,
                    vx=math.cos(ang) * spd,
                    vy=math.sin(ang) * spd,
                    age=0.0,
                    life=float(self.rng.uniform(0.32, 0.72)),
                    size=float(self.rng.uniform(1.8, 5.0)) * s,
                    color=self._pick_ink_color(True),
                    drag=3.2,
                    gravity=95.0 * s,
                )
            )

        # Luminous ink sparks
        self._spark_accum[idx] += dt * 36.0 * pen_down
        while self._spark_accum[idx] >= 1.0:
            self._spark_accum[idx] -= 1.0
            ang = base_ang + float(self.rng.normal(0.0, 1.05))
            spd = float(self.rng.uniform(140.0, 440.0)) * s
            is_crim = float(self.rng.random()) < 0.25
            col = INK_CRIMSON.copy() if is_crim else INK_HOT.copy()
            self.particles.append(
                Particle(
                    kind="spark",
                    x=x,
                    y=y,
                    vx=math.cos(ang) * spd,
                    vy=math.sin(ang) * spd,
                    age=0.0,
                    life=float(self.rng.uniform(0.18, 0.48)),
                    size=float(self.rng.uniform(1.6, 3.6)) * s,
                    color=col,
                    drag=4.2,
                    gravity=40.0 * s,
                )
            )

        # 4-point star glints ("destellos de tinta")
        self._glint_accum[idx] += dt * 6.5 * pen_down
        while self._glint_accum[idx] >= 1.0:
            self._glint_accum[idx] -= 1.0
            off_r = float(self.rng.uniform(4.0, 34.0)) * s
            off_a = float(self.rng.uniform(0.0, 2.0 * math.pi))
            is_crim = float(self.rng.random()) < 0.20
            self.particles.append(
                Particle(
                    kind="glint",
                    x=x + math.cos(off_a) * off_r,
                    y=y + math.sin(off_a) * off_r,
                    vx=float(self.rng.uniform(-18.0, 18.0)) * s,
                    vy=float(self.rng.uniform(-24.0, 12.0)) * s,
                    age=0.0,
                    life=float(self.rng.uniform(0.38, 0.80)),
                    size=float(self.rng.uniform(10.0, 26.0)) * s,
                    color=INK_CRIMSON.copy() if is_crim else INK_HOT.copy(),
                    rot=float(self.rng.uniform(-0.18, 0.18)),
                    vrot=float(self.rng.uniform(-0.4, 0.4)),
                    drag=1.8,
                )
            )

    def emit_burst(
        self,
        x: float,
        y: float,
        count_ink: int = 32,
        count_spark: int = 28,
        count_glint: int = 8,
        power: float = 1.0,
    ) -> None:
        s = self.scale * power
        for _ in range(count_ink):
            ang = float(self.rng.uniform(0.0, 2.0 * math.pi))
            spd = float(self.rng.uniform(120.0, 520.0)) * s
            self.particles.append(
                Particle(
                    kind="ink",
                    x=x,
                    y=y,
                    vx=math.cos(ang) * spd,
                    vy=math.sin(ang) * spd,
                    age=0.0,
                    life=float(self.rng.uniform(0.45, 0.98)),
                    size=float(self.rng.uniform(2.2, 6.2)) * self.scale,
                    color=self._pick_ink_color(True),
                    drag=2.8,
                    gravity=80.0 * self.scale,
                )
            )
        for _ in range(count_spark):
            ang = float(self.rng.uniform(0.0, 2.0 * math.pi))
            spd = float(self.rng.uniform(200.0, 680.0)) * s
            is_crim = float(self.rng.random()) < 0.28
            self.particles.append(
                Particle(
                    kind="spark",
                    x=x,
                    y=y,
                    vx=math.cos(ang) * spd,
                    vy=math.sin(ang) * spd,
                    age=0.0,
                    life=float(self.rng.uniform(0.28, 0.72)),
                    size=float(self.rng.uniform(2.0, 4.4)) * self.scale,
                    color=INK_CRIMSON.copy() if is_crim else INK_HOT.copy(),
                    drag=3.4,
                )
            )
        for _ in range(count_glint):
            off_r = float(self.rng.uniform(0.0, 55.0)) * s
            off_a = float(self.rng.uniform(0.0, 2.0 * math.pi))
            is_crim = float(self.rng.random()) < 0.22
            self.particles.append(
                Particle(
                    kind="glint",
                    x=x + math.cos(off_a) * off_r,
                    y=y + math.sin(off_a) * off_r,
                    vx=math.cos(off_a) * float(self.rng.uniform(15.0, 65.0)) * s,
                    vy=math.sin(off_a) * float(self.rng.uniform(15.0, 65.0)) * s,
                    age=0.0,
                    life=float(self.rng.uniform(0.50, 1.05)),
                    size=float(self.rng.uniform(16.0, 44.0)) * self.scale,
                    color=INK_CRIMSON.copy() if is_crim else INK_HOT.copy(),
                    rot=float(self.rng.uniform(-0.15, 0.15)),
                    vrot=float(self.rng.uniform(-0.25, 0.25)),
                    drag=1.5,
                )
            )

    def seed_ambient_motes(self, w: int, h: int, count: int = 24) -> None:
        for _ in range(count):
            is_crim = float(self.rng.random()) < 0.18
            self.particles.append(
                Particle(
                    kind="mote",
                    x=float(self.rng.uniform(0.08 * w, 0.92 * w)),
                    y=float(self.rng.uniform(0.12 * h, 0.88 * h)),
                    vx=float(self.rng.uniform(-16.0, 16.0)) * self.scale,
                    vy=float(self.rng.uniform(-28.0, -8.0)) * self.scale,
                    age=float(self.rng.uniform(0.0, 1.5)),
                    life=float(self.rng.uniform(4.5, 6.8)),
                    size=float(self.rng.uniform(1.5, 3.6)) * self.scale,
                    color=INK_CRIMSON_DEEP.copy() if is_crim else INK_SILVER.copy(),
                    drag=0.1,
                )
            )

    def step(self, dt: float) -> None:
        alive: List[Particle] = []
        for p in self.particles:
            p.age += dt
            if p.age >= p.life:
                continue
            damp = math.exp(-p.drag * dt)
            p.vx *= damp
            p.vy = p.vy * damp + p.gravity * dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.rot += p.vrot * dt
            alive.append(p)
        self.particles = alive

    def render(
        self,
        ink_under_layer: np.ndarray,
        ink_front_layer: np.ndarray,
        glow_layer: np.ndarray,
    ) -> None:
        """
        Render ink droplets cleanly with proper alpha (no darkening to muddy grey):
          - White/silver ink splashes go behind the logo (`ink_under_layer`) so they
            radiate cleanly into the dark background without dirtying white typography.
          - Subtle vibrant crimson splashes go lightly in front (`ink_front_layer`)
            with crisp straight alpha blending.
          - Sparks, 4-point star glints ("destellos"), and ambient motes go onto `glow_layer`.
        """
        h, w = ink_under_layer.shape[:2]
        for p in self.particles:
            u = p.age / p.life
            if p.kind == "ink":
                fade = (1.0 - u) ** 1.35
                if fade <= 0.02:
                    continue
                ix, iy = int(round(p.x)), int(round(p.y))
                if ix < -30 or ix > w + 30 or iy < -30 or iy > h + 30:
                    continue
                spd = math.hypot(p.vx, p.vy)
                r_minor = max(1.0, p.size * (1.0 - 0.30 * u))
                r_major = r_minor * (1.0 + min(2.6, spd / (200.0 * self.scale)))
                ang_deg = math.degrees(math.atan2(p.vy, p.vx))
                is_crimson = float(p.color[0] - p.color[2]) > 0.3

                # Tight ROI straight-alpha ellipse so droplets NEVER darken to black/grey
                pad = int(math.ceil(max(r_major, r_minor))) + 2
                x0, x1 = max(0, ix - pad), min(w, ix + pad + 1)
                y0, y1 = max(0, iy - pad), min(h, iy + pad + 1)
                if x1 <= x0 or y1 <= y0:
                    continue
                patch_a = np.zeros((y1 - y0, x1 - x0), dtype=np.float32)
                cv2.ellipse(
                    patch_a,
                    (ix - x0, iy - y0),
                    (max(1, int(round(r_major))), max(1, int(round(r_minor)))),
                    ang_deg,
                    0,
                    360,
                    1.0,
                    -1,
                    lineType=cv2.LINE_AA,
                )
                target = ink_front_layer if is_crimson else ink_under_layer
                a = (patch_a * (fade * (0.92 if is_crimson else 0.88)))[:, :, None]
                roi = target[y0:y1, x0:x1]
                target[y0:y1, x0:x1] = p.color[None, None, :] * a + roi * (1.0 - a)

                # Soft luminous rim glow on larger droplets
                if p.size > 2.6 * self.scale:
                    gcol = tuple(float(c * fade * (0.38 if is_crimson else 0.28)) for c in p.color)
                    cv2.circle(
                        glow_layer,
                        (ix, iy),
                        max(1, int(round(r_minor * 1.45))),
                        gcol,
                        -1,
                        lineType=cv2.LINE_AA,
                    )
            elif p.kind == "spark":
                fade = (1.0 - u) ** 1.15
                x0, y0 = p.x, p.y
                tail_scale = 0.036
                x1, y1 = x0 - p.vx * tail_scale, y0 - p.vy * tail_scale
                if (x0 < -40 and x1 < -40) or (x0 > w + 40 and x1 > w + 40):
                    continue
                col = tuple(float(c * fade * 1.32) for c in p.color)
                thick = max(1, int(round(p.size * (1.0 - 0.35 * u))))
                cv2.line(
                    glow_layer,
                    (int(round(x0)), int(round(y0))),
                    (int(round(x1)), int(round(y1))),
                    col,
                    thick,
                    lineType=cv2.LINE_AA,
                )
                cv2.circle(
                    glow_layer,
                    (int(round(x0)), int(round(y0))),
                    max(1, int(round(p.size * 0.95))),
                    tuple(float(c * fade) for c in INK_HOT),
                    -1,
                    lineType=cv2.LINE_AA,
                )
            elif p.kind == "glint":
                twinkle = math.sin(u * math.pi) ** 1.15
                if twinkle <= 0.01:
                    continue
                draw_4point_star(
                    glow_layer,
                    p.x,
                    p.y,
                    radius=p.size * (0.48 + 0.68 * twinkle),
                    color=p.color,
                    intensity=twinkle * 1.25,
                    rot=p.rot,
                )
            elif p.kind == "mote":
                fade = math.sin(u * math.pi) * 0.32
                if fade <= 0.01:
                    continue
                ix, iy = int(round(p.x)), int(round(p.y))
                if 0 <= ix < w and 0 <= iy < h:
                    cv2.circle(
                        glow_layer,
                        (ix, iy),
                        max(1, int(round(p.size))),
                        tuple(float(c * fade) for c in p.color),
                        -1,
                        lineType=cv2.LINE_AA,
                    )


def draw_4point_star(
    canvas: np.ndarray,
    cx: float,
    cy: float,
    radius: float,
    color: np.ndarray,
    intensity: float = 1.0,
    rot: float = 0.0,
) -> None:
    """Draw a crisp anti-aliased 4-point diamond star flare onto float32 RGB canvas (additive)."""
    h, w = canvas.shape[:2]
    if radius < 1.5 or cx < -radius or cx > w + radius or cy < -radius or cy > h + radius:
        return
    r = radius
    inner = r * 0.14
    pts = []
    for k in range(8):
        ang = rot + k * (math.pi / 4.0)
        rad = r if (k % 2 == 0) else inner
        pts.append([cx + math.cos(ang) * rad, cy + math.sin(ang) * rad])
    poly = np.asarray(pts, dtype=np.int32)
    x0 = max(0, int(poly[:, 0].min()) - 2)
    x1 = min(w, int(poly[:, 0].max()) + 3)
    y0 = max(0, int(poly[:, 1].min()) - 2)
    y1 = min(h, int(poly[:, 1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return

    local_mask = np.zeros((y1 - y0, x1 - x0), dtype=np.float32)
    cv2.fillPoly(local_mask, [poly - np.array([x0, y0], dtype=np.int32)], 1.0, lineType=cv2.LINE_AA)
    # Bright core radial dot
    lcx, lcy = cx - x0, cy - y0
    yy, xx = np.mgrid[0 : (y1 - y0), 0 : (x1 - x0)].astype(np.float32)
    dist2 = (xx - lcx) ** 2 + (yy - lcy) ** 2
    core = np.exp(-dist2 / max((r * 0.18) ** 2, 1.0))
    mask = np.clip(local_mask * 0.90 + core * 0.95, 0.0, 1.5) * float(intensity)
    canvas[y0:y1, x0:x1] += mask[:, :, None] * color[None, None, :]


# ---------------------------------------------------------------------------
# Video Writer (with Codec Fallback & Verification)
# ---------------------------------------------------------------------------
def create_video_writer(out_path: Path, width: int, height: int, fps: int) -> Tuple[cv2.VideoWriter, str]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    candidates = [
        ("MSMF/H264", cv2.CAP_MSMF, cv2.VideoWriter_fourcc(*"H264")),
        ("FFMPEG/avc1", cv2.CAP_FFMPEG, cv2.VideoWriter_fourcc(*"avc1")),
        ("FFMPEG/mp4v", cv2.CAP_FFMPEG, cv2.VideoWriter_fourcc(*"mp4v")),
    ]
    for label, backend, fourcc in candidates:
        if out_path.exists():
            try:
                out_path.unlink()
            except OSError:
                pass
        writer = cv2.VideoWriter(str(out_path), backend, fourcc, float(fps), (width, height))
        if writer.isOpened():
            print(f"[encode] Opened {out_path.name} with {label}")
            return writer, label
        writer.release()
    raise RuntimeError(f"Could not open VideoWriter for {out_path} with any codec")


# ---------------------------------------------------------------------------
# Frame Renderer for a Single Aspect Ratio
# ---------------------------------------------------------------------------
def render_format(
    fmt: dict,
    logo: LogoData,
    m1_segs: List[Segment],
    m2_segs: List[Segment],
) -> Dict[str, object]:
    t_start = time.time()
    W, H = fmt["width"], fmt["height"]
    out_path = OUT_DIR / fmt["filename"]

    # Base scale placing logo cleanly inside the canvas
    # Logo ink spans roughly x:[71..1466], y:[122..803] -> content width 1396, center (768, 463)
    ink_cx, ink_cy = 768.0, 480.0
    ink_w = 1396.0
    base_scale = (W * fmt["logo_width_frac"]) / ink_w
    dst_cx, dst_cy = W * 0.5, H * 0.5

    # Precompute component masks/progs mapped to base output resolution for ultra-fast rendering
    # Work in a tight ROI around the logo where possible
    logo_disp_w = int(round(logo.width * base_scale))
    logo_disp_h = int(round(logo.height * base_scale))
    roi_x0 = int(round(dst_cx - ink_cx * base_scale))
    roi_y0 = int(round(dst_cy - ink_cy * base_scale))

    # Resize each component's mask and progress map into base output scale
    scaled_comps: Dict[str, Tuple[np.ndarray, np.ndarray, Tuple[int, int, int, int]]] = {}
    for cname, comp in logo.components.items():
        x0, y0, x1, y1 = comp.bbox
        sx0 = max(0, int(math.floor(x0 * base_scale)) - 2)
        sy0 = max(0, int(math.floor(y0 * base_scale)) - 2)
        sx1 = min(logo_disp_w, int(math.ceil(x1 * base_scale)) + 3)
        sy1 = min(logo_disp_h, int(math.ceil(y1 * base_scale)) + 3)
        # Map patch from logo space cleanly using cv2.warpAffine
        M_patch = np.array(
            [
                [base_scale, 0.0, -sx0],
                [0.0, base_scale, -sy0],
            ],
            dtype=np.float32,
        )
        pw, ph = sx1 - sx0, sy1 - sy0
        m_res = cv2.warpAffine(
            comp.mask, M_patch, (pw, ph), flags=cv2.INTER_LINEAR, borderValue=0.0
        )
        # For progress map, fill outside with NaN/nearest before resizing? Actually mask edges use
        # NEAREST on prog so -1 never smears inward into valid pixels!
        p_valid = (comp.prog >= 0.0).astype(np.float32)
        p_num = cv2.warpAffine(
            np.where(comp.prog >= 0.0, comp.prog, 0.0),
            M_patch,
            (pw, ph),
            flags=cv2.INTER_LINEAR,
            borderValue=0.0,
        )
        p_den = cv2.warpAffine(
            p_valid, M_patch, (pw, ph), flags=cv2.INTER_LINEAR, borderValue=0.0
        )
        p_res = np.where(p_den > 0.01, p_num / np.maximum(p_den, 1e-4), -1.0).astype(np.float32)
        scaled_comps[cname] = (m_res, p_res, (sx0, sy0, sx1, sy1))

    # Full crisp logo alpha in base space for sheen pass
    M_full = np.array([[base_scale, 0.0, 0.0], [0.0, base_scale, 0.0]], dtype=np.float32)
    full_logo_scaled = cv2.warpAffine(
        logo.full_alpha, M_full, (logo_disp_w, logo_disp_h), flags=cv2.INTER_LINEAR, borderValue=0.0
    )

    # Build supersampled tattoo machine sprites
    machine_len = fmt["machine_len"]
    sprite_left = build_tattoo_machine_sprite(machine_len, mirror_x=False)
    sprite_right = build_tattoo_machine_sprite(machine_len, mirror_x=True)

    # Precompute gentle outer-margin vignette so the logo itself ALWAYS stays 100% pure bright ink
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.50)
    ny = (yy - H * 0.5) / (H * 0.50)
    rad = np.sqrt(nx * nx + ny * ny)
    # 1.0 everywhere inside rad <= 0.92; smooth falloff only at outer corners/borders
    edge_x = np.minimum(xx / (W * 0.035), (W - 1 - xx) / (W * 0.035))
    edge_y = np.minimum(yy / (H * 0.035), (H - 1 - yy) / (H * 0.035))
    edge_fade = smoothstep(0.0, 1.0, np.clip(np.minimum(edge_x, edge_y), 0.0, 1.0))
    vig = 1.0 - 0.55 * smoothstep(0.92, 1.45, rad)
    vignette = (vig * edge_fade)[:, :, None].astype(np.float32)

    # Particle system
    psys = ParticleSystem(seed=42, scale=W / 1080.0 if W < H else H / 1080.0)
    psys.seed_ambient_motes(W, H, count=26)

    # Helper mapping logo-space point -> current camera frame coordinate
    def to_screen(pt_logo: np.ndarray, zoom: float) -> Tuple[float, float]:
        bx = roi_x0 + float(pt_logo[0]) * base_scale
        by = roi_y0 + float(pt_logo[1]) * base_scale
        sx = dst_cx + (bx - dst_cx) * zoom
        sy = dst_cy + (by - dst_cy) * zoom
        return sx, sy

    # Persistent state for velocity-coupled tilt & clip cord sway
    prev_pos: List[Optional[np.ndarray]] = [None, None]
    tilt_filtered = [0.0, 0.0]
    sway_filtered = [0.0, 0.0]
    baton_fired = False
    finale_fired = False

    # Check timestamps to capture for contact sheet & full-res inspection
    debug_times = [0.50, 1.10, 1.80, 2.42, 2.95, 3.38, 4.10, 4.80]
    debug_frames: Dict[float, np.ndarray] = {}
    debug_frame_map = {int(round(dt_ * FPS)): dt_ for dt_ in debug_times}
    keyframe_indices = {int(round(1.40 * FPS)): "keyframe_1.4s.png", int(round(3.38 * FPS)): "keyframe_3.38s.png"}

    writer, codec_label = create_video_writer(out_path, W, H, FPS)
    dt = 1.0 / FPS

    # Create precomputed diagonal coordinate grid in base logo space for sheen sweep
    ly_grid, lx_grid = np.mgrid[0:logo_disp_h, 0:logo_disp_w].astype(np.float32)
    diag_coord = (lx_grid / max(logo_disp_w, 1)) * 0.85 + (ly_grid / max(logo_disp_h, 1)) * 0.35

    # Star world base coordinate
    star_bx = roi_x0 + float(logo.star_centroid[0]) * base_scale
    star_by = roi_y0 + float(logo.star_centroid[1]) * base_scale
    # Baton pass coordinate (far-left oval tip)
    baton_logo_pt = logo.components["oval_bottom"].paths[0][0]

    for frame_idx in range(TOTAL_FRAMES):
        t = frame_idx / FPS

        # Subtle cinematic camera micro-zoom (0.985 -> 1.035)
        zoom = 0.985 + 0.050 * ease_in_out_cubic(t / DURATION)

        # Evaluate dual tattoo machines
        m1_state, prog1 = eval_machine(m1_segs, logo, t)
        m2_state, prog2 = eval_machine(m2_segs, logo, t)
        all_prog: Dict[str, float] = {}
        all_prog.update(prog1)
        all_prog.update(prog2)

        # Trigger synchronized milestone bursts once
        if not baton_fired and t >= 2.42:
            baton_fired = True
            bsx, bsy = to_screen(baton_logo_pt, zoom)
            psys.emit_burst(bsx, bsy, count_ink=34, count_spark=30, count_glint=9, power=0.95)
        if not finale_fired and t >= 3.38:
            finale_fired = True
            ssx, ssy = to_screen(logo.star_centroid, zoom)
            psys.emit_burst(ssx, ssy, count_ink=54, count_spark=50, count_glint=14, power=1.25)
            # Crisp secondary spark & glint at oval_bottom end (lower-right near star)
            end_ov = logo.components["oval_bottom"].paths[0][-1]
            esx, esy = to_screen(end_ov, zoom)
            psys.emit_burst(esx, esy, count_ink=24, count_spark=26, count_glint=8, power=0.95)
            # Subtle twin diamond glints on the left arc and top center to frame the logo
            lsx, lsy = to_screen(baton_logo_pt, zoom)
            psys.emit_burst(lsx, lsy, count_ink=8, count_spark=10, count_glint=4, power=0.72)

        # Screen-space positions & velocities for particle emission and damped tilt
        states = [m1_state, m2_state]
        screen_pts: List[Tuple[float, float]] = []
        vels: List[Tuple[float, float]] = []
        for idx, st in enumerate(states):
            sx, sy = to_screen(st.pos, zoom)
            screen_pts.append((sx, sy))
            cur_p = np.array([sx, sy], dtype=np.float32)
            if prev_pos[idx] is None:
                vx, vy = 0.0, 0.0
            else:
                vx = float((cur_p[0] - prev_pos[idx][0]) / dt)
                vy = float((cur_p[1] - prev_pos[idx][1]) / dt)
            prev_pos[idx] = cur_p
            vels.append((vx, vy))
            # Emit ink trail & sparkles
            psys.emit_trail(idx, sx, sy, vx, vy, dt, st.pen_down)

        # Advance particles
        psys.step(dt)

        # ---- Compose Logo Layer in Base Logo Space ----
        logo_base_rgb = np.zeros((logo_disp_h, logo_disp_w, 3), dtype=np.float32)
        fresh_glow_base = np.zeros((logo_disp_h, logo_disp_w, 3), dtype=np.float32)

        feather = 0.095
        for cname, (m_res, p_res, (sx0, sy0, sx1, sy1)) in scaled_comps.items():
            p = all_prog.get(cname, 0.0)
            if p <= 0.0005:
                continue
            if p >= 0.999:
                rev = np.ones_like(m_res)
                wet = None
            else:
                # Smooth trailing ink reveal right behind the needle tip
                valid = p_res >= 0.0
                rev = np.zeros_like(m_res)
                # Edge goes from p-feather (1.0) to p (0.0)
                rvals = 1.0 - smoothstep(p - feather, p + 0.012, p_res)
                rev[valid] = rvals[valid]
                # Wet-ink frontier highlight (0.05 < rev < 0.92)
                wet = np.where((rev > 0.04) & (rev < 0.92), np.sin(rev * math.pi), 0.0)

            alpha_patch = m_res * rev
            logo_base_rgb[sy0:sy1, sx0:sx1] += alpha_patch[:, :, None] * INK_WHITE[None, None, :]

            if wet is not None:
                wet_a = m_res * wet * 0.95
                # Luminous liquid silver with subtle crimson hint on fresh ink frontier
                wet_col = INK_SILVER * 0.65 + INK_CRIMSON * 0.35
                fresh_glow_base[sy0:sy1, sx0:sx1] += wet_a[:, :, None] * wet_col[None, None, :]

        # Diagonal liquid-silver metallic sheen sweep (3.50s -> 4.35s)
        if 3.45 <= t <= 4.45:
            su = clamp((t - 3.50) / 0.85)
            sweep_pos = -0.22 + 1.50 * ease_in_out_cubic(su)
            band = np.exp(-((diag_coord - sweep_pos) / 0.075) ** 2)
            sheen_alpha = full_logo_scaled * band * math.sin(su * math.pi)
            logo_base_rgb += sheen_alpha[:, :, None] * (INK_HOT * 0.55)[None, None, :]
            fresh_glow_base += sheen_alpha[:, :, None] * (INK_SILVER * 0.45)[None, None, :]

        # ---- Place Logo Layer into Full Frame with Micro-Zoom ----
        frame = np.zeros((H, W, 3), dtype=np.float32)
        ink_front = np.zeros((H, W, 3), dtype=np.float32)
        glow_layer = np.zeros((H, W, 3), dtype=np.float32)

        # Render ink droplets & sparkles FIRST so white/silver droplets sit cleanly BEHIND the logo
        psys.render(frame, ink_front, glow_layer)

        # Affine from base logo space -> zoomed screen frame
        M_logo = np.array(
            [
                [zoom, 0.0, dst_cx + (roi_x0 - dst_cx) * zoom],
                [0.0, zoom, dst_cy + (roi_y0 - dst_cy) * zoom],
            ],
            dtype=np.float32,
        )
        # Tight ROI on screen to avoid warping empty pixels
        lx_s0 = max(0, int(math.floor(M_logo[0, 2])) - 2)
        ly_s0 = max(0, int(math.floor(M_logo[1, 2])) - 2)
        lx_s1 = min(W, int(math.ceil(M_logo[0, 2] + logo_disp_w * zoom)) + 3)
        ly_s1 = min(H, int(math.ceil(M_logo[1, 2] + logo_disp_h * zoom)) + 3)
        M_l = M_logo.copy()
        M_l[0, 2] -= lx_s0
        M_l[1, 2] -= ly_s0
        if lx_s1 > lx_s0 and ly_s1 > ly_s0:
            warped_logo = cv2.warpAffine(
                logo_base_rgb, M_l, (lx_s1 - lx_s0, ly_s1 - ly_s0), flags=cv2.INTER_LINEAR
            )
            # Composite crisp logo cleanly OVER under-ink droplets using logo luminance as alpha
            logo_a = np.clip(warped_logo.max(axis=2, keepdims=True) / max(float(INK_WHITE.max()), 1e-4), 0.0, 1.0)
            frame[ly_s0:ly_s1, lx_s0:lx_s1] = warped_logo + frame[ly_s0:ly_s1, lx_s0:lx_s1] * (1.0 - logo_a)
            warped_fresh = cv2.warpAffine(
                fresh_glow_base, M_l, (lx_s1 - lx_s0, ly_s1 - ly_s0), flags=cv2.INTER_LINEAR
            )
            glow_layer[ly_s0:ly_s1, lx_s0:lx_s1] += warped_fresh

        # Lightly blend vibrant crimson accent splashes over frame (clean straight alpha)
        front_a = np.clip(ink_front.max(axis=2, keepdims=True), 0.0, 1.0)
        if float(front_a.max()) > 0.005:
            frame = ink_front * 0.85 + frame * (1.0 - front_a * 0.65)

        # ---- Soft Luminous Finale Star Aura & Flare Burst at 3.38s ----
        star_sx = dst_cx + (star_bx - dst_cx) * zoom
        star_sy = dst_cy + (star_by - dst_cy) * zoom
        s_unit = W / 1080.0 if W < H else H / 1080.0
        if 3.36 <= t <= 4.35:
            fu = clamp((t - 3.38) / 0.90)
            # Silky glowing radial ink-mist pulse centered on the STAR (no hard ring over K!)
            aura_r = int(round((75.0 + 185.0 * ease_out_cubic(fu)) * s_unit))
            aura_a = (1.0 - fu) ** 2.1 * 0.30
            cv2.circle(
                glow_layer,
                (int(round(star_sx)), int(round(star_sy))),
                max(6, aura_r),
                tuple(float(c * aura_a) for c in (INK_SILVER * 0.65 + INK_CRIMSON * 0.35)),
                -1,
                lineType=cv2.LINE_AA,
            )
            # Big synchronized 4-point star flare burst right on the logo's star
            flare_k = math.sin(clamp(fu / 0.78) * math.pi) ** 1.2
            draw_4point_star(
                glow_layer,
                star_sx,
                star_sy,
                radius=(145.0 * s_unit) * (0.42 + 0.78 * ease_out_cubic(fu)),
                color=INK_HOT,
                intensity=flare_k * 1.55,
                rot=0.0,
            )
            draw_4point_star(
                glow_layer,
                star_sx,
                star_sy,
                radius=(96.0 * s_unit) * (0.35 + 0.65 * fu),
                color=INK_CRIMSON,
                intensity=flare_k * 0.70,
                rot=math.pi / 4.0,
            )

        # Gentle hero-hold star twinkle (3.90s -> 5.05s) + lingering sheen glint
        if 3.90 <= t <= 5.05:
            tu = clamp((t - 3.90) / 1.15)
            tw = 0.30 + 0.55 * (0.5 + 0.5 * math.sin(tu * math.pi * 2.5))
            tw_env = math.sin(tu * math.pi)
            draw_4point_star(
                glow_layer,
                star_sx,
                star_sy,
                radius=62.0 * s_unit * (0.82 + 0.25 * tw),
                color=INK_HOT,
                intensity=tw * tw_env * 0.85,
                rot=0.0,
            )

        # ---- Needle Contact Flares (incandescent core + soft crimson halo) ----
        for idx, st in enumerate(states):
            if st.pen_down > 0.08:
                sx, sy = screen_pts[idx]
                p_int = st.pen_down * (0.85 + 0.15 * math.sin(t * 72.0 + idx * 1.7))
                # Soft crimson-tinted outer contact halo
                cv2.circle(
                    glow_layer,
                    (int(round(sx)), int(round(sy))),
                    max(4, int(round(22.0 * s_unit))),
                    tuple(float(c * p_int * 0.50) for c in INK_CRIMSON),
                    -1,
                    lineType=cv2.LINE_AA,
                )
                # Tight incandescent white-silver core
                cv2.circle(
                    glow_layer,
                    (int(round(sx)), int(round(sy))),
                    max(2, int(round(7.5 * s_unit))),
                    tuple(float(c * p_int * 1.35) for c in INK_HOT),
                    -1,
                    lineType=cv2.LINE_AA,
                )
                draw_4point_star(
                    glow_layer,
                    sx,
                    sy,
                    radius=28.0 * s_unit * (0.85 + 0.25 * math.sin(t * 50.0 + idx)),
                    color=INK_HOT,
                    intensity=p_int * 0.95,
                    rot=0.08 * math.sin(t * 14.0 + idx),
                )

        # ---- Additive Soft Bloom Pass (4× downsampled Gaussian blur) ----
        bw, bh = max(1, W // 4), max(1, H // 4)
        glow_small = cv2.resize(glow_layer, (bw, bh), interpolation=cv2.INTER_AREA)
        glow_blur = cv2.GaussianBlur(glow_small, (0, 0), sigmaX=5.5, sigmaY=5.5)
        glow_bloom = cv2.resize(glow_blur, (W, H), interpolation=cv2.INTER_LINEAR)
        frame = frame + glow_layer * 0.92 + glow_bloom * 0.62

        # ---- Render Both Tattoo Machines + Clip Cords (on top of bloom for crispness) ----
        for idx, st in enumerate(states):
            if st.opacity <= 0.005:
                continue
            sx, sy = screen_pts[idx]
            vx, vy = vels[idx]
            # Base angle: left machine points down-right (-27°), right machine down-left (+27°)
            base_ang = -27.0 if idx == 0 else 27.0
            # Damped velocity-coupled wrist tilt (±10° smooth low-pass filter)
            target_tilt = clamp(vx / 1400.0, -1.0, 1.0) * 10.0
            tilt_filtered[idx] = tilt_filtered[idx] * 0.84 + target_tilt * 0.16
            sway_filtered[idx] = sway_filtered[idx] * 0.90 + clamp(-vx / 1200.0, -1.0, 1.0) * 55.0 * s_unit * 0.10
            ang_deg = base_ang + tilt_filtered[idx]

            # Subtle axial micro-vibration along the needle axis while tattooing
            vib = 1.25 * s_unit * math.sin(t * 2.0 * math.pi * 29.0 + idx * 1.1) * st.pen_down
            ang_rad = math.radians(ang_deg)
            # Local +Y rotated by ang_rad is (-sin(ang), cos(ang)) -> points toward needle tip
            ax_x, ax_y = -math.sin(ang_rad), math.cos(ang_rad)

            # Gentle lift offset when pen is up
            lift = (1.0 - st.pen_down) * 16.0 * s_unit
            draw_x = sx + ax_x * (vib - lift)
            draw_y = sy + ax_y * (vib - lift)
            scale_m = (1.0 + 0.025 * (1.0 - st.pen_down)) * zoom

            sprite = sprite_left if idx == 0 else sprite_right

            # Compute binding post first? Use a tiny pass: estimate clip cord exit edge after compositing
            # Better: draw clip cord right behind machine sprite by computing bind post analytically
            sh, sw = sprite.rgba.shape[:2]
            px, py = sprite.pivot
            bx, by = sprite.bind_post
            cos_t, sin_t = math.cos(ang_rad), math.sin(ang_rad)
            bind_wx = draw_x + scale_m * (cos_t * (bx - px) - sin_t * (by - py))
            bind_wy = draw_y + scale_m * (sin_t * (bx - px) + cos_t * (by - py))

            # Draw swaying Bezier clip cord from rear binding post off the upper/side frame edge
            anchor_x = -80.0 if idx == 0 else W + 80.0
            anchor_y = max(-80.0, H * 0.06)
            p0 = np.array([bind_wx, bind_wy], dtype=np.float32)
            p1 = p0 + np.array([(-110.0 if idx == 0 else 110.0) * s_unit + sway_filtered[idx], -140.0 * s_unit], dtype=np.float32)
            p2 = np.array([anchor_x * 0.35 + bind_wx * 0.65 + sway_filtered[idx] * 0.6, anchor_y + 220.0 * s_unit], dtype=np.float32)
            p3 = np.array([anchor_x, anchor_y], dtype=np.float32)
            cord_pts = cubic_bezier_points(p0, p1, p2, p3, n=28).astype(np.int32)
            cord_w = max(2, int(round(4.0 * s_unit)))
            # Dark rubber jacket
            cord_col = (0.14 * st.opacity, 0.14 * st.opacity, 0.17 * st.opacity)
            cv2.polylines(frame, [cord_pts], False, cord_col, cord_w, lineType=cv2.LINE_AA)
            # Subtle liquid-silver specular thread along cord
            hi_col = (0.50 * st.opacity, 0.52 * st.opacity, 0.58 * st.opacity)
            cv2.polylines(
                frame,
                [cord_pts + np.array([0, -1], dtype=np.int32)],
                False,
                hi_col,
                max(1, cord_w // 3),
                lineType=cv2.LINE_AA,
            )

            composite_rotated_sprite(frame, sprite, draw_x, draw_y, ang_deg, scale=scale_m, opacity=st.opacity)

        # ---- Radial Vignette, Clean Black Floor & Outro Cosine Fade ----
        frame *= vignette
        if t >= 4.95:
            fu = clamp((t - 4.95) / (DURATION - 4.95))
            fade_out = 0.5 * (1.0 + math.cos(fu * math.pi))
            frame *= fade_out
        # Clamp tiny near-black bloom floor to pure #000000 for clean blend overlays & smaller H264
        frame[frame < 0.005] = 0.0

        # Gentle tone-mapping clip -> uint8 BGR for OpenCV VideoWriter
        rgb_u8 = np.clip(frame * 255.0, 0.0, 255.0).astype(np.uint8)
        bgr_u8 = cv2.cvtColor(rgb_u8, cv2.COLOR_RGB2BGR)
        writer.write(bgr_u8)

        if fmt["save_debug"]:
            if frame_idx in debug_frame_map:
                debug_frames[debug_frame_map[frame_idx]] = rgb_u8.copy()
            if frame_idx in keyframe_indices:
                SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
                kf_path = SCRATCH_DIR / keyframe_indices[frame_idx]
                Image.fromarray(rgb_u8).save(kf_path)

    writer.release()

    # Save 8-frame contact sheet for visual verification
    if fmt["save_debug"] and len(debug_frames) == len(debug_times):
        SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
        cols, rows = 4, 2
        tw, th = 360, int(round(360 * H / W))
        sheet = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
        d = ImageDraw.Draw(sheet)
        for i, dt_ in enumerate(debug_times):
            tile = Image.fromarray(debug_frames[dt_]).resize((tw, th), Image.Resampling.LANCZOS)
            cx_i = (i % cols) * tw
            cy_i = (i // cols) * th
            sheet.paste(tile, (cx_i, cy_i))
            d.rectangle([cx_i + 6, cy_i + 6, cx_i + 92, cy_i + 30], fill=(15, 15, 18))
            d.text((cx_i + 12, cy_i + 11), f"t = {dt_:.2f}s", fill=(242, 239, 232))
        sheet.save(SCRATCH_DIR / "contact_sheet_9x16.png")

    elapsed = time.time() - t_start
    size_mb = out_path.stat().st_size / (1024 * 1024) if out_path.exists() else 0.0

    # Quick readback verification via OpenCV
    cap = cv2.VideoCapture(str(out_path))
    n_read = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps_read = float(cap.get(cv2.CAP_PROP_FPS))
    w_read = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h_read = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    ok_first, _ = cap.read()
    cap.release()

    info = {
        "name": fmt["name"],
        "path": str(out_path),
        "codec": codec_label,
        "frames": n_read,
        "fps": fps_read,
        "width": w_read,
        "height": h_read,
        "size_mb": round(size_mb, 2),
        "ok_first": ok_first,
        "render_s": round(elapsed, 1),
    }
    print(f"[done] {info}")
    return info


def main() -> int:
    print(f"[init] Loading logo from {LOGO_PATH}")
    logo = load_logo_components(LOGO_PATH)
    print(f"[init] Loaded {len(logo.components)} animated components: {list(logo.components.keys())}")
    m1_segs, m2_segs = build_choreography(logo)

    results = []
    for fmt in FORMATS:
        print(f"\n[render] Starting {fmt['name']} ({fmt['width']}x{fmt['height']} @ {FPS}fps, {TOTAL_FRAMES} frames)...")
        results.append(render_format(fmt, logo, m1_segs, m2_segs))

    print("\n=== SUMMARY ===")
    for r in results:
        print(
            f"  {r['name']}: {r['width']}x{r['height']} | {r['frames']} frames @ {r['fps']:.0f}fps "
            f"| {r['codec']} | {r['size_mb']} MB | ok={r['ok_first']} | {r['render_s']}s"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
