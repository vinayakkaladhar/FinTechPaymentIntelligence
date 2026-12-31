
import streamlit as st
from hybrid_retrieval.hybrid_retriever import HybridRetriever
from hybrid_retrieval.evidence_builder import build_evidence
from hybrid_retrieval.answer_generator import AnswerGenerator

st.set_page_config(
    page_title="PayFlow Intelligence",
    page_icon="💳",
    layout="wide"
)

# -----------------------------
# Application Header
# -----------------------------

st.title("💳 PayFlow Intelligence")
st.caption(
    "AI-powered payment incident investigation "
    "and Graph RAG analytics"
)

st.divider()

# -----------------------------
# Sidebar
# -----------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a page",
    [
        "Dashboard",
        "AI Investigation",
        "Graph Explorer",
        "Evidence Viewer",
        "Evaluation"
    ]
)

st.sidebar.divider()

st.sidebar.success("Neo4j: Connected")
st.sidebar.success("Chroma: Connected")
st.sidebar.success("LLM: Groq")

# -----------------------------
# Dashboard
# -----------------------------

if page == "Dashboard":

    st.header("Payment Operations Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Incidents", "50")
    col2.metric("Transactions", "10,000")
    col3.metric("Partners", "100")
    col4.metric("Services", "30")

    st.divider()

    st.subheader("Graph RAG Capabilities")

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            "**Vector Search**\n\n"
            "Semantic retrieval using Chroma."
        )

        st.info(
            "**Knowledge Graph**\n\n"
            "Multi-hop relationship traversal using Neo4j."
        )

    with col2:
        st.info(
            "**Hybrid Retrieval**\n\n"
            "Combines structured and unstructured evidence."
        )

        st.info(
            "**LLM Generation**\n\n"
            "Grounded answers using Groq."
        )

# -----------------------------
# AI Investigation
# -----------------------------


# -----------------------------
# AI Investigation
# -----------------------------

elif page == "AI Investigation":

    st.header("AI Payment Investigation")

    question = st.text_area(
        "Ask a question",
        placeholder=(
            "Why did partner payouts fail, "
            "and which partners were affected?"
        ),
        height=100
    )

    if st.button("Investigate", type="primary"):

        if question.strip():

            retriever = None

            try:
                with st.spinner(
                    "Searching documents and knowledge graph..."
                ):

                    retriever = HybridRetriever()

                    result = retriever.retrieve(question)

                    context = build_evidence(result)

                    generator = AnswerGenerator()

                    answer = generator.generate_answer(
                        question,
                        context
                    )

                st.subheader("Investigation Answer")
                st.markdown(answer)

                st.divider()

                st.subheader("Retrieval Statistics")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Documents Retrieved",
                    len(result["documents"])
                )

                col2.metric(
                    "Incidents Retrieved",
                    len(result["graph_results"])
                )

                col3.metric(
                    "Failed Payouts",
                    len(result.get("payout_evidence", []))
                )

                with st.expander("View Retrieved Documents"):
                    for document in result["documents"]:
                        st.markdown(
                            f"**Source:** {document.metadata.get('source')}"
                        )
                        st.text(document.page_content)

                with st.expander("View Graph Evidence"):
                    st.json(result["graph_results"])

                with st.expander("View Verified Payout Evidence"):
                    st.json(result.get("payout_evidence", []))

            except Exception as e:
                st.error(f"Investigation failed: {e}")

            finally:
                if retriever:
                    retriever.close()

        else:
            st.warning("Please enter a question.")
