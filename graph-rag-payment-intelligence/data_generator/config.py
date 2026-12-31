
# PayFlow Synthetic Data Generator

RANDOM_SEED = 42

# Dataset sizes
TOTAL_SERVICES = 30
TOTAL_PAYMENT_PROVIDERS = 5
TOTAL_PARTNERS = 100
TOTAL_TRANSACTIONS = 10_000
TOTAL_INCIDENTS = 50
TOTAL_DEPLOYMENTS = 100
TOTAL_EVALUATION_QUESTIONS = 50

# Company details
COMPANY_NAME = "PayFlow"
COMPANY_DESCRIPTION = (
    "A fictional fintech platform providing "
    "payment processing and partner payouts."
)

# Transaction configuration
TRANSACTION_CURRENCIES = ["USD", "EUR", "GBP", "INR"]
TRANSACTION_TYPES = [
    "PAYMENT",
    "REFUND",
    "PAYOUT",
    "SETTLEMENT"
]

TRANSACTION_STATUSES = [
    "SUCCESS",
    "FAILED",
    "PENDING"
]

# Incident configuration
INCIDENT_SEVERITIES = ["P1", "P2", "P3", "P4"]

# Keep all generated data reproducible
