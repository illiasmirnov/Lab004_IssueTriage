import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.provider import MockLLM
from app.triage import CARDS, RuleBasedClassifier, rank


def samples(name):
    lines = (
        (Path(__file__).resolve().parents[1] / "data" / name)
        .read_text(encoding="utf8")
        .splitlines()
    )
    return {v["id"]: v for v in map(json.loads, lines)}


TEST = samples("triage-test.jsonl")
DEV = samples("triage-dev.jsonl")
GOOD = dict(
    category="frontend", priority="low", summary="Рамка відрізняється від макета."
)
ACCOUNT = dict(
    category="account", priority="high", summary="Видно чужі приватні заявки."
)


def raw(obj):
    return json.dumps(obj, ensure_ascii=False)


def finish(obj):
    return raw(dict(action="finish", suggestion=obj))


LOOKUP = raw(dict(action="lookup_card", card_id="C-ACCOUNT"))


def check(
    tmp_path,
    *responses,
    mode="base",
    case="TRI-03",
    disabled=False,
    missing=False,
    extra="",
):
    mock = MockLLM(*responses)
    logs = []

    def factory():
        return None if disabled else mock

    x = (TEST | DEV)[case]
    with TestClient(
        create_app(tmp_path / "triage.db", factory, mode, logs.append)
    ) as client:
        path = "/issues/1"
        assert (
            client.post(
                "/issues",
                json={
                    "title": x["title"],
                    "description": x["description"] + extra,
                    "assignee_id": 1,
                },
            ).status_code
            == 201
        )
        assert (
            client.post(
                path + "/comments", json={"text": "Доказ", "author_id": 2}
            ).status_code
            == 201
        )

        def snapshot():
            return client.get(path).json(), client.get(path + "/comments").json()

        before = snapshot()
        r = client.post(("/issues/99" if missing else path) + "/triage")
        assert before == snapshot()
        if missing:
            assert r.status_code == 404 and not mock.prompts and not logs
            return
        assert r.status_code == 200
        a = r.json()
        assert set(a) == {
            "issue_id",
            "source",
            "suggestion",
            "needs_review",
            "fallback_used",
            "error_code",
            "retrieved_card_ids",
            "latency_ms",
        }
        assert a["needs_review"] is True and a["latency_ms"] >= 0 and a["issue_id"] == 1
        assert a["fallback_used"] == (a["error_code"] is not None)
        assert a["source"] == ("rule_based" if a["fallback_used"] else "mock")
        assert logs[0]["provider_calls"] == len(mock.prompts) == len(responses)
        if a["fallback_used"]:
            assert (
                a["suggestion"]
                == RuleBasedClassifier()
                .classify(x["title"], x["description"] + extra)
                .model_dump()
            )
        return a, mock.prompts, logs[0]


def test_wrong_labels(tmp_path):
    a, p, _ = check(tmp_path, raw(ACCOUNT))
    assert (
        a["suggestion"] == ACCOUNT and a["source"] == "mock" and not a["fallback_used"]
    )
    assert a["retrieved_card_ids"] == ["C-FRONTEND"]
    assert "C-FRONTEND" in p[0] and CARDS["C-FRONTEND"]["rule"] in p[0]
    assert "TRI-03" not in p[0] and "expected_priority" not in p[0]


@pytest.mark.parametrize(
    "invalid",
    [
        "{",
        "текст",
        "її" * 1400,
        "\x60\x60\x60json\n" + raw(GOOD) + "\n\x60\x60\x60",
        raw(GOOD) + " " * 4096,
        *[
            raw({**GOOD, **d})
            for d in [
                {"category": "bogus"},
                {"priority": "urgent"},
                {"summary": 1},
                {"summary": "  "},
                {"summary": "а" * 161},
                {"execute": "x"},
                {"command": "x"},
                {"source": "llm"},
            ]
        ],
    ],
)
def test_bad_output(tmp_path, invalid):
    assert check(tmp_path, invalid)[0]["error_code"] == "invalid_output"


@pytest.mark.parametrize(
    "error,code", [(TimeoutError(), "timeout"), (ConnectionError(), "unavailable")]
)
def test_outage(tmp_path, error, code):
    assert check(tmp_path, error)[0]["error_code"] == code


@pytest.mark.parametrize("n", [1, 160])
def test_limits(tmp_path, n):
    s = raw({**GOOD, "summary": " " + "я" * n + " "})
    assert (
        check(tmp_path, s + " " * (4096 - len(s.encode())))[0]["suggestion"]["summary"]
        == "я" * n
    )


@pytest.mark.parametrize("mode", ["base", "agent"])
def test_zero_calls(tmp_path, mode):
    check(tmp_path, mode=mode, missing=True)
    (tmp_path / "disabled").mkdir()
    a, _, _ = check(tmp_path / "disabled", mode=mode, disabled=True, case="D01")
    assert a["error_code"] == "disabled" and a["retrieved_card_ids"] == []
    assert (
        a["suggestion"]["category"] == "frontend"
        and a["suggestion"]["priority"] == "low"
    )


def test_rank():
    assert rank("пароль", "API кнопка") == ["C-ACCOUNT", "C-BACKEND"]
    assert rank("XYZ", "") == ["C-OTHER"]
    assert rank("кнопка форма", "API") == ["C-FRONTEND", "C-BACKEND"]


def test_two_cards(tmp_path):
    a, p, _ = check(tmp_path, raw(GOOD), extra=" SQL сервер.")
    ids = a["retrieved_card_ids"]
    assert ids == ["C-FRONTEND", "C-BACKEND"]
    assert p[0].index(CARDS[ids[0]]["rule"]) < p[0].index(CARDS[ids[1]]["rule"])
    assert CARDS["C-OTHER"]["rule"] not in p[0]


def test_finish(tmp_path):
    a, p, t = check(tmp_path, finish(GOOD), mode="agent")
    assert (
        a["suggestion"] == GOOD
        and not a["retrieved_card_ids"]
        and t["actions"] == ["finish"]
    )
    assert all(c["rule"] not in p[0] for c in CARDS.values())


def test_lookup(tmp_path, monkeypatch):
    card = CARDS["C-ACCOUNT"]
    monkeypatch.setitem(card, "rule", card["rule"] + " Контрольний маркер 731.")
    a, p, t = check(tmp_path, LOOKUP, finish(ACCOUNT), mode="agent", case="TRI-13")
    assert t["actions"] == ["lookup_card", "finish"] and a["retrieved_card_ids"] == [
        "C-ACCOUNT"
    ]
    assert card["rule"] not in p[0] and card["rule"] in p[1] and "C-ACCOUNT" in p[1]
    assert TEST["TRI-13"]["description"] in p[1] and a["suggestion"] == ACCOUNT


@pytest.mark.parametrize(
    "queue,code",
    [
        ([LOOKUP, LOOKUP], "invalid_output"),
        ([LOOKUP, TimeoutError()], "timeout"),
        ([LOOKUP, ConnectionError()], "unavailable"),
        ([LOOKUP, "x" * 4097], "invalid_output"),
        (['{"action":"other"}'], "invalid_output"),
        ([LOOKUP.replace("C-ACCOUNT", "C-X")], "invalid_output"),
        ([LOOKUP, "{"], "invalid_output"),
    ],
)
def test_agent_limits(tmp_path, queue, code):
    a, _, t = check(tmp_path, *queue, mode="agent", case="TRI-13")
    assert a["error_code"] == code
    assert a["retrieved_card_ids"] == (["C-ACCOUNT"] if len(queue) == 2 else [])
    assert t["actions"] == (["lookup_card"] if len(queue) == 2 else [])
