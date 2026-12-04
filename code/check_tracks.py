"""Automated checks for video QA rules QCV-21..24 on a CVAT Video 1.1 XML file."""

from __future__ import annotations

import argparse
import math
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_common import ShapeObs, Track, parse_cvat_video_xml  # noqa: E402


def _center(obs: ShapeObs) -> Tuple[float, float]:
    if obs.bbox is not None:
        return ((obs.bbox[0] + obs.bbox[2]) / 2.0, (obs.bbox[1] + obs.bbox[3]) / 2.0)
    return (0.0, 0.0)


def check_file(
    tracks: Dict[int, Track],
    jump_px: float = 10.0,
    total_frames: int = 20,
    width: int = 1280,
    height: int = 720,
) -> List[Dict[str, object]]:
    """Run automated QCV-21..24 heuristic checks and return list of findings."""
    findings: List[Dict[str, object]] = []

    # QCV-21: Potential track split (same label ending at t and starting at t+1 nearby)
    all_tracks = list(tracks.values())
    for i, t1 in enumerate(all_tracks):
        f1_max = max(t1.observations)
        o1 = t1.observations[f1_max]
        c1 = _center(o1)
        for t2 in all_tracks[i + 1 :]:
            if t1.label != t2.label:
                continue
            f2_min = min(t2.observations)
            if 1 <= f2_min - f1_max <= 3:
                c2 = _center(t2.observations[f2_min])
                dist = math.hypot(c1[0] - c2[0], c1[1] - c2[1])
                if dist < 40.0:
                    findings.append(
                        {
                            "code": "QCV-21",
                            "severity": "major",
                            "track_id": f"{t1.track_id}->{t2.track_id}",
                            "frame": f"{f1_max}->{f2_min}",
                            "detail": f"Nghi ngo ID switch cung lop '{t1.label}' (khoang cach {dist:.1f}px).",
                        }
                    )

    for tr in all_tracks:
        frames = sorted(tr.observations)
        # QCV-22: Flicker (A -> B -> A within <= 3 frames)
        for idx in range(len(frames) - 2):
            f0, f1, f2 = frames[idx], frames[idx + 1], frames[idx + 2]
            if f2 - f0 <= 3:
                a0 = tr.observations[f0].attrs
                a1 = tr.observations[f1].attrs
                a2 = tr.observations[f2].attrs
                if a0 == a2 and a0 != a1:
                    findings.append(
                        {
                            "code": "QCV-22",
                            "severity": "major",
                            "track_id": tr.track_id,
                            "frame": f"{f0}-{f2}",
                            "detail": f"Flicker thuoc tinh tren '{tr.label}': {a0} -> {a1} -> {a2}.",
                        }
                    )

        # QCV-23: Geometry jump > 10px on consecutive frames
        for idx in range(1, len(frames)):
            fp, fn = frames[idx - 1], frames[idx]
            if fn - fp != 1:
                continue
            cp = _center(tr.observations[fp])
            cn = _center(tr.observations[fn])
            dist = math.hypot(cn[0] - cp[0], cn[1] - cp[1])
            if dist > jump_px:
                findings.append(
                    {
                        "code": "QCV-23",
                        "severity": "minor",
                        "track_id": tr.track_id,
                        "frame": fn,
                        "detail": f"Hinh hoc nhay {dist:.1f}px (> {jump_px}px) tu f{fp} sang f{fn}.",
                    }
                )

        # QCV-24: Track gap without occluded or sudden mid-frame disappearance
        for idx in range(1, len(frames)):
            fp, fn = frames[idx - 1], frames[idx]
            if fn - fp > 1:
                findings.append(
                    {
                        "code": "QCV-24",
                        "severity": "major",
                        "track_id": tr.track_id,
                        "frame": f"{fp}-{fn}",
                        "detail": f"Track bi ngat quang {fn - fp - 1} frame; kiem tra dung occluded hay outside.",
                    }
                )
        f_last = frames[-1]
        if f_last < total_frames - 1:
            bbox = tr.observations[f_last].bbox
            if bbox is not None:
                xtl, ytl, xbr, ybr = bbox
                near_edge = xtl < 20 or ytl < 20 or xbr > width - 20 or ybr > height - 20
                if not near_edge and not tr.observations[f_last].occluded:
                    findings.append(
                        {
                            "code": "QCV-24",
                            "severity": "major",
                            "track_id": tr.track_id,
                            "frame": f_last,
                            "detail": f"Track ket thuc giua khung hinh tai f{f_last} khong danh dau occluded.",
                        }
                    )

    return findings


def selftest() -> None:
    xml_data = """<annotations><version>1.1</version>
      <track id="0" label="traffic_light">
        <box frame="0" outside="0" occluded="0" keyframe="1" xtl="500" ytl="200" xbr="520" ybr="250"><attribute name="color">red</attribute></box>
        <box frame="1" outside="0" occluded="0" keyframe="1" xtl="500" ytl="200" xbr="520" ybr="250"><attribute name="color">green</attribute></box>
        <box frame="2" outside="0" occluded="0" keyframe="1" xtl="530" ytl="200" xbr="550" ybr="250"><attribute name="color">red</attribute></box>
      </track>
    </annotations>"""
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "test.xml"
        p.write_text(xml_data, encoding="utf-8")
        res = check_file(parse_cvat_video_xml(p))
        codes = {r["code"] for r in res}
        assert "QCV-22" in codes, res
        assert "QCV-23" in codes, res
        assert "QCV-24" in codes, res
    print("check_tracks.py selftest PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check QCV-21..24 video QA rules on CVAT XML.")
    parser.add_argument("--file", help="CVAT video 1.1 XML file.")
    parser.add_argument("--jump-px", type=float, default=10.0)
    parser.add_argument("--frames", type=int, default=20)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        selftest()
        return 0
    if not args.file:
        parser.print_help()
        return 1

    findings = check_file(parse_cvat_video_xml(args.file), jump_px=args.jump_px, total_frames=args.frames)
    print(f"# QCV-21..24 Auto Check: {Path(args.file).name} ({len(findings)} warnings)")
    for item in findings:
        print(f"- [{item['code']} | {item['severity']}] track={item['track_id']} frame={item['frame']}: {item['detail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
