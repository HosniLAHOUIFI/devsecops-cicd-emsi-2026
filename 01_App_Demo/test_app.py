import pytest
import app as app_module


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_db = str(tmp_path / "test_notes.db")
    monkeypatch.setattr(app_module, "DB_PATH", test_db)
    app_module.init_db()
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as test_client:
        yield test_client


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_index_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"CloudNotes" in res.data


def test_create_and_list_notes(client):
    res = client.post("/api/notes", json={"title": "Activer Cosign", "category": "DevSecOps"})
    assert res.status_code == 201
    res_list = client.get("/api/notes")
    titles = [n["title"] for n in res_list.get_json()["notes"]]
    assert "Activer Cosign" in titles


def test_search_notes(client):
    res = client.get("/api/search?q=Trivy")
    assert res.status_code == 200
    assert len(res.get_json()["notes"]) >= 1
