"""
generate_slide_assets.py
═══════════════════════════════════════════════════════════════════════════════
Generates presentation helper visuals:
  1. helios/results/figures/helios_architecture_diagram.png
     Rough-draft matplotlib block diagram of the current HELIOS architecture.
  2. helios/results/figures/ups_voltage_compact.png
     Compact, single-panel voltage-only UPS slice plot for Slide 4.
═══════════════════════════════════════════════════════════════════════════════
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

REPO_ROOT = Path(__file__).resolve().parents[3]
FIG_DIR = REPO_ROOT / "helios" / "results" / "figures"
UPS_CSV = REPO_ROOT / "component_sim" / "results" / "data" / "ups_slice.csv"


def draw_box(ax, x, y, w, h, title, subtitle="", facecolor="#f0f4f8", edgecolor="#1f4e79", lw=2.0, title_size=11):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, zorder=2
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=edgecolor, zorder=3)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=8.8, color="#222222", zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=edgecolor, zorder=3)


def draw_arrow(ax, x1, y1, x2, y2, label="", color="#333333", rad=0.0, label_offset=(0, 0)):
    arrow = FancyArrowPatch(
        (x1, y1), (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=7,head_width=4.5",
        color=color, linewidth=1.8, zorder=4
    )
    ax.add_patch(arrow)
    if label:
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=8.5,
                fontweight="bold", color=color,
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.88),
                zorder=5)


def make_architecture_diagram():
    fig, ax = plt.subplots(figsize=(12.5, 6.4), dpi=220)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(0.5, 0.95, "HELIOS Current Architecture (Block Diagram Draft)",
            ha="center", va="center", fontsize=15, fontweight="bold", color="#111111")

    # Left: TS Federate
    draw_box(
        ax, 0.04, 0.50, 0.28, 0.34,
        "TS Federate (Bulk Grid)",
        "PSS/E (ACTIVSg2000, Bus 5385)\nor Synthetic / Stiff Baseline\n(ms-scale phasor swing)",
        facecolor="#e8f1fa", edgecolor="#1f4e79", lw=2.2
    )

    # Top-center: Adaptive RLS Scheduler
    draw_box(
        ax, 0.37, 0.68, 0.26, 0.20,
        "Adaptive RLS Scheduler",
        "Online RLS Boundary Surrogate\n+ Event Clamping & Uncertainty Gate\n(dt: 2 ms -> 40 ms, skip_emt)",
        facecolor="#fff4e0", edgecolor="#b35900", lw=2.2
    )

    # Middle-center: HELICS Broker
    draw_box(
        ax, 0.39, 0.42, 0.22, 0.16,
        "HELICS Broker",
        "Time-Synchronized Co-Sim\n(ZMQ / In-Process)",
        facecolor="#f3e8ff", edgecolor="#5a189a", lw=2.2
    )

    # Right: EMT Federate
    draw_box(
        ax, 0.68, 0.50, 0.28, 0.34,
        "EMT Federate (Datacenter)",
        "PSCAD (ComFab TCP 40001)\nModified ERCOT 150 MW Model\n(UPS, DC-Link, UV Trip, Ramp)",
        facecolor="#e9f7ef", edgecolor="#1b6e1b", lw=2.2
    )

    # Bottom-left: Optional NL Engine
    draw_box(
        ax, 0.04, 0.12, 0.28, 0.22,
        "Scenario & Study Layer",
        "run_reconnection_study.py\nclaude_nl_engine.py (Optional NL)\n-> Figures & JSON Results",
        facecolor="#f7f7f7", edgecolor="#555555", lw=1.6, title_size=10
    )

    # Bottom-right: Component Sim & Validation
    draw_box(
        ax, 0.62, 0.12, 0.34, 0.22,
        "Component Validator (component_sim/)",
        "Sparse Python MNA Solver + LTE Stepping\n(UPS Slice, Buck-Boost, Battery, Transformer)\ncompare_pscad.py (.psout / .out validation)",
        facecolor="#eef6f7", edgecolor="#0c5460", lw=1.8, title_size=10
    )

    # Arrows: TS <-> HELICS <-> EMT
    draw_arrow(ax, 0.32, 0.56, 0.39, 0.52, label="V, theta", color="#1f4e79", label_offset=(0, 0.03))
    draw_arrow(ax, 0.61, 0.52, 0.68, 0.56, label="V, theta,\ndt, skip", color="#1f4e79", label_offset=(0, 0.04))

    draw_arrow(ax, 0.68, 0.48, 0.61, 0.46, label="P, Q,\nP_ups, V_dc", color="#1b6e1b", label_offset=(0, -0.05))
    draw_arrow(ax, 0.39, 0.46, 0.32, 0.48, label="P, Q\n(or RLS P_hat)", color="#1b6e1b", label_offset=(0, -0.05))

    # Arrows: TS <-> Scheduler
    draw_arrow(ax, 0.28, 0.84, 0.37, 0.81, label="State & Error", color="#b35900", rad=-0.12, label_offset=(-0.01, 0.04))
    draw_arrow(ax, 0.37, 0.74, 0.32, 0.72, label="dt, skip_emt", color="#b35900", rad=-0.12, label_offset=(0.01, -0.04))

    # Arrows: Bottom supporting layers
    draw_arrow(ax, 0.18, 0.34, 0.18, 0.50, label="Config", color="#555555", label_offset=(0.04, 0))
    draw_arrow(ax, 0.82, 0.34, 0.82, 0.50, label="Validates\nEMT Physics", color="#0c5460", label_offset=(0.07, 0))

    out_path = FIG_DIR / "helios_architecture_diagram.png"
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved architecture diagram: {out_path}")


def make_compact_ups_voltage_plot():
    data = np.loadtxt(UPS_CSV, delimiter=",", skiprows=1)
    t_ms = data[:, 0] * 1e3
    v_dc = data[:, 1] - data[:, 2]      # v(vdc_p) - v(vdc_n) -> 900 V rail
    v_batt = data[:, 3] - data[:, 4]    # v(vbatt_p) - v(vbatt_n) -> ~600 V battery

    fig, ax = plt.subplots(figsize=(10.0, 3.2), dpi=240)
    ax.plot(t_ms, v_dc, color="#1f4e79", linewidth=2.3, label="DC-Link Voltage $V_{dc}$ (900 V Ref)")
    ax.plot(t_ms, v_batt, color="#2ca02c", linewidth=2.0, linestyle="--", label="UPS Battery Voltage $V_{batt}$ (~600 V)")
    ax.axhline(900.0, color="#888888", linestyle=":", linewidth=1.1)

    ax.set_xlim(0.0, t_ms[-1])
    y_top = max(1050.0, float(np.max(v_dc)) * 1.12)
    ax.set_ylim(0.0, y_top)
    ax.set_xlabel("Time (ms)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Voltage (V)", fontsize=11, fontweight="bold")
    ax.set_title("UPS Slice EMT Voltage Regulation (Sparse MNA Solver)", fontsize=12.5, fontweight="bold", pad=8)
    ax.grid(True, linestyle="-", color="#dcdcdc", alpha=0.8)
    ax.tick_params(axis="both", labelsize=10)
    ax.legend(loc="lower right", fontsize=9.5, framealpha=0.92)

    out_path = FIG_DIR / "ups_voltage_compact.png"
    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved compact UPS voltage plot: {out_path}")


if __name__ == "__main__":
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    make_architecture_diagram()
    make_compact_ups_voltage_plot()
