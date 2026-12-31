from graph_ingestion.neo4j_connection import Neo4jConnection

# An empty list means "no filter".
TRANSACTION_CONDITIONS = """
    t.status = 'FAILED'
    AND ($transaction_ids = [] OR t.transaction_id IN $transaction_ids)
    AND ($transaction_types = [] OR t.transaction_type IN $transaction_types)
    AND ($partner_ids = [] OR p.partner_id IN $partner_ids)
    AND ($providers = [] OR provider.name IN $providers)
"""


class IncidentRetriever:

    def __init__(self, db=None):
        self.db = db or Neo4jConnection()

    def _query(self, query, **parameters):
        return [
            record.data()
            for record in self.db.execute_query(query, parameters)
        ]

    def get_vocabulary(self):
        """Names the question parser should recognise."""

        def values(query):
            return [row["value"] for row in self._query(query)]

        partners = self._query(
            "MATCH (p:Partner) RETURN p.name AS name, p.partner_id AS id"
        )

        return {
            "services": values("MATCH (s:Service) RETURN s.name AS value"),
            "providers": values(
                "MATCH (p:PaymentProvider) RETURN p.name AS value"
            ),
            "partners": {row["name"]: row["id"] for row in partners},
            "error_codes": values(
                "MATCH (i:Incident) RETURN DISTINCT i.error_code AS value"
            ),
            "change_types": values(
                "MATCH (d:Deployment) RETURN DISTINCT d.change_type AS value"
            ),
        }

    def find_incidents(self, filters):
        """IDs of every incident that matches all of the filters."""

        rows = self._query(
            f"""
            MATCH (i:Incident)
            WHERE ($incident_ids = [] OR i.incident_id IN $incident_ids)
              AND ($severities = [] OR i.severity IN $severities)
              AND ($error_codes = [] OR i.error_code IN $error_codes)
              AND ($services = [] OR EXISTS {{
                    MATCH (i)-[:AFFECTS]->(s:Service)
                    WHERE s.name IN $services
              }})
              AND (($deployment_ids = [] AND $change_types = []) OR EXISTS {{
                    MATCH (i)-[:CAUSED_BY_DEPLOYMENT]->(d:Deployment)
                    WHERE ($deployment_ids = []
                           OR d.deployment_id IN $deployment_ids)
                      AND ($change_types = []
                           OR d.change_type IN $change_types)
              }})
              AND (NOT $about_transactions OR EXISTS {{
                    MATCH (i)-[:IMPACTS_TRANSACTION]->(t:Transaction),
                          (t)-[:BELONGS_TO]->(p:Partner),
                          (t)-[:ROUTED_TO]->(provider:PaymentProvider)
                    WHERE {TRANSACTION_CONDITIONS}
              }})
            RETURN i.incident_id AS incident_id
            ORDER BY incident_id
            """,
            about_transactions=filters.about_transactions(),
            **vars(filters)
        )

        return [row["incident_id"] for row in rows]

    def get_incident_details(self, incident_ids):
        return self._query(
            """
            MATCH (i:Incident)
            WHERE i.incident_id IN $incident_ids

            OPTIONAL MATCH (i)-[:CAUSED_BY_DEPLOYMENT]->(d:Deployment)
            OPTIONAL MATCH (i)-[:AFFECTS]->(s:Service)

            RETURN
                i.incident_id AS incident_id,
                i.title AS title,
                i.severity AS severity,
                i.root_cause AS root_cause,
                i.error_code AS error_code,
                d.deployment_id AS deployment_id,
                d.change_type AS change_type,
                d.change_description AS change_description,
                s.name AS service,
                COUNT { (i)-[:IMPACTS_TRANSACTION]->() } AS transaction_count,
                COUNT { (i)-[:IMPACTS_PARTNER]->() } AS partner_count

            ORDER BY incident_id
            """,
            incident_ids=incident_ids
        )

    def get_failed_transactions(self, incident_ids, filters):
        """Failed transactions linked to these incidents."""

        return self._query(
            f"""
            MATCH (i:Incident)-[:IMPACTS_TRANSACTION]->(t:Transaction),
                  (t)-[:BELONGS_TO]->(p:Partner),
                  (t)-[:ROUTED_TO]->(provider:PaymentProvider)
            WHERE i.incident_id IN $linked_incident_ids
              AND {TRANSACTION_CONDITIONS}
            RETURN
                i.incident_id AS incident_id,
                t.transaction_id AS transaction_id,
                t.transaction_type AS transaction_type,
                p.partner_id AS partner_id,
                p.name AS partner_name,
                provider.name AS provider,
                t.amount AS amount,
                t.currency AS currency
            ORDER BY incident_id, transaction_id
            """,
            linked_incident_ids=incident_ids,
            **vars(filters)
        )

    def count_unlinked_failures(self, filters):
        """Matching failures that aren't linked to any incident."""

        return self._query(
            f"""
            MATCH (t:Transaction)-[:BELONGS_TO]->(p:Partner),
                  (t)-[:ROUTED_TO]->(provider:PaymentProvider)
            WHERE {TRANSACTION_CONDITIONS}
              AND NOT EXISTS {{ (:Incident)-[:IMPACTS_TRANSACTION]->(t) }}
            RETURN t.error_code AS error_code, count(DISTINCT t) AS count
            ORDER BY count DESC, error_code
            """,
            **vars(filters)
        )

    def close(self):
        self.db.close()
