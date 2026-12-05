import uuid

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from types import SimpleNamespace


class AzureAISearchVectorStore:
    """Azure AI Search vector store."""

    def __init__(self, endpoint: str, api_key: str, index_name: str) -> None:
        self.client = SearchClient(
            endpoint=endpoint,
            index_name=index_name,
            credential=AzureKeyCredential(api_key),
        )

    def upload_chunks(
        self, chunks, embeddings, company: str, year: str, source_file: str
    ) -> None:
        """
        Upload chunks to Azure AI Search.
        """

        documents = []
        print("TYPE OF CHUNKS:", type(chunks))
        print("TOTAL CHUNKS:", len(chunks))

        if len(chunks) > 0:
            print("FIRST CHUNK TYPE:", type(chunks[0]))
            print("FIRST CHUNK:", chunks[0])

        # Extract all chunk text
        texts = [chunk.page_content for chunk in chunks]

        print(f"Generating embeddings for {len(texts)} chunks...")

        # Single API call instead of N API calls
        vectors = embeddings.embed_documents(texts)

        print(f"Generated {len(vectors)} embeddings.")

        for chunk, vector in zip(chunks, vectors):

            documents.append(
                {
                    "id": str(uuid.uuid4()),
                    "company": company,
                    "year": year,
                    "source_file": source_file,
                    "content": chunk.page_content,
                    "content_vector": vector,
                }
            )

        result = self.client.upload_documents(documents)

        uploaded = sum(item.succeeded for item in result)

        print(f"Uploaded {uploaded}/{len(documents)} chunks.")


class Retriever:
    """Simple wrapper around Azure Search client for retrieving relevant chunks.
    Mirrors the Retriever used in the RAG extractor.
    """

    def __init__(self, client):
        self.client = client

    def invoke(
        self,
        query: str,
        company: str | None = None,
        year: int | None = None,
        top_k: int = 20,
    ) -> list:
        """Retrieve relevant chunks from Azure AI Search.
        Returns a list of SimpleNamespace objects with `page_content`.
        """
        filter_expr = None
        if company and year:
            filter_expr = f"company eq '{company}' " f"and year eq '{year}'"
        results = (
            self.client.search(search_text=query, top=top_k, filter=filter_expr)
            if filter_expr
            else self.client.search(search_text=query, top=top_k)
        )
        documents = []
        for result in results:
            content = result.get("content", "")
            documents.append(SimpleNamespace(page_content=content))
        return documents
