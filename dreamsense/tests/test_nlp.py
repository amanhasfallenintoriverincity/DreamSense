"""분석 엔진 테스트. 딥러닝 모델 없이(사전 분석만) 돌아가므로 빠르고 결정적이다."""

import pytest

from src.nlp.analyzer import DreamAnalyzer


@pytest.fixture(scope="module")
def analyzer():
    return DreamAnalyzer(model=None)


# 기존 엔진은 아래 문장을 전부 '평온 50%'로 판정했다(활용형을 못 잡았음).
@pytest.mark.parametrize(
    "text, expected",
    [
        ("귀신에게 쫓기는 꿈을 꿨는데 너무 무서웠다.", "fear"),
        ("돌아가신 할머니를 만나서 정말 행복했다.", "joy"),
        ("친구랑 싸워서 화가 났고 깨서도 억울했다.", "anger"),
        ("바닷가에 앉아 있었는데 마음이 편안했어.", "calm"),
        ("강아지가 떠나는 걸 보고 펑펑 울었어. 너무 슬펐어.", "sadness"),
        ("갑자기 교실이 수영장으로 바뀌어서 황당했다.", "confusion"),
        ("발표를 앞두고 긴장돼서 식은땀이 흘렀어.", "fear"),
        ("오랜만에 친구를 만나서 반가웠고 신났음", "joy"),
    ],
)
def test_conjugated_korean_is_recognised(analyzer, text, expected):
    assert analyzer.analyze(text)["primary"] == expected


def test_negation_flips_feeling(analyzer):
    result = analyzer.analyze("하나도 안 무서웠고 오히려 즐거웠다.")
    assert result["primary"] == "joy"
    assert result["families"]["fear"] == 0


def test_long_form_negation(analyzer):
    result = analyzer.analyze("전혀 슬프지 않았어. 그냥 편안했어.")
    assert result["primary"] == "calm"
    assert result["families"]["sadness"] == 0


def test_substring_is_not_an_emotion(analyzer):
    # 기존 엔진은 '비행기'·'신비' 속 '비' 때문에 슬픔으로 판정했다.
    result = analyzer.analyze("비행기를 타고 신비한 섬에 갔다.")
    assert result["families"]["sadness"] == 0


def test_gibberish_has_no_emotion(analyzer):
    result = analyzer.analyze("ㅁㄴㅇㄹ ㅋㅋㅋ asdf 1234")
    assert result["primary"] is None
    assert result["intensity"] == 0


def test_evidence_offsets_point_into_original_text(analyzer):
    text = "복도가 길었다. 나는 너무 무서웠다."
    result = analyzer.analyze(text)
    evidence = [e for s in result["sentences"] for e in s["evidence"]]
    assert evidence
    assert text[evidence[0]["start"] : evidence[0]["end"]].startswith("무서")


def test_intensifier_raises_intensity(analyzer):
    soft = analyzer.analyze("조금 무서웠다.")["intensity"]
    strong = analyzer.analyze("너무 무서웠다.")["intensity"]
    assert strong > soft


def test_symbols_are_whole_words(analyzer):
    words = {s["word"] for s in analyzer.analyze("비행기를 타고 바다 위를 지나갔다.")["symbols"]}
    assert {"비행기", "바다"} <= words
    assert "비" not in words


@pytest.mark.parametrize(
    "text, theme",
    [
        ("누가 뒤에서 쫓아와서 계속 도망쳤다.", "chased"),
        ("절벽에서 한참 떨어졌다.", "falling"),
        ("시험에 떨어져서 멍하니 서 있었다.", "exam_fail"),
        ("이가 우수수 빠졌어.", "teeth"),
        ("내가 하늘을 훨훨 날아다녔다.", "flying"),
        ("학교에 지각해서 뛰어갔다.", "late"),
        ("가위에 눌려서 몸이 안 움직였다.", "paralysis"),
        ("돌아가신 할아버지가 살아 계셨다.", "dead_alive"),
    ],
)
def test_typical_themes(analyzer, text, theme):
    themes = {t["id"] for t in analyzer.analyze(text)["themes"]}
    assert theme in themes


@pytest.mark.parametrize(
    "text, theme",
    [
        ("시험에 떨어졌다.", "falling"),
        ("새가 하늘로 날아갔다.", "flying"),
        ("이 사람이 갑자기 빠졌다.", "teeth"),
        ("할머니가 살아 계실 때 살던 집이었다.", "death_of_living"),
    ],
)
def test_themes_do_not_overreach(analyzer, text, theme):
    themes = {t["id"] for t in analyzer.analyze(text)["themes"]}
    assert theme not in themes


def test_characters_and_interactions(analyzer):
    result = analyzer.analyze("할머니가 나를 꼭 안아주셨고, 그 뒤에 친구랑 크게 싸웠다. 강아지도 있었다.")
    kinds = {c["word"]: c["kind"] for c in result["characters"]}
    assert kinds["할머니"] == "family"
    assert kinds["친구"] == "friend"
    assert kinds["강아지"] == "animal"
    assert result["interactions"]["friendliness"] >= 1
    assert result["interactions"]["aggression"] >= 1


def test_safety_flags_only_explicit_ideation(analyzer):
    assert analyzer.analyze("깨고 나서 그냥 죽고 싶다는 생각이 들었어.")["safety"]["flag"]
    assert not analyzer.analyze("꿈에서 할머니가 돌아가셨다.")["safety"]["flag"]
    assert not analyzer.analyze("웃겨 죽는 줄 알았다.")["safety"]["flag"]


def test_excitement_is_not_a_god(analyzer):
    # '신났음'의 '신'을 신(神)으로, '눈물'·'걱정'을 꿈속 사물로 세지 않는다.
    result = analyzer.analyze("숲에서 보물을 찾고 엄청 신났음. 걱정은 없었고 눈물이 났다.")
    words = {s["word"] for s in result["symbols"]}
    assert not words & {"신", "걱정", "눈물"}
    assert result["primary"] == "joy"


def test_title_does_not_repeat_the_place(analyzer):
    title = analyzer.analyze("내가 하늘을 훨훨 날아다녔다.")["title"]
    assert title == "하늘을 나는 꿈"


def test_title_is_short_and_meaningful(analyzer):
    title = analyzer.analyze("학교에서 누가 쫓아와서 도망쳤다.")["title"]
    assert title and len(title) <= 24


def test_analysis_is_json_serialisable(analyzer):
    import json

    json.dumps(analyzer.analyze("바다에서 고래를 봤어. 신기했어."), ensure_ascii=False)
