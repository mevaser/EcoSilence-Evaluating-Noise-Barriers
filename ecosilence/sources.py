import csv
from contextlib import contextmanager
from pathlib import Path
import random
import time


def slide():
    path = Path(__file__).parent / "slide10.csv"
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.reader(source))
    if rows[0] != ["sample", *(f"sensor_{i}_max" for i in range(4))] or len(rows) != 16:
        raise ValueError("expected slide 10 peak table")
    if [int(row[0]) for row in rows[1:]] != list(range(1, 16)):
        raise ValueError("invalid round order")
    return [tuple(map(int, row[1:])) for row in rows[1:]]


@contextmanager
def hardware(port):
    import serial

    with serial.Serial(port, 9600, timeout=0.25) as device:
        time.sleep(2)
        device.reset_input_buffer()
        yield serial_lines(device)


def serial_lines(device):
    # Discard the rest of any truncated line before parsing another frame.
    partial = False
    while True:
        line = device.read_until(b"\n", size=81)
        if not line:
            yield b""
            continue
        discarded = partial
        partial = not line.endswith(b"\n")
        yield b"" if discarded else line


def simulate(count, seed=42, drift=0, faults=False):
    """Synthetic shared traffic pulses with channel noise. No material mapping."""
    rng = random.Random(seed)
    for i in range(count):
        pulse = 160 + 90 * (i % 23 < 5) + rng.randrange(-15, 16)
        channels = [pulse + delta + rng.randrange(-20, 21) for delta in (0, 9, 16, -4)]
        channels[2] += round(drift * i / max(1, count - 1))
        adc = [min(1023, max(0, v)) for v in channels]
        if faults and i % 13 == 5:
            yield b""
            yield b"0,0,900,77,bad,42\n"
        seq = i + (i // 19 if faults else 0)
        yield (",".join(map(str, [seq, seq * 100, *adc])) + "\n").encode("ascii")
