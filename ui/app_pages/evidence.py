import pandas as pd
import streamlit as st

investigation = st.session_state.investigation

if not investigation:
    st.info("Ask a question first. The evidence behind the answer appears here.")
    st.page_link(
        "app_pages/investigation.py",
        label="Go to AI investigation",
        icon=":material/search:",
    )
    st.stop()

result = investigation["result"]

st.caption(f"Question: {investigation['question']}")

st.subheader("Incidents")

if result["graph_results"]:
    st.dataframe(
        pd.DataFrame(result["graph_results"]), hide_index=True,
        alt="Incident records given to the model",
    )
else:
    st.write("No matching incidents.")

st.subheader("Failed transactions")

if result["failed_transactions"]:
    st.dataframe(
        pd.DataFrame(result["failed_transactions"]), hide_index=True,
        alt="Failed transactions linked to those incidents",
    )
else:
    st.write("No matching failed transactions.")

if result["unlinked_failures"]:
    total = sum(item["count"] for item in result["unlinked_failures"])
    st.caption(
        f"Another {total:,} matching transactions failed without being linked "
        "to any incident."
    )

st.subheader("Document passages")

for index, document in enumerate(result["documents"], start=1):
    source = document.metadata.get("source", "Unknown")

    with st.expander(f"{index}. {source}"):
        st.text(document.page_content)

with st.expander("Exact text sent to the model"):
    st.code(investigation["evidence"], language=None, wrap_lines=True)
