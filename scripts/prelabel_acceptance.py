"""Evaluate pre-label track acceptance (accept / edit / delete / missed) against edited CVAT XML."""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_common import (  # noqa: E402
    Track,
    hungarian_max_weight,
    parse_cvat_video_xml,
    polyline_row_deviation,
    shape_iou,
)


def _track_similarity(t_pre: Track, t_ed: Track) -> Tuple[float, bool]:
    """Return (avg_score in [0,1], exact_match_flag) across overlapping frames."""
    if t_pre.label != t_ed.label or t_pre.shape_type != t_ed.shape_type:
        return 0.0, False
    common_frames = sorted(set(t_pre.observations) & set(t_ed.observations))
    if not common_frames:
        return 0.0, False

    scores: List[float] = []
    exact = set(t_pre.observations) == set(t_ed.observations)

    for f in common_frames:
        o1 = t_pre.observations[f]
        o2 = t_ed.observations[f]
        if o1.attrs != o2.attrs:
            exact = False
        if o1.shape_type == "polyline":
            dev = polyline_row_deviation(o1.points, o2.points)
            if dev is None:
                scores.append(0.0)
                exact = False
            else:
                scores.append(max(0.0, 1.0 - dev / 50.0))
                if dev > 2.0:
                    exact = False
        else:
            iou = shape_iou(o1, o2)
            scores.append(iou)
            if iou < 0.95:
                exact = False

    avg_score = sum(scores) / len(scores)
    return avg_score, exact


def evaluate_prelabel(
    pre_tracks: Dict[int, Track],
    ed_tracks: Dict[int, Track],
    max_tracks: int = 0,
) -> Dict[str, object]:
    """Compute accept, edit, delete, and missed counts on pre-labeled tracks."""
    pre_ids = sorted(pre_tracks)
    if max_tracks > 0:
        pre_ids = pre_ids[:max_tracks]
    sub_pre = [pre_tracks[i] for i in pre_ids]
    ed_list = [ed_tracks[i] for i in sorted(ed_tracks)]

    weights: List[List[float]] = []
    exact_flags: Dict[Tuple[int, int], bool] = {}
    for i, tp in enumerate(sub_pre):
        row: List[float] = []
        for j, te in enumerate(ed_list):
            sc, ex = _track_similarity(tp, te)
            row.append(sc if sc >= 0.4 else 0.0)
            exact_flags[(i, j)] = ex
        weights.append(row)

    matched = hungarian_max_weight(weights)
    matched_pre = set()
    matched_ed = set()
    accept = 0
    edit = 0

    for i, j in matched:
        if weights[i][j] >= 0.4:
            matched_pre.add(i)
            matched_ed.add(j)
            if exact_flags[(i, j)]:
                accept += 1
            else:
                edit += 1

    delete = len(sub_pre) - len(matched_pre)
    missed = len(ed_list) - len(matched_ed) if max_tracks == 0 else max(0, len(ed_list) - len(matched_ed))

    return {
        "pre_total": len(sub_pre),
        "edited_total": len(ed_list),
        "accept": accept,
        "edit": edit,
        "delete": delete,
        "missed": missed,
    }


def selftest() -> None:
    pre_xml = """<annotations><version>1.1</version>
      <track id="0" label="traffic_light"><box frame="0" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">red</attribute></box></track>
      <track id="1" label="traffic_sign"><box frame="0" outside="0" occluded="0" keyframe="1" xtl="100" ytl="10" xbr="140" ybr="50"><attribute name="group">prohibitory</attribute></box></track>
      <track id="2" label="traffic_sign"><box frame="0" outside="0" occluded="0" keyframe="1" xtl="200" ytl="10" xbr="240" ybr="50"><attribute name="group">warning</attribute></box></track>
    </annotations>"""
    ed_xml = """<annotations><version>1.1</version>
      <track id="0" label="traffic_light"><box frame="0" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">red</attribute></box></track>
      <track id="1" label="traffic_sign"><box frame="0" outside="0" occluded="0" keyframe="1" xtl="105" ytl="12" xbr="145" ybr="52"><attribute name="group">prohibitory</attribute></box></track>
      <track id="3" label="lane"><polyline frame="0" outside="0" occluded="0" keyframe="1" points="10,400;20,300"><attribute name="style">solid</attribute></polyline></track>
    </annotations>"""
    with tempfile.TemporaryDirectory() as tmp:
        p1 = Path(tmp) / "pre.xml"
        p2 = Path(tmp) / "ed.xml"
        p1.write_text(pre_xml, encoding="utf-8")
        p2.write_text(ed_xml, encoding="utf-8")
        res = evaluate_prelabel(parse_cvat_video_xml(p1), parse_cvat_video_xml(p2))
        assert res["accept"] == 1, res
        assert res["edit"] == 1, res
        assert res["delete"] == 1, res
        assert res["missed"] == 1, res
    print("prelabel_acceptance.py selftest PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure pre-label accept/edit/delete/missed.")
    parser.add_argument("--pre", help="Pre-label CVAT video 1.1 XML")
    parser.add_argument("--edited", help="Edited CVAT video 1.1 XML")
    parser.add_argument("--max-tracks", type=int, default=0, help="Limit to first N pre-label tracks (e.g. 10).")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        selftest()
        return 0
    if not args.pre or not args.edited:
        parser.print_help()
        return 1

    res = evaluate_prelabel(
        parse_cvat_video_xml(args.pre),
        parse_cvat_video_xml(args.edited),
        max_tracks=args.max_tracks,
    )
    total = max(1, int(res["pre_total"]))
    print("# Pre-label Acceptance Summary")
    print(f"- Pre-label tracks evaluated: {res['pre_total']}")
    print(f"- Edited tracks total: {res['edited_total']}")
    print(f"- Accept: {res['accept']} ({res['accept'] / total:.1%})")
    print(f"- Edit:   {res['edit']} ({res['edit'] / total:.1%})")
    print(f"- Delete: {res['delete']} ({res['delete'] / total:.1%})")
    print(f"- Missed (added manually): {res['missed']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
