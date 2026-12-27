def test_T11(client, issue):
    path = "/issues/1/comments"
    r = client.post(path, json={"author_id": 2, "text": " hello "})
    assert r.status_code == 201 and r.json()["text"] == "hello"
    assert (
        r.json()["author_id"] == 2
        and r.json()["issue_id"] == 1
        and r.json()["created_at"]
    )
    assert client.post(path, json={"author_id": 2, "text": "  "}).status_code == 422
    assert client.get(path).json() == [r.json()]


def test_T12(client, issue):
    data = {"author_id": 1, "text": "OK"}
    assert client.post("/issues/99/comments", json=data).status_code == 404
    assert (
        client.patch("/issues/1/status", json={"status": "CLOSED"}).status_code == 200
    )
    assert client.post("/issues/1/comments", json=data).status_code == 201
