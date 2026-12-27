"""Control readings for isolated lab copies only."""

from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from app.main import create_app


def probe():
    with (
        TemporaryDirectory() as folder,
        TestClient(create_app(folder + "/control.db")) as c,
    ):
        for title in ["Save button", "O'Brien"]:
            r = c.post("/issues", json={"title": title})
            print(
                "title",
                title,
                r.status_code,
                c.get("/issues/" + str(r.json()["id"])).json()["title"],
            )
        c.patch("/issues/1", json={"assignee_id": 1})

        def pair():
            x = c.get("/issues/1").json()
            return x["priority"], x["assignee_id"]

        print(
            "atomic",
            pair(),
            c.patch(
                "/issues/1", json={"assignee_id": 999, "priority": "high"}
            ).status_code,
            pair(),
        )
        c.patch("/issues/1/status", json={"status": "CLOSED"})
        print(
            "reopen",
            c.patch("/issues/1/status", json={"status": "OPEN"}).status_code,
            c.get("/issues/1").json()["status"],
        )


if __name__ == "__main__":
    probe()
