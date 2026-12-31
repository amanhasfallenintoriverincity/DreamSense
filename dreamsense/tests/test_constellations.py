"""꿈을 별자리로 묶는 규칙."""

from collections import Counter

from src.ml import patterns


def dream(ident, primary="confusion", symbols=(), themes=(), clarity=5, intensity=0.5, day="2027-01-01"):
    return {
        "id": ident,
        "date": day,
        "content": "x",
        "clarity": clarity,
        "analysis": {
            "title": ident,
            "primary": primary,
            "intensity": intensity,
            "symbols": [{"word": w, "category": c, "count": 1} for w, c in
                        (s if isinstance(s, tuple) else (s, "place") for s in symbols)],
            "themes": [{"id": t, "name": t, "prevalence": 1.0} for t in themes],
        },
    }


def names(sky):
    return {g["name"]: sorted(g["members"]) for g in sky["groups"]}


def test_recurring_symbol_makes_one_constellation():
    sky = patterns.constellation([dream("a", symbols=["바다"]), dream("b", "joy", ["바다"]), dream("c", "fear", ["산"])])
    assert names(sky)["바다자리"] == ["a", "b"]
    assert [d["group"] for d in sky["dreams"] if d["id"] == "c"] == [None]


def test_themes_get_short_star_names():
    sky = patterns.constellation([dream("a", themes=["chased"]), dream("b", themes=["chased"])])
    assert list(names(sky)) == ["쫓김자리"]


def test_a_theme_and_a_symbol_with_the_same_name_are_one_constellation():
    many = [dream(f"t{i}", themes=["mirror"]) for i in range(3)] + [dream(f"s{i}", symbols=["거울"]) for i in range(3)]
    sky = patterns.constellation(many)
    assert [g["name"] for g in sky["groups"]] == ["거울자리"] and len(sky["groups"][0]["members"]) == 6


def test_leftovers_gather_by_feeling_then_month():
    # 사용자의 실제 상황: 겹치는 상징이 하나도 없는 꿈 다섯 편.
    sky = patterns.constellation([
        dream("j", "joy", ["자전거"]), dream("c1", "confusion", ["방"]), dream("s", "sadness", ["계단"]),
        dream("c2", "confusion", ["시계"]), dream("c3", "confusion", ["편의점"]),
    ])
    assert names(sky) == {"혼란자리": ["c1", "c2", "c3"], "1월자리": ["j", "s"]}


def test_a_single_dream_stays_a_lone_star():
    sky = patterns.constellation([dream("only", symbols=["바다"])])
    assert sky["groups"] == [] and sky["dreams"][0]["group"] is None


def test_vague_people_words_do_not_name_constellations():
    sky = patterns.constellation([dream("a", "joy", [("사람", "person")]), dream("b", "fear", [("사람", "person")])])
    assert "사람자리" not in names(sky)


def test_words_that_say_nothing_do_not_name_constellations():
    for word in ("공간", "장소", "모양"):
        sky = patterns.constellation([dream("a", "joy", [(word, "other")]), dream("b", "fear", [(word, "other")])])
        assert f"{word}자리" not in names(sky), word


def test_one_popular_word_does_not_swallow_the_sky():
    many = [dream(f"s{i}", symbols=["학교"]) for i in range(30)]
    many += [dream(f"e{i}", symbols=["학교", "시험"]) for i in range(8)]
    many += [dream(f"h{i}", symbols=["학교", "복도"]) for i in range(6)]
    sky = patterns.constellation(many)
    assert {"시험자리", "복도자리", "학교자리"} <= set(names(sky))


def test_every_dream_is_in_at_most_one_constellation_and_groups_are_big_enough():
    words = ["바다", "산", "학교", "집", "우주", "고래", "뱀", "시계"]
    many = [dream(f"d{i}", ["joy", "fear"][i % 2], [words[i % 8], words[(i * 3) % 8]]) for i in range(120)]
    sky = patterns.constellation(many)
    seen = Counter(m for g in sky["groups"] for m in g["members"])
    assert set(seen.values()) == {1}
    assert all(len(g["members"]) >= 3 for g in sky["groups"])
    assert len(sky["dreams"]) == 120
    for index, group in enumerate(sky["groups"]):
        assert all(d["group"] == index for d in sky["dreams"] if d["id"] in group["members"])


def test_brightest_dreams_come_first():
    sky = patterns.constellation([
        dream("dim", symbols=["바다"], clarity=2), dream("bright", symbols=["바다"], clarity=10),
        dream("mid", symbols=["바다"], clarity=6),
    ])
    assert sky["groups"][0]["members"] == ["bright", "mid", "dim"]


def test_very_long_diaries_keep_every_star_up_to_the_limit():
    many = [dream(f"m{i}", symbols=["학교"]) for i in range(patterns.MAX_STARS + 100)]
    sky = patterns.constellation(many)
    assert len(sky["dreams"]) == patterns.MAX_STARS and sky["total"] == patterns.MAX_STARS + 100
