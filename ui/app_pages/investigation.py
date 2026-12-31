import streamlit as st

from hybrid_retrieval.evidence_builder import build_evidence
from ui.services import get_generator, get_retriever

with st.form("investigation_form"):
    question = st.text_area(
        "Ask a question",
        placeholder="Why did partner payouts fail, and which partners were affected?",
        key="investigation_question",
    )
    submitted = st.form_submit_button(
        "Investigate", type="primary", key="investigation_submit"
    )

if submitted and not question.strip():
    st.warning("Please enter a question.")

elif submitted:
    st.session_state.investigation = None

    try:
        with st.spinner("Searching documents and the graph..."):
            result = get_retriever().retrieve(question)
            evidence = build_evidence(result)

        with st.spinner("Writing the answer..."):
            answer = get_generator().generate_answer(question, evidence)

        st.session_state.investigation = {
            "question": question,
            "result": result,
            "evidence": evidence,
            "answer": answer,
        }
    except Exception as error:
        st.error(str(error), title="Investigation failed")

investigation = st.session_state.investigation

if investigation:
    result = investigation["result"]

    st.subheader(investigation["question"])

    if result["method"] == "graph":
        terms = ", ".join(
            value for values in result["filters"].values() for value in values
        )
        st.caption(f"Searched the graph for: {terms}")
    else:
        st.caption(
            "The question didn't name anything specific, so this uses the "
            "incidents mentioned in the closest documents. It may miss some."
        )

    st.markdown(investigation["answer"])

    with st.container(horizontal=True):
        st.metric("Passages read", len(result["documents"]), border=True)
        st.metric("Incidents found", len(result["graph_results"]), border=True)
        st.metric(
            "Failed transactions", len(result["failed_transactions"]),
            border=True,
        )

    st.page_link(
        "app_pages/evidence.py",
        label="Check the evidence behind this answer",
        icon=":material/fact_check:",
    )
