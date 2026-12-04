
from rootcause.categorise import (
    RULES,
    UNCATEGORISED,
    Ticket,
    build_ai_prompt,
    categorise,
    categorise_with_ai,
    parse_ai_reply,
)

CATEGORIES = [name for name, _ in RULES]


def ticket(subject, description=""):
    return Ticket("T1", "2026-01-05", subject, description)


def test_rules_match_expected_categories():
    assert categorise(ticket("Locked out of my account")) == "password_reset"
    assert categorise(ticket("How do I book a hot desk?")) == "unclear_guidance"
    assert categorise(ticket("VPN keeps dropping")) == "network"


def test_description_is_searched_as_well_as_subject():
    assert categorise(ticket("Help", "my laptop will not start")) == "hardware"


def test_first_matching_rule_wins():
    # Mentions both a password and Outlook. Password is the more specific cause.
    assert categorise(ticket("Outlook asks for my password every time")) == "password_reset"


def test_unknown_ticket_is_uncategorised():
    assert categorise(ticket("Question about my leaving date")) == UNCATEGORISED


def test_prompt_lists_every_category_and_the_ticket():
    prompt = build_ai_prompt(ticket("Desk move", "next week"), CATEGORIES)
    assert all(name in prompt for name in CATEGORIES)
    assert "Desk move" in prompt and "next week" in prompt


def test_parse_accepts_json_wrapped_in_prose():
    assert parse_ai_reply('Sure. {"category": "hardware"} Hope that helps', CATEGORIES) == "hardware"


def test_parse_rejects_invented_labels_and_bad_json():
    assert parse_ai_reply('{"category": "aliens"}', CATEGORIES) == UNCATEGORISED
    assert parse_ai_reply("hardware", CATEGORIES) == UNCATEGORISED
    assert parse_ai_reply("{not json}", CATEGORIES) == UNCATEGORISED


def test_ai_categorise_sends_the_prompt_and_parses_the_reply():
    prompts = []

    def fake_model(prompt):
        prompts.append(prompt)
        return '{"category": "access_request"}'

    assert categorise_with_ai(ticket("Desk move"), fake_model) == "access_request"
    assert "Desk move" in prompts[0]
