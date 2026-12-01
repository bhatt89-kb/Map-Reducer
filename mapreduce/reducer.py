#!/usr/bin/env python3
import sys
import json
import hashlib
from difflib import SequenceMatcher

SIMILARITY_THRESHOLD = 0.85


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


def similarity_score(r1: dict, r2: dict) -> float:
    n1 = r1["full_name"].lower()
    n2 = r2["full_name"].lower()
    phone_same = bool(r1["phone"] and r1["phone"] == r2["phone"])
    city_same = r1["city"].lower() == r2["city"].lower()

    # Early exit: even with identical city (0.15), if phone differs (0.0) and name length
    # differs by > 3 chars, weighted score cannot reach SIMILARITY_THRESHOLD (0.85)
    if not phone_same and abs(len(n1) - len(n2)) > 3:
        return 0.0

    # Quick upper-bound check using SequenceMatcher.real_quick_ratio() before full ratio()
    matcher = SequenceMatcher(None, n1, n2)
    max_possible = (0.45 if phone_same else 0.0) + (0.40 * matcher.real_quick_ratio()) + (0.15 if city_same else 0.0)
    if max_possible < SIMILARITY_THRESHOLD:
        return 0.0

    phone_match = 1.0 if phone_same else 0.0
    city_sim = 1.0 if city_same else 0.0
    name_sim = matcher.ratio()
    return (0.45 * phone_match) + (0.40 * name_sim) + (0.15 * city_sim)


def process_block(block_key: str, records: list):
    emit_counter("Blocks_Evaluated", 1)
    # Sort deterministically by record_id so the earliest record is always treated as Master
    records.sort(key=lambda r: r["record_id"])

    unique_records = []
    seen_hashes = {}

    for rec in records:
        sig = compute_exact_signature(rec)
        if sig in seen_hashes:
            master_id = seen_hashes[sig]
            emit_counter("Raw_Exact_Duplicate_Hits", 1)
            print(f"DUPLICATE_EXACT\t{rec['record_id']}\t{master_id}\t1.000\t{json.dumps(rec)}")
            continue

        matched_master = None
        best_score = 0.0
        for u_rec in unique_records:
            score = similarity_score(rec, u_rec)
            if score >= SIMILARITY_THRESHOLD and score > best_score:
                best_score = score
                matched_master = u_rec["record_id"]

        if matched_master:
            emit_counter("Raw_Fuzzy_Duplicate_Hits", 1)
            print(f"DUPLICATE_FUZZY\t{rec['record_id']}\t{matched_master}\t{best_score:.3f}\t{json.dumps(rec)}")
        else:
            seen_hashes[sig] = rec["record_id"]
            unique_records.append(rec)
            emit_counter("Raw_Unique_Pass_Hits", 1)
            print(f"UNIQUE\t{rec['record_id']}\t-\t1.000\t{json.dumps(rec)}")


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
            process_block(current_key, current_records)
            current_records = []

        current_key = key
        current_records.append(record)

    if current_key is not None and current_records:
        process_block(current_key, current_records)


if __name__ == "__main__":
    main()