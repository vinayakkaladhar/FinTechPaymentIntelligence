"""Finds the specific things a question names, such as a provider or an error code.

This is plain text matching, not a language model, so the same question always
gives the same filters.
"""
import re
from dataclasses import dataclass, field

TRANSACTION_TYPES = ["PAYOUT", "REFUND", "SETTLEMENT"]


@dataclass
class QuestionFilters:
    incident_ids: list = field(default_factory=list)
    deployment_ids: list = field(default_factory=list)
    services: list = field(default_factory=list)
    severities: list = field(default_factory=list)
    error_codes: list = field(default_factory=list)
    change_types: list = field(default_factory=list)
    transaction_ids: list = field(default_factory=list)
    transaction_types: list = field(default_factory=list)
    partner_ids: list = field(default_factory=list)
    providers: list = field(default_factory=list)

    def about_incidents(self):
        return any([
            self.incident_ids, self.deployment_ids, self.services,
            self.severities, self.error_codes, self.change_types,
        ])

    def about_transactions(self):
        return any([
            self.transaction_ids, self.transaction_types,
            self.partner_ids, self.providers,
        ])

    def is_empty(self):
        return not (self.about_incidents() or self.about_transactions())

    def active(self):
        return {name: value for name, value in vars(self).items() if value}


def _find_ids(prefix, text):
    return sorted(set(re.findall(rf"\b{prefix}-\d+\b", text.upper())))


def _mentions(phrase, text):
    return re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text, re.IGNORECASE)


def _find_codes(codes, text):
    """Match DATABASE_ERROR against 'database error' and 'database errors'."""
    found = []
    for code in codes:
        words = r"[\s_-]+".join(re.escape(word) for word in code.split("_"))
        if re.search(rf"\b{words}(?:s|es)?\b", text, re.IGNORECASE):
            found.append(code)
    return found


def parse_question(question, vocabulary):
    """vocabulary holds the known names: services, providers, partners
    (name to ID), error_codes and change_types."""
    remaining = question
    services = []

    # Longest names first, so a short name can't match inside a longer one.
    for name in sorted(vocabulary["services"], key=len, reverse=True):
        # "Partner payout" is also everyday wording for a kind of transaction,
        # so that name only counts as a service when followed by "service".
        is_ambiguous = (
            not name.lower().endswith("service")
            and _find_codes(TRANSACTION_TYPES, name)
        )
        phrase = f"{name} service" if is_ambiguous else name

        if _mentions(phrase, remaining):
            services.append(name)
            # Stops "Refund Service" from also matching the REFUND type.
            remaining = re.sub(
                re.escape(phrase), " ", remaining, flags=re.IGNORECASE
            )

    partner_ids = set(_find_ids("PTR", question))
    partner_ids.update(
        partner_id for name, partner_id in vocabulary["partners"].items()
        if _mentions(name, question)
    )

    return QuestionFilters(
        incident_ids=_find_ids("INC", question),
        deployment_ids=_find_ids("DEP", question),
        services=sorted(services),
        severities=sorted(set(re.findall(r"\bP[1-4]\b", question.upper()))),
        error_codes=_find_codes(vocabulary["error_codes"], remaining),
        change_types=_find_codes(vocabulary["change_types"], remaining),
        transaction_ids=_find_ids("TXN", question),
        transaction_types=_find_codes(TRANSACTION_TYPES, remaining),
        partner_ids=sorted(partner_ids),
        providers=[p for p in vocabulary["providers"] if _mentions(p, question)],
    )
