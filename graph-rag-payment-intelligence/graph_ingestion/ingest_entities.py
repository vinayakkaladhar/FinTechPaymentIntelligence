
import json
from pathlib import Path

from graph_ingestion.neo4j_connection import Neo4jConnection


RAW_DIR = Path("data/raw")


def load_json(filename):
    with open(RAW_DIR / filename, "r") as file:
        return json.load(file)


def ingest_services(db, services):
    query = """
    UNWIND $records AS record
    MERGE (s:Service {service_id: record.service_id})
    SET s.name = record.name,
        s.criticality = record.criticality,
        s.team = record.team,
        s.status = record.status
    """

    db.execute_query(query, {"records": services})
    print(f"Ingested {len(services)} services")


def ingest_providers(db, providers):
    query = """
    UNWIND $records AS record
    MERGE (p:PaymentProvider {provider_id: record.provider_id})
    SET p.name = record.name,
        p.status = record.status
    """

    db.execute_query(query, {"records": providers})
    print(f"Ingested {len(providers)} payment providers")


def ingest_partners(db, partners):
    query = """
    UNWIND $records AS record
    MERGE (p:Partner {partner_id: record.partner_id})
    SET p.name = record.name,
        p.industry = record.industry,
        p.country = record.country,
        p.currency = record.currency,
        p.status = record.status
    """

    db.execute_query(query, {"records": partners})
    print(f"Ingested {len(partners)} partners")


def create_partner_relationships(db, partners):
    query = """
    UNWIND $records AS record

    MATCH (partner:Partner {partner_id: record.partner_id})

    MATCH (provider:PaymentProvider)
    WHERE provider.provider_id IN record.provider_ids

    MERGE (partner)-[:USES]->(provider)

    WITH record, partner

    MATCH (service:Service {
        service_id: record.payout_service_id
    })

    MERGE (partner)-[:PAYOUT_HANDLED_BY]->(service)
    """

    db.execute_query(query, {"records": partners})
    print("Created partner relationships")


def main():
    services = load_json("services.json")
    providers = load_json("payment_providers.json")
    partners = load_json("partners.json")

    db = Neo4jConnection()

    try:
        ingest_services(db, services)
        ingest_providers(db, providers)
        ingest_partners(db, partners)
        create_partner_relationships(db, partners)
    finally:
        db.close()


if __name__ == "__main__":
    main()
