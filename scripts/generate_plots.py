import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
SUMMARY_CSV = ROOT_DIR / "results" / "raw" / "benchmark_summary.csv"
PLOTS_DIR = ROOT_DIR / "results" / "plots"


def load_summary():
    data = defaultdict(lambda: defaultdict(list))
    with SUMMARY_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["topology"], row["scenario"], row["algorithm"])
            data[key]["n"].append(int(row["n"]))
            data[key]["median_ms"].append(float(row["median_ms"]))
            data[key]["mean_basic_ops"].append(float(row["mean_basic_ops"]))
            data[key]["max_depth"].append(int(row["max_depth"]))
    return data


def plot_running_time(data):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), dpi=300)
    styles = {
        ("best", "recursive"): ("#2ca02c", "--", "o", "Best - Rekursif"),
        ("best", "iterative"): ("#98df8a", "-", "s", "Best - Iteratif"),
        ("average", "recursive"): ("#1f77b4", "--", "o", "Average - Rekursif"),
        ("average", "iterative"): ("#aec7e8", "-", "s", "Average - Iteratif"),
        ("worst", "recursive"): ("#d62728", "--", "o", "Worst - Rekursif"),
        ("worst", "iterative"): ("#ff9896", "-", "s", "Worst - Iteratif"),
    }

    for ax, topo, title in [
        (axes[0], "balanced", "Pohon Seimbang (Balanced)"),
        (axes[1], "skewed", "Pohon Miring (Skewed)"),
    ]:
        for (scenario, algo), (color, ls, marker, label) in styles.items():
            series = data[(topo, scenario, algo)]
            ax.plot(series["n"], series["median_ms"], color=color, linestyle=ls, marker=marker, markersize=4, label=label)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Ukuran Pohon (N node)")
        ax.set_ylabel("Waktu Eksekusi Median (ms)")
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(fontsize=8)

    fig.suptitle("Perbandingan Running Time: Tree-Walk Rekursif vs Iteratif", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "1_running_time_comparison.png", dpi=300)
    plt.close(fig)


def plot_loglog_and_theoretical(data):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), dpi=300)

    for ax, topo, title in [
        (axes[0], "balanced", "Log-Log Worst Case (Balanced)"),
        (axes[1], "skewed", "Log-Log Worst Case (Skewed)"),
    ]:
        rec = data[(topo, "worst", "recursive")]
        itr = data[(topo, "worst", "iterative")]
        n_vals = np.array(rec["n"], dtype=float)
        t_rec = np.array(rec["median_ms"], dtype=float)
        t_itr = np.array(itr["median_ms"], dtype=float)

        mid = len(n_vals) // 2
        c = t_itr[mid] / n_vals[mid]
        theo = c * n_vals

        ax.loglog(n_vals, t_rec, "o--", color="#d62728", label="Empiris - Rekursif")
        ax.loglog(n_vals, t_itr, "s-", color="#1f77b4", label="Empiris - Iteratif")
        ax.loglog(n_vals, theo, ":", color="#333333", linewidth=1.8, label=r"Kurva Teoretis $\Theta(N)$")

        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Ukuran Pohon N (skala log)")
        ax.set_ylabel("Waktu Eksekusi Median ms (skala log)")
        ax.grid(True, which="both", linestyle=":", alpha=0.5)
        ax.legend(fontsize=9)

    fig.suptitle("Analisis Skala Logaritmik vs Kurva Teoretis Worst Case", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "2_loglog_theoretical_comparison.png", dpi=300)
    plt.close(fig)


def plot_ops_and_depth(data):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), dpi=300)

    ax0 = axes[0]
    for scenario, color, label in [
        ("worst", "#d62728", "Worst Case (N operasi)"),
        ("average", "#1f77b4", "Average Case"),
        ("best", "#2ca02c", "Best Case (2 operasi / O(1))"),
    ]:
        s = data[("balanced", scenario, "recursive")]
        ax0.plot(s["n"], s["mean_basic_ops"], marker="o", markersize=4, color=color, label=label)
    ax0.set_title("Jumlah Operasi Dasar (Pohon Seimbang)", fontsize=11, fontweight="bold")
    ax0.set_xlabel("Ukuran Pohon (N node)")
    ax0.set_ylabel("Rata-rata Operasi Dasar")
    ax0.grid(True, linestyle=":", alpha=0.6)
    ax0.legend(fontsize=9)

    ax1 = axes[1]
    bal_rec = data[("balanced", "worst", "recursive")]
    skew_rec = data[("skewed", "worst", "recursive")]
    ax1.plot(bal_rec["n"], bal_rec["max_depth"], "o-", color="#1f77b4", markersize=4, label=r"Balanced: $\Theta(\log N)$")
    ax1.plot(skew_rec["n"], skew_rec["max_depth"], "s-", color="#d62728", markersize=4, label=r"Skewed: $\Theta(N)$")
    ax1.axhline(1000, color="#ff7f0e", linestyle="--", linewidth=1.5, label="Batas Rekursi Default Python (1000)")
    ax1.set_title("Kedalaman Rekursi / Stack Maksimum (Worst Case)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Ukuran Pohon (N node)")
    ax1.set_ylabel("Kedalaman Maksimum")
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(fontsize=8)

    fig.suptitle("Metrik Tambahan: Operasi Dasar & Kedalaman Rekursi/Stack", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "3_ops_and_depth_metrics.png", dpi=300)
    plt.close(fig)


def main():
    if not SUMMARY_CSV.exists():
        print(f"File {SUMMARY_CSV} tidak ditemukan. Jalankan benchmark terlebih dahulu.")
        sys.exit(1)

    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_summary()
    plot_running_time(data)
    plot_loglog_and_theoretical(data)
    plot_ops_and_depth(data)
    print(f"Grafik berhasil dibuat di: {PLOTS_DIR}")


if __name__ == "__main__":
    main()
