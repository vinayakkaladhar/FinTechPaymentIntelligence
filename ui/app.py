import sys
from pathlib import Path

import streamlit as st

# Hosts start the app with "streamlit run", which only makes the ui folder
# importable. Add the project root so the other packages are found too.
ROOT = str(Path(__file__).resolve().parent.parent)

if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from ui.services import service_status

st.session_state.setdefault("investigation", None)

page = st.navigation([
    st.Page(
        "app_pages/dashboard.py",
        title="Dashboard",
        icon=":material/dashboard:",
        help="Totals and incident patterns, read live from the graph.",
    ),
    st.Page(
        "app_pages/investigation.py",
        title="AI investigation",
        icon=":material/search:",
        help="Ask a question and get an answer built from the evidence.",
    ),
    st.Page(
        "app_pages/evidence.py",
        title="Evidence viewer",
        icon=":material/fact_check:",
        help="Everything the model was given for your last question.",
    ),
    st.Page(
        "app_pages/graph_explorer.py",
        title="Graph explorer",
        icon=":material/hub:",
        help="Pick an incident and see what it is connected to.",
    ),
    st.Page(
        "app_pages/evaluation.py",
        title="Evaluation",
        icon=":material/checklist:",
        help="How often the search finds the correct incidents.",
    ),
])

st.title(page.title)

with st.sidebar:
    st.subheader("PayFlow Intelligence")

    for name, (is_ok, detail) in service_status().items():
        if is_ok:
            st.success(detail, title=name, icon=":material/check_circle:")
        else:
            st.error(detail, title=name, icon=":material/error:")

page.run()
