"""Measure local RMS around selected audio cues. Requires FFmpeg on PATH."""

import argparse
from array import array
import json
import math
from pathlib import Path
import subprocess
import sys


RATE = 48000
CHANNELS = 2
WINDOWS = {"baseline": (-1.0, -0.8), "before": (-0.18, -0.03), "after": (0.0, 0.18)}


def levels(path, cue):
    # Decode a short stereo excerpt per cue, preserving opposite channel phases.
    frame = round(cue * RATE)
    start = max(0, frame - RATE)
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{start/RATE:.9f}",
           "-i", str(path), "-map", "0:a:0", "-t", "1.2", "-ar", str(RATE),
           "-ac", str(CHANNELS), "-f", "f32le", "-"]
    samples = array("f", subprocess.check_output(cmd))
    if sys.byteorder == "big":
        samples.byteswap()
    result = {}
    for name, (left, right) in WINDOWS.items():
        a = (frame - start + round(left * RATE)) * CHANNELS
        b = (frame - start + round(right * RATE)) * CHANNELS
        power = (sum(v*v for v in samples[a:b]) / (b-a)
                 if 0 <= a < b <= len(samples) else 0)
        result[name] = 10 * math.log10(power) if power > 0 else None
    delta = None
    if result["baseline"] is not None and result["before"] is not None:
        delta = round(result["before"] - result["baseline"], 2)
    return {"cue_s": cue, "rms_dbfs": {k: None if v is None else round(v, 2)
            for k, v in result.items()}, "before_minus_baseline_db": delta}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    parser.add_argument("seconds", type=float, nargs="+")
    args = parser.parse_args()
    if not args.media.is_file() or any(not math.isfinite(t) or t < 0 for t in args.seconds):
        parser.error("Expected a media file and finite, non-negative cue times in seconds.")
    try:
        rows = [levels(args.media.resolve(), t) for t in args.seconds]
    except (OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print(json.dumps(rows, indent=2, allow_nan=False))
