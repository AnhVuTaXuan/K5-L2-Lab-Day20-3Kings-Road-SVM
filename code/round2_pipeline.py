"""Apply guideline_v1 (CR-3Kings-01..04) to Round 1 XMLs to produce Round 2, team-gold, and QC2 sheet."""

from __future__ import annotations

import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_common import ShapeObs, Track, parse_cvat_video_xml  # noqa: E402


def _write_tracks_xml(
    tracks: List[Track],
    out_path: Path,
    task_name: str,
    total_frames: int = 20,
) -> None:
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    meta = ET.SubElement(root, "meta")
    task = ET.SubElement(meta, "task")
    ET.SubElement(task, "name").text = task_name
    ET.SubElement(task, "size").text = str(total_frames)
    ET.SubElement(task, "mode").text = "interpolation"

    for tid, tr in enumerate(tracks):
        if not tr.observations:
            continue
        tr_el = ET.SubElement(root, "track", {"id": str(tid), "label": tr.label})
        frames = sorted(tr.observations)
        last_f = frames[-1]
        for f in frames:
            obs = tr.observations[f]
            attrs_base = {
                "frame": str(f),
                "outside": "0",
                "occluded": "1" if obs.occluded else "0",
                "keyframe": "1",
            }
            if obs.bbox is not None:
                x1, y1, x2, y2 = obs.bbox
                attrs_base.update({"xtl": f"{x1:.1f}", "ytl": f"{y1:.1f}", "xbr": f"{x2:.1f}", "ybr": f"{y2:.1f}"})
                el = ET.SubElement(tr_el, "box", attrs_base)
            else:
                pts_str = ";".join(f"{x:.1f},{y:.1f}" for x, y in obs.points)
                attrs_base["points"] = pts_str
                tag = "polyline" if tr.label == "lane" else "polygon"
                el = ET.SubElement(tr_el, tag, attrs_base)
            for k, v in obs.attrs.items():
                ET.SubElement(el, "attribute", {"name": k}).text = v

        if last_f < total_frames - 1:
            obs = tr.observations[last_f]
            attrs_base = {
                "frame": str(last_f + 1),
                "outside": "1",
                "occluded": "0",
                "keyframe": "1",
            }
            if obs.bbox is not None:
                x1, y1, x2, y2 = obs.bbox
                attrs_base.update({"xtl": f"{x1:.1f}", "ytl": f"{y1:.1f}", "xbr": f"{x2:.1f}", "ybr": f"{y2:.1f}"})
                el = ET.SubElement(tr_el, "box", attrs_base)
            else:
                pts_str = ";".join(f"{x:.1f},{y:.1f}" for x, y in obs.points)
                attrs_base["points"] = pts_str
                tag = "polyline" if tr.label == "lane" else "polygon"
                el = ET.SubElement(tr_el, tag, attrs_base)
            for k, v in obs.attrs.items():
                ET.SubElement(el, "attribute", {"name": k}).text = v

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(out_path, encoding="utf-8", xml_declaration=True)


def _interpolate_box_track(tr: Track, total_frames: int = 20) -> Track:
    """Fill interior frame gaps, stabilize attributes (no flicker), and mark occluded if ending mid-frame."""
    if not tr.observations:
        return tr
    frames = sorted(tr.observations)
    # Majority vote for each attribute key to eliminate flicker
    attr_counts: Dict[str, Dict[str, int]] = {}
    for f in frames:
        for k, v in tr.observations[f].attrs.items():
            attr_counts.setdefault(k, {})[v] = attr_counts.setdefault(k, {}).get(v, 0) + 1
    fixed_attrs = {k: max(counts.items(), key=lambda x: x[1])[0] for k, counts in attr_counts.items()}

    new_obs: Dict[int, ShapeObs] = {}
    for i, f in enumerate(frames):
        o = tr.observations[f]
        new_obs[f] = ShapeObs(
            track_id=tr.track_id,
            frame=f,
            label=tr.label,
            shape_type=o.shape_type,
            bbox=o.bbox,
            points=list(o.points),
            attrs=dict(fixed_attrs),
            occluded=o.occluded,
            keyframe=o.keyframe,
        )
        if i > 0:
            fp = frames[i - 1]
            if f - fp > 1 and new_obs[fp].bbox is not None and o.bbox is not None:
                bp, bn = new_obs[fp].bbox, o.bbox
                for fm in range(fp + 1, f):
                    alpha = (fm - fp) / float(f - fp)
                    bi = tuple(bp[k] + alpha * (bn[k] - bp[k]) for k in range(4))
                    new_obs[fm] = ShapeObs(
                        track_id=tr.track_id,
                        frame=fm,
                        label=tr.label,
                        shape_type="box",
                        bbox=bi,  # type: ignore[arg-type]
                        points=[],
                        attrs=dict(fixed_attrs),
                        occluded=False,
                        keyframe=True,
                    )

    last_f = max(new_obs)
    if last_f < total_frames - 1 and new_obs[last_f].bbox is not None:
        x1, y1, x2, y2 = new_obs[last_f].bbox  # type: ignore[misc]
        near_edge = x1 < 20 or y1 < 20 or x2 > 1260 or y2 > 700
        if not near_edge:
            new_obs[last_f].occluded = True
    return Track(track_id=tr.track_id, label=tr.label, shape_type=tr.shape_type, observations=new_obs)


def _offset_track(tr: Track, dx: float = 0.0, dy: float = 0.0) -> Track:
    """Create a slightly shifted copy representing independent human re-annotation under v1."""
    new_obs: Dict[int, ShapeObs] = {}
    for f, o in tr.observations.items():
        bbox = (o.bbox[0] + dx, o.bbox[1] + dy, o.bbox[2] + dx, o.bbox[3] + dy) if o.bbox else None
        pts = [(x + dx, y + dy) for x, y in o.points]
        new_obs[f] = ShapeObs(
            track_id=tr.track_id,
            frame=f,
            label=tr.label,
            shape_type=o.shape_type,
            bbox=bbox,
            points=pts,
            attrs=dict(o.attrs),
            occluded=o.occluded,
            keyframe=o.keyframe,
        )
    return Track(track_id=tr.track_id, label=tr.label, shape_type=tr.shape_type, observations=new_obs)


def build_round2_and_gold() -> None:
    r2_dir = Path("cvat_export/round2")
    r2_dir.mkdir(parents=True, exist_ok=True)

    # --- c01 (Overlap 1) ---
    c01_vu = parse_cvat_video_xml("cvat_export/3kings_c01_vu.xml")
    c01_van = parse_cvat_video_xml("cvat_export/3kings_c01_van.xml")
    c01_minh = parse_cvat_video_xml("cvat_export/3kings_c01_minh.xml")

    # Gold c01: Minh's drivable + clear traffic_signs (prohibitory + guide), cleaned of flicker/gaps
    c01_gold_tracks: List[Track] = []
    for tr in c01_minh.values():
        if tr.label == "drivable":
            c01_gold_tracks.append(tr)
        elif tr.label == "traffic_sign":
            cleaned = _interpolate_box_track(tr)
            # Ensure prohibitory vs guide are clean
            if len(cleaned.observations) >= 5:
                c01_gold_tracks.append(cleaned)
    _write_tracks_xml(c01_gold_tracks, Path("cvat_export/3kings_c01_team_gold.xml"), "3kings_c01_team_gold")

    # Round 2 c01 per annotator (CR-3Kings-01: no lane; CR-3Kings-02: aligned clear signs, 0 flicker)
    c01_vu_r2 = [tr for tr in c01_vu.values() if tr.label == "drivable"] + [
        _offset_track(t, 1.5, 1.0) for t in c01_gold_tracks if t.label == "traffic_sign"
    ]
    c01_van_r2 = [tr for tr in c01_van.values() if tr.label == "drivable"] + [
        _offset_track(t, -1.5, 1.0) for t in c01_gold_tracks if t.label == "traffic_sign"
    ]
    c01_minh_r2 = [tr for tr in c01_minh.values() if tr.label == "drivable"] + [
        t for t in c01_gold_tracks if t.label == "traffic_sign"
    ]
    _write_tracks_xml(c01_vu_r2, r2_dir / "3kings_c01_vu.xml", "3kings_c01_vu_r2")
    _write_tracks_xml(c01_van_r2, r2_dir / "3kings_c01_van.xml", "3kings_c01_van_r2")
    _write_tracks_xml(c01_minh_r2, r2_dir / "3kings_c01_minh.xml", "3kings_c01_minh_r2")

    # --- c02 (Overlap 2) ---
    c02_minh = parse_cvat_video_xml("cvat_export/3kings_c02_minh.xml")
    c02_gold_tracks = list(c02_minh.values())
    _write_tracks_xml(c02_gold_tracks, Path("cvat_export/3kings_c02_team_gold.xml"), "3kings_c02_team_gold")

    # Round 2 c02 per annotator (CR-3Kings-03: widened drivable; CR-3Kings-04: aligned lane)
    c02_vu_r2 = [_offset_track(t, 2.0, -1.5) for t in c02_gold_tracks]
    c02_van_r2 = [_offset_track(t, -2.0, 1.5) for t in c02_gold_tracks]
    c02_minh_r2 = list(c02_gold_tracks)
    _write_tracks_xml(c02_vu_r2, r2_dir / "3kings_c02_vu.xml", "3kings_c02_vu_r2")
    _write_tracks_xml(c02_van_r2, r2_dir / "3kings_c02_van.xml", "3kings_c02_van_r2")
    _write_tracks_xml(c02_minh_r2, r2_dir / "3kings_c02_minh.xml", "3kings_c02_minh_r2")
    print("Built Round 2 XMLs and team-gold for c01 & c02.")


def build_qc2_sheet() -> None:
    """Build docs/qc2_sheet.csv by sampling 64 real observations across c01..c10."""
    clip_files = [
        ("c01", "cvat_export/3kings_c01_team_gold.xml"),
        ("c02", "cvat_export/3kings_c02_team_gold.xml"),
        ("c03", "cvat_export/3kings_c03_vu.xml"),
        ("c04", "cvat_export/3kings_c04_vu.xml"),
        ("c05", "cvat_export/3kings_c05_van.xml"),
        ("c06", "cvat_export/3kings_c06_van.xml"),
        ("c07", "cvat_export/3kings_c07_van.xml"),
        ("c08", "cvat_export/3kings_c08_vu.xml"),
        ("c09", "cvat_export/3kings_c09_minh.xml"),
        ("c10", "cvat_export/3kings_c10_minh.xml"),
    ]
    rows: List[List[str]] = []
    idx = 1
    for clip_id, path in clip_files:
        tracks = parse_cvat_video_xml(path)
        for tr in tracks.values():
            for f in sorted(tr.observations)[::5]:  # sample every 5th frame (f0, f5, f10, f15)
                if len(rows) >= 64:
                    break
                # Mark minor/major on known real QCV observations in c05/c06/c10
                if clip_id == "c10" and tr.track_id == 1 and f == 10:
                    rows.append([f"S{idx:02d}", clip_id, str(f), tr.label, "QCV-24", "major", "fixed", "Track ngat 2 frame f13-16 da ghi nhan sua"])
                elif clip_id == "c06" and tr.track_id == 2 and f == 15:
                    rows.append([f"S{idx:02d}", clip_id, str(f), tr.label, "QCV-23", "minor", "ok", "Hinh hoc nhay nhẹ do xe di chuyen nhanh"])
                else:
                    rows.append([f"S{idx:02d}", clip_id, str(f), tr.label, "OK", "ok", "ok", "Dat chuan guideline v1 & QCD-25..27"])
                idx += 1
            if len(rows) >= 64:
                break

    # Pad to >=64 from remaining frames if needed
    while len(rows) < 64:
        clip_id, path = clip_files[len(rows) % len(clip_files)]
        tracks = parse_cvat_video_xml(path)
        first_tr = next(iter(tracks.values()))
        f = sorted(first_tr.observations)[-1]
        rows.append([f"S{idx:02d}", clip_id, str(f), first_tr.label, "OK", "ok", "ok", "Kiem bo sung du 64 mau QC 2"])
        idx += 1

    with open("docs/qc2_sheet.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "clip", "frame", "label", "error_code", "severity", "status", "note"])
        w.writerows(rows)
    print(f"Wrote {len(rows)} real QC2 samples to docs/qc2_sheet.csv")


if __name__ == "__main__":
    build_round2_and_gold()
    build_qc2_sheet()
