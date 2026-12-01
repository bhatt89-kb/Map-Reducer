import csv
import os
import subprocess
import sys
import time


SCALES = [10000, 25000, 50000, 100000]


def run_cmd(cmd):
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    elapsed = time.time() - t0
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{proc.stderr}")
    return proc.stdout, elapsed


def parse_summary(summary_text: str) -> dict:
    metrics = {}
    for line in summary_text.splitlines():
        if ":" in line and not line.startswith("==="):
            k, v = line.split(":", 1)
            metrics[k.strip()] = v.strip()
    return metrics


def main():
    os.makedirs("output", exist_ok=True)
    rows_out = []

    print("=== Running Multi-Scale MapReduce Deduplication Benchmark ===")
    for n in SCALES:
        print(f"\n[Scale: {n:,} records] Generating dataset...")
        run_cmd([sys.executable, "data/generate_dataset.py", "--rows", str(n)])

        print(f"[Scale: {n:,} records] Executing MapReduce job...")
        stdout, wall_time = run_cmd([sys.executable, "scripts/run_local_mapreduce.py"])
        metrics = parse_summary(stdout)

        blocks = int(metrics.get("Total Blocks Created", "0").replace(",", ""))
        unique_cnt = int(metrics.get("Unique Clean Records", "0").replace(",", ""))
        dups_cnt = int(metrics.get("Total Duplicates", "0").replace(",", ""))
        throughput = round(n / wall_time, 1)

        rows_out.append({
            "input_records": n,
            "blocks_created": blocks,
            "unique_records": unique_cnt,
            "duplicates_detected": dups_cnt,
            "execution_time_sec": round(wall_time, 2),
            "throughput_rec_per_sec": throughput
        })
        print(
            f"  -> Done in {wall_time:.2f}s | Throughput: {throughput:,.1f} rec/s | "
            f"Duplicates: {dups_cnt:,}/{int(n*0.2):,}"
        )

    out_csv = "output/benchmark_results.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "input_records",
                "blocks_created",
                "unique_records",
                "duplicates_detected",
                "execution_time_sec",
                "throughput_rec_per_sec"
            ]
        )
        writer.writeheader()
        writer.writerows(rows_out)

    print(f"\n[OK] Saved scalability benchmark table to '{out_csv}'.")


if __name__ == "__main__":
    main()