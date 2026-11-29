import os
from types import SimpleNamespace

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from database.save_metrics import save_metrics
from llm.openrouter import get_structured_completion
from vectorstore.azure_ai_search import AzureAISearchVectorStore
load_dotenv()


class FinancialMetrics(BaseModel):


    revenue: str | int | None = Field(
        None,
        alias="Revenue"
    )

    net_income: str | int | None = Field(
        None,
        alias="Net Income"
    )

    operating_income: str | int | None = Field(
        None,
        alias="Operating Income"
    )

    cash_flow: str | int | None = Field(
        None,
        alias="Cash Flow from Operating Activities"
    )

    total_assets: str | int | None = Field(
        None,
        alias="Total Assets"
    )

    total_liabilities: str | int | None = Field(
        None,
        alias="Total Liabilities"
    )

    risk_factors: str | list | None = Field(
        None,
        alias="Top Risk Factors"
    )

    growth_drivers: str | list | None = Field(
        None,
        alias="Top Growth Drivers"
    )
    

class Retriever:

    def __init__(self, client):
        self.client = client

    def invoke(
        self,
        query: str,
        company: str | None = None,
        year: int | None = None,
        top_k: int = 20
    ) -> list:
            
        filter_expr = None
        if company and year:
            filter_expr = (
                f"company eq '{company}' "
                f"and year eq '{year}'"
            )
        results = (
            self.client.search(
                search_text=query,
                top=top_k,
                filter=filter_expr
            )
            if filter_expr
            else self.client.search(
                search_text=query,
                top=top_k
            )
        )

        documents = []
        for result in results:        
            content = result.get("content", "")
            documents.append(
                SimpleNamespace(
                    page_content=content
                )
            )   
        return documents

def retrieve_context(
    retriever: Retriever,
    company: str,
    year: int
) -> str:
    """
    Retrieve broad financial context from the vector store.
    """

    query = f"""
    Annual report financial statements,
    income statement,
    balance sheet,
    cash flow statement,
    risks,
    growth drivers,
    financial performance
    for {company} fiscal year {year}
    """

    documents = retriever.invoke(
        query=query,
        company=company,
        year=year,
        top_k=20
    )

    return "\n\n".join(
        doc.page_content
        for doc in documents
    )

def build_extraction_prompt(
    company: str,
    year: int,
    context: str
) -> str:
    return f"""
You are an expert financial analyst.

Company: {company}
Year: {year}

Context:
{context}

Extract the following information:

1. Revenue
2. Net Income
3. Operating Income
4. Cash Flow from Operating Activities
5. Total Assets
6. Total Liabilities
7. Top Risk Factors
8. Top Growth Drivers

Financial values must be returned as numbers only.

Do not include:
- Currency symbols
- Units
- Commas
- Million/Billion text

Examples:

✅ 11650
✅ 472

❌ 11 650 US$'m
❌ $11.6 billion
❌ 472 million

Instructions:
- Use only the provided context.
- Return null if information is unavailable.
- Financial values must match the report exactly.
- Return ONLY valid JSON.
- Do not provide explanations.
- Do not provide analysis.
- Do not provide markdown.
- Do not provide headings.
- Do not provide tables.
- Response must start with {{ and end with }}.

"""
def extract_financial_metrics(
    retriever: Retriever,
    company: str,
    year: int
) -> dict:

    context = retrieve_context(
        retriever=retriever,
        company=company,
        year=year
    )

    prompt = build_extraction_prompt(
        company=company,
        year=year,
        context=context
    )

    metrics = get_structured_completion(
        prompt=prompt,
        response_model=FinancialMetrics
    )

    return metrics.model_dump()

def main():
    
     # local testing only
    company = "prosus-financial-results-fy26-booklet"
    year = ""

    vector_store = AzureAISearchVectorStore(
        endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
        api_key=os.getenv("AZURE_SEARCH_API_KEY"),
        index_name=os.getenv("AZURE_SEARCH_INDEX_NAME")
    )

    retriever = Retriever(
        vector_store.client
    )
    results = extract_financial_metrics(
        retriever=retriever,
        company=company,
        year=year
    )
    save_metrics(
    company=company,
    year=year,
    metrics=results
    )

    print(f"\nExtracted KPIs for {company} {year}\n")

    for key, value in results.items():
        print(f"{key}:")
        print(value)
        print("-" * 80)


if __name__ == "__main__":
    main()


            