from datetime import date, timedelta

from src.ml import patterns

TODAY = date(2026, 12, 31)


def dream(days_ago, primary, symbols=(), themes=(), nightmare=False, ident=None):
    day = (TODAY - timedelta(days=days_ago)).isoformat()
    families = {f: 0.0 for f in ("joy", "calm", "fear", "sadness", "anger", "confusion")}
    if primary:
        families[primary] = 1.0
    return {
        "id": ident or f"d{days_ago}-{primary}",
        "date": day,
        "content": "x",
        "clarity": 5,
        "lucid": False,
        "nightmare": nightmare,
        "recurring": False,
        "demo": False,
        "analysis": {
            "title": "t",
            "primary": primary,
            "intensity": 0.7 if primary else 0,
            "families": families,
            "symbols": [{"word": w, "category": "place", "count": 1} for w in symbols],
            "themes": [{"id": t, "name": t, "prevalence": 10.0} for t in themes],
            "characters": [],
            "settings": [],
            "interactions": {"aggression": 0, "friendliness": 0},
            "fortunes": {"misfortune": 0, "good_fortune": 0, "success": 0, "failure": 0},
        },
    }


def test_rising_negative_emotions_raise_a_watch_alert():
    baseline = [dream(20 + i, "joy", ident=f"b{i}") for i in range(10)]
    recent = [dream(i, "fear", ident=f"r{i}") for i in range(6)]
    alerts = patterns.alerts(baseline + recent, TODAY)
    assert any(a["level"] == "watch" for a in alerts)


def test_no_alert_without_enough_history():
    assert not [a for a in patterns.alerts([dream(0, "fear"), dream(1, "fear")], TODAY) if a["level"] == "watch"]


def test_insights_counts_only_the_period():
    data = patterns.insights([dream(1, "fear"), dream(2, "joy"), dream(60, "sadness")], period=30, today=TODAY)
    assert data["count"] == 2
    assert data["total"] == 3
    assert data["negative_share"] == 0.5


def test_streak_counts_consecutive_days_ending_today_or_yesterday():
    assert patterns.streak([dream(0, "joy"), dream(1, "joy"), dream(2, "joy"), dream(4, "joy")], TODAY) == 3
    assert patterns.streak([dream(1, "joy"), dream(2, "joy")], TODAY) == 2
    assert patterns.streak([dream(3, "joy")], TODAY) == 0


def test_similar_dreams_share_symbols():
    a = dream(0, "fear", ["학교", "시험"], ident="a")
    b = dream(5, "fear", ["학교", "시험", "복도"], ident="b")
    c = dream(6, "joy", ["바다"], ident="c")
    found = patterns.similar(a, [a, b, c])
    assert [f["id"] for f in found] == ["b"]
    assert "학교" in found[0]["shared"]


def test_constellation_links_only_recurring_or_key_symbols():
    a = dream(0, "fear", ["학교", "열쇠"], ident="a")
    b = dream(1, "joy", ["학교"], ident="b")
    sky = patterns.constellation([a, b])
    assert {d["id"] for d in sky["dreams"]} == {"a", "b"}
    assert ["a", "학교"] in sky["links"] and ["b", "학교"] in sky["links"]


def test_report_for_empty_period_does_not_crash():
    data = patterns.insights([], period=7, today=TODAY)
    assert data["count"] == 0
    assert data["summary"]
