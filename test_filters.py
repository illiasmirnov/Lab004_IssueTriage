import pytest

from app.services import matches_priority, matches_status


@pytest.mark.parametrize(
    "key,fn,actual",
    [("status", matches_status, "OPEN"), ("priority", matches_priority, "low")],
)
@pytest.mark.parametrize("kind", ["none", "same", "different", "case"])
def test_predicate(key, fn, actual, kind):
    issue = {key: actual}
    before = issue.copy()
    value = {
        "none": None,
        "same": actual,
        "different": "unknown",
        "case": actual.swapcase(),
    }[kind]
    assert fn(issue, value) == (kind in ["same", "none"])
    assert issue == before
