import os
import requests

from dotenv import load_dotenv

load_dotenv()


class OpenRouterEmbeddings:

    def __init__(self, model="nvidia/nemotron-3.5-embed-1b:free"):
        self.model = model
        self.api_key = os.getenv("OPENROUTER_API_KEY")

        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found")

        self.url = "https://openrouter.ai/api/v1/embeddings"

    def embed_query(self, text: str):
        print(f"Embedding request: {len(text)} chars")

        response = requests.post(
            self.url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={"model": self.model, "input": text},
        )
        print(response.status_code)
        print(response.text)

        response.raise_for_status()

        return response.json()["data"][0]["embedding"]

    def embed_documents(self, texts: list[str]):
        print(f"Generating embeddings for {len(texts)} chunks")
        response = requests.post(
            self.url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={"model": self.model, "input": texts},
        )

        response.raise_for_status()

        return [item["embedding"] for item in response.json()["data"]]
