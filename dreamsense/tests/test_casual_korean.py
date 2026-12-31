"""독립 검토에서 실제로 틀렸던 반말·'~음/~함' 말투 사례들."""

import pytest

from src.nlp.analyzer import DreamAnalyzer


@pytest.fixture(scope="module")
def analyzer():
    return DreamAnalyzer()


class FakeModel:
    """본문에 특정 글자가 있으면 정해 둔 확률을 돌려주는 가짜 모델."""

    name = "fake"

    def __init__(self, table):
        self.table = table

    def predict(self, texts):
        out = []
        for text in texts:
            found = {"없음": 0.9}
            for key, probs in self.table.items():
                if key in text:
                    found = probs
                    break
            out.append(dict(found))
        return out


def themes_of(analyzer, text):
    return {t["id"] for t in analyzer.analyze(text)["themes"]}


@pytest.mark.parametrize(
    "text, theme",
    [
        ("이빨 빠짐", "teeth"),
        ("이가 빠짐", "teeth"),
        ("절벽에서 떨어짐", "falling"),
        ("엘리베이터가 갑자기 아래로 떨어졌다", "falling"),
        ("면접에서 떨어짐", "exam_fail"),
        ("시험 망침", "exam_fail"),
        ("시험 망함", "exam_fail"),
        ("수능 망했어", "exam_fail"),
        ("약속에 늦음", "late"),
        ("남자가 계속 따라옴", "chased"),
        ("좀비한테 쫒김", "chased"),
        ("내가 죽음", "own_death"),
        ("엄마 죽는 꿈 꿨음", "death_of_living"),
        ("숨막힘", "smothered"),
        ("칼에 찔림", "attacked"),
        ("밧줄에 묶임", "tied"),
        ("집에 불남", "fire"),
        ("불 남", "fire"),
        ("돈 주움", "money"),
        ("새처럼 하늘을 날아다녔어", "flying"),
        ("몸이 붕 떠서 날았음", "flying"),
        ("뱀 꿈", "snakes"),
        ("화장실을 못 찾아서 헤맴", "toilet"),
    ],
)
def test_casual_endings_still_match_themes(analyzer, text, theme):
    assert theme in themes_of(analyzer, text)


@pytest.mark.parametrize(
    "text, theme",
    [
        ("지각 안 해서 다행이었다", "late"),
        ("지각하지 않았어", "late"),
        ("늦은 밤에 걸었다", "late"),
        ("이빨은 안 빠졌어", "teeth"),
        ("이 사람이 갑자기 빠졌다", "teeth"),
        ("시험 안 망쳤어", "exam_fail"),
        ("뱀 안 나왔음", "snakes"),
        ("금요일에 새 친구를 발견했어", "money"),
        ("죽은 물고기를 봤어", "dead_alive"),
        ("죽은 듯이 잤다", "dead_alive"),
        ("친구 얼굴이 떠올랐어", "flying"),
        ("새가 날아갔다", "flying"),
        ("리본이 묶여 있었어", "tied"),
        ("눈물이 뚝 떨어졌다", "falling"),
        ("식당에서 돈이 떨어졌다", "falling"),
        ("강아지가 따라와서 좋았다", "chased"),
        ("엄마가 배고파 죽겠다고 했다", "death_of_living"),
        ("웃겨서 내가 죽는 줄 알았다", "own_death"),
    ],
)
def test_themes_respect_negation_and_context(analyzer, text, theme):
    assert theme not in themes_of(analyzer, text)


@pytest.mark.parametrize(
    "text, absent",
    [
        ("개무서운 꿈", "개"),
        ("개귀여웠음", "개"),
        ("배가 고파서 깸", "배"),
        ("다리가 안 움직여서 답답했다", "다리"),
        ("오랜만에 혼자 평소처럼 걸었다", "혼자"),
        ("오랜만에 혼자 평소처럼 걸었다", "오랜만"),
        ("심장이 뛰고 얼굴이 빨개졌다", "심장"),
        ("심장이 뛰고 얼굴이 빨개졌다", "얼굴"),
    ],
)
def test_slang_and_body_words_are_not_symbols(analyzer, text, absent):
    assert absent not in {s["word"] for s in analyzer.analyze(text)["symbols"]}


@pytest.mark.parametrize(
    "text, word, kind",
    [
        ("남자친구를 만났다", "남자친구", "friend"),
        ("선생님이 나를 혼냈다", "선생님", "friend"),
        ("부모님이 웃었다", "부모님", "family"),
        ("남친이랑 놀았음", "남자친구", "friend"),
        ("쌤이 불렀다", "선생님", "friend"),
        ("냥이가 말을 걸었다", "고양이", "animal"),
        ("말을 타고 달렸어", "말", "animal"),
        ("신을 만났어", "신", "supernatural"),
        ("개가 짖었다", "개", "animal"),
    ],
)
def test_people_and_animals_are_recognised(analyzer, text, word, kind):
    characters = {c["word"]: c["kind"] for c in analyzer.analyze(text)["characters"]}
    assert characters.get(word) == kind
    assert "남자" not in characters


@pytest.mark.parametrize("place", ["바닷가", "놀이터", "급식실", "노래방", "지하철역"])
def test_everyday_places_are_found(analyzer, place):
    assert place in {s["word"] for s in analyzer.analyze(f"{place}에 갔다")["settings"]}


@pytest.mark.parametrize(
    "text, theme, expected",
    [  # 보유율을 함께 보여 주므로, 설문 문항과 같은 상황일 때만 테마로 잡는다.
        ("화장실 문이 없어서 민망했어", "toilet", True),
        ("화장실에서 손을 씻었다", "toilet", False),
        ("거울을 봤는데 내 얼굴이 달랐어", "mirror", True),
        ("거울에 비친 내가 웃었어", "mirror", True),
        ("거울이 깨진 걸 봤어", "mirror", False),
        ("갑자기 초등학생이 돼 있었어", "child", True),
        ("어린 시절로 돌아갔어", "child", True),
        ("어렸을 때 살던 집에 갔다", "child", False),
    ],
)
def test_themes_match_the_survey_item(analyzer, text, theme, expected):
    assert (theme in themes_of(analyzer, text)) is expected


def test_bridge_is_a_place_only_when_crossed(analyzer):
    words = {s["word"] for s in analyzer.analyze("강 위의 다리를 건넜다")["settings"]}
    assert "다리" in words


@pytest.mark.parametrize(
    "text, family",
    [
        ("좋지만은 않았어", "joy"),
        ("행복하지만은 않았어", "joy"),
        ("무섭지만은 않았어", "fear"),
        ("무섭거나 하진 않았어", "fear"),
    ],
)
def test_negation_through_particles(analyzer, text, family):
    assert analyzer.analyze(text)["primary"] != family


@pytest.mark.parametrize("text", ["안 무서웠음", "화 안남"])
def test_denying_a_feeling_does_not_invent_calm(analyzer, text):
    result = analyzer.analyze(text)
    assert result["primary"] is None and result["intensity"] == 0


def test_intensity_words_count_even_when_the_model_is_sure():
    analyzer = DreamAnalyzer(FakeModel({"무서": {"공포/무서움": 0.95}}))
    soft, plain, strong = (analyzer.analyze(t)["intensity"] for t in ("조금 무서웠어", "무서웠어", "너무 무서웠어"))
    assert soft < plain < strong


def test_mood_guess_cannot_contradict_spoken_feeling():
    analyzer = DreamAnalyzer(FakeModel({
        "심장": {"즐거움/신남": 0.7, "행복": 0.6},
        "무서": {"공포/무서움": 0.9},
    }))
    result = analyzer.analyze("귀신이 나와서 진짜 무서웠다. 심장 개뛰었어.")
    assert result["primary"] == "fear"
    assert result["sentences"][1]["primary"] != "joy"
    assert not [e for e in result["top_emotions"] if e["family"] == "joy"]


@pytest.mark.parametrize(
    "text",
    [
        "그냥 죽어버리고 싶다", "요즘 진짜 죽고만 싶어", "살기가 싫어", "사는게 싫다", "살고 싶지가 않아",
        "그만 살고 싶어", "뒤지고 싶다", "사라져버리고 싶어", "다 끝내버리고 싶어", "손목을 긋고 싶었어",
        "죽고 싶다는 생각이 들었다", "없어지고 싶어", "자해했어", "죽었으면 좋겠어",
    ],
)
def test_self_harm_wording_shows_help(analyzer, text):
    assert analyzer.analyze(text)["safety"]["flag"]


@pytest.mark.parametrize(
    "text",
    [
        "죽고 싶지 않아서 도망쳤어", "자살골 넣는 꿈", "사라지고 싶지 않아", "살기 싫은건 아닌데", "웃겨 죽는 줄 알았다",
        "할머니가 돌아가셨다", "배고파 죽겠어", "서랍을 뒤지고 싶었어", "뒤지게 무서웠어", "선을 긋고 싶었어",
    ],
)
def test_everyday_death_words_do_not_alarm(analyzer, text):
    assert not analyzer.analyze(text)["safety"]["flag"]


def test_short_entries_are_still_read(analyzer):
    assert "뱀" in {s["word"] for s in analyzer.analyze("뱀 꿈")["symbols"]}


def test_title_is_never_blank(analyzer):
    assert analyzer.analyze("... 뭔가 이상했음")["title"].strip()


def test_evidence_offsets_count_characters_not_utf16(analyzer):
    text = "🐶🐶🐶 강아지랑 놀아서 너무 행복했어 😭 그런데 도둑이 와서 무서웠어"
    words = [text[e["start"]:e["end"]] for s in analyzer.analyze(text)["sentences"] for e in s["evidence"]]
    assert any(w.startswith("행복") for w in words) and any(w.startswith("무서") for w in words)
