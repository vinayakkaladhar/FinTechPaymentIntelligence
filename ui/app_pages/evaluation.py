import json
from pathlib import Path

import pandas as pd
import streamlit as st

RESULTS = Path("data/evaluation/results.json")

st.write(
    "Each test question has a known list of correct incidents, taken from the "
    "raw data. These scores show how many of them the search step finds. They "
    "don't grade the wording of the model's answer."
)

if not RESULTS.exists():
    st.info("No results yet. Run `python -m evaluation.run_evaluation`.")
    st.stop()

results = json.loads(RESULTS.read_text())

GROUPS = {
    "specific": "Questions that name something, such as a provider or service",
    "plain": "Questions in everyday words",
}

for group, title in GROUPS.items():
    summary = results["summary"][group]
    before, after = summary["documents_first"], summary["with_graph_search"]

    st.subheader(title)

    with st.container(horizontal=True):
        st.metric("Questions", summary["questions"], border=True)
        st.metric(
            "Correct incidents found", f"{after['recall']:.0%}", border=True,
            help="Recall, averaged over the questions.",
        )
        st.metric(
            "Found incidents that were correct", f"{after['precision']:.0%}",
            border=True, help="Precision, averaged over the questions.",
        )
        st.metric(
            "Correct incidents found, documents only",
            f"{before['recall']:.0%}", border=True,
            help="Recall when only following incidents named in the top five passages.",
        )

st.subheader("Every question")

table = pd.DataFrame([
    {
        "Question": row["question"],
        "Correct incidents": row["expected_incidents"],
        "Found, documents only": row["documents_first"]["recall"],
        "Found, with graph search": row["with_graph_search"]["recall"],
    }
    for row in results["questions"]
])

percent = st.column_config.NumberColumn(format="percent")

st.dataframe(
    table, hide_index=True,
    column_config={
        "Found, documents only": percent,
        "Found, with graph search": percent,
    },
    alt="Share of correct incidents found for each question, before and after graph search",
)
