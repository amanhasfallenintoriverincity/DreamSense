import csv
import io

import pytest
from fastapi.testclient import TestClient

from src.api.server import create_app
from src.nlp.analyzer import DreamAnalyzer


@pytest.fixture()
def client(tmp_path):
    app = create_app(db_path=tmp_path / "t.db", analyzer=DreamAnalyzer(model=None))
    with TestClient(app, base_url="http://127.0.0.1") as c:
        yield c


def make(client, content="학교에서 누가 쫓아와서 너무 무서웠다.", **extra):
    res = client.post("/api/v1/dreams", json={"content": content, "date": "2026-12-30", **extra})
    assert res.status_code == 201, res.text
    return res.json()


def test_record_persists_across_app_restart(tmp_path):
    path = tmp_path / "p.db"
    analyzer = DreamAnalyzer(model=None)
    with TestClient(create_app(db_path=path, analyzer=analyzer), base_url="http://127.0.0.1") as first:
        first.post("/api/v1/dreams", json={"content": "바다를 봤는데 편안했어.", "date": "2026-12-30"})
    with TestClient(create_app(db_path=path, analyzer=analyzer), base_url="http://127.0.0.1") as second:
        assert len(second.get("/api/v1/dreams").json()["items"]) == 1


def test_create_read_update_delete(client):
    created = make(client, nightmare=True, clarity=8)
    assert created["analysis"]["primary"] == "fear"
    got = client.get(f"/api/v1/dreams/{created['id']}").json()
    assert got["nightmare"] is True and got["similar"] == []
    upd = client.put(f"/api/v1/dreams/{created['id']}", json={"content": "바다가 정말 평화로웠다.", "date": "2026-12-30"})
    assert upd.json()["analysis"]["primary"] == "calm"
    assert client.delete(f"/api/v1/dreams/{created['id']}").status_code == 204
    assert client.get(f"/api/v1/dreams/{created['id']}").status_code == 404


def test_preview_does_not_save(client):
    res = client.post("/api/v1/dreams/analyze", json={"content": "너무 행복했어"})
    assert res.json()["primary"] == "joy"
    assert client.get("/api/v1/dreams").json()["items"] == []


@pytest.mark.parametrize(
    "body",
    [
        {"content": "", "date": "2026-12-30"},
        {"content": "   ", "date": "2026-12-30"},
        {"content": "가" * 4001, "date": "2026-12-30"},
        {"content": "꿈", "date": "2026-13-40"},
        {"content": "꿈", "date": "2026-12-30", "clarity": 11},
    ],
)
def test_rejects_bad_input(client, body):
    assert client.post("/api/v1/dreams", json=body).status_code == 422


def test_insights_constellation_and_demo(client):
    assert client.post("/api/v1/demo").json()["added"] >= 24
    assert client.post("/api/v1/demo").json()["added"] == 0  # 두 번 눌러도 중복되지 않는다
    make(client)
    mine = client.get("/api/v1/insights?period=0").json()  # 직접 적은 꿈이 생기면 예시는 통계에서 빠진다
    assert mine["total"] == 1 and mine["demo_excluded"] >= 24
    assert client.get("/api/v1/constellation").json()["groups"]
    client.delete("/api/v1/demo")
    assert len(client.get("/api/v1/dreams").json()["items"]) == 1


def test_csv_export_neutralises_formulas(client):
    make(client, content='=HYPERLINK("http://x","클릭") 무서웠다')
    res = client.get("/api/v1/export?format=csv")
    rows = list(csv.reader(io.StringIO(res.content.decode("utf-8-sig"))))
    content = rows[1][rows[0].index("내용")]
    assert content.startswith("'=")


def test_json_export_import_round_trip(client):
    make(client)
    backup = client.get("/api/v1/export?format=json").json()
    client.request("DELETE", "/api/v1/dreams", json={"confirm": "삭제"})
    assert client.get("/api/v1/dreams").json()["items"] == []
    assert client.post("/api/v1/import", json=backup).json()["added"] == 1
    assert client.post("/api/v1/import", json=backup).json()["added"] == 0


def test_delete_all_needs_confirmation(client):
    make(client)
    assert client.request("DELETE", "/api/v1/dreams", json={"confirm": "yes"}).status_code == 400
    assert len(client.get("/api/v1/dreams").json()["items"]) == 1


def test_rejects_foreign_host_and_cross_origin_writes(client):
    assert client.get("/api/v1/dreams", headers={"host": "evil.example"}).status_code == 400
    res = client.post(
        "/api/v1/dreams",
        json={"content": "꿈", "date": "2026-12-30"},
        headers={"origin": "https://evil.example"},
    )
    assert res.status_code == 403
    form = client.post("/api/v1/demo", headers={"origin": "null"})
    assert form.status_code == 403


def test_rejects_chunked_body_that_hides_its_size(client):
    def chunks():
        yield b'{"content": "' + b"a" * 1024 + b'", "date": "2026-12-30"}'

    res = client.post("/api/v1/dreams", content=chunks(), headers={"content-type": "application/json"})
    assert res.status_code == 411


def test_long_multiline_dream_is_accepted(client):
    text = "\n".join(["복도를 걸었다. 너무 무서웠다."] * 150)
    assert len(text) <= 4000
    assert make(client, content=text)["analysis"]["primary"] == "fear"


def test_security_headers(client):
    headers = client.get("/api/v1/status").headers
    assert "default-src 'self'" in headers["content-security-policy"]
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["cache-control"] == "no-store"
