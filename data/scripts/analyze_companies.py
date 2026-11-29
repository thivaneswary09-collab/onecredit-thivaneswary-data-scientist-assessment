import json
from pathlib import Path


DATA_FILE = Path("data/companies.jsonl")


def load_companies():
    """Load all company records from the JSONL dataset."""

    companies = []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                companies.append(json.loads(line))

    return companies


def analyse_company(company):
    """Extract useful facts about one company."""

    profile = company.get("profile", {})
    relationships = company.get("relationships", {})
    financials = company.get("financials", {})
    litigation = company.get("litigation", {})

    years = sorted(
        financials.get("years", []),
        key=lambda item: item["financialYear"]
    )

    directors = relationships.get("directors", [])
    shareholders = relationships.get("shareholders", [])
    cases = litigation.get("cases", [])

    result = {
        "registrationNumber": company.get("registrationNumber"),
        "companyName": profile.get("companyName", "Unknown"),
        "industry": profile.get("industry", "Unknown"),
        "state": profile.get("state", "Unknown"),
        "status": profile.get("status", "Unknown"),
        "business": profile.get("natureOfBusiness", "Unknown"),
        "directorCount": len(directors),
        "shareholderCount": len(shareholders),
        "litigationCount": len(cases),
        "financialYearsAvailable": len(years),
        "financialDataAvailable": bool(years),
        "financialTrend": {},
        "auditOpinions": [],
    }

    if not years:
        return result

    first_year = years[0]
    latest_year = years[-1]

    first_statements = first_year.get("statements", {})
    latest_statements = latest_year.get("statements", {})

    revenue_start = first_statements.get("revenue")
    revenue_end = latest_statements.get("revenue")

    profit_start = first_statements.get("profitAfterTax")
    profit_end = latest_statements.get("profitAfterTax")

    def percentage_change(start, end):
        if start is None or end is None or start == 0:
            return None

        return round(((end - start) / abs(start)) * 100, 2)

    result["financialTrend"] = {
        "firstYear": first_year["financialYear"],
        "latestYear": latest_year["financialYear"],
        "revenueStart": revenue_start,
        "revenueLatest": revenue_end,
        "revenueChangePercent": percentage_change(
            revenue_start, revenue_end
        ),
        "profitStart": profit_start,
        "profitLatest": profit_end,
        "profitChangePercent": percentage_change(
            profit_start, profit_end
        ),
        "latestFreeCashFlow": (
            latest_year.get("ratiosAndMetrics", {})
            .get("liquidityAndCashFlow", {})
            .get("freeCashFlow")
        ),
    }

    result["auditOpinions"] = [
        {
            "year": year["financialYear"],
            "opinion": year.get("audit", {}).get("opinion", "Unknown"),
        }
        for year in years
    ]

    return result


def main():
    companies = load_companies()

    print("=" * 60)
    print("COMPANY ANALYSIS ENGINE")
    print("=" * 60)

    print(f"\nTotal companies analysed: {len(companies)}")

    for company in companies[:3]:
        analysis = analyse_company(company)

        print("\n" + "=" * 60)
        print(analysis["companyName"])
        print("=" * 60)

        print("Registration:", analysis["registrationNumber"])
        print("Industry:", analysis["industry"])
        print("Location:", analysis["state"])
        print("Status:", analysis["status"])
        print("Directors:", analysis["directorCount"])
        print("Shareholders:", analysis["shareholderCount"])
        print("Litigation cases:", analysis["litigationCount"])

        print("\nFinancial analysis:")
        print(json.dumps(
            analysis["financialTrend"],
            indent=4
        ))

        print("\nAudit opinions:")
        print(json.dumps(
            analysis["auditOpinions"],
            indent=4
        ))

    print("\nAnalysis completed successfully.")


if __name__ == "__main__":
    main()
