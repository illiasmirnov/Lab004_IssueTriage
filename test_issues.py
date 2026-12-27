import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def test_T01(client):
    r = client.post("/issues", json={"title": "  Save button "})
    assert r.status_code == 201
    x = r.json()
    assert (
        x["id"] > 0
        and x["title"] == "Save button"
        and x["created_at"].endswith("+00:00")
    )
    assert (x["status"], x["priority"], x["description"], x["assignee_id"]) == (
        "OPEN",
        "medium",
        "",
        None,
    )


@pytest.mark.parametrize("n,code", [(2, 422), (3, 201), (120, 201), (121, 422)])
def test_T02(client, n, code):
    r = client.post("/issues", json={"title": " " + "x" * n + " "})
    assert r.status_code == code
    if code == 422:
        assert client.get("/issues").json() == []


def test_T03(client, issue):
    assert client.get("/issues").json() == [issue]
    assert client.get("/issues/1").json() == issue
    assert client.get("/issues/99").status_code == 404


def test_T13(tmp_path):
    path = tmp_path / "repeat.db"
    with TestClient(create_app(path)) as c:
        item = c.post("/issues", json={"title": "Save button"}).json()
    with TestClient(create_app(path)) as c:
        assert c.get("/issues/1").json() == item
        assert len(c.get("/users").json()) == 2


def test_T07(client, issue):
    path = "/issues/1"
    assert client.patch(path, json={"title": "Fixed"}).json() == {
        **issue,
        "title": "Fixed",
    }
    for k in ["title", "description", "priority"]:
        assert client.patch(path, json={k: None}).status_code == 422
    assert client.get(path).json() == {**issue, "title": "Fixed"}


def test_T08(client, issue):
    for uid in [1, 2, None]:
        assert (
            client.patch("/issues/1", json={"assignee_id": uid}).json()["assignee_id"]
            == uid
        )
    assert client.patch("/issues/1", json={"assignee_id": 999}).status_code == 422
    assert client.get("/issues/1").json() == issue


def test_T09(client, issue):
    for s in ["IN_PROGRESS", "IN_PROGRESS", "CLOSED", "CLOSED"]:
        r = client.patch("/issues/1/status", json={"status": s})
        assert r.status_code == 200 and r.json()["status"] == s


def test_T10(client, issue):
    path = "/issues/1/status"
    assert client.patch(path, json={"status": "CLOSED"}).status_code == 200
    code = client.patch(path, json={"status": "OPEN"}).status_code
    after = client.get("/issues/1").json()["status"]
    assert (code, after) == (409, "CLOSED")


@pytest.mark.parametrize("body", [{}, {"surprise": 0}, {"status": "OPEN"}])
def test_T14(client, issue, body):
    assert client.patch("/issues/1", json=body).status_code == 422
    assert client.get("/issues/1").json() == issue


def test_T04(client, issue):
    assert client.get("/issues?status=OPEN").json() == [issue]
    r = client.get("/issues?status=CLOSED")
    assert r.status_code == 200 and r.json() == []


def test_T05(client, issue):
    assert client.get("/issues?priority=medium").json() == [issue]
    assert client.get("/issues?priority=HIGH").status_code == 422


def test_T06(client, issue):
    for name in ["First", "Second"]:
        client.post("/issues", json={"title": name, "priority": "high"})
    client.patch("/issues/2/status", json={"status": "CLOSED"})
    assert [
        x["id"] for x in client.get("/issues?priority=high&status=OPEN").json()
    ] == [3]
