
import pandas as pd

from graph_ingestion.neo4j_connection import Neo4jConnection


TRANSACTIONS_FILE = "data/raw/transactions.csv"


def ingest_transactions(db):
    df = pd.read_csv(TRANSACTIONS_FILE)

    # Convert pandas NaN values to None for Neo4j.
    df = df.astype(object).where(pd.notna(df), None)

    records = df.to_dict(orient="records")

    query = """
    UNWIND $records AS record

    MATCH (partner:Partner {
        partner_id: record.partner_id
    })

    MATCH (provider:PaymentProvider {
        provider_id: record.provider_id
    })

    MATCH (service:Service {
        service_id: record.service_id
    })

    MERGE (t:Transaction {
        transaction_id: record.transaction_id
    })

    SET t.amount = record.amount,
        t.currency = record.currency,
        t.status = record.status,
        t.transaction_type = record.transaction_type,
        t.error_code = record.error_code,
        t.created_at = datetime(
        replace(record.created_at, ' ', 'T')
    )   

    MERGE (t)-[:BELONGS_TO]->(partner)
    MERGE (t)-[:ROUTED_TO]->(provider)
    MERGE (t)-[:PROCESSED_BY]->(service)
    """

    # Batch the ingestion instead of sending 10,000
    # records in one transaction.
    batch_size = 1000

    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]

        db.execute_query(query, {"records": batch})

        print(
            f"Ingested transactions "
            f"{start + 1} to {start + len(batch)}"
        )


def main():
    db = Neo4jConnection()

    try:
        ingest_transactions(db)
        print("Transaction ingestion completed!")
    finally:
        db.close()


if __name__ == "__main__":
    main()
