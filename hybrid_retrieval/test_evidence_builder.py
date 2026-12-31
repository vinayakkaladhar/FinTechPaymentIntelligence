
from hybrid_retrieval.hybrid_retriever import HybridRetriever
from hybrid_retrieval.evidence_builder import build_evidence


if __name__ == "__main__":

    retriever = HybridRetriever()

    try:
        result = retriever.retrieve(
            "Why did partner payouts fail?"
        )

        context = build_evidence(result)

        print("\n===== COMBINED EVIDENCE =====")
        print(context)

    finally:
        retriever.close()
