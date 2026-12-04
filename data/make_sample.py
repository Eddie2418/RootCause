"""Generate a synthetic ticket export. No real tickets or people are in this repo."""

import csv
import random
from datetime import date, timedelta

random.seed(7)

SUBJECTS = {
    "unclear_guidance": [
        "How do I book a hot desk?",
        "Where do I find the expenses form",
        "Can't find the instructions for the new portal",
        "Not sure how to submit my timesheet",
        "Confused by the new starter guide",
    ],
    "password_reset": ["Password expired", "Locked out of my account", "Need to reset my login"],
    "mfa": ["Authenticator app not working", "Not getting my verification code"],
    "access_request": ["Need access to the finance shared drive", "Please add me to the team mailbox"],
    "hardware": ["Laptop will not turn on", "Monitor flickering", "Headset not detected"],
    "software": ["Outlook keeps crashing", "Please install Visio", "Teams won't open"],
    "network": ["VPN keeps dropping", "No wifi in meeting room 3"],
    "other": ["Question about my leaving date", "Desk move next week"],
}
WEIGHTS = {
    "unclear_guidance": 46, "password_reset": 14, "mfa": 6, "access_request": 10,
    "hardware": 8, "software": 9, "network": 4, "other": 3,
}

start = date(2026, 1, 5)
rows = []
for week in range(8):
    for _ in range(random.randint(140, 160)):
        kind = random.choices(list(WEIGHTS), weights=list(WEIGHTS.values()))[0]
        day = start + timedelta(weeks=week, days=random.randint(0, 4))
        rows.append((day.isoformat(), random.choice(SUBJECTS[kind])))

rows.sort()
with open("data/sample_tickets.csv", "w", newline="", encoding="utf-8") as handle:
    writer = csv.writer(handle)
    writer.writerow(["ticket_id", "created", "subject", "description"])
    for number, (created, subject) in enumerate(rows, start=1):
        writer.writerow([f"T{number:05d}", created, subject, ""])
print(f"wrote {len(rows)} tickets")
