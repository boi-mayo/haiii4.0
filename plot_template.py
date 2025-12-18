#!/usr/bin/env python3
"""
plot_template.py

Reads results/results_summary.csv and produces several plots:
  - L1D miss rate vs L1D size (per algorithm)
  - LL miss rate vs LL size (per algorithm)
  - L1D miss rate vs L1D associativity (per algorithm)

Assumes your CSV (from parse_results.py) has columns like:
  ALG or algorithm
  N
  LINE
  L1D_SIZE, L1D_ASSOC, L1D_miss_rate
  L1I_SIZE, L1I_ASSOC, L1I_miss_rate
  LL_SIZE,  LL_ASSOC,  LL_miss_rate
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import os


CSV_PATH = Path("results") / "results_summary.csv"
PLOTS_DIR = Path("plots")


def size_to_bytes(s):
    """Convert strings like '32K', '1M' to integer bytes."""
    if isinstance(s, str):
        s = s.strip().upper()
        if s.endswith("K"):
            return int(s[:-1]) * 1024
        if s.endswith("M"):
            return int(s[:-1]) * 1024 * 1024
        if s.endswith("G"):
            return int(s[:-1]) * 1024 * 1024 * 1024
        # fall through: maybe it's just a plain number in string form
        return int(s)
    # already numeric
    return int(s)


def get_alg_column(df):
    """Return the name of the algorithm column ('ALG' or 'algorithm')."""
    if "algorithm" in df.columns:
        return "algorithm"
    if "ALG" in df.columns:
        return "ALG"
    raise KeyError("No algorithm column found. Expected 'ALG' or 'algorithm'.")


def ensure_dirs():
    PLOTS_DIR.mkdir(exist_ok=True)


def plot_l1d_vs_size(df, alg_col):
    """L1D miss rate vs L1D size, one curve per algorithm."""
    required = {"L1D_SIZE", "L1D_miss_rate"}
    if not required.issubset(df.columns):
        print("Skipping L1D vs size plot: missing columns", required - set(df.columns))
        return

    df = df.copy()
    df["L1D_SIZE_BYTES"] = df["L1D_SIZE"].apply(size_to_bytes)

    plt.figure(figsize=(10, 6))
    for alg in df[alg_col].unique():
        sub = df[df[alg_col] == alg].sort_values("L1D_SIZE_BYTES")
        plt.plot(
            sub["L1D_SIZE_BYTES"],
            sub["L1D_miss_rate"],
            marker="o",
            linewidth=2.0,
            markersize=7,
            label=str(alg),
        )

    plt.xscale("log")
    plt.xlabel("L1D Size (bytes)")
    plt.ylabel("L1D Miss Rate (misses / accesses)")
    plt.title("L1D Miss Rate vs L1D Size (per Algorithm)")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend(title="Algorithm")
    plt.tight_layout()

    out = PLOTS_DIR / "l1d_missrate_vs_size.png"
    plt.savefig(out, dpi=180)
    print(f"Wrote {out}")
    plt.show()


def plot_ll_vs_size(df, alg_col):
    """LL miss rate vs LL size, one curve per algorithm."""
    required = {"LL_SIZE", "LL_miss_rate"}
    if not required.issubset(df.columns):
        print("Skipping LL vs size plot: missing columns", required - set(df.columns))
        return

    df = df.copy()
    df["LL_SIZE_BYTES"] = df["LL_SIZE"].apply(size_to_bytes)

    plt.figure(figsize=(10, 6))
    for alg in df[alg_col].unique():
        sub = df[df[alg_col] == alg].sort_values("LL_SIZE_BYTES")
        plt.plot(
            sub["LL_SIZE_BYTES"],
            sub["LL_miss_rate"],
            marker="s",
            linewidth=2.0,
            markersize=7,
            label=str(alg),
        )

    plt.xscale("log")
    plt.xlabel("LL Size (bytes)")
    plt.ylabel("LL Miss Rate (misses / accesses)")
    plt.title("Last-Level (LL) Miss Rate vs LL Size (per Algorithm)")
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.legend(title="Algorithm")
    plt.tight_layout()

    out = PLOTS_DIR / "ll_missrate_vs_size.png"
    plt.savefig(out, dpi=180)
    print(f"Wrote {out}")
    plt.show()


def plot_l1d_vs_assoc(df, alg_col):
    """L1D miss rate vs L1D associativity, one curve per algorithm."""
    required = {"L1D_ASSOC", "L1D_miss_rate"}
    if not required.issubset(df.columns):
        print("Skipping L1D vs associativity plot: missing columns", required - set(df.columns))
        return

    df = df.copy()

    # Sort for nicer plotting
    df = df.sort_values("L1D_ASSOC")

    plt.figure(figsize=(10, 6))
    for alg in df[alg_col].unique():
        sub = df[df[alg_col] == alg]
        # For associativity, aggregate by mean miss rate for each assoc
        grouped = sub.groupby("L1D_ASSOC", as_index=False)["L1D_miss_rate"].mean()
        plt.plot(
            grouped["L1D_ASSOC"],
            grouped["L1D_miss_rate"],
            marker="D",
            linewidth=2.0,
            markersize=7,
            label=str(alg),
        )

    plt.xlabel("L1D Associativity")
    plt.ylabel("L1D Miss Rate (misses / accesses)")
    plt.title("L1D Miss Rate vs Associativity (per Algorithm, averaged over sizes)")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend(title="Algorithm")
    plt.tight_layout()

    out = PLOTS_DIR / "l1d_missrate_vs_assoc.png"
    plt.savefig(out, dpi=180)
    print(f"Wrote {out}")
    plt.show()


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"{CSV_PATH} not found. "
            "Make sure you ran parse_results.py and that results/results_summary.csv exists."
        )

    ensure_dirs()

    df = pd.read_csv(CSV_PATH)
    print("Loaded:", CSV_PATH)
    print("Columns:", list(df.columns))

    alg_col = get_alg_column(df)

    # Generate plots
    plot_l1d_vs_size(df, alg_col)
    plot_ll_vs_size(df, alg_col)
    plot_l1d_vs_assoc(df, alg_col)


if __name__ == "__main__":
    main()