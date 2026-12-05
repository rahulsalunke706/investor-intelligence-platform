from embeddings.openrouter_embeddings import OpenRouterEmbeddings

emb = OpenRouterEmbeddings()

vec = emb.embed_query("hello world")

print(len(vec))
