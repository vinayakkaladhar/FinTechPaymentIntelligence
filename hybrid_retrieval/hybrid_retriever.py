import re

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from graph_retrieval.incident_retriever import IncidentRetriever
from hybrid_retrieval.question_parser import QuestionFilters, parse_question


def find_incident_ids(documents):
    incident_ids = set()

    for document in documents:
        text = document.page_content + document.metadata.get("source", "")
        incident_ids.update(re.findall(r"INC-\d+", text))

    return sorted(incident_ids)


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
        self.vocabulary = self.graph_retriever.get_vocabulary()

    def retrieve(self, question, search_graph_directly=True):
        """Collect evidence for a question.

        search_graph_directly=False only follows incidents mentioned in the
        documents. The evaluation uses it as the baseline to compare against.
        """

        # 1. Search the documents by meaning
        documents = self.vector_store.similarity_search(question, k=5)

        # 2. Decide which incidents to look up
        filters = QuestionFilters()

        if search_graph_directly:
            filters = parse_question(question, self.vocabulary)

        if filters.is_empty():
            method = "documents"
            incident_ids = find_incident_ids(documents)
        else:
            # The question names something specific, so ask the graph for every
            # match rather than relying on what the top five passages mention.
            method = "graph"
            incident_ids = self.graph_retriever.find_incidents(filters)

        # 3. Look up those incidents and their failed transactions
        graph_results = self.graph_retriever.get_incident_details(incident_ids)
        failed_transactions = self.graph_retriever.get_failed_transactions(
            incident_ids, filters
        )

        # 4. Count matching failures that no incident explains
        unlinked_failures = []

        if filters.about_transactions() and not filters.about_incidents():
            unlinked_failures = self.graph_retriever.count_unlinked_failures(
                filters
            )

        return {
            "question": question,
            "method": method,
            "filters": filters.active(),
            "documents": documents,
            "graph_results": graph_results,
            "failed_transactions": failed_transactions,
            "unlinked_failures": unlinked_failures
        }

    def close(self):
        self.graph_retriever.close()


if __name__ == "__main__":

    retriever = HybridRetriever()

    try:
        result = retriever.retrieve("Why did partner payouts fail?")

        print("Filters:", result["filters"])

        for incident in result["graph_results"]:
            print(incident)

    finally:
        retriever.close()
