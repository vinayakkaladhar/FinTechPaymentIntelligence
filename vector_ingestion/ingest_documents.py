from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


DOCUMENTS_PATH = "data/documents"
CHROMA_PATH = "data/chroma_db"

def load_documents():
    documents = []

    for file_path in Path(DOCUMENTS_PATH).rglob("*.md"):
        content = file_path.read_text(encoding="utf-8")

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": str(file_path),
                    "file_name": file_path.name
                }
            )
        )

    return documents


def ingest_documents():
    documents = load_documents()

    print(f"Loaded {len(documents)} documents")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )

    chunks = splitter.split_documents(documents)

    print(f"Created {len(chunks)} chunks")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        collection_name="payflow_documents",
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH
    )

    # Start from an empty collection so running this twice doesn't store
    # every passage twice.
    vector_store.reset_collection()
    vector_store.add_documents(chunks)

    print("Documents successfully stored in Chroma!")


if __name__ == "__main__":
    ingest_documents()