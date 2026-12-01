import os
import sys
import csv
import json
import time
import subprocess
from collections import defaultdict
from multiprocessing import Pool, cpu_count


def parse_counters(stderr_text: str) -> dict:
    counters = defaultdict(int)
    for line in stderr_text.splitlines():
        if line.startswith("reporter:counter:"):
            parts = line.split(":")[-1].split(",")
            if len(parts) == 3:
                _, name, val = parts
                counters[name] += int(val)
    return dict(counters)


def run_mapper_chunk(lines_chunk):
    proc = subprocess.Popen(
        [sys.executable, "mapreduce/mapper.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    )
    out, err = proc.communicate("".join(lines_chunk))
    if proc.returncode != 0:
        raise RuntimeError(f"Mapper failed: {err}")
    return out.splitlines(), parse_counters(err)


def main():
    input_csv = "data/customers_large.csv"
    if not os.path.exists(input_csv):
        print(f"Input file '{input_csv}' not found. Run 'python data/generate_dataset.py' first.")
        sys.exit(1)

    os.makedirs("output", exist_ok=True)
    start_time = time.time()

    with open(input_csv, "r", encoding="utf-8") as f:
        lines = f.readlines()

    total_input_rows = len(lines) - 1
    workers = min(4, cpu_count())
    chunk_size = max(1, len(lines) // workers)
    chunks = [lines[i:i + chunk_size] for i in range(0, len(lines), chunk_size)]

    print(f"[1/3] Map Phase (Multi-Key Blocking): Processing {total_input_rows:,} records across {len(chunks)} mappers...")
    with Pool(workers) as pool:
        mapper_outputs = pool.map(run_mapper_chunk, chunks)

    print("[2/3] Shuffle & Sort Phase: Grouping B1 & B2 Blocking Keys...")
    shuffled = defaultdict(list)
    total_counters = defaultdict(int)

    for m_lines, m_counters in mapper_outputs:
        for k, v in m_counters.items():
            total_counters[k] += v
        for line in m_lines:
            if "\t" in line:
                k, v = line.split("\t", 1)
                shuffled[k].append(v)

    sorted_stream = []
    for k in sorted(shuffled.keys()):
        for v in shuffled[k]:
            sorted_stream.append(f"{k}\t{v}\n")

    print(f"[3/3] Reduce Phase: Evaluating {len(shuffled):,} multi-key blocks...")
    proc = subprocess.Popen(
        [sys.executable, "mapreduce/reducer.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    )
    reduced_out, err = proc.communicate("".join(sorted_stream))
    if proc.returncode != 0:
        raise RuntimeError(f"Reducer failed: {err}")

    for k, v in parse_counters(err).items():
        total_counters[k] += v

    # Consolidate decisions across B1 and B2 blocks:
    # Priority: DUPLICATE_EXACT > DUPLICATE_FUZZY > UNIQUE
    priority = {"DUPLICATE_EXACT": 3, "DUPLICATE_FUZZY": 2, "UNIQUE": 1}
    consolidated = {}

    for line in reduced_out.splitlines():
        status, rec_id, master_id, score, rec_json = line.split("\t", 4)
        rec = json.loads(rec_json)
        if rec_id not in consolidated or priority[status] > priority[consolidated[rec_id]["status"]]:
            consolidated[rec_id] = {
                "status": status,
                "master_id": master_id,
                "score": score,
                "rec": rec
            }

    unique_rows = []
    duplicate_rows = []
    exact_dups = 0
    fuzzy_dups = 0

    for rec_id in sorted(consolidated.keys()):
        entry = consolidated[rec_id]
        rec = entry["rec"]
        if entry["status"] == "UNIQUE":
            unique_rows.append(rec)
        else:
            if entry["status"] == "DUPLICATE_EXACT":
                exact_dups += 1
            else:
                fuzzy_dups += 1
            duplicate_rows.append({
                "duplicate_type": entry["status"],
                "duplicate_record_id": rec_id,
                "matched_master_id": entry["master_id"],
                "similarity_score": entry["score"],
                "full_name": rec["full_name"],
                "email": rec["email"],
                "phone": rec["phone"],
                "city": rec["city"]
            })

    with open("output/deduplicated_clean.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["record_id", "full_name", "email", "phone", "city"])
        writer.writeheader()
        writer.writerows(unique_rows)

    with open("output/detected_duplicates.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["duplicate_type", "duplicate_record_id", "matched_master_id", "similarity_score", "full_name", "email", "phone", "city"]
        )
        writer.writeheader()
        writer.writerows(duplicate_rows)

    elapsed = time.time() - start_time
    counter_lines = "\n".join(f"  - {k}: {v:,}" for k, v in sorted(total_counters.items()))

    summary = (
        f"=== Multi-Key MapReduce Duplicate Detection Summary ===\n"
        f"Total Input Records   : {total_input_rows:,}\n"
        f"Total Blocks Created  : {len(shuffled):,}\n"
        f"Unique Clean Records  : {len(unique_rows):,}\n"
        f"Exact Duplicates Found: {exact_dups:,}\n"
        f"Fuzzy Duplicates Found: {fuzzy_dups:,}\n"
        f"Total Duplicates      : {len(duplicate_rows):,}\n"
        f"Execution Time        : {elapsed:.2f} seconds\n\n"
        f"=== Hadoop Streaming Job Counters ===\n"
        f"{counter_lines}\n"
    )

    with open("output/summary_report.txt", "w", encoding="utf-8") as f:
        f.write(summary)

    print("\n" + summary)


if __name__ == "__main__":
    main()