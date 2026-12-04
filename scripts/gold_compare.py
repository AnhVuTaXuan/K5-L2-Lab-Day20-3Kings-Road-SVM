"""Compare annotator exports against team-gold and evaluate Release/Hold/Rework decision."""

from __future__ import annotations

import argparse
import csv
import sys
import tempfile
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cvat_common import parse_cvat_video_xml  # noqa: E402
from iaa_video import compare_pair  # noqa: E402


def evaluate_qc_decision(qc_csv_path: str | Path) -> Dict[str, object]:
    """Apply Day 20 Release / Hold / Rework rules from qc2_sheet.csv."""
    sample_count = 0
    critical = 0
    major = 0
    minor = 0
    pending = 0

    with open(qc_csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            lbl_id = (row.get("sample_id") or "").strip()
            if not lbl_id:
                continue
            is_data = (row.get("error_code") or "").strip().startswith("QCD-")
            if not is_data:
                sample_count += 1
            sev = (row.get("severity") or "").strip().lower()
            status = (row.get("status") or "").strip().lower()
            missing_source = (row.get("error_code") or "").strip() == "QCD-25" and status in ("missing_source", "missing_info", "pending", "hold")
            if status in ("pending", "hold", "cho_duyet") or missing_source:
                pending += 1
            if missing_source:
                continue
            if sev in ("critical", "nang"):
                critical += 1
            elif sev in ("major", "chinh"):
                major += 1
            elif sev in ("minor", "nhe"):
                minor += 1

    major_pct = (major / sample_count * 100.0) if sample_count > 0 else 0.0

    if sample_count < 60:
        decision = "HOLD"
        reason = f"Mau kiem moi co {sample_count} nhan (< 60 nhan toi thieu), can kiem them."
    elif critical >= 1:
        decision = "REWORK"
        reason = f"Co {critical} loi nang (critical >= 1)."
    elif major_pct > 5.0:
        decision = "REWORK"
        reason = f"Ti le loi chinh {major_pct:.1f}% > 5.0%."
    elif pending > 0:
        decision = "HOLD"
        reason = f"Con {pending} ca mo ho cho quyet dinh duyet."
    else:
        decision = "RELEASE"
        reason = f"Mau {sample_count} nhan (>= 60), 0 loi nang, loi chinh {major_pct:.1f}% (<= 5%)."

    return {
        "sample_count": sample_count,
        "critical": critical,
        "major": major,
        "minor": minor,
        "major_pct": major_pct,
        "pending": pending,
        "decision": decision,
        "reason": reason,
    }


def selftest() -> None:
    gold_xml = """<annotations><version>1.1</version>
      <track id="0" label="traffic_sign"><box frame="0" outside="0" occluded="0" keyframe="1" xtl="10" ytl="10" xbr="50" ybr="50"><attribute name="group">warning</attribute></box></track>
    </annotations>"""
    with tempfile.TemporaryDirectory() as tmp:
        g_path = Path(tmp) / "gold.xml"
        g_path.write_text(gold_xml, encoding="utf-8")
        res_gold = compare_pair(parse_cvat_video_xml(g_path), parse_cvat_video_xml(g_path))
        assert abs(float(res_gold["overall_f1"]) - 1.0) < 1e-6

        qc_path = Path(tmp) / "qc.csv"
        lines = ["sample_id,clip,frame,label,error_code,severity,status,note"]
        for i in range(60):
            sev = "major" if i < 2 else "ok"
            lines.append(f"s{i},clip_02,{i},lane,QC1-01,{sev},ok,")
        qc_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        dec = evaluate_qc_decision(qc_path)
        assert dec["decision"] == "RELEASE", dec
    print("gold_compare.py selftest PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare annotators vs team-gold and compute QC decision.")
    parser.add_argument("--gold", help="team-gold CVAT video 1.1 XML.")
    parser.add_argument("--files", nargs="+", help="Annotator XML files to compare against gold.")
    parser.add_argument("--qc", help="Path to qc2_sheet.csv.")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        selftest()
        return 0

    if args.gold and args.files:
        gold_tracks = parse_cvat_video_xml(args.gold)
        print("## Gold Comparison (vs team-gold)")
        for p in args.files:
            res = compare_pair(gold_tracks, parse_cvat_video_xml(p))
            print(f"- `{Path(p).stem}`: F1={res['overall_f1']:.3f}, ID_switch={res['id_switches']}")

    if args.qc:
        dec = evaluate_qc_decision(args.qc)
        print("\n## Memo Quyet Dinh (Draft)")
        print("Nhóm: 3Kings   Guideline: v1   Ngày: 2026-12-04")
        print(
            f"Mẫu kiểm: {dec['sample_count']} nhãn · lỗi nặng: {dec['critical']} "
            f"· lỗi chính: {dec['major_pct']:.1f}% ({dec['major']}) · lỗi nhẹ: {dec['minor']}"
        )
        print(f"Quyết định: {dec['decision']} — lý do: {dec['reason']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
