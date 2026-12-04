"""Turn categorised tickets into the numbers a service lead needs."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .categorise import Ticket, categorise


def load_tickets(path: str | Path) -> list[Ticket]:
    """Read tickets from a CSV with ticket_id, created, subject, description."""
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = {"ticket_id", "created", "subject"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing))}")
        return [
            Ticket(
                ticket_id=row["ticket_id"],
                created=row["created"],
                subject=row["subject"],
                description=row.get("description") or "",
            )
            for row in reader
        ]


def iso_week(day: str) -> str:
    """'2026-03-02' -> '2026-W10'."""
    year, week, _ = date.fromisoformat(day).isocalendar()
    return f"{year}-W{week:02d}"


@dataclass(frozen=True)
class CategoryStat:
    category: str
    count: int
    share: float  # 0 to 1
    cumulative_share: float  # 0 to 1, in descending order of count


@dataclass(frozen=True)
class Report:
    total: int
    weeks: int
    weekly_average: float
    categories: list[CategoryStat]
    weekly_counts: dict[str, int]

    def projected_weekly_average(self, category: str, reduction: float) -> float:
        """Weekly average if `reduction` (0 to 1) of one category disappeared.

        This is the question that matters before fixing a root cause: how much
        of the queue would go away if the fix works.
        """
        if not 0 <= reduction <= 1:
            raise ValueError("reduction must be between 0 and 1")
        removed = next((c.count for c in self.categories if c.category == category), 0) * reduction
        return (self.total - removed) / self.weeks if self.weeks else 0.0


def build_report(tickets: list[Ticket], labels: dict[str, str] | None = None) -> Report:
    """Summarise tickets. `labels` can override the rule based category by ticket id."""
    labels = labels or {}
    by_category: Counter[str] = Counter()
    by_week: dict[str, int] = defaultdict(int)
    for ticket in tickets:
        by_category[labels.get(ticket.ticket_id) or categorise(ticket)] += 1
        by_week[iso_week(ticket.created)] += 1

    total = len(tickets)
    stats: list[CategoryStat] = []
    running = 0
    for name, count in by_category.most_common():
        running += count
        stats.append(CategoryStat(name, count, count / total, running / total))

    weeks = len(by_week)
    return Report(
        total=total,
        weeks=weeks,
        weekly_average=total / weeks if weeks else 0.0,
        categories=stats,
        weekly_counts=dict(sorted(by_week.items())),
    )


def to_markdown(report: Report, what_if: tuple[str, float] | None = None) -> str:
    """Render the report as markdown, ready to paste into a ticket or a document."""
    lines = [
        "# RootCause report",
        "",
        f"{report.total} tickets over {report.weeks} weeks, "
        f"an average of {report.weekly_average:.0f} a week.",
        "",
        "| Category | Tickets | Share | Cumulative |",
        "| --- | ---: | ---: | ---: |",
    ]
    for stat in report.categories:
        lines.append(
            f"| {stat.category} | {stat.count} | {stat.share:.0%} | {stat.cumulative_share:.0%} |"
        )
    if what_if:
        category, reduction = what_if
        projected = report.projected_weekly_average(category, reduction)
        change = 1 - projected / report.weekly_average if report.weekly_average else 0
        lines += [
            "",
            f"If {reduction:.0%} of `{category}` tickets were prevented, the weekly average "
            f"would fall from {report.weekly_average:.0f} to {projected:.0f} ({change:.0%} lower).",
        ]
    return "\n".join(lines) + "\n"
