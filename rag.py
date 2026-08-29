from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


DOCUMENTS_DIR = Path("documents")


def build_vector_store():
    """Load company documents and build a FAISS vector store."""

    documents = []

    for file_path in DOCUMENTS_DIR.glob("*.txt"):
        loader = TextLoader(
            str(file_path),
            encoding="utf-8",
        )

        documents.extend(loader.load())

    if not documents:
        raise ValueError("No documents found in the documents directory.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )

    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = FAISS.from_documents(
        chunks,
        embeddings,
    )

    return vector_store


def search_documents(query: str, k: int = 3):
    """Search company documents for information relevant to a query."""

    vector_store = build_vector_store()

    results = vector_store.similarity_search(
        query,
        k=k,
    )

    return results


if __name__ == "__main__":
    results = search_documents("What is the refund policy?")

    for result in results:
        print("\n--- Document ---")
        print(result.page_content)