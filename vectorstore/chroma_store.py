from langchain_community.vectorstores import Chroma


class ChromaVectorStore:

    def __init__(
        self,
        embeddings,
        persist_directory="chroma_db",
        collection_name="financial_reports"
    ):
        self.embeddings = embeddings
        self.persist_directory = persist_directory
        self.collection_name = collection_name

        self.vector_store = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )

    def add_documents(self, documents):
        self.vector_store.add_documents(documents)

    def similarity_search(self, query, k=5):
        return self.vector_store.similarity_search(
            query,
            k=k
        )