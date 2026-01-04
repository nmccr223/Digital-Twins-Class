#!/usr/bin/env python3
from dataclasses import dataclass
from typing import List, Dict
import math
import matplotlib.pyplot as plt

@dataclass
class Machine:
    name: str
    cycle_time_min: float
    changeover_min: float
    tool_change_per_100_min: float
    capacity_per_setup: int

    def operator_time_per_setup(self) -> float:
        per_part_tool_min = self.tool_change_per_100_min / 100.0
        return self.changeover_min + per_part_tool_min * self.capacity_per_setup


def default_machines() -> List[Machine]:
    return [
        Machine("M1", 12, 4, 3, 10),
        Machine("M2", 30, 10, 1, 10),
        Machine("M3", 27, 7, 6, 7),
        Machine("M4", 70, 10, 1, 2),
    ]


def operator_limited_weekly_output(machines: List[Machine], operators: int, shift_hours_per_day=8, days_per_week=5) -> Dict:
    op_min_per_round = sum(m.operator_time_per_setup() for m in machines)
    parts_per_round = sum(m.capacity_per_setup for m in machines)
    weekly_op_minutes = operators * shift_hours_per_day * 60 * days_per_week
    parts_per_min = parts_per_round / op_min_per_round
    weekly_parts = parts_per_min * weekly_op_minutes
    return {
        "operators": operators,
        "parts_per_round": parts_per_round,
        "operator_min_per_round": op_min_per_round,
        "parts_per_min": parts_per_min,
        "weekly_parts": weekly_parts,
    }


def scenario2_plots(out_dir: str = ".") -> None:
    import os
    os.makedirs(out_dir, exist_ok=True)
    machines = default_machines()
    single = operator_limited_weekly_output(machines, operators=1)
    double = operator_limited_weekly_output(machines, operators=2)

    # Bar chart: weekly parts for 1 vs 2 operators
    fig, ax = plt.subplots(figsize=(6, 4))
    labels = ["1 operator", "2 operators"]
    values = [single["weekly_parts"], double["weekly_parts"]]
    ax.bar(labels, values, color=["tab:gray", "tab:green"])
    gain_pct = (values[1] - values[0]) / values[0] * 100.0
    ax.set_title(f"Weekly Output: {values[0]:.0f} → {values[1]:.0f} parts (Gain {gain_pct:.1f}%)")
    ax.set_ylabel("Parts produced per week")
    ax.grid(True, axis="y", alpha=0.3)
    for i, v in enumerate(values):
        ax.text(i, v, f"{v:.0f}", ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(f"{out_dir}/scenario2_weekly_output.png", dpi=200)
    plt.close(fig)

    # Stacked bar of operator time per round by machine (visualizing where time goes)
    op_times = [m.operator_time_per_setup() for m in machines]
    fig2, ax2 = plt.subplots(figsize=(7, 4))
    ax2.bar(["Round"], [op_times[0]], label=machines[0].name)
    cum = op_times[0]
    for i in range(1, len(op_times)):
        ax2.bar(["Round"], [op_times[i]], bottom=[cum], label=machines[i].name)
        cum += op_times[i]
    ax2.set_ylabel("Operator minutes per round")
    ax2.set_title("Operator Time Composition per Round")
    ax2.legend()
    ax2.grid(True, axis="y", alpha=0.3)
    fig2.tight_layout()
    fig2.savefig(f"{out_dir}/scenario2_operator_time_composition.png", dpi=200)
    plt.close(fig2)

    # Optional: simple Gantt-style timeline for one round (illustrative operator sequence)
    fig3, ax3 = plt.subplots(figsize=(8, 3))
    start = 0.0
    colors = ["tab:red", "tab:blue", "tab:orange", "tab:purple"]
    for idx, m in enumerate(machines):
        dur = m.operator_time_per_setup()
        ax3.broken_barh([(start, dur)], (10*idx, 8), facecolors=colors[idx])
        ax3.text(start + dur/2, 10*idx + 4, f"{m.name}: {dur:.2f}m", ha="center", va="center", color="white")
        start += dur
    ax3.set_ylim(0, 45)
    ax3.set_xlim(0, start)
    ax3.set_xlabel("Operator minutes (one round)")
    ax3.set_yticks([])
    ax3.set_title("Single Operator Sequence per Round")
    ax3.grid(True, axis="x", alpha=0.3)
    fig3.tight_layout()
    fig3.savefig(f"{out_dir}/scenario2_operator_timeline.png", dpi=200)
    plt.close(fig3)

    # Two-operator timeline showing parallel work
    fig4, ax4 = plt.subplots(figsize=(8, 4))
    op_times = [m.operator_time_per_setup() for m in machines]
    
    # Strategy: Operators work in parallel on different machines
    # Operator 1 handles machines with longer setup times, Operator 2 handles others
    # Simple allocation: alternate or balance by time
    op1_machines = [0, 1]  # M1, M2
    op2_machines = [2, 3]  # M3, M4
    
    # Operator 1 timeline
    start1 = 0.0
    for idx in op1_machines:
        m = machines[idx]
        dur = m.operator_time_per_setup()
        ax4.broken_barh([(start1, dur)], (20, 8), facecolors=colors[idx])
        ax4.text(start1 + dur/2, 24, f"{m.name}: {dur:.2f}m", ha="center", va="center", color="white", fontsize=9)
        start1 += dur
    
    # Operator 2 timeline
    start2 = 0.0
    for idx in op2_machines:
        m = machines[idx]
        dur = m.operator_time_per_setup()
        ax4.broken_barh([(start2, dur)], (5, 8), facecolors=colors[idx])
        ax4.text(start2 + dur/2, 9, f"{m.name}: {dur:.2f}m", ha="center", va="center", color="white", fontsize=9)
        start2 += dur
    
    max_time = max(start1, start2)
    ax4.set_ylim(0, 35)
    ax4.set_xlim(0, max_time + 1)
    ax4.set_xlabel("Minutes per round")
    ax4.set_yticks([9, 24])
    ax4.set_yticklabels(["Operator 2", "Operator 1"])
    ax4.set_title(f"Two-Operator Sequence per Round (Parallel Work)\nRound time: {max_time:.2f}m (vs {sum(op_times):.2f}m single)")
    ax4.grid(True, axis="x", alpha=0.3)
    fig4.tight_layout()
    fig4.savefig(f"{out_dir}/scenario2_two_operator_timeline.png", dpi=200)
    plt.close(fig4)


def main():
    import argparse, json, os
    parser = argparse.ArgumentParser(description="Scenario 2: Production throughput with operators")
    parser.add_argument("--operators", type=int, default=1, help="Number of operators for calculation output")
    parser.add_argument("--out_dir", type=str, default=".", help="Output directory for plots")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    machines = default_machines()
    single = operator_limited_weekly_output(machines, operators=1)
    double = operator_limited_weekly_output(machines, operators=2)

    print("Single operator:")
    print(json.dumps(single, indent=2))
    print("Two operators:")
    print(json.dumps(double, indent=2))
    gain_pct = (double["weekly_parts"] - single["weekly_parts"]) / single["weekly_parts"] * 100.0
    print(f"Productivity gain with second operator: {gain_pct:.2f}%")

    scenario2_plots(out_dir=args.out_dir)
    print(f"Saved plots to {args.out_dir}")


if __name__ == "__main__":
    main()
