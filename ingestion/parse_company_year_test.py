from pathlib import Path

from ingestion.ingest_documents import parse_company_year


def main():

    test_files = [
        "2024_Apple.pdf",
        "2024_AnnualReport_Apple.pdf",
        "Annual-Report-2024_Ecoreco-Park-Pvt-Ltd.pdf",
        "Apple_2024.pdf",
        "FY25_Apple.pdf",
        "prosus-financial-results-fy26-booklet.pdf"
    ]

    for file_name in test_files:

        company, year = parse_company_year(
            Path(file_name)
        )

        print(f"\nFile: {file_name}")
        print(f"Company: {company}")
        print(f"Year: {year}")


if __name__ == "__main__":
    main()