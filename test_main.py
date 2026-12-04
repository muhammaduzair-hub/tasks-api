import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB", str(tmp_path / "test.db"))
    with TestClient(main.app) as c:  # context manager runs lifespan -> creates schema
        yield c


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_crud_flow(client):
    r = client.post("/tasks", json={"title": "write tests"})
    assert r.status_code == 201
    task = r.json()
    assert task["done"] is False and task["id"] == 1 and task["created_at"]

    assert client.get("/tasks").json() == [task]
    assert client.get("/tasks/1").json() == task

    r = client.patch("/tasks/1", json={"done": True})
    assert r.status_code == 200
    assert r.json()["done"] is True and r.json()["title"] == "write tests"  # untouched field kept

    assert client.delete("/tasks/1").status_code == 204
    assert client.get("/tasks/1").status_code == 404
    assert client.get("/tasks").json() == []


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_missing_task_is_404(client, method):
    kwargs = {"json": {"done": True}} if method == "patch" else {}
    assert getattr(client, method)("/tasks/999", **kwargs).status_code == 404


@pytest.mark.parametrize("title", ["", "x" * 201])
def test_bad_title_is_422(client, title):
    assert client.post("/tasks", json={"title": title}).status_code == 422
    client.post("/tasks", json={"title": "ok"})
    assert client.patch("/tasks/1", json={"title": title}).status_code == 422
