import streamlit as st

from ui.services import query_graph

try:
    incidents = query_graph(
        """
        MATCH (i:Incident)-[:AFFECTS]->(s:Service)
        RETURN i.incident_id AS id, s.name AS service, i.severity AS severity,
               i.root_cause AS root_cause,
               COUNT { (i)-[:IMPACTS_TRANSACTION]->() } AS transactions
        ORDER BY transactions DESC, id
        """
    )
except Exception as error:
    st.error(str(error), title="Couldn't read from Neo4j")
    st.stop()

if incidents.empty:
    st.info("No incidents loaded yet. The README has the steps.")
    st.stop()

incidents = incidents.set_index("id")


def describe(incident_id):
    row = incidents.loc[incident_id]
    return f"{incident_id}: {row.service} ({row.transactions} failed transactions)"


incident_id = st.selectbox(
    "Incident", incidents.index, format_func=describe, key="explorer_incident"
)
incident = incidents.loc[incident_id]

st.markdown(f"**{incident.severity}** · {incident.root_cause}")

deployment = query_graph(
    """
    MATCH (:Incident {incident_id: $id})-[:CAUSED_BY_DEPLOYMENT]->(d)
    RETURN d.deployment_id AS id, d.change_description AS description
    """,
    {"id": incident_id},
)
transactions = query_graph(
    """
    MATCH (:Incident {incident_id: $id})-[:IMPACTS_TRANSACTION]->(t),
          (t)-[:BELONGS_TO]->(p:Partner),
          (t)-[:ROUTED_TO]->(provider:PaymentProvider)
    RETURN t.transaction_id AS Transaction, t.transaction_type AS Type,
           p.name AS Partner, provider.name AS Provider,
           t.amount AS Amount, t.currency AS Currency
    ORDER BY Provider, Transaction
    """,
    {"id": incident_id},
)

lines = ["flowchart LR", f'incident["{incident_id}"]']

for row in deployment.itertuples():
    lines.append(f'deploy["{row.id}<br/>{row.description}"] -->|caused| incident')

lines.append(f'incident -->|affected| service["{incident.service}"]')

if not transactions.empty:
    for number, (provider, group) in enumerate(transactions.groupby("Provider")):
        partners = group["Partner"].nunique()
        lines.append(
            f'incident -->|"{len(group)} failed"| provider{number}'
            f'["{provider}<br/>partners affected: {partners}"]'
        )

st.mermaid_chart(
    "\n".join(lines),
    alt=f"What caused {incident_id} and which payment providers it hit",
)

if transactions.empty:
    st.caption("This incident isn't linked to any transactions.")
else:
    st.dataframe(
        transactions, hide_index=True,
        alt=f"Transactions that failed during {incident_id}",
    )
