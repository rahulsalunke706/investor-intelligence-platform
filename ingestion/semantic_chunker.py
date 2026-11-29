from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from dotenv import load_dotenv
load_dotenv()

def read_markdown(markdown_file: str) -> str:
    """
    Read markdown content.

    Args:
        markdown_file: Markdown file path.

    Returns:
        Markdown content.
    """
    return Path(markdown_file).read_text(encoding="utf-8")

def chunk_markdown(
    markdown_file: str,
    embeddings
) -> list[Document]:
    """
        Generate chunks from a markdown document.

        Uses RecursiveCharacterTextSplitter to split
        large documents into smaller overlapping chunks
        for embedding generation and vector indexing.

        Args:
            markdown_file: Path to the markdown file.
            embeddings: Embedding model instance.

        Returns:
            List of Document chunks.
    """

    markdown_content = read_markdown(markdown_file)

    splitter = RecursiveCharacterTextSplitter(
    chunk_size=1500,
    chunk_overlap=200
    )

    return splitter.create_documents(
    [markdown_content]
    )

if __name__ == "__main__":
    from langchain_community.embeddings import OllamaEmbeddings

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    markdown_file = "../data/markdown/Annual_Report_2024_Ecoreco_Park_Pvt_Ltd.md"

    chunks = chunk_markdown(
        markdown_file=markdown_file,
        embeddings=embeddings
    )

    print(f"Generated {len(chunks)} chunks\n")

    for index, chunk in enumerate(chunks[:3]):
        print("=" * 80)
        print(f"Chunk {index + 1}")
        print("=" * 80)
        print(chunk.page_content[:1000])
        print()
