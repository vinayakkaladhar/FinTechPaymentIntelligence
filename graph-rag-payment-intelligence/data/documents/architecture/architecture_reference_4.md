# PayFlow Architecture Reference 4

## Platform Overview

PayFlow is a fictional fintech platform for payment
processing and partner payouts.

## Services in This Reference

- Currency Exchange (SVC-019) | Criticality: CRITICAL | Team: Team-7
- Tax Calculation (SVC-020) | Criticality: CRITICAL | Team: Team-6
- Billing Service (SVC-021) | Criticality: HIGH | Team: Team-5
- Webhook Service (SVC-022) | Criticality: CRITICAL | Team: Team-8
- Dispute Management (SVC-023) | Criticality: MEDIUM | Team: Team-2
- Compliance Service (SVC-024) | Criticality: HIGH | Team: Team-2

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
