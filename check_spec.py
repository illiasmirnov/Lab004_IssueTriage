"""Check traceability and the full transition table, without starting an API."""

import csv
from pathlib import Path

docs = Path(__file__).resolve().parents[1] / "docs"
spec = (docs / "requirements.md").read_text(encoding="utf8")
api = (docs / "api-contract.md").read_text(encoding="utf8")
rows = list(
    csv.DictReader((docs / "traceability.csv").read_text(encoding="utf8").splitlines())
)
for i, row in enumerate(rows[:7], 1):
    assert row["FR"] == f"FR-{i:02}" and row["Test"]
    for key in [row["US"], row["FR"], *row["AC"].split()]:
        assert key in spec, key
assert len(rows) >= 8
matrix = [
    [v.strip() for v in line.split("|")[1:]]
    for line in spec.splitlines()
    if line.startswith(("OPEN |", "IN_PROGRESS |", "CLOSED |"))
]
assert matrix == [
    ["same", "allow", "allow"],
    ["deny", "same", "allow"],
    ["deny", "deny", "same"],
]
assert (
    sum(line.startswith(("GET /", "POST /", "PATCH /")) for line in api.splitlines())
    >= 9
)
print("FR 7/7 = 100%, 9 state pairs, API inventory OK")
