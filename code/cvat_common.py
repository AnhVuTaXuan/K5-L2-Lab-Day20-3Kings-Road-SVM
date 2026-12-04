"""Shared utilities for parsing CVAT Video 1.1 XML and computing geometry/IAA metrics."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass
class ShapeObs:
    """A single object observation at a specific frame."""

    track_id: int
    label: str
    shape_type: str  # "box", "polygon", "polyline"
    frame: int
    occluded: bool
    keyframe: bool
    bbox: Optional[Tuple[float, float, float, float]] = None  # xtl, ytl, xbr, ybr
    points: List[Tuple[float, float]] = field(default_factory=list)
    attrs: Dict[str, str] = field(default_factory=dict)


@dataclass
class Track:
    """A labeled track across video frames."""

    track_id: int
    label: str
    shape_type: str
    observations: Dict[int, ShapeObs] = field(default_factory=dict)


def _parse_points(raw: str) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    for pair in raw.strip().split(";"):
        pair = pair.strip()
        if not pair:
            continue
        x_str, y_str = pair.split(",")
        pts.append((float(x_str), float(y_str)))
    return pts


def _points_bbox(pts: List[Tuple[float, float]]) -> Tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def parse_cvat_video_xml(xml_path: str | Path) -> Dict[int, Track]:
    """Parse CVAT for video 1.1 XML into a mapping of track_id -> Track."""
    tree = ET.parse(str(xml_path))
    root = tree.getroot()
    tracks: Dict[int, Track] = {}

    for tr_elem in root.findall("track"):
        tid = int(tr_elem.attrib["id"])
        label = tr_elem.attrib["label"]
        obs_map: Dict[int, ShapeObs] = {}
        shape_type = ""

        for child in tr_elem:
            tag = child.tag
            if tag not in ("box", "polygon", "polyline"):
                continue
            shape_type = tag
            outside = child.attrib.get("outside", "0") == "1"
            if outside:
                continue
            frame = int(child.attrib["frame"])
            occluded = child.attrib.get("occluded", "0") == "1"
            keyframe = child.attrib.get("keyframe", "0") == "1"

            attrs: Dict[str, str] = {}
            for attr_el in child.findall("attribute"):
                name = attr_el.attrib.get("name", "")
                attrs[name] = (attr_el.text or "").strip()

            if tag == "box":
                bbox = (
                    float(child.attrib["xtl"]),
                    float(child.attrib["ytl"]),
                    float(child.attrib["xbr"]),
                    float(child.attrib["ybr"]),
                )
                pts = [
                    (bbox[0], bbox[1]),
                    (bbox[2], bbox[1]),
                    (bbox[2], bbox[3]),
                    (bbox[0], bbox[3]),
                ]
            else:
                pts = _parse_points(child.attrib.get("points", ""))
                bbox = _points_bbox(pts) if pts else None

            obs_map[frame] = ShapeObs(
                track_id=tid,
                label=label,
                shape_type=tag,
                frame=frame,
                occluded=occluded,
                keyframe=keyframe,
                bbox=bbox,
                points=pts,
                attrs=attrs,
            )

        if obs_map:
            tracks[tid] = Track(
                track_id=tid,
                label=label,
                shape_type=shape_type or "box",
                observations=obs_map,
            )
    return tracks


def get_frames_map(tracks: Dict[int, Track]) -> Dict[int, List[ShapeObs]]:
    """Group all active observations by frame index."""
    frames: Dict[int, List[ShapeObs]] = {}
    for tr in tracks.values():
        for f, obs in tr.observations.items():
            frames.setdefault(f, []).append(obs)
    return frames


def bbox_iou(
    b1: Optional[Tuple[float, float, float, float]],
    b2: Optional[Tuple[float, float, float, float]],
) -> float:
    """Compute exact IoU for two axis-aligned bounding boxes."""
    if b1 is None or b2 is None:
        return 0.0
    ix1 = max(b1[0], b2[0])
    iy1 = max(b1[1], b2[1])
    ix2 = min(b1[2], b2[2])
    iy2 = min(b1[3], b2[3])
    iw = max(0.0, ix2 - ix1)
    ih = max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    a1 = max(0.0, (b1[2] - b1[0]) * (b1[3] - b1[1]))
    a2 = max(0.0, (b2[2] - b2[0]) * (b2[3] - b2[1]))
    union = a1 + a2 - inter
    return inter / union if union > 0.0 else 0.0


def _point_in_poly(x: float, y: float, poly: List[Tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def polygon_iou(
    p1: List[Tuple[float, float]],
    p2: List[Tuple[float, float]],
    grid_n: int = 32,
) -> float:
    """Estimate IoU of two polygons via uniform grid sampling over their union bbox."""
    if len(p1) < 3 or len(p2) < 3:
        return 0.0
    b1 = _points_bbox(p1)
    b2 = _points_bbox(p2)
    if bbox_iou(b1, b2) <= 0.0:
        return 0.0
    ux1 = min(b1[0], b2[0])
    uy1 = min(b1[1], b2[1])
    ux2 = max(b1[2], b2[2])
    uy2 = max(b1[3], b2[3])
    w = ux2 - ux1
    h = uy2 - uy1
    if w <= 0.0 or h <= 0.0:
        return 0.0

    inter = 0
    union = 0
    for iy in range(grid_n):
        y = uy1 + (iy + 0.5) * h / grid_n
        for ix in range(grid_n):
            x = ux1 + (ix + 0.5) * w / grid_n
            in1 = _point_in_poly(x, y, p1)
            in2 = _point_in_poly(x, y, p2)
            if in1 and in2:
                inter += 1
                union += 1
            elif in1 or in2:
                union += 1
    return inter / union if union > 0 else 0.0


def shape_iou(o1: ShapeObs, o2: ShapeObs) -> float:
    """Compute IoU for box or polygon observations."""
    if o1.shape_type == "polygon" and o2.shape_type == "polygon":
        return polygon_iou(o1.points, o2.points)
    return bbox_iou(o1.bbox, o2.bbox)


def _interp_x_at_y(pts: List[Tuple[float, float]], y: float) -> Optional[float]:
    xs: List[float] = []
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        if (y1 <= y <= y2) or (y2 <= y <= y1):
            if abs(y2 - y1) < 1e-9:
                xs.append((x1 + x2) / 2.0)
            else:
                t = (y - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
    if not xs:
        return None
    return sum(xs) / len(xs)


def polyline_row_deviation(
    p1: List[Tuple[float, float]],
    p2: List[Tuple[float, float]],
    step_px: float = 2.0,
) -> Optional[float]:
    """Compute average horizontal (row-wise) pixel deviation between two polylines."""
    if len(p1) < 2 or len(p2) < 2:
        return None
    y1_min, y1_max = min(p[1] for p in p1), max(p[1] for p in p1)
    y2_min, y2_max = min(p[1] for p in p2), max(p[1] for p in p2)
    lo = max(y1_min, y2_min)
    hi = min(y1_max, y2_max)
    if hi <= lo:
        return None

    diffs: List[float] = []
    y = lo
    while y <= hi + 1e-6:
        x1 = _interp_x_at_y(p1, y)
        x2 = _interp_x_at_y(p2, y)
        if x1 is not None and x2 is not None:
            diffs.append(abs(x1 - x2))
        y += step_px
    return sum(diffs) / len(diffs) if diffs else None


def hungarian_max_weight(weights: List[List[float]]) -> List[Tuple[int, int]]:
    """Solve maximum-weight bipartite matching in pure Python (O(n^3))."""
    n_rows = len(weights)
    if n_rows == 0:
        return []
    n_cols = len(weights[0])
    if n_cols == 0:
        return []

    n = max(n_rows, n_cols)
    max_w = max((w for row in weights for w in row), default=0.0)
    cost = [[max_w] * n for _ in range(n)]
    for i in range(n_rows):
        for j in range(n_cols):
            cost[i][j] = max_w - weights[i][j]

    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [math.inf] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = math.inf
            j1 = 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    pairs: List[Tuple[int, int]] = []
    for j in range(1, n + 1):
        if p[j] != 0:
            r, c = p[j] - 1, j - 1
            if r < n_rows and c < n_cols:
                pairs.append((r, c))
    return pairs


def cohens_kappa(pairs: List[Tuple[str, str]]) -> Optional[float]:
    """Compute Cohen's kappa for a list of (label_a, label_b) categorical pairs."""
    n = len(pairs)
    if n == 0:
        return None
    agree = sum(1 for a, b in pairs if a == b)
    p_o = agree / n
    cats = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    p_e = 0.0
    for c in cats:
        fa = sum(1 for a, _ in pairs if a == c) / n
        fb = sum(1 for _, b in pairs if b == c) / n
        p_e += fa * fb
    if abs(1.0 - p_e) < 1e-12:
        return 1.0 if p_o == 1.0 else 0.0
    return (p_o - p_e) / (1.0 - p_e)
