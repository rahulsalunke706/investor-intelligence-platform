# embeddings/test_batch.py

from embeddings.openrouter_embeddings import OpenRouterEmbeddings

emb = OpenRouterEmbeddings()

vectors = emb.embed_documents(
    ["hello world", "investor intelligence", "financial statements"]
)

print(len(vectors))
print(len(vectors[0]))
