# Troubleshooting: Transaction Error Codes

## TIMEOUT

A transaction did not complete within the expected time.

Investigate service latency, timeout configuration,
provider responsiveness and related deployments.

## HIGH_LATENCY

The processing path experienced elevated response times.

Investigate service performance, resource utilization
and recent changes.

## DATABASE_ERROR

A database operation failed.

Investigate database connectivity, schema changes,
migrations and query execution.

## APPLICATION_ERROR

The application encountered an unexpected error.

Investigate application logs, code changes and
deployment history.

## VALIDATION_ERROR

A transaction failed validation.

Investigate request data, business rules and
validation changes.

## AUTHENTICATION_ERROR

Authentication or authorization failed.

Investigate credentials, token validation and
access configuration.