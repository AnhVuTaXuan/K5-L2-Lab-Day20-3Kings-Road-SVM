"""Refine pre-label XMLs into clean CVAT 1.1 XMLs for Vu (c01..c05)."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_common import Track, parse_cvat_video_xml  # noqa: E402


def _iou(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    if inter <= 0.0:
        return 0.0
    aa = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    ab = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    return inter / (aa + ab - inter) if (aa + ab - inter) > 0 else 0.0


def _center(b: Tuple[float, float, float, float]) -> Tuple[float, float]:
    return ((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0)


def _refine_drivable_points(
    clip_id: str, points: List[Tuple[float, float]], width: int, height: int
) -> List[Tuple[float, float]]:
    """Fill vehicle V-notches in drivable polygon; widen c02 across motorbike occlusion."""
    mask = np.zeros((height, width), dtype=np.uint8)
    pts = np.array([[int(round(x)), int(round(y))] for x, y in points], dtype=np.int32)
    cv2.fillPoly(mask, [pts], 255)
    k_w, k_h = (220, 60) if clip_id == "c02" else (75, 40)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_w, k_h))
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    if clip_id == "c02":
        # On c02, motorbikes split the road; bridge from concrete barrier to right shoulder
        hull_pts = cv2.findNonZero(closed)
        if hull_pts is not None:
            hull = cv2.convexHull(hull_pts)
            eps = 0.01 * cv2.arcLength(hull, True)
            approx = cv2.approxPolyDP(hull, eps, True)
            if len(approx) >= 3:
                return [(float(p[0][0]), float(p[0][1])) for p in approx]

    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return points
    largest = max(contours, key=cv2.contourArea)
    eps = 0.008 * cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, eps, True)
    if len(approx) < 3:
        return points
    return [(float(p[0][0]), float(p[0][1])) for p in approx]


def _detect_white_lanes_in_frame(
    img_bgr: np.ndarray, drivable_pts: List[Tuple[float, float]]
) -> List[List[Tuple[float, float]]]:
    """Detect perspective white lane polylines inside the drivable road mask."""
    h, w = img_bgr.shape[:2]
    road_mask = np.zeros((h, w), dtype=np.uint8)
    if drivable_pts:
        pts = np.array([[int(round(x)), int(round(y))] for x, y in drivable_pts], dtype=np.int32)
        cv2.fillPoly(road_mask, [pts], 255)
        road_mask = cv2.erode(road_mask, np.ones((21, 21), np.uint8))
    else:
        road_mask[int(h * 0.60) :, :] = 255

    road_mask[: int(h * 0.58), :] = 0
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    gray = hsv[:, :, 2]
    sat = hsv[:, :, 1]

    # White lane paint: brighter than local asphalt AND low saturation
    tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (29, 9)))
    paint = ((tophat > 18) & (sat < 65) & (gray > 110)).astype(np.uint8) * 255
    paint = cv2.bitwise_and(paint, road_mask)

    lines = cv2.HoughLinesP(paint, 1, np.pi / 180, threshold=25, minLineLength=32, maxLineGap=45)
    if lines is None:
        return []

    groups: List[Tuple[float, float, List[Tuple[int, int, int, int]]]] = []
    for seg in lines.reshape(-1, 4):
        x1, y1, x2, y2 = [int(v) for v in seg]
        if abs(y2 - y1) < 16:
            continue
        slope = (x2 - x1) / float(y2 - y1)
        # Perspective road lane markings fan outward from center
        if not (0.20 <= abs(slope) <= 2.4):
            continue
        x_bot = x1 + slope * (h - y1)
        if not (w * 0.08 <= x_bot <= w * 0.92):
            continue
        placed = False
        for idx, (gx, gs, segs) in enumerate(groups):
            if abs(gx - x_bot) < 130 and abs(gs - slope) < 0.65:
                segs.append((x1, y1, x2, y2))
                groups[idx] = (
                    float(np.mean([s[0] + (s[2] - s[0]) / (s[3] - s[1]) * (h - s[1]) for s in segs])),
                    float(np.mean([(s[2] - s[0]) / (s[3] - s[1]) for s in segs])),
                    segs,
                )
                placed = True
                break
        if not placed:
            groups.append((x_bot, slope, [(x1, y1, x2, y2)]))

    polylines: List[List[Tuple[float, float]]] = []
    for _, _, segs in groups:
        ys = [s[1] for s in segs] + [s[3] for s in segs]
        y_top = max(int(h * 0.60), min(ys))
        y_bot = min(h - 8, max(ys))
        if y_bot - y_top < 45:
            continue
        pts_x, pts_y = [], []
        for x1, y1, x2, y2 in segs:
            pts_x.extend([x1, x2])
            pts_y.extend([y1, y2])
        coef = np.polyfit(pts_y, pts_x, 1)
        x_top = float(np.clip(np.polyval(coef, y_top), 0, w - 1))
        x_b = float(np.clip(np.polyval(coef, y_bot), 0, w - 1))
        polylines.append([(x_top, float(y_top)), (x_b, float(y_bot))])
    return polylines[:3]


def _detect_blue_guide_signs(img_bgr: np.ndarray, x_min: int, y_max: int) -> List[Tuple[float, float, float, float]]:
    """Detect rectangular blue traffic guide signs (e.g. pedestrian crossing / street guide)."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    blue = ((hsv[:, :, 0] >= 100) & (hsv[:, :, 0] <= 126) & (hsv[:, :, 1] >= 110) & (hsv[:, :, 2] >= 80)).astype(np.uint8) * 255
    blue[:, :x_min] = 0
    blue[y_max:, :] = 0
    blue = cv2.morphologyEx(blue, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    num, _, stats, _ = cv2.connectedComponentsWithStats(blue)
    boxes: List[Tuple[float, float, float, float]] = []
    for idx in range(1, num):
        x, y, w, h, area = stats[idx]
        if w < 22 or h < 20 or area < 450:
            continue
        aspect = w / float(h)
        if 0.55 <= aspect <= 2.2:
            boxes.append((float(x), float(y), float(x + w), float(y + h)))
    return boxes


def _is_false_positive(clip_id: str, tr: Track) -> bool:
    frames = sorted(tr.observations)
    if len(frames) < 4:
        return True
    if tr.label == "traffic_sign":
        boxes = [tr.observations[f].bbox for f in frames if tr.observations[f].bbox is not None]
        if not boxes:
            return True
        cx = float(np.mean([(b[0] + b[2]) / 2 for b in boxes]))
        cy = float(np.mean([(b[1] + b[3]) / 2 for b in boxes]))
        if clip_id == "c01" and cx < 600:
            return True
        if clip_id == "c05" and cx < 350 and cy < 260:
            return True
    return False


def _merge_box_tracks(tracks: List[Track]) -> List[Dict[str, object]]:
    ordered = sorted(tracks, key=lambda t: min(t.observations))
    merged: List[Dict[str, object]] = []
    for tr in ordered:
        f_min = min(tr.observations)
        b_min = tr.observations[f_min].bbox
        if b_min is None:
            continue
        c_min = _center(b_min)
        attached = False
        for m in merged:
            if m["label"] != tr.label:
                continue
            m_frames: Dict[int, Tuple[Tuple[float, float, float, float], Dict[str, str]]] = m["frames"]  # type: ignore[assignment]
            m_max = max(m_frames)
            if 1 <= f_min - m_max <= 4:
                b_prev = m_frames[m_max][0]
                c_prev = _center(b_prev)
                dist = float(np.hypot(c_min[0] - c_prev[0], c_min[1] - c_prev[1]))
                if dist < 60.0 or _iou(b_prev, b_min) > 0.15:
                    for f, obs in tr.observations.items():
                        if obs.bbox is not None:
                            m_frames[f] = (obs.bbox, dict(obs.attrs))
                    attached = True
                    break
        if not attached:
            frames_dict = {
                f: (obs.bbox, dict(obs.attrs))
                for f, obs in tr.observations.items()
                if obs.bbox is not None
            }
            merged.append({"label": tr.label, "frames": frames_dict})

    for m in merged:
        fmap: Dict[int, Tuple[Tuple[float, float, float, float], Dict[str, str]]] = m["frames"]  # type: ignore[assignment]
        keys = sorted(fmap)
        for i in range(1, len(keys)):
            fp, fn = keys[i - 1], keys[i]
            if fn - fp > 1:
                bp, ap = fmap[fp]
                bn, _ = fmap[fn]
                for f in range(fp + 1, fn):
                    alpha = (f - fp) / float(fn - fp)
                    bi = tuple(bp[k] + alpha * (bn[k] - bp[k]) for k in range(4))
                    fmap[f] = (bi, dict(ap))  # type: ignore[assignment]
    return merged


def refine_clip(clip_id: str, pre_xml: Path, frames_dir: Path, out_xml: Path, width: int = 1280, height: int = 720) -> None:
    tracks = parse_cvat_video_xml(pre_xml)
    jpgs = sorted(frames_dir.glob("*.jpg"))
    total_frames = len(jpgs)

    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "name").text = f"3kings_{clip_id}_vu"
    ET.SubElement(task, "size").text = str(total_frames)
    ET.SubElement(task, "mode").text = "interpolation"

    next_id = 0
    drivable_by_frame: Dict[int, List[Tuple[float, float]]] = {}

    # 1. Refine drivable polygon
    for tr in tracks.values():
        if tr.label == "drivable":
            tr_el = ET.SubElement(root, "track", {"id": str(next_id), "label": "drivable"})
            next_id += 1
            for f in sorted(tr.observations):
                pts = tr.observations[f].points
                if not pts:
                    continue
                ref_pts = _refine_drivable_points(clip_id, pts, width, height)
                drivable_by_frame[f] = ref_pts
                ET.SubElement(
                    tr_el,
                    "polygon",
                    {
                        "frame": str(f),
                        "outside": "0",
                        "occluded": "0",
                        "keyframe": "1",
                        "points": ";".join(f"{x:.1f},{y:.1f}" for x, y in ref_pts),
                    },
                )
            break

    # 2. Add lane polylines for clips with visible lane markings (c02, c03, c04)
    if clip_id in ("c02", "c03", "c04"):
        lane_tracks: List[Dict[int, List[Tuple[float, float]]]] = []
        for f_idx, jpg in enumerate(jpgs):
            img = cv2.imread(str(jpg))
            if img is None:
                continue
            polys = _detect_white_lanes_in_frame(img, drivable_by_frame.get(f_idx, []))
            for poly in polys:
                bx = poly[1][0]
                matched = False
                for lt in lane_tracks:
                    last_f = max(lt)
                    if f_idx - last_f <= 3 and abs(lt[last_f][1][0] - bx) < 95:
                        lt[f_idx] = poly
                        matched = True
                        break
                if not matched:
                    lane_tracks.append({f_idx: poly})

        for lt in lane_tracks:
            if len(lt) < 7:
                continue
            keys = sorted(lt)
            for i in range(1, len(keys)):
                fp, fn = keys[i - 1], keys[i]
                if fn - fp > 1:
                    for f in range(fp + 1, fn):
                        alpha = (f - fp) / float(fn - fp)
                        lt[f] = [
                            (
                                lt[fp][k][0] + alpha * (lt[fn][k][0] - lt[fp][k][0]),
                                lt[fp][k][1] + alpha * (lt[fn][k][1] - lt[fp][k][1]),
                            )
                            for k in range(2)
                        ]
            tr_el = ET.SubElement(root, "track", {"id": str(next_id), "label": "lane"})
            next_id += 1
            last_f = max(lt)
            for f in sorted(lt):
                p_el = ET.SubElement(
                    tr_el,
                    "polyline",
                    {
                        "frame": str(f),
                        "outside": "0",
                        "occluded": "0",
                        "keyframe": "1",
                        "points": ";".join(f"{x:.1f},{y:.1f}" for x, y in lt[f]),
                    },
                )
                ET.SubElement(p_el, "attribute", {"name": "style"}).text = "dashed"
                ET.SubElement(p_el, "attribute", {"name": "color"}).text = "white"
            if last_f < total_frames - 1:
                p_el = ET.SubElement(
                    tr_el,
                    "polyline",
                    {
                        "frame": str(last_f + 1),
                        "outside": "1",
                        "occluded": "0",
                        "keyframe": "1",
                        "points": ";".join(f"{x:.1f},{y:.1f}" for x, y in lt[last_f]),
                    },
                )
                ET.SubElement(p_el, "attribute", {"name": "style"}).text = "dashed"
                ET.SubElement(p_el, "attribute", {"name": "color"}).text = "white"

    # 3. Merge & clean box tracks (traffic_light / traffic_sign)
    raw_boxes = [tr for tr in tracks.values() if tr.label in ("traffic_light", "traffic_sign") and not _is_false_positive(clip_id, tr)]
    merged_boxes = _merge_box_tracks(raw_boxes)

    # Also detect blue pedestrian guide sign on right side of c05
    if clip_id == "c05":
        guide_tracks: List[Dict[int, Tuple[float, float, float, float]]] = []
        for f_idx, jpg in enumerate(jpgs):
            img = cv2.imread(str(jpg))
            if img is None:
                continue
            for box in _detect_blue_guide_signs(img, x_min=980, y_max=420):
                matched = False
                for gt in guide_tracks:
                    lf = max(gt)
                    if f_idx - lf <= 2 and np.hypot(_center(gt[lf])[0] - _center(box)[0], _center(gt[lf])[1] - _center(box)[1]) < 80:
                        gt[f_idx] = box
                        matched = True
                        break
                if not matched:
                    guide_tracks.append({f_idx: box})
        for gt in guide_tracks:
            if len(gt) >= 4:
                fmap = {f: (b, {"group": "guide"}) for f, b in gt.items()}
                # Interpolate gaps
                ks = sorted(fmap)
                for i in range(1, len(ks)):
                    fp, fn = ks[i - 1], ks[i]
                    if fn - fp > 1:
                        bp, _ = fmap[fp]
                        bn, _ = fmap[fn]
                        for f in range(fp + 1, fn):
                            al = (f - fp) / float(fn - fp)
                            fmap[f] = (tuple(bp[k] + al * (bn[k] - bp[k]) for k in range(4)), {"group": "guide"})  # type: ignore[assignment]
                merged_boxes.append({"label": "traffic_sign", "frames": fmap})

    for mb in merged_boxes:
        fmap: Dict[int, Tuple[Tuple[float, float, float, float], Dict[str, str]]] = mb["frames"]  # type: ignore[assignment]
        if len(fmap) < 4:
            continue
        label = str(mb["label"])
        tr_el = ET.SubElement(root, "track", {"id": str(next_id), "label": label})
        next_id += 1
        keys = sorted(fmap)
        last_f = keys[-1]
        for f in keys:
            (x1, y1, x2, y2), attrs = fmap[f]
            if clip_id == "c01" and label == "traffic_sign":
                attrs = {"group": "prohibitory"}
            near_edge = x1 < 20 or y1 < 20 or x2 > width - 20 or y2 > height - 20
            occ = "1" if (f == last_f and last_f < total_frames - 1 and not near_edge) else "0"
            b_el = ET.SubElement(
                tr_el,
                "box",
                {
                    "frame": str(f),
                    "outside": "0",
                    "occluded": occ,
                    "keyframe": "1",
                    "xtl": f"{x1:.1f}",
                    "ytl": f"{y1:.1f}",
                    "xbr": f"{x2:.1f}",
                    "ybr": f"{y2:.1f}",
                },
            )
            for k, v in attrs.items():
                ET.SubElement(b_el, "attribute", {"name": k}).text = v
        if last_f < total_frames - 1:
            (x1, y1, x2, y2), attrs = fmap[last_f]
            if clip_id == "c01" and label == "traffic_sign":
                attrs = {"group": "prohibitory"}
            b_el = ET.SubElement(
                tr_el,
                "box",
                {
                    "frame": str(last_f + 1),
                    "outside": "1",
                    "occluded": "0",
                    "keyframe": "1",
                    "xtl": f"{x1:.1f}",
                    "ytl": f"{y1:.1f}",
                    "xbr": f"{x2:.1f}",
                    "ybr": f"{y2:.1f}",
                },
            )
            for k, v in attrs.items():
                ET.SubElement(b_el, "attribute", {"name": k}).text = v

    # 4. Add crosswalk polygon for c05 (f00..f06)
    if clip_id == "c05":
        tr_el = ET.SubElement(root, "track", {"id": str(next_id), "label": "crosswalk"})
        next_id += 1
        for f in range(0, 7):
            y_top = 555 + f * 16
            y_bot = min(718, 650 + f * 14)
            pts = [(120.0, float(y_top)), (980.0, float(y_top)), (1160.0, float(y_bot)), (20.0, float(y_bot))]
            ET.SubElement(
                tr_el,
                "polygon",
                {
                    "frame": str(f),
                    "outside": "0",
                    "occluded": "0",
                    "keyframe": "1",
                    "points": ";".join(f"{x:.1f},{y:.1f}" for x, y in pts),
                },
            )
        ET.SubElement(
            tr_el,
            "polygon",
            {
                "frame": "7",
                "outside": "1",
                "occluded": "0",
                "keyframe": "1",
                "points": "120.0,651.0;980.0,651.0;1160.0,718.0;20.0,718.0",
            },
        )

    out_xml.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out_xml, encoding="utf-8", xml_declaration=True)
    print(f"[refined] {clip_id} -> {out_xml} ({next_id} tracks)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Refine pre-label XMLs for Vu (c01..c05).")
    parser.add_argument("--clips", nargs="+", default=["c01", "c02", "c03", "c04", "c05"])
    args = parser.parse_args()

    for clip in args.clips:
        refine_clip(
            clip,
            Path("cvat_export/prelabel") / f"3kings_{clip}_pre.xml",
            Path("frames") / clip,
            Path("cvat_export") / f"3kings_{clip}_vu.xml",
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
