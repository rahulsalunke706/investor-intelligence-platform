import os

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from llm.openrouter import get_openrouter_client
from rag.kpi_extractor_rag import Retriever
from vectorstore.azure_ai_search import AzureAISearchVectorStore

router = APIRouter()


class ChatRequest(BaseModel):

    question: str

    company: str | None = None

    year: int | None = None


@router.post("/chat")
async def chat(
    request: ChatRequest
):

    try:

        vector_store = AzureAISearchVectorStore(
            endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
            api_key=os.getenv("AZURE_SEARCH_API_KEY"),
            index_name=os.getenv("AZURE_SEARCH_INDEX_NAME")
        )

        retriever = Retriever(
            vector_store.client
        )

        if request.company and request.year:

            docs = retriever.invoke(
                query=request.question,
                company=request.company,
                year=request.year
            )

        else:

            docs = retriever.invoke(
                query=request.question
            )

        context = "\n\n".join(
            doc.page_content
            for doc in docs
        )

        prompt = f"""
You are an expert financial analyst.

Use the following context from corporate reports
to answer the user's question.

If the context does not contain enough information,
say so clearly.

Context:

{context}

User Question:
{request.question}

Answer:
"""

        client = get_openrouter_client()

        response = client.chat.completions.create(
            model=os.getenv("OPENROUTER_MODEL"),
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        answer = response.choices[0].message.content

        return {
            "answer": answer
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )