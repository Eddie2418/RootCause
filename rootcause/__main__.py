"""Command line entry point: python -m rootcause report tickets.csv"""

from __future__ import annotations

import argparse
import sys

from .analyse import build_report, load_tickets, to_markdown
from .ai_model import AIConfigError, from_environment
from .categorise import UNCATEGORISED, categorise, categorise_with_ai


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rootcause", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    report = sub.add_parser("report", help="print a markdown report for a ticket CSV")
    report.add_argument("csv_path")
    report.add_argument(
        "--what-if",
        nargs=2,
        metavar=("CATEGORY", "REDUCTION"),
        help="project the weekly average if a share of one category were prevented, e.g. unclear_guidance 0.8",
    )
    report.add_argument(
        "--ai",
        action="store_true",
        help="label tickets the rules could not, using an AI model (needs AI_API_URL, AI_API_KEY and AI_MODEL)",
    )
    args = parser.parse_args(argv)

    tickets = load_tickets(args.csv_path)
    labels: dict[str, str] = {}
    if args.ai:
        try:
            ask = from_environment()
        except AIConfigError as error:
            print(error, file=sys.stderr)
            return 2
        for ticket in tickets:
            if categorise(ticket) == UNCATEGORISED:
                labels[ticket.ticket_id] = categorise_with_ai(ticket, ask)

    what_if = (args.what_if[0], float(args.what_if[1])) if args.what_if else None
    print(to_markdown(build_report(tickets, labels), what_if), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
