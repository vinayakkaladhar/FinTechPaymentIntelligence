# Troubleshooting: Incident Correlation

## Objective

Correlate incidents with services, deployments,
transactions and partners.

## Correlation Fields

- incident_id
- deployment_id
- service_id
- transaction_id
- partner_id
- provider_id
- error_code
- timestamps

## Investigation Approach

1. Start with the incident or affected transaction.
2. Identify the associated service.
3. Retrieve related deployments.
4. Compare timestamps.
5. Follow transaction-to-partner relationships.
6. Follow partner-to-provider relationships.
7. Retrieve supporting incident reports and runbooks.

## Evidence Rules

Use stable IDs to connect entities.

Do not infer a relationship simply because two records
have similar names or occur around the same time.