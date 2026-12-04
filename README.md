# RootCause

**The architecture of an idea.** Every support queue is telling a story. RootCause reads it.

It takes a CSV export of tickets and shows which causes make up most of the
queue, and what the weekly volume would look like if one of them were fixed.

## 01 Curiosity

This project began with a question. Why does the same queue fill up every week?

When I worked in IT service delivery, the team was handling about 150 tickets a
week. I read through the ticket data, grouped the tickets by cause and found
that a large share traced back to one thing, which was unclear guidance.
Rewriting that guidance in plain English cut weekly demand by 55%. The fix was
words. The analysis was how I found where the words were needed.

## 02 Conceptualisation

I see data as a kind of language. A queue looks like noise until you read it
closely, and then it becomes a narrative about where people keep getting stuck.

So I imagined a system that could do that reading for anyone. Give it an export,
and it gives back the few causes behind most of the work, and a projection of
what changes if you fix one.

## 03 Architecture

The logic runs in five steps.

1. Read tickets from a CSV file.
2. Put each ticket in a category using keyword rules, which are fast and easy to explain.
3. Optionally ask an AI model to label the tickets the rules could not. The answer is only accepted if it is one of a fixed list of categories.
4. Report the share of each category, the cumulative share and the weekly average.
5. Project the weekly average if a share of one category were prevented.

Three intentions shaped the structure.

- **Logic before AI.** Rules are free, instant and anyone can read why a ticket landed where it did. The model only sees what the rules missed.
- **Never trust the model's output.** The reply is parsed and checked against the allowed labels. Anything else is thrown away.
- **No dependencies for the core.** It uses only the Python standard library, so it runs anywhere Python does.

| File | Purpose |
| --- | --- |
| `rootcause/categorise.py` | The rules, the prompt and the check on the model's reply |
| `rootcause/analyse.py` | Loading tickets, the weekly maths and the report |
| `rootcause/ai_model.py` | A small client for the optional AI step |
| `rootcause/__main__.py` | The command line |

## 04 Execution

```bash
python data/make_sample.py
python -m rootcause report data/sample_tickets.csv --what-if unclear_guidance 0.9
```

Output:

```
1172 tickets over 8 weeks, an average of 146 a week.

| Category | Tickets | Share | Cumulative |
| --- | ---: | ---: | ---: |
| unclear_guidance | 546 | 47% | 47% |
| password_reset | 166 | 14% | 61% |
...

If 90% of `unclear_guidance` tickets were prevented, the weekly average would
fall from 146 to 85 (42% lower).
```

The core tool uses only the Python standard library, so there is nothing to install.

### The AI step

```bash
export AI_API_URL=...   # the chat completions URL of your provider
export AI_API_KEY=...
export AI_MODEL=...
python -m rootcause report data/sample_tickets.csv --ai
```

Only tickets the rules could not place are sent to the model. The reply must be
JSON and the label must be one of the known categories, otherwise the ticket
stays uncategorised. Treat the model's labels as suggestions and review them
before acting on them. The AI step works with any provider that offers the
common chat completions format. Do not send real ticket text to an external API unless
your organisation allows it.

### Your own data

The CSV needs these columns: `ticket_id`, `created` (as `YYYY-MM-DD`) and
`subject`. A `description` column is used if present. Edit the rules in
`rootcause/categorise.py` to match your own queue.

### Tests

```bash
pip install pytest
python -m pytest
```

The tests run on every push through GitHub Actions. The AI step is tested with
a fake model, so the tests never call the network.

## 05 Reflection

Building this taught me that the precision is in the question, not the tooling.
The hardest part was deciding what counts as a cause. The code was the easy part.

It also taught me where AI belongs. It is useful for the leftovers and risky as
the first step, so it sits behind rules and behind a check.

The limits are real and worth naming.

- Keyword rules miss tickets worded in unexpected ways. Check the `uncategorised` share before trusting the picture.
- The projection assumes the remaining tickets stay the same, which is a simplification.

The sample data in this repository is synthetic. It contains no real tickets
and no real people.

*Imagination, engineered.*
