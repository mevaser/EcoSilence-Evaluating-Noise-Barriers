# EcoSilence · Four sensors, one road

[Interactive field study](https://mevaserzehoray.com/eco/index.html?lang=en) · [Original submission](https://github.com/mevaser/EcoSilence-Evaluating-Noise-Barriers/tree/0251def5ae9e4c6ab52f23cac1d84092a55c9a12) · [Automated checks](.github/workflows/verify.yml)

Which everyday materials could shield wildlife from roadside noise? At Ruppin Academic Center, **Mevaser Zehoray, Almog Zinger and Agam Levi** compared cardboard, styrofoam and sponge against an open control under the supervision of Dr. Zohar Barnett-Itzhaki.

[![Arduino and four sensing positions with experimental barriers](docs/setup.jpg)](https://mevaserzehoray.com/eco/index.html?lang=en)

## Try the engineering follow-up

Run this branch locally with Python 3.13 in a fresh virtual environment. The simulator and historical replay need no hardware, keys or cloud accounts.

```sh
python -m pip install -r requirements.txt
python -m ecosilence simulate --seed 42 --faults --out runs/demo
python -m ecosilence replay --file runs/demo/frames.csv --out runs/replay
python -m ecosilence slide --out runs/peaks
python -m unittest discover -s tests -v
```

Open **runs/demo/index.html** in a browser. Compare the channel averages, view the paired tests, then expand the table and capture metadata. Each command writes to a new directory. Omit `--out` for a UTC-stamped run.

With the settings above, six malformed lines are discarded, four missing sequence numbers are detected and **80 valid frames form eight windows**. Replay reads the accepted frames, so its quality counters describe the replay itself. Try `--drift 50` to gradually add 50 ADC counts to channel 2.

## How it works

```mermaid
flowchart LR
    A[Arduino] --> C[Frame validation]
    B[Seeded simulator] --> C
    C --> D[Accepted frames CSV]
    D --> E[Window means]
    E --> F[Paired analysis]
    G[Slide 10 peaks] --> F
    F --> H[JSON and offline HTML]
```

| Decision | Reason |
| --- | --- |
| [Validate four channels together](ecosilence/capture.py) | A failed field must never leave other channels with extra observations. |
| [Count valid frames](ecosilence/sources.py) | An empty serial queue says nothing about elapsed sampling time. Ten accepted frames can span longer than expected. |
| [Check sequence and clock](firmware/EcoSilence/EcoSilence.ino) | Gaps remain visible. Repeated or backward frames are rejected. Restart capture after a board reset or clock rollover. |
| [Separate inference from display](ecosilence/analysis.py) | The report derives decisions from adjusted p-values. Channel labels remain independent of uncertain material assignments. |

## What did the measurements show?

The original team report identified cardboard as the most promising barrier. This branch replays the [15 rounds of channel peaks transcribed from slide 10](ecosilence/slide10.csv). The submission script aggregates eight means per channel. The raw trace connecting those summaries to the presentation is unavailable.

| Channel | Mean of 15 peaks · ADC counts |
| --- | ---: |
| 0 | 145.60 |
| 1 | 155.67 |
| 2 | 160.07 |
| 3 | 142.27 |

The tie-corrected Friedman statistic is 10.9796 (approximate p = 0.01184). Only channels **2 and 3** pass the 0.05 threshold after Holm adjustment across all six pairs. Channel 2 was higher in 14 of 15 rounds, with a median paired difference of 14 counts. Raw p = 0.000244, adjusted p = 0.001465.

These exploratory comparisons depend on independent rounds. Repeated traffic events, position and sensor drift may affect the readings. The peak table alone cannot establish material ranking, decibel reduction, frequency response or wildlife outcomes. A repeat experiment should calibrate the sensors together, rotate locations and barriers, and record the mapping for every block.

## Capture with a board

The [new sketch](firmware/EcoSilence/EcoSilence.ino) targets the Arduino Uno with 10-bit analog inputs A0–A3, read sequentially at a nominal 100 ms interval. The serial format at 9600 baud is `sequence,millis,A0,A1,A2,A3`. Compile with Arduino AVR Boards 1.8.6. Upload manually only to a suitable test board.

```sh
arduino-cli compile --fqbn arduino:avr:uno firmware/EcoSilence
python -m ecosilence live --port COM3 --timeout 30 --note "Bench test, Uno, independent calibration pending"
```

Replace COM3 with the actual port. For the original four-column firmware use `--legacy`. Legacy sequence numbers and timestamps are generated at the host. Frame loss before arrival cannot be reconstructed. Use `--windows` (2–64) and `--width` (1–1000) to set the run size, and increase the timeout accordingly. The input buffer is cleared after a two-second startup wait. Incomplete acquisitions fail without generating a success report.

Each complete capture writes frames.csv, windows.csv, report.json and index.html. Peak replay omits frames.csv. Keep local outputs private if notes identify people or locations. The original root-level Python and C++ files are archived unchanged. Use the module commands above for all new runs.
