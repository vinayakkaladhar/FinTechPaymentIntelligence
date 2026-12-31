# PayFlow Architecture Reference 3

## Platform Overview

PayFlow is a fictional fintech platform for payment
processing and partner payouts.

## Services in This Reference

- Notification Service (SVC-013) | Criticality: MEDIUM | Team: Team-5
- Authentication Service (SVC-014) | Criticality: CRITICAL | Team: Team-3
- Authorization Service (SVC-015) | Criticality: MEDIUM | Team: Team-7
- Customer Service (SVC-016) | Criticality: HIGH | Team: Team-5
- Reporting Service (SVC-017) | Criticality: CRITICAL | Team: Team-4
- Reconciliation Service (SVC-018) | Criticality: HIGH | Team: Team-2

## Configured Payment Providers

- Stripe (PRV-001)
- Adyen (PRV-002)
- PayPal (PRV-003)
- Checkout.com (PRV-004)
- Worldpay (PRV-005)

## Architecture Notes

These services and providers are represented as structured
entities in the PayFlow synthetic dataset.

Their relationships are maintained in the structured data.
Do not infer service dependencies solely from their names.

This document is part of the synthetic PayFlow project.
