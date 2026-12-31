
from hybrid_retrieval.hybrid_retriever import HybridRetriever
from hybrid_retrieval.evidence_builder import build_evidence
from hybrid_retrieval.answer_generator import AnswerGenerator


if __name__ == "__main__":

    question = "Why did partner payouts fail, and which partners were affected?"

    retriever = HybridRetriever()

    try:
        # Step 1: Hybrid retrieval
        result = retriever.retrieve(question)

        # Step 2: Evidence fusion
        context = build_evidence(result)

        # Step 3: LLM generation
        generator = AnswerGenerator()

        answer = generator.generate_answer(
            question,
            context
        )

        print("\n===== GRAPH RAG ANSWER =====")
        print(answer)

    finally:
        retriever.close()
