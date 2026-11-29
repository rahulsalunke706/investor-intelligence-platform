import os
from dotenv import load_dotenv
from pathlib import Path
from ingestion.pdf_to_markdown import PDFToMarkdownConverter
from ingestion.semantic_chunker import chunk_markdown
from vectorstore.azure_ai_search import AzureAISearchVectorStore

load_dotenv()
from rag.kpi_extractor_rag import Retriever
from rag.kpi_extractor_rag import extract_financial_metrics
from database.save_metrics import save_metrics

import re
from pathlib import Path


def parse_company_year(
    pdf_file: Path
) -> tuple[str, str]:

    stem = pdf_file.stem

    # Find first 4-digit year
    # First try standard year format (2024, 2025, etc.)
    match = re.search(r"20\d{2}", stem)
    if match:
        year = match.group(0)
    else:
        # Try FY24, FY25, FY26 format
        fy_match = re.search(
            r"FY(\d{2})",
            stem,
            re.IGNORECASE
        )
        if fy_match:
            year = f"20{fy_match.group(1)}"
        else:
            year = ""

    company = stem

    if "_" in stem:
        parts = stem.split("_")

        # 2024_Apple.pdf
        if parts[0].isdigit():
            company = parts[-1]

        # Annual-Report-2024_Ecoreco-Park-Pvt-Ltd.pdf
        elif year:
            if parts[-1] == year:
                company = parts[0]
            else:
                company = parts[-1]

        # Apple_2024.pdf
        else:
            company = parts[0]

    company = re.sub(r"20\d{2}", "", company)
    company = company.strip("_- ")

    return company, year

def ingest_document(
    pdf_path: str,
    embeddings,
    vector_store
) -> None:
    """
    Ingest a single PDF document.
    """
    pdf_file = Path(pdf_path)

    company, year = parse_company_year(pdf_file)
    print(f"Ingesting {pdf_file.name} as company={company!r}, year={year!r}")

    converter = PDFToMarkdownConverter()

    markdown_file = converter.convert_pdf(
        pdf_path=pdf_path,
        output_dir="data/markdown"
    )

    chunks = chunk_markdown(
        markdown_file=markdown_file,
        embeddings=embeddings
    )

    print(f"Generated {len(chunks)} chunks for {pdf_file.name}")
    
    ##vector_store.add_documents(chunks): we have used this when we were using chroma db vector serach.

    vector_store.upload_chunks(
    chunks=chunks,
    embeddings=embeddings,
    company=company,
    year=year,
    source_file=pdf_file.name
)

    metrics = extract_financial_metrics(
        retriever=Retriever(vector_store.client),
        company=company,
        year=year
        )
    print(f"Extracted metrics for {company}:")
    print(metrics)

    if metrics:
        save_metrics(
        company=company,
        year=year,
        metrics=metrics
        )
    print("Metrics saved to PostgreSQL")

    # Extract financial metrics using the newly ingested data
    # metrics = extract_financial_metrics(
    #     retriever=Retriever(vector_store.client),
    #     company=company,
    #     year=int(year) if year.isdigit() else None
    # )

    # Persist metrics to PostgreSQL
    # if metrics:
    #     save_metrics(company=company, year=int(year) if str(year).isdigit() else None, metrics=metrics)

def ingest_directory(input_dir: str) -> None:

    from langchain_community.embeddings import OllamaEmbeddings

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    vector_store = AzureAISearchVectorStore(
    endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
    api_key=os.getenv("AZURE_SEARCH_API_KEY"),
    index_name=os.getenv("AZURE_SEARCH_INDEX_NAME")
)

    pdf_files = list(Path(input_dir).glob("*.pdf"))

    print(f"Found {len(pdf_files)} PDF(s)")

    for pdf_file in pdf_files:
        ingest_document(
            pdf_path=str(pdf_file),
            embeddings=embeddings,
            vector_store=vector_store
        )
if __name__ == "__main__":
    ingest_directory("data/raw_pdfs")

