import json
from pathlib import Path
from collections import Counter

DATA_FILE = Path("data/companies.jsonl")

# Load dataset
companies = []

with DATA_FILE.open("r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            companies.append(json.loads(line))

print("=" * 60)
print("DATA EXPLORATION REPORT")
print("=" * 60)

# 1. Total companies
print(f"\nTotal companies: {len(companies)}")

# 2. Industry distribution
industries = Counter(
    company.get("profile", {}).get("industry", "Unknown")
    for company in companies
)

print("\nCompanies by industry:")
for industry, count in industries.most_common():
    print(f"{industry}: {count}")

# 3. State distribution
states = Counter(
    company.get("profile", {}).get("state", "Unknown")
    for company in companies
)

print("\nCompanies by state:")
for state, count in states.most_common():
    print(f"{state}: {count}")

# 4. Financial records
financial_counts = [
    len(company.get("financials", {}).get("years", []))
    for company in companies
]

print("\nFinancial records:")
print(f"Companies with financial data: "
      f"{sum(count > 0 for count in financial_counts)}")

print(f"Companies without financial data: "
      f"{sum(count == 0 for count in financial_counts)}")

print(f"Average financial years per company: "
      f"{sum(financial_counts) / len(companies):.2f}")

# 5. Litigation / court cases
litigation_counts = [
    len(company.get("litigation", {}).get("cases", []))
    for company in companies
]

print("\nLitigation:")
print(f"Companies with court cases: "
      f"{sum(count > 0 for count in litigation_counts)}")

print(f"Companies without court cases: "
      f"{sum(count == 0 for count in litigation_counts)}")

print(f"Total court cases: {sum(litigation_counts)}")

# 6. Duplicate registration numbers
registration_numbers = [
    company.get("registrationNumber")
    for company in companies
]

duplicates = [
    number
    for number, count in Counter(registration_numbers).items()
    if count > 1
]

print("\nDuplicate registration numbers:")
print(duplicates if duplicates else "No duplicates found")

# 7. Top-level field completeness
print("\nMissing top-level fields:")
expected_fields = [
    "registrationNumber",
    "profile",
    "relationships",
    "financials",
    "litigation",
]

for field in expected_fields:
    missing = sum(field not in company for company in companies)
    print(f"{field}: {missing} missing")

print("\nEDA COMPLETE")
print("=" * 60)