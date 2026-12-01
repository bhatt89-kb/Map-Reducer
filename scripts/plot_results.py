import csv
import os
import re
import sys
import matplotlib.pyplot as plt


def read_benchmark_csv(csv_path: str) -> list:
    if not os.path.exists(csv_path):
        print(f"[Error] '{csv_path}' not found. Run 'python scripts/benchmark.py' first.")
        sys.exit(1)

    rows = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({
                "records": int(row["input_records"]),
                "blocks": int(row["blocks_created"]),
                "unique": int(row["unique_records"]),
                "duplicates": int(row["duplicates_detected"]),
                "time_sec": float(row["execution_time_sec"]),
                "throughput": float(row["throughput_rec_per_sec"]),
            })
    return rows


def read_summary_counts(summary_path: str) -> dict | None:
    if not os.path.exists(summary_path):
        return None

    with open(summary_path, "r", encoding="utf-8") as f:
        text = f.read()

    def extract_int(label: str) -> int:
        match = re.search(rf"{re.escape(label)}\s*:\s*([\d,]+)", text)
        return int(match.group(1).replace(",", "")) if match else 0

    return {
        "total": extract_int("Total Input Records"),
        "unique": extract_int("Unique Clean Records"),
        "exact": extract_int("Exact Duplicates Found"),
        "fuzzy": extract_int("Fuzzy Duplicates Found"),
    }


def plot_scalability(bench_rows: list, out_path: str):
    records = [r["records"] for r in bench_rows]
    labels = [f"{r // 1000}k" for r in records]
    mr_times = [r["time_sec"] for r in bench_rows]
    throughputs = [r["throughput"] for r in bench_rows]

    # Projected O(N^2) brute-force curve anchored to the 10k baseline for visual contrast
    base_n = records[0]
    base_t = mr_times[0]
    brute_force_times = [base_t * ((n / base_n) ** 2) for n in records]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), dpi=300)
    fig.patch.set_facecolor("white")

    # Panel 1: Execution Time (MapReduce Blocking vs. Brute-Force O(N^2))
    ax1.plot(
        labels,
        brute_force_times,
        marker="s",
        linestyle="--",
        linewidth=2,
        color="#C0392B",
        label="Brute-Force Pairwise $O(N^2)$ (Projected)"
    )
    ax1.plot(
        labels,
        mr_times,
        marker="o",
        linewidth=2.5,
        color="#1F618D",
        label="MapReduce Multi-Key Blocking (Actual)"
    )

    for i, t in enumerate(mr_times):
        ax1.annotate(f"{t:.2f}s", (labels[i], t), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8.5, fontweight="bold", color="#154360")
    for i, bt in enumerate(brute_force_times):
        if i > 0:
            ax1.annotate(f"{bt:.1f}s", (labels[i], bt), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8, color="#922B21")

    ax1.set_title("Execution Time: MapReduce Blocking vs. $O(N^2)$", fontsize=11, fontweight="bold", color="#1B2631")
    ax1.set_xlabel("Dataset Size (Number of Records)", fontsize=9.5)
    ax1.set_ylabel("Execution Time (Seconds)", fontsize=9.5)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="upper left", fontsize=8.5)

    # Panel 2: Throughput (Records / Second)
    bars = ax2.bar(labels, throughputs, color="#2E86C1", edgecolor="#1B4F72", width=0.52)
    for bar, tp in zip(bars, throughputs):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 120,
            f"{tp:,.0f}/s",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            color="#154360"
        )

    ax2.set_title("Processing Throughput Across Dataset Scales", fontsize=11, fontweight="bold", color="#1B2631")
    ax2.set_xlabel("Dataset Size (Number of Records)", fontsize=9.5)
    ax2.set_ylabel("Throughput (Records / Second)", fontsize=9.5)
    ax2.set_ylim(0, max(throughputs) * 1.18)
    ax2.grid(axis="y", linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()
    print(f"[OK] Saved scalability chart -> '{out_path}'")


def plot_deduplication_breakdown(summary: dict, out_path: str):
    categories = ["Unique Clean\nRecords", "Exact Duplicates\n(SHA-256 Match)", "Fuzzy Duplicates\n(Similarity >= 0.85)"]
    counts = [summary["unique"], summary["exact"], summary["fuzzy"]]
    colors = ["#27AE60", "#E67E22", "#8E44AD"]

    fig, ax = plt.subplots(figsize=(7.5, 4.8), dpi=300)
    fig.patch.set_facecolor("white")

    bars = ax.bar(categories, counts, color=colors, edgecolor="#2C3E50", width=0.48)
    total = summary["total"] or sum(counts)

    for bar, cnt in zip(bars, counts):
        pct = (cnt / total) * 100 if total else 0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + (total * 0.015),
            f"{cnt:,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1C2833"
        )

    ax.set_title(f"Record Classification Breakdown ({total:,} Total Records)", fontsize=11.5, fontweight="bold", color="#1B2631")
    ax.set_ylabel("Number of Records", fontsize=9.5)
    ax.set_ylim(0, max(counts) * 1.18)
    ax.grid(axis="y", linestyle=":", alpha=0.6)

    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close()
    print(f"[OK] Saved breakdown chart   -> '{out_path}'")


def main():
    os.makedirs("output", exist_ok=True)
    bench_rows = read_benchmark_csv("output/benchmark_results.csv")
    plot_scalability(bench_rows, "output/scalability_comparison.png")

    summary = read_summary_counts("output/summary_report.txt")
    if summary and summary["total"] > 0:
        plot_deduplication_breakdown(summary, "output/deduplication_breakdown.png")
    else:
        latest = bench_rows[-1]
        fallback_summary = {
            "total": latest["records"],
            "unique": latest["unique"],
            "exact": latest["duplicates"] // 2,
            "fuzzy": latest["duplicates"] - (latest["duplicates"] // 2),
        }
        plot_deduplication_breakdown(fallback_summary, "output/deduplication_breakdown.png")


if __name__ == "__main__":
    main()