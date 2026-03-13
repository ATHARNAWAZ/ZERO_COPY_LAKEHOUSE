#!/usr/bin/env python3
"""
Phase 5: Visualize benchmark results.

Generates:
  1. Execution time comparison bar chart (DuckDB vs Snowflake vs Redshift)
  2. Cost comparison bar chart (DuckDB vs Snowflake vs Redshift)
  3. Saves both as PNG for README embedding.
"""

import json
import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend for server/CI use
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

RESULTS_FILE = Path("benchmarks/results/benchmark_results.json")
OUTPUT_DIR = Path("benchmarks/results")

# Professional colour palette
COLORS = {
    "duckdb":     "#F5A623",   # DuckDB amber
    "snowflake":  "#29B5E8",   # Snowflake blue
    "redshift":   "#FF9900",   # Redshift orange
}
BACKGROUND = "#FAFAFA"
GRID_COLOR = "#E0E0E0"


def load_results() -> dict:
    if not RESULTS_FILE.exists():
        raise FileNotFoundError(
            f"{RESULTS_FILE} not found — run run_benchmarks.py first"
        )
    return json.loads(RESULTS_FILE.read_text())


def shorten_label(label: str) -> str:
    mapping = {
        "Full Table Scan Aggregation": "Full Scan\nAggregation",
        "Top Zones by Revenue":        "Top Zones\nby Revenue",
        "Rolling 7-Day Average Revenue": "Rolling 7-Day\nAvg Revenue",
        "Time Travel: Row Count Comparison": "Time Travel\nComparison",
    }
    return mapping.get(label, label)


def plot_execution_time(queries: list[dict], output: Path) -> None:
    labels = [shorten_label(q["query_label"]) for q in queries]
    duck_ms   = [q["duckdb_ms"]    for q in queries]
    sf_ms     = [q["snowflake_ms"] for q in queries]
    rs_ms     = [q["redshift_ms"]  for q in queries]

    x = np.arange(len(labels))
    width = 0.25

    fig, ax = plt.subplots(figsize=(12, 6), facecolor=BACKGROUND)
    ax.set_facecolor(BACKGROUND)

    bars_duck = ax.bar(x - width,     duck_ms, width, label="DuckDB (local)",     color=COLORS["duckdb"],     zorder=3)
    bars_sf   = ax.bar(x,             sf_ms,   width, label="Snowflake XS (est)", color=COLORS["snowflake"],  zorder=3)
    bars_rs   = ax.bar(x + width,     rs_ms,   width, label="Redshift dc2.large (est)", color=COLORS["redshift"], zorder=3)

    ax.set_xlabel("Query", fontsize=12, labelpad=10)
    ax.set_ylabel("Execution Time (ms)", fontsize=12, labelpad=10)
    ax.set_title("Query Execution Time: DuckDB vs Snowflake vs Redshift",
                 fontsize=14, fontweight="bold", pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:,.0f} ms"))
    ax.legend(fontsize=10, framealpha=0.9)
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Value labels on bars
    for bar in bars_duck:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 50,
                f"{h:,.0f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    for bar in [*bars_sf, *bars_rs]:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 50,
                f"{h/1000:.0f}s", ha="center", va="bottom", fontsize=8, color="#555")

    fig.tight_layout()
    fig.savefig(output, dpi=150, bbox_inches="tight", facecolor=BACKGROUND)
    plt.close(fig)
    log.info("Saved execution time chart to %s", output)


def plot_cost_comparison(queries: list[dict], summary: dict, output: Path) -> None:
    labels = [shorten_label(q["query_label"]) for q in queries]
    duck_cost = [q["duckdb_cost_usd"]    for q in queries]
    sf_cost   = [q["snowflake_cost_usd"] for q in queries]
    rs_cost   = [q["redshift_cost_usd"]  for q in queries]

    x = np.arange(len(labels))
    width = 0.25

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15, 6),
        gridspec_kw={"width_ratios": [3, 1]},
        facecolor=BACKGROUND,
    )

    # Left: per-query cost bars
    for ax in (ax1, ax2):
        ax.set_facecolor(BACKGROUND)

    ax1.bar(x - width, duck_cost, width, label="DuckDB (local)",          color=COLORS["duckdb"],    zorder=3)
    ax1.bar(x,          sf_cost,  width, label="Snowflake XS (est)",       color=COLORS["snowflake"], zorder=3)
    ax1.bar(x + width,  rs_cost,  width, label="Redshift dc2.large (est)", color=COLORS["redshift"],  zorder=3)

    ax1.set_xlabel("Query", fontsize=12, labelpad=10)
    ax1.set_ylabel("Estimated Cost (USD)", fontsize=12, labelpad=10)
    ax1.set_title("Cost Per Query: DuckDB vs Snowflake vs Redshift",
                  fontsize=13, fontweight="bold", pad=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=9)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:.4f}"))
    ax1.legend(fontsize=10, framealpha=0.9)
    ax1.grid(axis="y", color=GRID_COLOR, linewidth=0.8, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right: total cost summary
    totals = [
        summary["total_duckdb_cost_usd"],
        summary["total_snowflake_cost_usd"],
    ]
    total_labels = ["DuckDB\n(local)", "Snowflake XS\n(estimated)"]
    colors = [COLORS["duckdb"], COLORS["snowflake"]]
    bars = ax2.bar(total_labels, totals, color=colors, width=0.5, zorder=3)
    ax2.set_title("Total Cost\n(All 4 Queries)", fontsize=12, fontweight="bold", pad=12)
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:.4f}"))
    ax2.grid(axis="y", color=GRID_COLOR, linewidth=0.8, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    for bar, val in zip(bars, totals):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.001,
            f"${val:.4f}",
            ha="center", va="bottom", fontsize=11, fontweight="bold",
        )

    savings = summary["overall_savings_pct_vs_snowflake"]
    ax2.text(
        0.5, -0.18,
        f"DuckDB saves {savings:.0f}%\nvs Snowflake",
        ha="center", va="top",
        transform=ax2.transAxes,
        fontsize=12, fontweight="bold",
        color="#2E7D32",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#E8F5E9", edgecolor="#A5D6A7"),
    )

    fig.tight_layout()
    fig.savefig(output, dpi=150, bbox_inches="tight", facecolor=BACKGROUND)
    plt.close(fig)
    log.info("Saved cost comparison chart to %s", output)


def main() -> None:
    log.info("=== Phase 5: Visualize Benchmark Results ===")
    data = load_results()
    queries = data["queries"]
    summary = data["summary"]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    plot_execution_time(queries, OUTPUT_DIR / "execution_time_comparison.png")
    plot_cost_comparison(queries, summary, OUTPUT_DIR / "cost_comparison.png")

    savings = summary["overall_savings_pct_vs_snowflake"]
    print("")
    print("=" * 55)
    print("  BENCHMARK VISUALIZATION COMPLETE")
    print("=" * 55)
    print(f"  execution_time_comparison.png  <- saved")
    print(f"  cost_comparison.png            <- saved")
    print(f"  Total estimated savings vs Snowflake: {savings:.0f}%")
    print("=" * 55)


if __name__ == "__main__":
    main()
