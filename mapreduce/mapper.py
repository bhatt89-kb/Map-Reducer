#!/usr/bin/env python3
import sys
import csv
import re
import json


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    return digits[-10:] if len(digits) >= 10 else digits


def normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def build_blocking_keys(full_name: str, city: str, phone: str) -> list:
    clean_name = normalize_text(full_name)
    clean_city = normalize_text(city)
    clean_phone = normalize_phone(phone)

    name_prefix = clean_name[:4] if len(clean_name) >= 4 else clean_name
    city_prefix = clean_city[:3] if len(clean_city) >= 3 else clean_city
    phone_suffix = clean_phone[-4:] if len(clean_phone) >= 4 else clean_phone

    # Extract last-name initial to keep B2 buckets granular and prevent quadratic slowdown
    parts = (full_name or "").strip().lower().split()
    last_initial = re.sub(r"[^a-z]", "", parts[-1])[:1] if len(parts) > 1 else ""

    # Two complementary blocking passes:
    # B1 catches typos in names (grouped by city + last 4 digits of phone)
    # B2 catches typos/changes in phone numbers (grouped by city + first 4 chars of name + last initial)
    key_phone_block = f"B1_{city_prefix}_{phone_suffix}"
    key_name_block = f"B2_{city_prefix}_{name_prefix}_{last_initial}"

    return [key_phone_block, key_name_block]


def main():
    reader = csv.reader(sys.stdin)
    for row in reader:
        if not row or len(row) < 5:
            continue
        if row[0].strip().lower() == "record_id":
            continue

        record_id, full_name, email, phone, city = [col.strip() for col in row[:5]]
        norm_phone = normalize_phone(phone)

        payload = {
            "record_id": record_id,
            "full_name": full_name,
            "email": email,
            "phone": norm_phone,
            "city": city.title()
        }
        serialized = json.dumps(payload)

        # Emit record under both blocking keys + Hadoop Streaming mapper counter
        for b_key in build_blocking_keys(full_name, city, phone):
            print(f"{b_key}\t{serialized}")

        sys.stderr.write("reporter:counter:Deduplication,Mapper_Records_Processed,1\n")


if __name__ == "__main__":
    main()