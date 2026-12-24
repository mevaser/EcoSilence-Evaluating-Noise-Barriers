"""Offline unless the user explicitly selects the serial port."""

import argparse
from pathlib import Path
from .capture import collect, summarize
from .sources import hardware, simulate, slide
from .analysis import analyze
from .report import export


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in ["simulate", "replay", "live", "slide"]:
        cmd = sub.add_parser(mode)
        cmd.add_argument("--out", type=Path)
        cmd.add_argument(
            "--note",
            default="",
            help="Setup, firmware, location and sensor mapping for this run",
        )
        if mode == "slide":
            continue
        cmd.add_argument("--width", type=int, default=10)
        if mode == "replay":
            cmd.add_argument("--file", type=Path, required=True)
            continue
        cmd.add_argument("--windows", type=int, default=8)
        if mode == "simulate":
            cmd.add_argument("--seed", type=int, default=42)
            cmd.add_argument("--drift", type=int, default=0)
            cmd.add_argument("--faults", action="store_true")
        if mode == "live":
            cmd.add_argument("--port", required=True)
            cmd.add_argument("--legacy", action="store_true")
            cmd.add_argument("--timeout", type=float, default=30)
    a = parser.parse_args(argv)
    frames = []
    quality = None
    report = dict(
        source=a.mode, note=a.note, metric="mean", units="ADC", calibration="unverified"
    )
    if a.mode == "slide":
        rows = slide()
        report.update(metric="peak", source="Presentation slide 10", clock="unknown")
    else:
        if not 1 <= a.width <= 1000:
            parser.error("width must be 1–1000")
        report.update(width=a.width, clock="sequence and elapsed ms")
        if a.mode == "replay":
            with a.file.open("rb") as f:
                if f.readline().strip() != b"seq,ms,A0,A1,A2,A3":
                    raise ValueError("wrong frame header")
                lines = f.readlines(8_000_000)
            if not 2 * a.width <= len(lines) <= 64 * a.width:
                raise ValueError("expected 2–64 windows")
            frames, quality = collect(lines, len(lines), timeout=60)
            report.update(input=a.file.name, clock="as recorded in source CSV")
        else:
            if not 2 <= a.windows <= 64:
                parser.error("windows must be 2–64")
            count = a.windows * a.width
            if a.mode == "simulate":
                frames, quality = collect(
                    simulate(count, a.seed, a.drift, a.faults), count
                )
                report.update(
                    seed=a.seed,
                    drift=a.drift,
                    faults=a.faults,
                    source="Synthetic simulation",
                )
            else:
                with hardware(a.port) as device:
                    frames, quality = collect(
                        device, count, legacy=a.legacy, timeout=a.timeout
                    )
                report.update(
                    legacy=a.legacy,
                    clock="host arrival ms" if a.legacy else "board millis",
                )
        rows = summarize(frames, a.width)
        report["window_spans_ms"] = [
            frames[i + a.width - 1].ms - frames[i].ms
            for i in range(0, len(frames), a.width)
        ]
    report.update(
        frames=len(frames), windows=len(rows), quality=quality, analysis=analyze(rows)
    )
    print(export(a.out, report, frames, rows) / "index.html")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, EOFError, OSError) as exc:
        raise SystemExit(str(exc))
