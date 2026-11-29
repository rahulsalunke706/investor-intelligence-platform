import os

from dotenv import load_dotenv
from vectorstore.azure_ai_search import AzureAISearchVectorStore
from rag.kpi_extractor_rag import Retriever


load_dotenv()

vector_store = AzureAISearchVectorStore(
    endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
    api_key=os.getenv("AZURE_SEARCH_API_KEY"),
    index_name=os.getenv("AZURE_SEARCH_INDEX_NAME")
)

retriever = Retriever(
    vector_store.client
)

documents = retriever.invoke(
    query="profit",
    top_k=5
)

print(f"Retrieved {len(documents)} documents\n")

for idx, doc in enumerate(documents, start=1):

    print(f"Result {idx}")

    print(doc.page_content[:300])

    print("-" * 60)