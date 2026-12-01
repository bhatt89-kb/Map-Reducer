#!/usr/bin/env python3
import sys
import json
import hashlib


def emit_counter(name: str, amount: int = 1):
    sys.stderr.write(f"reporter:counter:Deduplication,{name},{amount}\n")


def compute_exact_signature(rec: dict) -> str:
    canonical = (
        f"{rec['full_name'].lower()}|"
        f"{rec['email'].lower()}|"
        f"{rec['phone']}|"
        f"{rec['city'].lower()}"
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def flush_block(block_key: str, records: list):
    # Collapse exact identical records within the same mapper split before shuffle
    records.sort(key=lambda r: r["record_id"])
    seen_hashes = set()

    for rec in records:
        sig = compute_exact_signature(rec)
        if sig in seen_hashes:
            emit_counter("Combiner_Exact_Pruned", 1)
            continue
        seen_hashes.add(sig)
        print(f"{block_key}\t{json.dumps(rec)}")


def main():
    current_key = None
    current_records = []

    for line in sys.stdin:
        line = line.strip()
        if not line or "\t" not in line:
            continue

        key, val = line.split("\t", 1)
        record = json.loads(val)

        if current_key is not None and key != current_key:
            flush_block(current_key, current_records)
            current_records = []

        current_key = key
        current_records.append(record)

    if current_key is not None and current_records:
        flush_block(current_key, current_records)


if __name__ == "__main__":
    main()