
from graph_ingestion.neo4j_connection import Neo4jConnection


class IncidentRetriever:

    def __init__(self):
        self.db = Neo4jConnection()

    def get_critical_incidents(self):
        query = """
        MATCH (i:Incident)-[:IMPACTS_PARTNER]->(p:Partner)

        RETURN
            i.incident_id AS incident_id,
            i.severity AS severity,
            i.title AS title,
            collect(DISTINCT p.partner_id) AS partners,
            count(DISTINCT p) AS partner_count

        ORDER BY partner_count DESC
        """

        result = self.db.execute_query(query)

        return [record.data() for record in result]

    def get_failed_payout_evidence(self, incident_ids):
        query = """
        UNWIND $incident_ids AS incident_id

        MATCH (i:Incident {incident_id: incident_id})
              -[:IMPACTS_TRANSACTION]->(t:Transaction)

        WHERE t.transaction_type = 'PAYOUT'
          AND t.status = 'FAILED'

        MATCH (t)-[:BELONGS_TO]->(p:Partner)
        MATCH (t)-[:ROUTED_TO]->(provider:PaymentProvider)

        RETURN
            i.incident_id AS incident,
            i.root_cause AS root_cause,
            t.transaction_id AS transaction,
            p.partner_id AS partner,
            provider.name AS payment_provider,
            t.amount AS amount,
            t.currency AS currency,
            t.status AS status

        ORDER BY incident, partner
        """

        result = self.db.execute_query(
            query,
            {"incident_ids": incident_ids}
        )

        return [record.data() for record in result]

    def get_incident_details(self, incident_id):

        query = """
        MATCH (i:Incident {incident_id: $incident_id})

        OPTIONAL MATCH (i)-[:CAUSED_BY_DEPLOYMENT]->(d:Deployment)
        OPTIONAL MATCH (i)-[:AFFECTS]->(s:Service)
        OPTIONAL MATCH (i)-[:IMPACTS_TRANSACTION]->(t:Transaction)
        OPTIONAL MATCH (i)-[:IMPACTS_PARTNER]->(p:Partner)

        RETURN
            i.incident_id AS incident_id,
            i.title AS title,
            i.severity AS severity,
            i.root_cause AS root_cause,
            i.error_code AS error_code,
            d.deployment_id AS deployment_id,
            s.name AS service,
            collect(DISTINCT t.transaction_id) AS transactions,
            collect(DISTINCT p.partner_id) AS partners
        """

        result = self.db.execute_query(
            query,
            {"incident_id": incident_id}
        )

        return result[0].data() if result else None

    def close(self):
        self.db.close()


if __name__ == "__main__":

    retriever = IncidentRetriever()

    try:
        results = retriever.get_failed_payout_evidence(
            ["INC-0005", "INC-0014"]
        )

        print("\n===== FAILED PAYOUT EVIDENCE =====")

        for item in results:
            print(item)

        print(f"\nTotal failed payouts: {len(results)}")

    finally:
        retriever.close()

