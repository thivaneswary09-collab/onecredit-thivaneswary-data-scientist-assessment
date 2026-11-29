import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

companies_file = ROOT / "data" / "companies.jsonl"
summaries_file = ROOT / "summaries" / "v4.jsonl"

with companies_file.open(encoding="utf-8") as f:
    companies = [json.loads(line) for line in f if line.strip()]

with summaries_file.open(encoding="utf-8") as f:
    summaries = {
        item["registrationNumber"]: item["summary"]
        for line in f if line.strip()
        for item in [json.loads(line)]
    }

# Select a mix of company records for manual review.
selected = companies[:5]

for company in selected:
    registration = company["registrationNumber"]

    print("\n" + "=" * 70)
    print("COMPANY:", registration)
    print("=" * 70)

    print("\nORIGINAL COMPANY DATA:")
    print(json.dumps(company, indent=2, ensure_ascii=False))

    print("\nGENERATED SUMMARY:")
    print(summaries.get(registration, "SUMMARY NOT FOUND"))

    print("\n" + "=" * 70)
