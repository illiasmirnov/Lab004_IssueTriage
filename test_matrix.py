import pytest


@pytest.mark.parametrize(
    "start,end,code",
    [
        ("OPEN", "OPEN", 200),
        ("OPEN", "IN_PROGRESS", 200),
        ("OPEN", "CLOSED", 200),
        ("IN_PROGRESS", "OPEN", 409),
        ("IN_PROGRESS", "IN_PROGRESS", 200),
        ("IN_PROGRESS", "CLOSED", 200),
        ("CLOSED", "OPEN", 409),
        ("CLOSED", "IN_PROGRESS", 409),
        ("CLOSED", "CLOSED", 200),
    ],
)
def test_matrix(client, issue, start, end, code):
    path = "/issues/1/status"
    assert client.patch(path, json={"status": start}).status_code == 200
    response = client.patch(path, json={"status": end})
    actual = client.get("/issues/1").json()["status"]
    assert (response.status_code, actual) == (code, end if code == 200 else start)


def test_bounds_and_read(client, issue):
    assert client.get("/health").json() == {"status": "ok"}
    assert [x["name"] for x in client.get("/users").json()] == ["Agent A", "Agent B"]
    assert client.get("/issues/99/comments").status_code == 404
    assert client.get("/issues?status=closed").status_code == 422
    assert (
        client.patch("/issues/1", json={"description": "a" * 2000}).status_code == 200
    )
    before = client.get("/issues/1").json()
    for body in [
        {"description": "b" * 2001},
        {"description": None},
        {"title": "ok", "priority": "low"},
    ]:
        r = client.patch("/issues/1", json=body)
        assert r.status_code == 422 and "detail" in r.json()
        assert client.get("/issues/1").json() == before
