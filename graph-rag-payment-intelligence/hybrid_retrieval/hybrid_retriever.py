
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from graph_retrieval.incident_retriever import IncidentRetriever


class HybridRetriever:

    def __init__(self):

        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.vector_store = Chroma(
            collection_name="payflow_documents",
            embedding_function=embeddings,
            persist_directory="data/chroma_db"
        )

        self.graph_retriever = IncidentRetriever()

    def retrieve(self, question):

        # 1. Retrieve relevant documents from Chroma
        documents = self.vector_store.similarity_search(
            question,
            k=5
        )

        print("\n===== VECTOR SEARCH RESULTS =====")

        incident_ids = set()

        for document in documents:

            print("\nSource:", document.metadata.get("source"))
            print(document.page_content[:300])

            # Extract incident ID from document metadata/content
            import re

            import re

            # Extract IDs from document content
            content_matches = re.findall(
                r"INC-\d+",
                document.page_content
            )

            # Extract IDs from document filename
            source = document.metadata.get("source", "")

            filename_matches = re.findall(
                r"INC-\d+",
                source
            )

            incident_ids.update(content_matches)
            incident_ids.update(filename_matches)

        # 2. Retrieve corresponding graph evidence
        graph_results = []

        for incident_id in incident_ids:

            incident = self.graph_retriever.get_incident_details(
                incident_id
            )

            if incident:
                graph_results.append(incident)
        # 3. Retrieve verified failed payout evidence
        payout_evidence = []

        if incident_ids:
            payout_evidence = (
                self.graph_retriever.get_failed_payout_evidence(
                    list(incident_ids)
                )
            )

        return {
            "question": question,
            "documents": documents,
            "graph_results": graph_results,
            "payout_evidence": payout_evidence
        }

    def close(self):
        self.graph_retriever.close()


if __name__ == "__main__":

    retriever = HybridRetriever()

    result = retriever.retrieve(
        "Why did partner payouts fail?"
    )

    print("\n===== GRAPH RESULTS =====")

    for incident in result["graph_results"]:
        print(incident)

    retriever.close()
