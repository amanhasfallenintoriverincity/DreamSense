"""독립 검토에서 나온 서버·통계 쪽 결함."""

import json
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from src.api.server import create_app
from src.ml import patterns
from src.nlp.analyzer import DreamAnalyzer
from src.utils.db import DreamStore

from tests.test_patterns import TODAY, dream

PAST = "2026-12-30"


@pytest.fixture()
def client(tmp_path):
    app = create_app(db_path=tmp_path / "t.db", analyzer=DreamAnalyzer(model=None))
    with TestClient(app, base_url="http://127.0.0.1", raise_server_exceptions=False) as c:
        yield c


def make(client, content="학교에서 누가 쫓아와서 너무 무서웠다.", day=PAST):
    res = client.post("/api/v1/dreams", json={"content": content, "date": day})
    assert res.status_code == 201, res.text
    return res.json()


def test_future_date_is_rejected(client):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    res = client.post("/api/v1/dreams", json={"content": "뱀 꿈", "date": tomorrow})
    assert res.status_code == 422 and "날짜" in res.json()["detail"]


def test_broken_unicode_is_a_client_error(client):
    body = b'{"content": "\\ud800 \xea\xbf\x88", "date": "2026-12-30"}'
    res = client.post("/api/v1/dreams", content=body, headers={"content-type": "application/json"})
    assert res.status_code == 422


def test_large_backup_can_be_restored(client):
    make(client)
    backup = client.get("/api/v1/export?format=json").json()
    client.request("DELETE", "/api/v1/dreams", json={"confirm": "삭제"})
    backup["padding"] = "a" * (13 * 1024 * 1024)
    assert client.post("/api/v1/import", json=backup).json() == {"added": 1}


def test_editing_a_deleted_dream_does_not_bring_it_back(tmp_path):
    store = DreamStore(tmp_path / "s.db")
    gone = {"id": "gone1", "date": PAST, "content": "x", "clarity": 5, "lucid": False, "nightmare": False,
            "recurring": False, "demo": False, "created_at": "2026-12-30T00:00:00", "analysis": {}, "feeling": None}
    assert store.replace(gone) is False
    assert store.all() == []


def test_user_can_correct_the_feeling(client):
    ident = make(client)["id"]
    fixed = client.put(f"/api/v1/dreams/{ident}/feeling", json={"feeling": "joy"}).json()
    assert fixed["feeling"] == "joy"
    assert fixed["analysis"]["primary"] == "joy" and fixed["analysis"]["auto_primary"] == "fear"
    assert fixed["analysis"]["basis"] == "user"
    assert client.get("/api/v1/insights?period=0").json()["families"]["joy"] == 1.0
    # 글을 고쳐도, 백업했다 불러와도 고른 감정은 남는다.
    client.put(f"/api/v1/dreams/{ident}", json={"content": "누가 쫓아왔다.", "date": PAST})
    backup = client.get("/api/v1/export?format=json").json()
    client.request("DELETE", "/api/v1/dreams", json={"confirm": "삭제"})
    client.post("/api/v1/import", json=backup)
    assert client.get(f"/api/v1/dreams/{ident}").json()["feeling"] == "joy"
    reset = client.put(f"/api/v1/dreams/{ident}/feeling", json={"feeling": None}).json()
    assert reset["analysis"]["primary"] == "fear" and reset["feeling"] is None
    assert client.put(f"/api/v1/dreams/{ident}/feeling", json={"feeling": "bored"}).status_code == 422
    assert client.put("/api/v1/dreams/nothing/feeling", json={"feeling": None}).status_code == 404


def test_dreams_can_be_searched_and_filtered(client):
    make(client, "바다에서 고래를 봤어. 편안했다.", "2026-12-01")
    make(client, "학교에서 누가 쫓아와서 너무 무서웠다.", "2026-12-02")

    def titles(query):
        return [d["excerpt"][:2] for d in client.get(f"/api/v1/dreams?{query}").json()["items"]]

    assert titles("q=고래") == ["바다"]
    assert titles("q=쫓기는") == ["학교"]  # 본문에 없어도 테마 이름으로 찾는다
    assert titles("feeling=fear") == ["학교"]
    assert titles("day=2026-12-01") == ["바다"]
    assert titles("q=없는말") == []


def test_csv_is_readable_in_korean(client):
    make(client)
    text = client.get("/api/v1/export?format=csv").content.decode("utf-8-sig")
    header, row = text.splitlines()[:2]
    assert header.startswith("날짜,내용,대표 감정")
    assert "불안" in row and "True" not in row and "fear" not in row


def test_sample_dreams_stay_out_of_my_statistics(client):
    client.post("/api/v1/demo")
    only_demo = client.get("/api/v1/insights?period=0").json()
    assert only_demo["demo_only"] is True and only_demo["count"] >= 24
    make(client)
    mine = client.get("/api/v1/insights?period=0").json()
    assert mine["count"] == 1 and mine["demo_only"] is False and mine["demo_excluded"] >= 24


def test_report_does_not_say_two_opposite_things():
    earlier = [dream(20 + i, "joy", ident=f"e{i}") for i in range(10)]
    previous = [dream(8 + i, "fear", ident=f"p{i}") for i in range(4)]
    recent = [dream(i, "fear", ident=f"r{i}") for i in range(3)] + [dream(3 + i, "joy", ident=f"j{i}") for i in range(3)]
    data = patterns.insights(earlier + previous + recent, period=7, today=TODAY)
    assert data["alerts"]
    assert not any("늘었어요" in line or "줄었어요" in line for line in data["summary"])


def test_percentages_round_like_the_screen():
    assert patterns.pct(0.265) == "27%" and patterns.pct(0.125) == "13%" and patterns.pct(1.0) == "100%"


def test_content_indices_need_enough_examples():
    few = [dream(i, "fear", ident=f"f{i}") for i in range(3)]
    few[0]["analysis"]["interactions"] = {"aggression": 1, "friendliness": 0}
    values = {i["key"]: i for i in patterns.insights(few, 0, TODAY)["indices"]}
    assert values["aggression"]["value"] is None and values["aggression"]["total"] == 1


def test_constellation_stays_small_for_very_long_diaries():
    many = [dream(i, "fear", ["학교"], ident=f"m{i}") for i in range(700)]
    sky = patterns.constellation(many)
    assert len(sky["dreams"]) == 600 and sky["total"] == 700


def test_backup_json_is_plain(client):
    make(client)
    backup = json.loads(client.get("/api/v1/export?format=json").content)
    assert backup["app"] == "dreamsense" and backup["dreams"][0]["feeling"] is None
