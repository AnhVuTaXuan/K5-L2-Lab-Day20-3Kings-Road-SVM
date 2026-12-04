"""Generate CVAT for video 1.1 pre-label XMLs from 20 JPG frames using SegFormer + YOLO."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

# Cityscapes label IDs: 0=road, 6=traffic light, 7=traffic sign
CITYSCAPES_ROAD = 0
CITYSCAPES_LIGHT = 6
CITYSCAPES_SIGN = 7


def _iou(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]) -> float:
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[2], b[2])
    y2 = min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    denom = area_a + area_b - inter
    return inter / denom if denom > 0.0 else 0.0


def _mask_to_polygon(mask: np.ndarray, min_area: float = 2500.0) -> List[Tuple[float, float]]:
    """Extract largest simplified polygon from binary mask."""
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return []
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < min_area:
        return []
    eps = 0.008 * cv2.arcLength(largest, True)
    approx = cv2.approxPolyDP(largest, eps, True)
    if len(approx) < 3:
        return []
    return [(float(pt[0][0]), float(pt[0][1])) for pt in approx]


def _mask_to_boxes(mask: np.ndarray, min_area: int = 80) -> List[Tuple[float, float, float, float]]:
    """Extract bounding boxes from connected components of a binary mask."""
    num, _, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    boxes: List[Tuple[float, float, float, float]] = []
    for idx in range(1, num):
        x, y, w, h, area = stats[idx]
        if area < min_area or w < 6 or h < 6:
            continue
        boxes.append((float(x), float(y), float(x + w), float(y + h)))
    return boxes


def _estimate_light_color(img_rgb: np.ndarray, box: Tuple[float, float, float, float]) -> str:
    """Simple HSV heuristic for traffic_light.color."""
    h_img, w_img = img_rgb.shape[:2]
    x1, y1, x2, y2 = [int(round(v)) for v in box]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w_img, x2), min(h_img, y2)
    if x2 <= x1 or y2 <= y1:
        return "unknown"
    crop = img_rgb[y1:y2, x1:x2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_RGB2HSV)
    bright = hsv[:, :, 2] > 160
    if not np.any(bright):
        return "unknown"
    hues = hsv[:, :, 0][bright]
    sats = hsv[:, :, 1][bright]
    sat_hues = hues[sats > 60]
    if len(sat_hues) == 0:
        return "unknown"
    red_cnt = int(np.sum((sat_hues < 12) | (sat_hues > 165)))
    yellow_cnt = int(np.sum((sat_hues >= 12) & (sat_hues <= 32)))
    green_cnt = int(np.sum((sat_hues >= 38) & (sat_hues <= 90)))
    best = max((red_cnt, "red"), (yellow_cnt, "yellow"), (green_cnt, "green"), key=lambda x: x[0])
    return best[1] if best[0] >= 5 else "unknown"


def generate_prelabel(
    frames_dir: Path,
    output_xml: Path,
    clip_id: str,
    model_id: str = "nvidia/segformer-b0-finetuned-cityscapes-1024-1024",
) -> int:
    """Run SegFormer on 20 JPG frames and write CVAT for video 1.1 XML."""
    jpgs = sorted(frames_dir.glob("*.jpg"))
    if not jpgs:
        raise RuntimeError(f"Khong tim thay anh JPG trong {frames_dir}")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    processor = SegformerImageProcessor.from_pretrained(model_id)
    model = SegformerForSemanticSegmentation.from_pretrained(model_id).to(device)
    model.eval()

    first_img = Image.open(jpgs[0]).convert("RGB")
    width, height = first_img.size

    # Track containers
    drivable_frames: Dict[int, List[Tuple[float, float]]] = {}
    active_boxes: List[Dict[str, object]] = []  # {"id", "label", "last_frame", "last_box", "frames": {f: (box, attr)}}
    next_track_id = 0

    # Reserve track 0 for drivable polygon
    drivable_id = next_track_id
    next_track_id += 1

    for f_idx, jpg in enumerate(jpgs):
        img = Image.open(jpg).convert("RGB")
        img_np = np.array(img)
        inputs = processor(images=img, return_tensors="pt").to(device)
        with torch.no_grad():
            outputs = model(**inputs)
        logits = torch.nn.functional.interpolate(
            outputs.logits, size=(height, width), mode="bilinear", align_corners=False
        )
        pred = logits.argmax(dim=1)[0].cpu().numpy()

        poly = _mask_to_polygon(pred == CITYSCAPES_ROAD)
        if poly:
            drivable_frames[f_idx] = poly

        det_items: List[Tuple[str, Tuple[float, float, float, float], str]] = []
        for b in _mask_to_boxes(pred == CITYSCAPES_LIGHT, min_area=60):
            det_items.append(("traffic_light", b, _estimate_light_color(img_np, b)))
        for b in _mask_to_boxes(pred == CITYSCAPES_SIGN, min_area=90):
            det_items.append(("traffic_sign", b, "other"))

        used_tracks = set()
        for label, box, attr_val in det_items:
            best_idx = -1
            best_iou = 0.25
            for idx, tr in enumerate(active_boxes):
                if idx in used_tracks or tr["label"] != label:
                    continue
                if f_idx - int(tr["last_frame"]) > 2:
                    continue
                score = _iou(tr["last_box"], box)  # type: ignore[arg-type]
                if score > best_iou:
                    best_iou = score
                    best_idx = idx
            if best_idx >= 0:
                tr = active_boxes[best_idx]
                tr["last_frame"] = f_idx
                tr["last_box"] = box
                tr["frames"][f_idx] = (box, attr_val)  # type: ignore[index]
                used_tracks.add(best_idx)
            else:
                active_boxes.append(
                    {
                        "id": next_track_id,
                        "label": label,
                        "last_frame": f_idx,
                        "last_box": box,
                        "frames": {f_idx: (box, attr_val)},
                    }
                )
                used_tracks.add(len(active_boxes) - 1)
                next_track_id += 1

    # Build CVAT for video 1.1 XML
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "name").text = f"3kings_{clip_id}_pre"
    ET.SubElement(task, "size").text = str(len(jpgs))
    ET.SubElement(task, "mode").text = "interpolation"

    if drivable_frames:
        tr_el = ET.SubElement(root, "track", {"id": str(drivable_id), "label": "drivable"})
        sorted_f = sorted(drivable_frames)
        for f_idx in sorted_f:
            pts_str = ";".join(f"{x:.1f},{y:.1f}" for x, y in drivable_frames[f_idx])
            ET.SubElement(
                tr_el,
                "polygon",
                {
                    "frame": str(f_idx),
                    "outside": "0",
                    "occluded": "0",
                    "keyframe": "1",
                    "points": pts_str,
                },
            )

    total_tracks = 1 if drivable_frames else 0
    for tr in active_boxes:
        frames_map: Dict[int, Tuple[Tuple[float, float, float, float], str]] = tr["frames"]  # type: ignore[assignment]
        if len(frames_map) < 2:
            # Drop 1-frame noise detections
            continue
        total_tracks += 1
        label = str(tr["label"])
        attr_name = "color" if label == "traffic_light" else "group"
        tr_el = ET.SubElement(root, "track", {"id": str(tr["id"]), "label": label})
        sorted_f = sorted(frames_map)
        for f_idx in sorted_f:
            (x1, y1, x2, y2), attr_val = frames_map[f_idx]
            box_el = ET.SubElement(
                tr_el,
                "box",
                {
                    "frame": str(f_idx),
                    "outside": "0",
                    "occluded": "0",
                    "keyframe": "1",
                    "xtl": f"{x1:.1f}",
                    "ytl": f"{y1:.1f}",
                    "xbr": f"{x2:.1f}",
                    "ybr": f"{y2:.1f}",
                },
            )
            ET.SubElement(box_el, "attribute", {"name": attr_name}).text = attr_val
        last_f = sorted_f[-1]
        if last_f < len(jpgs) - 1:
            (x1, y1, x2, y2), attr_val = frames_map[last_f]
            box_el = ET.SubElement(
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
            ET.SubElement(box_el, "attribute", {"name": attr_name}).text = attr_val

    output_xml.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(output_xml, encoding="utf-8", xml_declaration=True)
    return total_tracks


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-generate CVAT 1.1 pre-label XMLs.")
    parser.add_argument("--frames-root", type=Path, default=Path("frames"))
    parser.add_argument("--out-dir", type=Path, default=Path("cvat_export/prelabel"))
    parser.add_argument("--clips", nargs="+", default=["c01", "c02", "c03", "c04", "c05"])
    args = parser.parse_args()

    for clip in args.clips:
        cdir = args.frames_root / clip
        out_xml = args.out_dir / f"3kings_{clip}_pre.xml"
        n_tracks = generate_prelabel(cdir, out_xml, clip)
        print(f"[prelabel] {clip} -> {out_xml} ({n_tracks} tracks)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
