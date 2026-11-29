
import json
import os
import re
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_DIR / "data" / "companies.jsonl"
OUTPUT_DIR = PROJECT_DIR / "summaries"
OUTPUT_FILE = OUTPUT_DIR / "v4.jsonl"

MODEL_NAME = "gemini-3.5-flash-lite"

MIN_WORDS = 120
MAX_WORDS = 180

MAX_API_ATTEMPTS = 3
MAX_VALIDATION_ATTEMPTS = 2

DELAY_BETWEEN_COMPANIES = 2

load_dotenv(PROJECT_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")


# --------------------------------------------------
# 2. LOAD ALL COMPANIES
# --------------------------------------------------

def load_companies():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    companies = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                company = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}"
                ) from error

            if "registrationNumber" not in company:
                raise ValueError(
                    f"Missing registration number on line {line_number}"
                )

            companies.append(company)

    registration_numbers = [
        company["registrationNumber"]
        for company in companies
    ]

    if len(registration_numbers) != len(set(registration_numbers)):
        raise ValueError(
            "Duplicate company registration numbers found."
        )

    return companies


# --------------------------------------------------
# 3. BUILD THE SUMMARY PROMPT
# --------------------------------------------------

def build_prompt(company):

    company_data = json.dumps(
        company,
        ensure_ascii=False,
        indent=2
    )

    return f"""
You are a professional Malaysian corporate research analyst.

Prepare a concise, evidence-based company summary for
a business and credit assessment team.

STRICT REQUIREMENTS:

1. Write between 120 and 180 words.
2. Aim for approximately 150 words.
3. Use professional business English.
4. Use ONLY information in the supplied company data.
5. Never invent company information.
6. Distinguish directors from shareholders.
7. Do not assume the registered state is the headquarters.
8. Do not invent explanations for financial changes.
9. Use RM for Malaysian Ringgit.
10. Do not treat an unqualified audit opinion as proof
    that a company has no financial risks.
11. If there are no litigation cases, say that no cases
    are recorded in the supplied dataset.
12. Do not describe missing information as a negative finding.
13. Do not calculate or invent financial ratios.
14. Mention negative free cash flow when the data provides it.
15. Use the earliest and latest available financial years
    for meaningful comparisons.

USE EXACTLY THESE FOUR HEADINGS:

### Company Profile
Summarise the company name, registration number,
business status, incorporation date, industry,
nature of business and share capital where available.

### Ownership
Summarise the number of directors and shareholders.
Mention the largest shareholder and ownership percentage
where available. Keep these roles separate.

### Financial Performance
Discuss revenue, profit, profit margins and cash flow
trends across available financial years.
Include negative free cash flow where relevant.

### Risk Indicators
Discuss audit opinions, available financial indicators
and litigation records. Use only supported information.

Do not add an introduction or conclusion outside
these four sections.

The complete summary must contain 120 to 180 words.

COMPANY DATA:

{company_data}
"""


# --------------------------------------------------
# 4. VALIDATE THE SUMMARY
# --------------------------------------------------

def validate_summary(summary):

    word_count = len(summary.split())

    required_headings = [
        "### Company Profile",
        "### Ownership",
        "### Financial Performance",
        "### Risk Indicators"
    ]

    missing_headings = [
        heading
        for heading in required_headings
        if heading not in summary
    ]

    if not MIN_WORDS <= word_count <= MAX_WORDS:
        return False, (
            f"Word count {word_count} is outside "
            f"the {MIN_WORDS}-{MAX_WORDS} range."
        )

    if missing_headings:
        return False, (
            f"Missing headings: {missing_headings}"
        )

    return True, f"{word_count} words"


# --------------------------------------------------
# 5. GENERATE WITH API RETRIES
# --------------------------------------------------

def call_gemini(client, prompt):

    for attempt in range(1, MAX_API_ATTEMPTS + 1):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text.strip()

        except Exception as error:

            print(
                f"API attempt {attempt}/{MAX_API_ATTEMPTS} failed: "
                f"{error}"
            )

            if attempt == MAX_API_ATTEMPTS:
                raise

            wait_seconds = 2 ** attempt

            print(f"Retrying in {wait_seconds} seconds...")
            time.sleep(wait_seconds)


# --------------------------------------------------
# 6. GENERATE AND VALIDATE ONE COMPANY
# --------------------------------------------------

def generate_company_summary(client, company):

    prompt = build_prompt(company)

    for attempt in range(1, MAX_VALIDATION_ATTEMPTS + 1):

        summary = call_gemini(client, prompt)

        is_valid, message = validate_summary(summary)

        if is_valid:
            return summary

        print(f"Validation attempt {attempt}: {message}")

        prompt = f"""
Your previous summary did not meet the requirements.

Please rewrite it.

Correction required:
{message}

The new summary MUST contain 120 to 180 words
and include all four required headings.

Use only the original company data below.
Do not invent information.

{build_prompt(company)}
"""

    raise ValueError(
        "Summary failed validation after retry."
    )


# --------------------------------------------------
# 7. LOAD EXISTING OUTPUT FOR RESUMING
# --------------------------------------------------

def load_existing_results():

    completed = {}

    if not OUTPUT_FILE.exists():
        return completed

    with OUTPUT_FILE.open("r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            record = json.loads(line)

            registration_number = record["registrationNumber"]

            if registration_number in completed:
                raise ValueError(
                    f"Duplicate output record: {registration_number}"
                )

            completed[registration_number] = record

    return completed


# --------------------------------------------------
# 8. SAVE ONE RESULT IMMEDIATELY
# --------------------------------------------------

def save_result(company, summary):

    result = {
        "registrationNumber": company["registrationNumber"],
        "summary": summary
    }

    with OUTPUT_FILE.open("a", encoding="utf-8") as file:

        file.write(
            json.dumps(result, ensure_ascii=False) + "\n"
        )


# --------------------------------------------------
# 9. MAIN PROGRAM
# --------------------------------------------------

def main():

    print("=" * 60)
    print("ONE CREDIT - COMPANY SUMMARY GENERATOR")
    print("Version 4 - Full Dataset")
    print("=" * 60)

    companies = load_companies()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    completed = load_existing_results()

    print(f"\nTotal companies: {len(companies)}")
    print(f"Already completed: {len(completed)}")

    remaining = [
        company
        for company in companies
        if company["registrationNumber"] not in completed
    ]

    print(f"Remaining: {len(remaining)}")
    print(f"Output file: {OUTPUT_FILE}")

    if not remaining:
        print("\nAll company summaries have already been generated.")
        return

    client = genai.Client(api_key=API_KEY)

    successful = 0
    failed = []

    try:

        for index, company in enumerate(remaining, start=1):

            registration_number = company["registrationNumber"]

            company_name = (
                company.get("profile", {})
                .get("companyName", "Unknown")
            )

            print("\n" + "-" * 60)
            print(f"Progress: {index}/{len(remaining)}")
            print(f"Company: {company_name}")
            print(f"Registration: {registration_number}")

            try:

                summary = generate_company_summary(
                    client,
                    company
                )

                is_valid, message = validate_summary(summary)

                if not is_valid:
                    raise ValueError(message)

                save_result(company, summary)

                successful += 1

                print(f"SUCCESS: {message}")
                print("Summary saved.")

            except Exception as error:

                failed.append(registration_number)

                print(f"FAILED: {registration_number}")
                print(f"Reason: {error}")

            if index < len(remaining):
                time.sleep(DELAY_BETWEEN_COMPANIES)

    finally:
        client.close()

    final_completed = load_existing_results()

    print("\n" + "=" * 60)
    print("GENERATION REPORT")
    print("=" * 60)

    print(f"Total companies: {len(companies)}")
    print(f"New successful summaries: {successful}")
    print(f"Total saved summaries: {len(final_completed)}")
    print(f"Failed in this run: {len(failed)}")

    if failed:
        print("\nFailed registration numbers:")
        for registration_number in failed:
            print(f"- {registration_number}")

        print("\nRun the script again to retry missing companies.")

    if len(final_completed) == len(companies):
        print("\nALL 50 COMPANY SUMMARIES COMPLETED SUCCESSFULLY.")

    print(f"\nOutput: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
