"""Count complete four-channel frames, never polling attempts."""

from dataclasses import dataclass
import time
from statistics import mean


@dataclass(frozen=True)
class Frame:
    seq: int
    ms: int
    adc: tuple[int, ...]


def parse(line, legacy=False):
    if len(line) > 80 or not line.endswith(b"\n"):
        raise ValueError("incomplete frame")
    parts = line.removesuffix(b"\n").removesuffix(b"\r").split(b",")
    if len(parts) != (4 if legacy else 6) or not all(x.isdigit() for x in parts):
        raise ValueError("invalid fields")
    values = tuple(map(int, parts))
    if max(values[-4:]) > 1023 or max(values) > 0xFFFFFFFF:
        raise ValueError("out of range")
    return values


def collect(lines, count, *, legacy=False, timeout=30, clock=time.monotonic):
    if count < 1 or not 0 < timeout <= 3600:
        raise ValueError("invalid capture limits")
    start = clock()
    frames = []
    log = dict(empty=0, invalid=0, out_of_order=0, missing=None if legacy else 0)
    for line in lines:
        elapsed = clock() - start
        if elapsed >= timeout:
            raise TimeoutError(f"Only {len(frames)}/{count} valid frames. {log}")
        if not line:
            log["empty"] += 1
            continue
        try:
            values = parse(line, legacy)
        except ValueError:
            log["invalid"] += 1
            continue
        seq, ms = (len(frames), int(elapsed * 1000)) if legacy else values[:2]
        if frames and not legacy:
            last = frames[-1]
            if seq <= last.seq or ms <= last.ms:
                log["out_of_order"] += 1
                continue
            log["missing"] += seq - last.seq - 1
        frames.append(Frame(seq, ms, values[-4:]))
        if len(frames) == count:
            return frames, log
    raise EOFError(f"Only {len(frames)}/{count} valid frames. {log}")


def summarize(frames, width):
    if width < 1 or not frames or len(frames) % width:
        raise ValueError("partial window")
    return [
        tuple(mean(col) for col in zip(*(f.adc for f in frames[i : i + width])))
        for i in range(0, len(frames), width)
    ]
