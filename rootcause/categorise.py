"""Assign each ticket to a category.

Rules run first because they are free, fast and explainable. An optional AI
step can then label whatever the rules could not, and a person should review
those labels before acting on them.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

UNCATEGORISED = "uncategorised"

# Order matters: the first rule that matches wins, so the most specific
# categories sit at the top.
RULES: list[tuple[str, re.Pattern[str]]] = [
    ("password_reset", re.compile(r"\b(password|passcode|locked out|reset my login)\b", re.I)),
    ("mfa", re.compile(r"\b(mfa|2fa|two factor|authenticator|verification code)\b", re.I)),
    ("unclear_guidance", re.compile(r"\b(how do i|where do i|can't find|cannot find|instructions|guide|confus\w*|not sure how)\b", re.I)),
    ("access_request", re.compile(r"\b(access to|permission|shared drive|mailbox|add me to|licen[cs]e)\b", re.I)),
    ("hardware", re.compile(r"\b(laptop|monitor|keyboard|mouse|dock|headset|printer|screen)\b", re.I)),
    ("software", re.compile(r"\b(install|update|crash\w*|error message|won't open|teams|outlook|excel)\b", re.I)),
    ("network", re.compile(r"\b(wifi|wi-fi|vpn|network|internet|connection)\b", re.I)),
]


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    created: str  # ISO date, e.g. 2026-03-02
    subject: str
    description: str = ""

    @property
    def text(self) -> str:
        return f"{self.subject} {self.description}".strip()


def categorise(ticket: Ticket) -> str:
    """Return the first matching rule's category, or UNCATEGORISED."""
    for name, pattern in RULES:
        if pattern.search(ticket.text):
            return name
    return UNCATEGORISED


def build_ai_prompt(ticket: Ticket, categories: list[str]) -> str:
    """Prompt that asks for one category as strict JSON, so it can be parsed."""
    options = ", ".join(categories)
    return (
        "You label IT support tickets. Choose exactly one category for the ticket "
        f"from this list: {options}. If none fits, answer {UNCATEGORISED}.\n"
        'Reply with JSON only, in the form {"category": "<name>"}.\n\n'
        f"Ticket subject: {ticket.subject}\n"
        f"Ticket description: {ticket.description}"
    )


def parse_ai_reply(reply: str, categories: list[str]) -> str:
    """Read the model's JSON reply. Anything unexpected becomes UNCATEGORISED.

    Models sometimes wrap JSON in prose or invent a label, so the reply is never
    trusted: it must parse and the label must be one we offered.
    """
    match = re.search(r"\{.*\}", reply, re.S)
    if not match:
        return UNCATEGORISED
    try:
        label = json.loads(match.group(0)).get("category", "")
    except (json.JSONDecodeError, AttributeError):
        return UNCATEGORISED
    return label if label in categories else UNCATEGORISED


def categorise_with_ai(ticket: Ticket, ask) -> str:
    """Label one ticket with an AI model.

    `ask` is any function that takes a prompt and returns the model's reply as
    text. Passing it in keeps this module free of network code, and lets the
    tests use a fake model.
    """
    categories = [name for name, _ in RULES]
    return parse_ai_reply(ask(build_ai_prompt(ticket, categories)), categories)
