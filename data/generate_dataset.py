import csv
import os
import random
import argparse

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Ananya", "Diya", "Priya", "Kavya", "Riya", "Sneha",
    "Rohan", "Vikram", "Neha", "Pooja", "Rahul", "Amit", "Suresh", "Meera"
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Bhatt", "Joshi", "Rawat", "Negi", "Bisht",
    "Patel", "Singh", "Kumar", "Nair", "Reddy", "Mehta", "Malhotra", "Kapoor"
]

CITIES = [
    "Dehradun", "Delhi", "Mumbai", "Bengaluru", "Hyderabad",
    "Pune", "Chennai", "Kolkata", "Jaipur", "Chandigarh"
]

DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "company.org"]


def introduce_typo(text: str) -> str:
    if len(text) < 4:
        return text
    idx = random.randint(1, len(text) - 2)
    chars = list(text)
    # Swap two adjacent characters to simulate human data-entry typo
    chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
    return "".join(chars)


def generate_dataset(output_path: str, total_records: int, dup_ratio: float = 0.20):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    random.seed(42)

    unique_count = int(total_records * (1 - dup_ratio))
    base_records = []

    for i in range(1, unique_count + 1):
        fname = random.choice(FIRST_NAMES)
        lname = random.choice(LAST_NAMES)
        city = random.choice(CITIES)
        phone = f"9{random.randint(100000000, 999999999)}"
        email = f"{fname.lower()}.{lname.lower()}{random.randint(1, 999)}@{random.choice(DOMAINS)}"
        base_records.append({
            "record_id": f"REC-{i:07d}",
            "full_name": f"{fname} {lname}",
            "email": email,
            "phone": phone,
            "city": city
        })

    all_records = list(base_records)
    dup_count = total_records - unique_count

    for j in range(1, dup_count + 1):
        orig = random.choice(base_records)
        if j % 2 == 0:
            # Exact duplicate with a new ingest ID
            dup = dict(orig)
            dup["record_id"] = f"REC-{unique_count + j:07d}"
        else:
            # Fuzzy / noisy duplicate (typo in name or formatting difference in phone/case)
            dup = {
                "record_id": f"REC-{unique_count + j:07d}",
                "full_name": introduce_typo(orig["full_name"]).upper(),
                "email": orig["email"].replace(".", "_"),
                "phone": f"+91-{orig['phone']}",
                "city": orig["city"].lower()
            }
        all_records.append(dup)

    random.shuffle(all_records)

    with open(output_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["record_id", "full_name", "email", "phone", "city"])
        writer.writeheader()
        writer.writerows(all_records)

    print(f"[OK] Generated {len(all_records):,} records at '{output_path}' (~{int(dup_ratio*100)}% duplicates).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate large dataset with duplicates")
    parser.add_argument("--rows", type=int, default=50000, help="Total number of records to generate")
    parser.add_argument("--out", type=str, default="data/customers_large.csv", help="Output CSV file path")
    args = parser.parse_args()
    generate_dataset(args.out, args.rows)