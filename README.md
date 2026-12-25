# Noise Pollution Analysis Project

**[Try the demo](https://mevaserzehoray.com/eco/index.html?lang=en) · [Improved code](https://github.com/mevaser/EcoSilence-Evaluating-Noise-Barriers/tree/engineering/reproducible-measurements) · [Test results](https://github.com/mevaser/EcoSilence-Evaluating-Noise-Barriers/actions/runs/51677419161) · [Original version](https://github.com/mevaser/EcoSilence-Evaluating-Noise-Barriers/tree/0251def5ae9e4c6ab52f23cac1d84092a55c9a12)**

> **Engineering follow-up** — I built a sensor simulator, rejected incomplete readings and added reproducible comparisons with Holm correction.

## Project Overview
This project aims to analyze noise pollution and its impact on wildlife, particularly in environments affected by human activities such as transportation and construction. The research focused on evaluating the effectiveness of different materials in reducing high-frequency traffic noise from highways. A custom-built sensor system connected to an Arduino controller was used to collect and analyze real-time noise data, identifying the most effective sound-absorbing material.

## Objectives
- To understand the impact of continuous and intermittent noise pollution on wildlife behavior and survival.
- To identify a statistically effective and cost-efficient material for reducing noise pollution in areas affected by highway traffic.

## Research Question
**Which readily available material offers the most effective sound absorption for high-frequency traffic noise from highways?**

## Methodology
The project utilized an Arduino controller to sample noise levels at various points between Ruppin Junction and Sharon Junction. The setup included:
- **Control Point:** No noise barrier.
- **Experimental Points:** Three points with noise barriers made from Styrofoam, Cardboard, and Sponge.

### Materials Tested
1. **Styrofoam**
2. **Cardboard**
3. **Sponge**

### Statistical Analysis
- **Friedman Test:** A non-parametric test used to detect differences in treatments across multiple test attempts. It compared the effectiveness of the materials in reducing noise pollution.
- **Paired Wilcoxon Tests:** Conducted between pairs of materials to validate the results of the Friedman Test.

## Key Findings
- **Best Insulator:** Cardboard (Sensor 2) had the lowest average noise levels.
- **Control (Sensor 1):** Had higher average noise levels than both Cardboard and Styrofoam.
- **Styrofoam (Sensor 0):** Performed well but was less effective than Cardboard.
- **Sponge (Sensor 3):** Increased noise levels, making it the least effective for insulation.

### Limitations
- **Sensor Calibration:** Potential inaccuracies due to calibration drift; sensors were not calibrated for decibel measurements, which could affect accuracy.
- **Further Research:** Controlled experiments with precise decibel meters are recommended for more accurate data.

## Run the simulator without hardware

Using Python 3.13 in a clean virtual environment:

```sh
git clone --branch engineering/reproducible-measurements https://github.com/mevaser/EcoSilence-Evaluating-Noise-Barriers.git
cd EcoSilence-Evaluating-Noise-Barriers
python -m pip install -r requirements.txt
python -m ecosilence simulate --faults
```

Open the HTML report printed by the command. The original field study is documented below.

## Results
The analysis showed that Cardboard is the most effective material for noise insulation among the tested options, followed by Styrofoam. Sponge was counterproductive, increasing noise levels. The project emphasizes the importance of sensor calibration and suggests that future research should use more accurate measurement tools.

## Presentation
For a detailed visual representation of the project, including methodology, findings, and analysis, view the full presentation on Canva: [Noise Pollution Analysis Presentation](https://docs.google.com/document/d/1t-kqGy8c_D_ZUPttaLC9V96sMvk-oIRRKdkIE3U8umw/edit)

## Future Work
- **Expand Sensor Network:** Add more sensors to cover additional environmental variables and improve data accuracy.
- **Enhanced Processing Algorithms:** Implement advanced algorithms for real-time noise cancellation and deeper noise pattern analysis.
- **Publication:** Explore publishing the research findings in relevant academic or environmental journals.


