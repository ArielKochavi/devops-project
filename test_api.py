import pytest

from app import create_app


@pytest.fixture
def client():
    """A client for a fresh app, so tests never share tasks."""
    return create_app().test_client()


@pytest.fixture
def task(client):
    return client.post("/api/tasks", json={"title": "Learn Docker"}).get_json()


def test_home_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.content_type


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_list_starts_empty(client):
    res = client.get("/api/tasks")
    assert res.status_code == 200
    assert res.get_json() == []


def test_create_task(client):
    res = client.post("/api/tasks", json={"title": "  Write tests  "})
    expected = {"id": 1, "title": "Write tests", "done": False}
    assert res.status_code == 201
    assert res.get_json() == expected
    assert client.get("/api/tasks").get_json() == [expected]


@pytest.mark.parametrize(
    "body", [{}, {"title": ""}, {"title": "  "}, {"title": 5}, {"title": "x", "done": "yes"}, []]
)
def test_create_rejects_invalid_data(client, body):
    res = client.post("/api/tasks", json=body)
    assert res.status_code == 400
    assert "error" in res.get_json()
    assert client.get("/api/tasks").get_json() == []


def test_create_rejects_malformed_json(client):
    res = client.post("/api/tasks", data="{bad", content_type="application/json")
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_create_rejects_non_json(client):
    res = client.post("/api/tasks", data="title=x", content_type="text/plain")
    assert res.status_code == 415
    assert "error" in res.get_json()


def test_get_task(client, task):
    res = client.get(f"/api/tasks/{task['id']}")
    assert res.status_code == 200
    assert res.get_json() == task


@pytest.mark.parametrize("change", [{"done": True}, {"title": "New title"}])
def test_update_changes_only_given_fields(client, task, change):
    url = f"/api/tasks/{task['id']}"
    res = client.patch(url, json=change)
    assert res.status_code == 200
    assert res.get_json() == {**task, **change}
    assert client.get(url).get_json() == {**task, **change}


@pytest.mark.parametrize("body", [{}, {"title": ""}, {"done": "yes"}])
def test_update_rejects_invalid_data(client, task, body):
    url = f"/api/tasks/{task['id']}"
    assert client.patch(url, json=body).status_code == 400
    assert client.get(url).get_json() == task


def test_delete_task(client, task):
    url = f"/api/tasks/{task['id']}"
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


@pytest.mark.parametrize("method", ["GET", "PATCH", "DELETE"])
def test_missing_task_returns_404(client, method):
    body = {"done": True} if method == "PATCH" else None
    res = client.open("/api/tasks/999", method=method, json=body)
    assert res.status_code == 404
    assert res.get_json() == {"error": "Task not found"}
