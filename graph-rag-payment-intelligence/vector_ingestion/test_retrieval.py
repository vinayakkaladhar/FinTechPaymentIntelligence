
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

CHROMA_PATH = "data/chroma_db"

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vector_store = Chroma(
    collection_name="payflow_documents",
    embedding_function=embeddings,
    persist_directory=CHROMA_PATH
)

query = "Why did partner payouts fail?"

results = vector_store.similarity_search_with_score(
    query,
    k=5
)

for index, (document, score) in enumerate(results, start=1):
    print(f"\n--- Result {index} ---")
    print(f"Source: {document.metadata.get('source')}")
    print(f"Distance: {score}")
    print(f"Content:\n{document.page_content[:500]}")
