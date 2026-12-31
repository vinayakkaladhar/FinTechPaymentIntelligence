"""Tests that need no database, model or API key."""
import unittest

from evaluation.run_evaluation import score
from hybrid_retrieval.evidence_builder import build_evidence
from hybrid_retrieval.question_parser import parse_question

VOCABULARY = {
    "services": ["Partner Payout", "Refund Service", "Payment Gateway"],
    "providers": ["Stripe", "Checkout.com"],
    "partners": {"Smith Ltd": "PTR-0007"},
    "error_codes": ["TIMEOUT", "DATABASE_ERROR"],
    "change_types": ["SECURITY_PATCH", "BUG_FIX"],
}


def active(question):
    return parse_question(question, VOCABULARY).active()


class QuestionParserTests(unittest.TestCase):

    def test_partner_payouts_means_transactions(self):
        self.assertEqual(
            active("Why did partner payouts fail?"),
            {"transaction_types": ["PAYOUT"]},
        )

    def test_partner_payout_service_means_the_service(self):
        self.assertEqual(
            active("What broke the Partner Payout service?"),
            {"services": ["Partner Payout"]},
        )

    def test_refund_service_is_not_read_as_refunds(self):
        self.assertEqual(
            active("Is the Refund Service down?"),
            {"services": ["Refund Service"]},
        )

    def test_filters_combine(self):
        self.assertEqual(
            active("P1 timeouts on refunds via checkout.com?"),
            {
                "severities": ["P1"],
                "error_codes": ["TIMEOUT"],
                "transaction_types": ["REFUND"],
                "providers": ["Checkout.com"],
            },
        )

    def test_plurals_ids_and_partner_names(self):
        self.assertEqual(
            active("Security patches and inc-0005 for Smith Ltd"),
            {
                "incident_ids": ["INC-0005"],
                "change_types": ["SECURITY_PATCH"],
                "partner_ids": ["PTR-0007"],
            },
        )

    def test_general_question_has_no_filters(self):
        self.assertEqual(active("Why was the system slow?"), {})


class EvidenceTests(unittest.TestCase):

    def test_each_transaction_appears_once(self):
        incident = {
            "title": "t", "severity": "P1", "root_cause": "r",
            "error_code": "e", "service": "s", "deployment_id": "d",
            "change_type": "c", "change_description": "x",
            "transaction_count": 1, "partner_count": 1,
        }
        text = build_evidence({
            "documents": [],
            "graph_results": [
                {**incident, "incident_id": "INC-0001"},
                {**incident, "incident_id": "INC-0002"},
            ],
            "failed_transactions": [{
                "incident_id": "INC-0001", "transaction_id": "TXN-000001",
                "transaction_type": "PAYOUT", "partner_id": "PTR-0001",
                "partner_name": "A", "provider": "Stripe",
                "amount": 1.0, "currency": "USD",
            }],
            "unlinked_failures": [],
        })
        self.assertEqual(text.count("TXN-000001"), 1)


class ScoreTests(unittest.TestCase):

    def test_partial_match(self):
        self.assertEqual(
            score(["a", "b"], ["a", "c", "d", "e"]),
            {"recall": 0.5, "precision": 0.25},
        )

    def test_nothing_expected(self):
        self.assertEqual(score([], [])["recall"], 1.0)
        self.assertEqual(score([], ["a"])["precision"], 0.0)


if __name__ == "__main__":
    unittest.main()
