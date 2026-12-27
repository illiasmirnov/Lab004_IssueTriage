# AC-05-02, AC-03-02: reject the entire change, verify full state.
def test_atomic(client, issue):
    path = "/issues/1"
    assert client.patch(path, json={"assignee_id": 1}).status_code == 200
    before = client.get(path).json()
    assert (before["priority"], before["assignee_id"]) == ("medium", 1)
    response = client.patch(path, json={"priority": "high", "assignee_id": 999})
    after = client.get(path).json()
    assert response.status_code == 422
    assert after == before


# AC-01-01, AC-02-01: both valid strings must round-trip exactly.
def test_apostrophe(client):
    for title in ["Save button", "O'Brien"]:
        result = client.post("/issues", json={"title": title})
        assert result.status_code == 201
        stored = client.get("/issues/" + str(result.json()["id"])).json()["title"]
        assert stored == title


# AC-03-02: closed records cannot be edited.
def test_frozen(client, issue):
    client.patch("/issues/1/status", json={"status": "CLOSED"})
    before = client.get("/issues/1").json()
    for body in [{"assignee_id": 2}, {"priority": "low"}, {"title": "Next"}]:
        assert client.patch("/issues/1", json=body).status_code == 409
        assert client.get("/issues/1").json() == before


# AC-06-01/02: limit, user directory and order.
def test_comment_contract(client, issue):
    path = "/issues/1/comments"
    for author, size, expected in [
        (1, 1000, 201),
        (2, 1001, 422),
        (3, 2, 422),
        (2, 1, 201),
    ]:
        response = client.post(path, json={"author_id": author, "text": "a" * size})
        assert response.status_code == expected
    assert [len(x["text"]) for x in client.get(path).json()] == [1000, 1]


# AC-07-02: forbid generated fields and bad references.
def test_invalid_creation(client):
    for extra in [
        {"id": 1},
        {"status": "OPEN"},
        {"created_at": "x"},
        {"assignee_id": True},
        {"description": "a" * 2001},
        {"priority": "High"},
        {"assignee_id": 999},
    ]:
        response = client.post("/issues", json={"title": "Demo", **extra})
        assert response.status_code == 422 and "detail" in response.json()
        assert "Traceback" not in response.text
    assert client.get("/issues").json() == []
