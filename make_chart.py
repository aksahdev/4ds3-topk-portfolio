"""Build the benchmark chart used in the portfolio.

Reads results/benchmark.csv and writes docs/runtime.svg plus results/runtime.png.
Requires matplotlib.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "results" / "benchmark.csv"
SVG_PATH = ROOT / "docs" / "runtime.svg"
PNG_PATH = ROOT / "results" / "runtime.png"

COLORS = {
    "heap_random": "#0F766E",
    "heap_ascending": "#D97706",
    "merge_sort": "#B42318",
}
LABELS = {
    "heap_random": "heap, typical",
    "heap_ascending": "heap, worst case",
    "merge_sort": "merge sort",
}
OFFSETS = {
    "heap_random": 1.10,
    "heap_ascending": 1.10,
    "merge_sort": 1.12,
}


def load_series() -> dict[str, tuple[list[int], list[float]]]:
    values: dict[str, list[tuple[int, float]]] = defaultdict(list)
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            values[row["method"]].append((int(row["n"]), float(row["median_ms"])))
    return {
        method: ([n for n, _ in points], [ms for _, ms in points])
        for method, points in values.items()
    }


def main() -> None:
    series = load_series()

    plt.rcParams.update(
        {
            "font.family": "Lato",
            "font.size": 9,
            "axes.labelcolor": "#334155",
            "xtick.color": "#475569",
            "ytick.color": "#334155",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.7,
            "svg.fonttype": "path",
        }
    )

    fig, ax = plt.subplots(figsize=(7.2, 2.55), dpi=220)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    ax.set_yscale("log")
    ax.set_xlim(45_000, 640_000)
    ax.set_ylim(6, 4_500)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value / 1000:.0f}k"))
    ax.set_xticks([50_000, 100_000, 200_000, 400_000])
    yticks = [10, 30, 100, 300, 1_000, 3_000]
    ax.yaxis.set_major_locator(FixedLocator(yticks))
    ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda value, _: f"{value:,.0f}")
    )

    for method in ("merge_sort", "heap_ascending", "heap_random"):
        xs, ys = series[method]
        ax.plot(
            xs,
            ys,
            color=COLORS[method],
            linewidth=1.9,
            marker="o",
            markersize=4.2,
            markerfacecolor="white",
            markeredgewidth=1.5,
            label=LABELS[method],
            zorder=3,
        )
        last_y = ys[-1] * OFFSETS[method]
        ax.text(
            420_000,
            last_y,
            f"{LABELS[method]}\n{ys[-1]:,.0f} ms",
            color=COLORS[method],
            fontsize=8.4,
            fontweight="bold",
            va="center",
            ha="left",
            linespacing=1.15,
        )

    ax.set_xlabel("Customers (N)", labelpad=8)
    ax.set_ylabel("Runtime (ms, log scale)", labelpad=8)
    ax.set_title(
        "Bounded heap vs. full merge sort — K = 1,000",
        loc="left",
        fontsize=11,
        fontweight="bold",
        color="#0F172A",
        pad=9,
    )
    ax.grid(axis="y", color="#E2E8F0", linewidth=0.7, linestyle="-")
    ax.grid(axis="x", color="#F1F5F9", linewidth=0.6)
    ax.tick_params(axis="both", length=0, pad=3)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)

    ax.text(
        0.0,
        -0.30,
        "Python 3.14.4  ·  median of 3 timed runs after warm-up  ·  log-scaled y-axis",
        transform=ax.transAxes,
        fontsize=7.4,
        color="#64748B",
    )

    fig.subplots_adjust(left=0.085, right=0.975, top=0.86, bottom=0.30)
    SVG_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(SVG_PATH, format="svg", bbox_inches="tight", pad_inches=0.03)
    fig.savefig(PNG_PATH, format="png", dpi=220, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print(f"wrote {SVG_PATH}")
    print(f"wrote {PNG_PATH}")


if __name__ == "__main__":
    main()
