import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

COMPANIES_FILE = ROOT / "data" / "companies.jsonl"
SUMMARIES_FILE = ROOT / "summaries" / "v4.jsonl"

REQUIRED_HEADINGS = [
    "### Company Profile",
    "### Ownership",
    "### Financial Performance",
    "### Risk Indicators",
]


def load_jsonl(file_path):
    records = []

    with file_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {error}"
                )

    return records


def count_words(text):
    return len(re.findall(r"\b[\w.,%-]+\b", text))


def main():
    companies = load_jsonl(COMPANIES_FILE)
    summaries = load_jsonl(SUMMARIES_FILE)

    company_ids = [
        company["registrationNumber"] for company in companies
    ]

    summary_ids = [
        summary["registrationNumber"] for summary in summaries
    ]

    print("=" * 55)
    print("ONECREDIT SUMMARY EVALUATION")
    print("=" * 55)

    print(f"\nInput companies: {len(companies)}")
    print(f"Generated summaries: {len(summaries)}")

    duplicate_ids = len(summary_ids) - len(set(summary_ids))

    missing_ids = set(company_ids) - set(summary_ids)
    extra_ids = set(summary_ids) - set(company_ids)

    print(f"\nDuplicate summaries: {duplicate_ids}")
    print(f"Missing summaries: {len(missing_ids)}")
    print(f"Unexpected summaries: {len(extra_ids)}")

    word_counts = []
    word_count_failures = []
    heading_failures = []
    empty_summaries = []

    for item in summaries:
        registration_number = item["registrationNumber"]
        summary_text = item.get("summary", "")

        words = count_words(summary_text)
        word_counts.append(words)

        if not summary_text.strip():
            empty_summaries.append(registration_number)

        if not 120 <= words <= 180:
            word_count_failures.append(
                (registration_number, words)
            )

        missing_headings = [
            heading
            for heading in REQUIRED_HEADINGS
            if heading not in summary_text
        ]

        if missing_headings:
            heading_failures.append(
                (registration_number, missing_headings)
            )

    print("\n--- QUALITY CHECKS ---")

    print(
        f"Word count passed: "
        f"{len(summaries) - len(word_count_failures)}/{len(summaries)}"
    )

    print(
        f"Required headings passed: "
        f"{len(summaries) - len(heading_failures)}/{len(summaries)}"
    )

    print(f"Empty summaries: {len(empty_summaries)}")

    if word_counts:
        print(f"Shortest summary: {min(word_counts)} words")
        print(f"Longest summary: {max(word_counts)} words")
        print(
            f"Average summary length: "
            f"{sum(word_counts) / len(word_counts):.1f} words"
        )

    if missing_ids:
        print("\nMissing registration numbers:")
        for item in sorted(missing_ids):
            print(item)

    if extra_ids:
        print("\nUnexpected registration numbers:")
        for item in sorted(extra_ids):
            print(item)

    if word_count_failures:
        print("\nWord count failures:")
        for registration_number, words in word_count_failures:
            print(f"{registration_number}: {words} words")

    if heading_failures:
        print("\nMissing heading failures:")
        for registration_number, headings in heading_failures:
            print(f"{registration_number}: {headings}")

    if empty_summaries:
        print("\nEmpty summaries:")
        for registration_number in empty_summaries:
            print(registration_number)

    print("\n" + "=" * 55)
    print("EVALUATION COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    main()
