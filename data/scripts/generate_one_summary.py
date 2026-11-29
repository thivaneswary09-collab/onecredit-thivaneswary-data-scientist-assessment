import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Configuration
PROJECT_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_DIR / "data" / "companies.jsonl"
OUTPUT_DIR = PROJECT_DIR / "summaries"
OUTPUT_FILE = OUTPUT_DIR / "v3.jsonl"

MODEL_NAME = "gemini-3.5-flash-lite"

load_dotenv(PROJECT_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")


# Load the first company
def load_first_company():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        first_line = file.readline()

    if not first_line.strip():
        raise ValueError("Company dataset is empty.")

    return json.loads(first_line)


# Build the prompt
def build_prompt(company):
    company_data = json.dumps(
        company,
        ensure_ascii=False,
        indent=2
    )

    return f"""
You are a professional Malaysian corporate research analyst.

Write a factual company summary using ONLY the supplied data.

REQUIREMENTS:
- Write between 120 and 180 words.
- Aim for approximately 145 words.
- Use clear professional business English.
- Do not invent facts or unsupported explanations.
- Do not assume the registered state is the headquarters.
- Clearly distinguish directors from shareholders.
- Do not call shareholders directors unless the data confirms
  they hold both roles.
- Do not invent reasons for financial changes.
- Do not treat an unqualified audit opinion as proof of
  an absence of financial risks.
- If there are no litigation records, say no cases are
  recorded in the supplied dataset.
- Use RM for Malaysian Ringgit.

Use exactly these four headings:

### Company Profile
Include company name, registration number, status,
incorporation date, industry, business activity and
share capital where available.

### Ownership
Include directors and shareholders separately.
Mention the largest shareholder and percentage where available.

### Financial Performance
Compare earliest and latest financial years.
Mention revenue, profit, margins and cash flow trends.

### Risk Indicators
Mention audit opinions, financial indicators
and litigation records.

Do not include an introduction or conclusion outside
these four sections.

Keep the entire summary between 120 and 180 words.

COMPANY DATA:

{company_data}
"""


# Generate summary
def generate_summary(company):
    client = genai.Client(api_key=API_KEY)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=build_prompt(company)
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text.strip()

    finally:
        client.close()


# Validate summary
def validate_summary(summary):
    word_count = len(summary.split())

    print(f"Word count: {word_count}")

    if not 120 <= word_count <= 180:
        raise ValueError(
            f"Summary has {word_count} words. "
            "Expected 120-180 words. Output not saved."
        )

    headings = [
        "### Company Profile",
        "### Ownership",
        "### Financial Performance",
        "### Risk Indicators"
    ]

    for heading in headings:
        if heading not in summary:
            raise ValueError(f"Missing heading: {heading}")


# Save JSONL output
def save_summary(company, summary):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    result = {
        "registrationNumber": company["registrationNumber"],
        "summary": summary
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        file.write(json.dumps(result, ensure_ascii=False) + "\n")

    print(f"Saved to: {OUTPUT_FILE}")


# Main program
def main():
    print("Generating Version 3 summary...")
    print(f"Model: {MODEL_NAME}")

    company = load_first_company()

    print(
        "Company:",
        company["profile"].get("companyName", "Unknown")
    )

    summary = generate_summary(company)

    validate_summary(summary)

    save_summary(company, summary)

    print("\nVERSION 3 SUMMARY GENERATED SUCCESSFULLY")
    print("=" * 60)
    print(summary)
    print("=" * 60)


if __name__ == "__main__":
    main()
