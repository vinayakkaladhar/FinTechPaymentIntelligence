# Runbook: Deployment-Related Incident Investigation

## Objective

Investigate whether a production deployment is associated
with a service incident.

## Investigation Steps

1. Identify the affected service.
2. Retrieve its deployment history.
3. Compare deployment and incident timestamps.
4. Inspect deployment change descriptions.
5. Review error patterns after deployment.
6. Identify affected transactions and partners.
7. Compare the evidence with the incident record.

## Important

Temporal correlation alone does not establish causation.
Use the incident record and supporting evidence.