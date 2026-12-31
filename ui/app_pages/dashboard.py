import streamlit as st

from ui.services import query_graph

st.caption("Read from the graph. Refreshes every five minutes.")

try:
    counts = query_graph(
        "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS count"
    )
    failures = query_graph(
        """
        MATCH (t:Transaction) WHERE t.status = 'FAILED'
        RETURN count(t) AS failed,
               count(CASE WHEN EXISTS {
                   (:Incident)-[:IMPACTS_TRANSACTION]->(t)
               } THEN 1 END) AS linked
        """
    )
    root_causes = query_graph(
        """
        MATCH (i:Incident)
        RETURN i.root_cause AS `Root cause`, count(*) AS Incidents
        ORDER BY Incidents DESC, `Root cause`
        """
    )
    impact = query_graph(
        """
        MATCH (i:Incident)-[:IMPACTS_TRANSACTION]->(t:Transaction)
        MATCH (i)-[:AFFECTS]->(s:Service)
        MATCH (t)-[:BELONGS_TO]->(p:Partner)
        RETURN i.incident_id AS Incident, s.name AS Service,
               i.severity AS Severity,
               count(DISTINCT t) AS `Failed transactions`,
               count(DISTINCT p) AS `Partners affected`
        ORDER BY `Failed transactions` DESC, Incident
        """
    )
except Exception as error:
    st.error(str(error), title="Couldn't read from Neo4j")
    st.stop()

if counts.empty:
    st.info("The graph is empty. Load the data first; the README has the steps.")
    st.stop()

totals = dict(zip(counts["label"], counts["count"]))

with st.container(horizontal=True):
    for title, label in [
        ("Incidents", "Incident"),
        ("Transactions", "Transaction"),
        ("Partners", "Partner"),
        ("Services", "Service"),
    ]:
        st.metric(title, f"{totals.get(label, 0):,}", border=True)

    st.metric("Failed transactions", f"{failures['failed'][0]:,}", border=True)

st.subheader("Incidents that hit transactions")
st.caption(
    f"{failures['linked'][0]:,} of {failures['failed'][0]:,} failed "
    "transactions are linked to an incident. The rest are everyday failures, "
    "such as insufficient funds."
)
st.dataframe(
    impact, hide_index=True,
    alt="Incidents ranked by how many transactions failed",
)

st.subheader("What causes incidents")
st.dataframe(
    root_causes, hide_index=True,
    alt="Recorded root causes ranked by number of incidents",
)
