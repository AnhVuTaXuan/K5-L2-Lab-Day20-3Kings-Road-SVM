"""Legacy 10s-video helper. Corrected lab uses code/prepare_dataset.py (20 JPGs)."""

from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List


def build_cut_cmd(
    input_path: str,
    start: str,
    output_path: str,
    duration: int = 10,
    fps: int = 5,
    width: int = 1280,
) -> List[str]:
    """Build the ffmpeg command matching the Lab Day 20 specification."""
    return [
        "ffmpeg",
        "-y",
        "-ss",
        start,
        "-t",
        str(duration),
        "-i",
        input_path,
        "-vf",
        f"fps={fps},scale={width}:-2",
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        "20",
        output_path,
    ]


def build_sheet_cmd(
    input_path: str,
    output_image: str,
    cols: int = 5,
    rows: int = 2,
    tile_width: int = 320,
) -> List[str]:
    """Build ffmpeg command to render a contact sheet from a clip."""
    return [
        "ffmpeg",
        "-y",
        "-i",
        input_path,
        "-vf",
        f"fps=1,scale={tile_width}:-2,tile={cols}x{rows}",
        "-frames:v",
        "1",
        output_image,
    ]


def _ensure_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise RuntimeError(f"Khong tim thay '{name}' trong PATH. Hay cai dat ffmpeg.")


def run_probe(input_path: str) -> None:
    _ensure_tool("ffprobe")
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=width,height,r_frame_rate,nb_frames,duration",
        "-of",
        "default=noprint_wrappers=1",
        input_path,
    ]
    subprocess.run(cmd, check=True)


def run_cut(input_path: str, start: str, output_path: str, duration: int, fps: int, width: int) -> None:
    _ensure_tool("ffmpeg")
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cmd = build_cut_cmd(input_path, start, output_path, duration=duration, fps=fps, width=width)
    subprocess.run(cmd, check=True)


def run_batch(csv_path: str, duration: int, fps: int, width: int) -> None:
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            inp = row["input"].strip()
            start = row["start"].strip()
            out = row["output"].strip()
            print(f"[cut] {inp} ({start}) -> {out}")
            run_cut(inp, start, out, duration=duration, fps=fps, width=width)


def run_sheet(input_path: str, output_image: str) -> None:
    _ensure_tool("ffmpeg")
    Path(output_image).parent.mkdir(parents=True, exist_ok=True)
    cmd = build_sheet_cmd(input_path, output_image)
    subprocess.run(cmd, check=True)


def selftest() -> None:
    cmd = build_cut_cmd("raw.mp4", "00:01:25", "clip_01.mp4")
    assert "fps=5,scale=1280:-2" in cmd
    assert "-an" in cmd and "libx264" in cmd
    sheet_cmd = build_sheet_cmd("clip_01.mp4", "sheet.jpg")
    assert any("tile=5x2" in c for c in sheet_cmd)

    with tempfile.TemporaryDirectory() as tmp:
        csv_file = Path(tmp) / "batch.csv"
        csv_file.write_text("input,start,output\na.mp4,00:00:10,out.mp4\n", encoding="utf-8")
        with open(csv_file, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
            assert len(rows) == 1 and rows[0]["output"] == "out.mp4"
    print("make_clips.py selftest PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare 10s 5fps clips for CVAT video labeling.")
    parser.add_argument("--selftest", action="store_true", help="Run internal self-tests.")
    sub = parser.add_subparsers(dest="cmd")

    p_probe = sub.add_parser("probe", help="Inspect video metadata with ffprobe.")
    p_probe.add_argument("--input", required=True)

    p_cut = sub.add_parser("cut", help="Cut a 10s 5fps 1280px clip.")
    p_cut.add_argument("--input", required=True)
    p_cut.add_argument("--start", required=True, help="Start timestamp (e.g. 00:01:25)")
    p_cut.add_argument("--output", required=True)
    p_cut.add_argument("--duration", type=int, default=10)
    p_cut.add_argument("--fps", type=int, default=5)
    p_cut.add_argument("--width", type=int, default=1280)

    p_batch = sub.add_parser("batch", help="Cut multiple clips from CSV (input,start,output).")
    p_batch.add_argument("--csv", required=True)
    p_batch.add_argument("--duration", type=int, default=10)
    p_batch.add_argument("--fps", type=int, default=5)
    p_batch.add_argument("--width", type=int, default=1280)

    p_sheet = sub.add_parser("sheet", help="Create a 5x2 contact sheet image from a clip.")
    p_sheet.add_argument("--input", required=True)
    p_sheet.add_argument("--output", required=True)

    args = parser.parse_args()
    if args.selftest:
        selftest()
        return 0
    if args.cmd == "probe":
        run_probe(args.input)
    elif args.cmd == "cut":
        run_cut(args.input, args.start, args.output, args.duration, args.fps, args.width)
    elif args.cmd == "batch":
        run_batch(args.csv, args.duration, args.fps, args.width)
    elif args.cmd == "sheet":
        run_sheet(args.input, args.output)
    else:
        parser.print_help()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
