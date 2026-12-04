"""Compute video IAA metrics: IoU F1, polyline deviation, Cohen's kappa, ID switches, and flicker."""

from __future__ import annotations

import argparse
import itertools
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_common import (  # noqa: E402
    ShapeObs,
    Track,
    cohens_kappa,
    get_frames_map,
    hungarian_max_weight,
    parse_cvat_video_xml,
    polyline_row_deviation,
    shape_iou,
)


def count_flickers(tracks: Dict[int, Track]) -> Tuple[int, int]:
    """Count total attribute transitions on consecutive active frames across all tracks."""
    transitions = 0
    steps = 0
    for tr in tracks.values():
        frames = sorted(tr.observations)
        for i in range(1, len(frames)):
            if frames[i] - frames[i - 1] != 1:
                continue
            steps += 1
            if tr.observations[frames[i]].attrs != tr.observations[frames[i - 1]].attrs:
                transitions += 1
    return transitions, steps


def compare_pair(
    tracks_a: Dict[int, Track],
    tracks_b: Dict[int, Track],
    iou_thresh: float = 0.5,
    poly_max_px: float = 50.0,
    frame_step: int = 1,
) -> Dict[str, object]:
    """Compute pairwise IAA metrics between two annotators on the same clip."""
    fa = get_frames_map(tracks_a)
    fb = get_frames_map(tracks_b)
    all_frames = sorted(set(fa) | set(fb))
    if frame_step > 1:
        all_frames = [f for f in all_frames if f % frame_step == 0]

    tp_by_cls: Dict[str, int] = defaultdict(int)
    cnt_a_cls: Dict[str, int] = defaultdict(int)
    cnt_b_cls: Dict[str, int] = defaultdict(int)
    poly_devs: Dict[str, List[float]] = defaultdict(list)
    attr_pairs: Dict[Tuple[str, str], List[Tuple[str, str]]] = defaultdict(list)

    # Track ID mapping consistency across frames: (label, tid_a) -> last matched tid_b
    last_match_b: Dict[Tuple[str, int], int] = {}
    id_switches = 0

    for f in all_frames:
        obs_a = fa.get(f, [])
        obs_b = fb.get(f, [])
        labels = sorted({o.label for o in obs_a} | {o.label for o in obs_b})

        for lbl in labels:
            la = [o for o in obs_a if o.label == lbl]
            lb = [o for o in obs_b if o.label == lbl]
            cnt_a_cls[lbl] += len(la)
            cnt_b_cls[lbl] += len(lb)
            if not la or not lb:
                continue

            is_poly = la[0].shape_type == "polyline" and lb[0].shape_type == "polyline"
            weights: List[List[float]] = []
            raw_vals: Dict[Tuple[int, int], float] = {}

            for i, oa in enumerate(la):
                row: List[float] = []
                for j, ob in enumerate(lb):
                    if is_poly:
                        dev = polyline_row_deviation(oa.points, ob.points)
                        if dev is not None and dev <= poly_max_px:
                            w = max(0.0, 1.0 - dev / poly_max_px)
                            raw_vals[(i, j)] = dev
                        else:
                            w = 0.0
                        row.append(w)
                    else:
                        iou = shape_iou(oa, ob)
                        raw_vals[(i, j)] = iou
                        row.append(iou if iou >= iou_thresh else 0.0)
                weights.append(row)

            matched = hungarian_max_weight(weights)
            for i, j in matched:
                if weights[i][j] <= 0.0:
                    continue
                tp_by_cls[lbl] += 1
                oa, ob = la[i], lb[j]
                if is_poly:
                    poly_devs[lbl].append(raw_vals[(i, j)])

                key_tid = (lbl, oa.track_id)
                if key_tid in last_match_b and last_match_b[key_tid] != ob.track_id:
                    id_switches += 1
                last_match_b[key_tid] = ob.track_id

                for k in set(oa.attrs) & set(ob.attrs):
                    attr_pairs[(lbl, k)].append((oa.attrs[k], ob.attrs[k]))

    class_metrics: Dict[str, Dict[str, float]] = {}
    all_tp = sum(tp_by_cls.values())
    all_a = sum(cnt_a_cls.values())
    all_b = sum(cnt_b_cls.values())

    for lbl in sorted(set(cnt_a_cls) | set(cnt_b_cls)):
        tp = tp_by_cls[lbl]
        na = cnt_a_cls[lbl]
        nb = cnt_b_cls[lbl]
        prec = tp / nb if nb > 0 else 0.0
        rec = tp / na if na > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        class_metrics[lbl] = {"precision": prec, "recall": rec, "f1": f1, "tp": tp, "n_a": na, "n_b": nb}

    overall_p = all_tp / all_b if all_b > 0 else 0.0
    overall_r = all_tp / all_a if all_a > 0 else 0.0
    overall_f1 = (2 * overall_p * overall_r / (overall_p + overall_r)) if (overall_p + overall_r) > 0 else 0.0

    kappas: Dict[str, Optional[float]] = {}
    for (lbl, attr), pairs in sorted(attr_pairs.items()):
        kappas[f"{lbl}.{attr}"] = cohens_kappa(pairs)

    poly_mean = {
        lbl: (sum(devs) / len(devs)) for lbl, devs in sorted(poly_devs.items()) if devs
    }

    return {
        "overall_f1": overall_f1,
        "overall_precision": overall_p,
        "overall_recall": overall_r,
        "class_metrics": class_metrics,
        "poly_mean_px": poly_mean,
        "kappas": kappas,
        "id_switches": id_switches,
    }


def selftest() -> None:
    xml_a = """<annotations><version>1.1</version>
      <track id="0" label="traffic_light">
        <box frame="0" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">red</attribute></box>
        <box frame="1" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">green</attribute></box>
        <box frame="2" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">red</attribute></box>
      </track>
      <track id="1" label="lane">
        <polyline frame="0" outside="0" occluded="0" keyframe="1" points="100,100;100,200"><attribute name="style">solid</attribute></polyline>
      </track>
    </annotations>"""
    xml_b = """<annotations><version>1.1</version>
      <track id="10" label="traffic_light">
        <box frame="0" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">red</attribute></box>
        <box frame="1" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">green</attribute></box>
        <box frame="2" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="30" ybr="50"><attribute name="color">green</attribute></box>
      </track>
      <track id="11" label="lane">
        <polyline frame="0" outside="0" occluded="0" keyframe="1" points="103,100;103,200"><attribute name="style">solid</attribute></polyline>
      </track>
    </annotations>"""
    with tempfile.TemporaryDirectory() as tmp:
        pa = Path(tmp) / "a.xml"
        pb = Path(tmp) / "b.xml"
        pa.write_text(xml_a, encoding="utf-8")
        pb.write_text(xml_b, encoding="utf-8")
        ta = parse_cvat_video_xml(pa)
        tb = parse_cvat_video_xml(pb)
        res = compare_pair(ta, tb)
        assert abs(float(res["overall_f1"]) - 1.0) < 1e-6, res
        assert abs(float(res["poly_mean_px"]["lane"]) - 3.0) < 1e-6, res
        fl, _ = count_flickers(ta)
        assert fl == 2, fl
    print("iaa_video.py selftest PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute IAA metrics across CVAT video 1.1 XML files.")
    parser.add_argument("--files", nargs="+", help="List of CVAT XML files (2 or more).")
    parser.add_argument("--iou", type=float, default=0.5)
    parser.add_argument("--step", type=int, default=1, help="Frame sampling step (default 1 = all frames).")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        selftest()
        return 0
    if not args.files or len(args.files) < 2:
        parser.print_help()
        return 1

    loaded = [(Path(p).stem, parse_cvat_video_xml(p)) for p in args.files]
    print("# IAA Video Report\n")

    print("## Flicker per Annotator")
    for name, trs in loaded:
        fl, steps = count_flickers(trs)
        rate = fl / steps if steps > 0 else 0.0
        print(f"- `{name}`: {fl} transitions / {steps} consecutive frame steps (rate={rate:.3f})")

    print("\n## Pairwise Agreement")
    f1_list: List[float] = []
    for (na, ta), (nb, tb) in itertools.combinations(loaded, 2):
        res = compare_pair(ta, tb, iou_thresh=args.iou, frame_step=args.step)
        f1_list.append(float(res["overall_f1"]))
        print(f"\n### {na} vs {nb}")
        print(f"- **Overall F1**: {res['overall_f1']:.3f} (P={res['overall_precision']:.3f}, R={res['overall_recall']:.3f})")
        print(f"- **ID switches**: {res['id_switches']}")
        for lbl, m in res["class_metrics"].items():  # type: ignore[union-attr]
            print(f"  - `{lbl}`: F1={m['f1']:.3f} (P={m['precision']:.3f}, R={m['recall']:.3f})")
        for lbl, dev in res["poly_mean_px"].items():  # type: ignore[union-attr]
            print(f"  - Polyline dev `{lbl}`: {dev:.2f} px (target <= 5.0 px)")
        for attr_key, kap in res["kappas"].items():  # type: ignore[union-attr]
            kap_s = f"{kap:.3f}" if kap is not None else "N/A"
            print(f"  - Kappa `{attr_key}`: {kap_s}")

    if f1_list:
        print(f"\n**Mean Pairwise F1**: {sum(f1_list) / len(f1_list):.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
