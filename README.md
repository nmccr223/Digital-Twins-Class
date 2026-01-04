# Scenario Calculators

This workspace contains two standalone Python scripts that compute results and generate report-ready charts for your scenarios.

## Files
- `scenario1_battery.py` — Battery performance comparison for two 3.7V 4400mAh options at 0.8A, with ±9% vs ±4% capacity variation. Outputs JSON results and PNG charts.
- `scenario2_production.py` — Production throughput estimates for 1 vs 2 operators tending four CNCs. Outputs JSON results and PNG charts.

## Setup
Ensure Python 3 is installed. Install plotting dependency:

```bash
python -m pip install matplotlib numpy
```

## Usage
Scenario 1 (battery):
```bash
python scenario1_battery.py --load_mA 800 --out_dir outputs
```
This writes:
- `outputs/scenario1_runtime_ranges.png`
- `outputs/scenario1_runtime_distributions.png`

Scenario 2 (production):
```bash
python scenario2_production.py --out_dir outputs
```
This writes:
- `outputs/scenario2_weekly_output.png`
- `outputs/scenario2_operator_time_composition.png`
- `outputs/scenario2_operator_timeline.png`

## Notes
- Scenario 1: Average runtime for both batteries is identical (5.5 h at 0.8A), but the ±4% option is more robust (narrower spread, better worst-case). Charts visualize min/max ranges and simulated distributions.
- Scenario 2: Assumes operator time (changeovers + tool changes) is the bottleneck; cycles run autonomously once started. Shows weekly output for 1 vs 2 operators and where operator time is spent.
