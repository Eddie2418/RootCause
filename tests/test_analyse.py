import pytest

from rootcause.analyse import build_report, iso_week, load_tickets, to_markdown
from rootcause.categorise import Ticket


def make(n, subject, created="2026-01-05", start=0):
    return [Ticket(f"T{start + i}", created, subject) for i in range(n)]


def test_iso_week():
    assert iso_week("2026-01-05") == "2026-W02"


def test_report_counts_shares_and_weekly_average():
    tickets = make(6, "Password expired") + make(4, "VPN keeps dropping", "2026-01-12", start=6)
    report = build_report(tickets)
    assert report.total == 10 and report.weeks == 2 and report.weekly_average == 5
    top = report.categories[0]
    assert (top.category, top.count, top.share) == ("password_reset", 6, 0.6)
    assert report.categories[-1].cumulative_share == 1.0


def test_labels_override_rules():
    tickets = make(2, "Desk move next week")
    report = build_report(tickets, labels={"T0": "hardware"})
    assert {c.category: c.count for c in report.categories} == {"hardware": 1, "uncategorised": 1}


def test_projection_removes_a_share_of_one_category():
    tickets = make(8, "How do I book a hot desk?") + make(2, "Monitor flickering", start=8)
    report = build_report(tickets)
    assert report.projected_weekly_average("unclear_guidance", 0.5) == 6
    assert report.projected_weekly_average("no_such_category", 1.0) == 10
    with pytest.raises(ValueError):
        report.projected_weekly_average("unclear_guidance", 1.5)


def test_markdown_includes_the_what_if_line():
    report = build_report(make(10, "How do I book a hot desk?"))
    text = to_markdown(report, what_if=("unclear_guidance", 0.5))
    assert "| unclear_guidance | 10 | 100% | 100% |" in text
    assert "fall from 10 to 5 (50% lower)" in text


def test_load_tickets_reads_csv_and_rejects_missing_columns(tmp_path):
    good = tmp_path / "good.csv"
    good.write_text("ticket_id,created,subject,description\nT1,2026-01-05,Hello,\n", encoding="utf-8")
    assert load_tickets(good)[0].subject == "Hello"
    bad = tmp_path / "bad.csv"
    bad.write_text("id,subject\n1,Hello\n", encoding="utf-8")
    with pytest.raises(ValueError, match="created"):
        load_tickets(bad)


def test_sample_data_ships_with_the_repo():
    report = build_report(load_tickets("data/sample_tickets.csv"))
    assert report.total > 1000 and report.categories[0].category == "unclear_guidance"
