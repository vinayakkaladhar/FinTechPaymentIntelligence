# PayFlow Architecture Reference 2

## Platform Overview

PayFlow is a fictional fintech platform for payment
processing and partner payouts.

## Services in This Reference

- Refund Service (SVC-007) | Criticality: CRITICAL | Team: Team-1
- Transaction Service (SVC-008) | Criticality: CRITICAL | Team: Team-4
- Fraud Detection (SVC-009) | Criticality: CRITICAL | Team: Team-1
- Risk Engine (SVC-010) | Criticality: MEDIUM | Team: Team-4
- Ledger Service (SVC-011) | Criticality: MEDIUM | Team: Team-7
- Wallet Service (SVC-012) | Criticality: CRITICAL | Team: Team-8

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
