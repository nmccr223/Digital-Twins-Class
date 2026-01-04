#!/usr/bin/env python3
import math
from dataclasses import dataclass
from typing import Tuple
import matplotlib.pyplot as plt
import numpy as np

@dataclass
class BatterySpec:
    name: str
    capacity_mAh: float
    variation_pct: float  # e.g., 0.09 for ±9%
    voltage_V: float = 3.7


def runtime_hours(capacity_mAh: float, load_mA: float) -> float:
    return capacity_mAh / load_mA


def scenario1_compute(load_mA: float = 800.0) -> dict:
    a = BatterySpec("±9%", 4400.0, 0.09)
    b = BatterySpec("±4%", 4400.0, 0.04)

    avgA = runtime_hours(a.capacity_mAh, load_mA)
    avgB = runtime_hours(b.capacity_mAh, load_mA)

    minA = runtime_hours(a.capacity_mAh * (1 - a.variation_pct), load_mA)
    maxA = runtime_hours(a.capacity_mAh * (1 + a.variation_pct), load_mA)
    minB = runtime_hours(b.capacity_mAh * (1 - b.variation_pct), load_mA)
    maxB = runtime_hours(b.capacity_mAh * (1 + b.variation_pct), load_mA)

    # Performance indicator based on worst-case runtime (critical for field deployment)
    performance_A = minA  # Worst-case runtime is the performance metric
    performance_B = minB
    performance_diff_pct = ((performance_B - performance_A) / performance_A) * 100.0

    return {
        "batteryA": {"name": a.name, "avg": avgA, "min": minA, "max": maxA, "spread": maxA - minA, "performance_indicator": performance_A},
        "batteryB": {"name": b.name, "avg": avgB, "min": minB, "max": maxB, "spread": maxB - minB, "performance_indicator": performance_B},
        "avg_diff_hours": avgA - avgB,
        "worst_case_gain_hours_B_over_A": minB - minA,
        "performance_difference_percentage": performance_diff_pct,
    }


def scenario1_plots(load_mA: float = 800.0, out_dir: str = ".") -> None:
    # Create range plots and distribution visuals
    a_var = 0.09
    b_var = 0.04
    cap = 4400.0

    # Range bars (min-max) for each battery
    minA = runtime_hours(cap * (1 - a_var), load_mA)
    maxA = runtime_hours(cap * (1 + a_var), load_mA)
    minB = runtime_hours(cap * (1 - b_var), load_mA)
    maxB = runtime_hours(cap * (1 + b_var), load_mA)
    avg = runtime_hours(cap, load_mA)

    # Performance indicator calculation
    perf_A = minA
    perf_B = minB
    perf_diff_pct = ((perf_B - perf_A) / perf_A) * 100.0

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hlines(y=[0, 1], xmin=[minA, minB], xmax=[maxA, maxB], colors=["tab:red", "tab:blue"], lw=6, label="Runtime range")
    ax.plot([avg, avg], [-0.5, 1.5], "k--", label=f"Average: {avg:.2f} h")
    ax.plot([minA, minB], [0, 1], "ko", markersize=8, label=f"Performance Indicator (worst-case)")
    ax.set_yticks([0, 1])
    ax.set_yticklabels([f"±9% (PI: {perf_A:.2f}h)", f"±4% (PI: {perf_B:.2f}h)"])
    ax.set_xlabel("Runtime (hours)")
    ax.set_title(f"Battery Runtime Range at 0.8A\nPerformance Difference: {perf_diff_pct:.2f}%")
    ax.grid(True, axis="x", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{out_dir}/scenario1_runtime_ranges.png", dpi=200)
    plt.close(fig)

    # Visualize expected capacity distribution (simple uniform within ± variation)
    n = 2000
    caps_A = cap * (1 + np.random.uniform(-a_var, a_var, size=n))
    caps_B = cap * (1 + np.random.uniform(-b_var, b_var, size=n))
    runtimes_A = caps_A / load_mA
    runtimes_B = caps_B / load_mA

    fig2, ax2 = plt.subplots(figsize=(7, 4))
    ax2.hist(runtimes_A, bins=40, alpha=0.6, label="±9%", color="tab:red")
    ax2.hist(runtimes_B, bins=40, alpha=0.6, label="±4%", color="tab:blue")
    ax2.axvline(avg, color="k", linestyle="--", label=f"Average: {avg:.2f} h")
    ax2.set_xlabel("Runtime (hours)")
    ax2.set_ylabel("Count")
    ax2.set_title("Simulated Runtime Distributions")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    fig2.tight_layout()
    fig2.savefig(f"{out_dir}/scenario1_runtime_distributions.png", dpi=200)
    plt.close(fig2)


def main():
    import argparse, os, json
    parser = argparse.ArgumentParser(description="Scenario 1: Battery performance comparison")
    parser.add_argument("--load_mA", type=float, default=800.0, help="Sensor discharge current in mA")
    parser.add_argument("--out_dir", type=str, default=".", help="Output directory for plots")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    res = scenario1_compute(load_mA=args.load_mA)
    print(json.dumps(res, indent=2))
    scenario1_plots(load_mA=args.load_mA, out_dir=args.out_dir)
    print(f"Saved plots to {args.out_dir}")


if __name__ == "__main__":
    main()
