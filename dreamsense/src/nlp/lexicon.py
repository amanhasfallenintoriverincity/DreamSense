"""직접 표현한 감정 찾기 (Hall–Van de Castle 처럼 '꿈꾼 사람이 말로 한 감정'을 코딩).

단어는 기본형으로 비교하므로 활용형을 모두 잡고, 부정('안', '-지 않')과 강조('너무', '조금')를 반영한다.
"""

from dataclasses import dataclass

FAMILIES = ("joy", "calm", "fear", "sadness", "anger", "confusion")
NEGATIVE = ("fear", "sadness", "anger")

WORDS = {
    "joy": {
        "행복하다": 1.0, "기쁘다": 1.0, "즐겁다": 1.0, "신나다": 1.0, "좋다": 0.55, "재밌다": 0.8,
        "재미있다": 0.8, "설레다": 0.9, "반갑다": 0.9, "뿌듯하다": 0.9, "웃다": 0.55, "웃기다": 0.6,
        "사랑하다": 0.7, "감동하다": 0.8, "감동받다": 0.8, "감동스럽다": 0.8, "벅차다": 0.8,
        "황홀하다": 1.0, "짜릿하다": 0.8, "따뜻하다": 0.45, "흐뭇하다": 0.9, "고맙다": 0.6,
        "감사하다": 0.6, "귀엽다": 0.55, "예쁘다": 0.4, "아름답다": 0.45, "통쾌하다": 0.8,
        "상쾌하다": 0.7, "흥분되다": 0.7, "들뜨다": 0.8, "만족하다": 0.8, "만족스럽다": 0.8,
        "행복": 0.8, "기쁨": 0.8, "환희": 1.0,
    },
    "calm": {
        "편안하다": 1.0, "평화롭다": 1.0, "평온하다": 1.0, "차분하다": 0.9, "고요하다": 0.7,
        "아늑하다": 0.9, "포근하다": 0.8, "여유롭다": 0.9, "안심되다": 1.0, "안심하다": 1.0,
        "안도하다": 1.0, "잔잔하다": 0.7, "느긋하다": 0.9, "조용하다": 0.35, "홀가분하다": 0.9,
        "개운하다": 0.8, "편하다": 0.7, "평화": 0.8, "안심": 0.9,
    },
    "fear": {
        "무섭다": 1.0, "무서워지다": 1.0, "두렵다": 1.0, "겁나다": 1.0, "불안하다": 1.0, "불안해지다": 1.0,
        "떨리다": 0.75, "긴장되다": 0.9, "긴장하다": 0.9, "초조하다": 0.9, "걱정되다": 0.9, "걱정하다": 0.75,
        "걱정스럽다": 0.85, "오싹하다": 1.0, "섬뜩하다": 1.0, "끔찍하다": 0.9, "공포스럽다": 1.0,
        "소름끼치다": 1.0, "징그럽다": 0.7, "창피하다": 0.85, "부끄럽다": 0.8, "민망하다": 0.8,
        "쪽팔리다": 0.8, "미안하다": 0.55, "후회하다": 0.55, "후회스럽다": 0.6, "다급하다": 0.75,
        "조마조마하다": 1.0, "아찔하다": 0.9, "떨다": 0.55, "공포": 0.9, "불안": 0.8, "비명": 0.6,
        "식은땀": 0.7, "악몽": 0.6, "무서움": 0.9, "두려움": 0.9, "긴장": 0.7, "걱정": 0.6,
        "철렁하다": 0.9, "덜컥하다": 0.8, "섬찟하다": 0.9,
    },
    "sadness": {
        "슬프다": 1.0, "슬퍼지다": 1.0, "울다": 0.7, "우울하다": 1.0, "외롭다": 0.9, "쓸쓸하다": 0.9,
        "그립다": 0.8, "서럽다": 1.0, "서운하다": 0.8, "섭섭하다": 0.8, "허전하다": 0.8, "허무하다": 0.8,
        "아쉽다": 0.55, "속상하다": 0.85, "비참하다": 1.0, "절망하다": 1.0, "절망스럽다": 1.0,
        "실망하다": 0.8, "실망스럽다": 0.8, "먹먹하다": 0.9, "안타깝다": 0.7, "가엾다": 0.6,
        "불쌍하다": 0.65, "우울": 0.8, "눈물": 0.55, "상실감": 1.0, "그리움": 0.8, "슬픔": 0.9,
    },
    "anger": {
        "화나다": 1.0, "화내다": 0.9, "짜증나다": 1.0, "짜증스럽다": 1.0, "분하다": 1.0, "억울하다": 1.0,
        "열받다": 1.0, "빡치다": 1.0, "분노하다": 1.0, "밉다": 0.8, "약오르다": 0.8, "괘씸하다": 0.9,
        "분노": 1.0, "짜증": 0.8, "신경질": 0.8, "원망스럽다": 0.85, "원망하다": 0.8, "싸우다": 0.5,
    },
    "confusion": {
        "혼란스럽다": 1.0, "당황하다": 0.9, "당황스럽다": 0.9, "황당하다": 1.0, "어리둥절하다": 1.0,
        "헷갈리다": 0.9, "이상하다": 0.55, "신기하다": 0.7, "놀라다": 0.65, "놀랍다": 0.6,
        "의아하다": 0.9, "멍하다": 0.65, "어지럽다": 0.6, "기묘하다": 0.8, "낯설다": 0.65,
        "어이없다": 1.0, "뜬금없다": 0.8, "얼떨떨하다": 1.0, "혼란": 0.9,
    },
}

# (명사, 용언) 형태: '화가 났다', '눈물이 났다', '마음이 놓였다'
PAIRS = {
    ("화", "나다"): ("anger", 1.0), ("화", "내다"): ("anger", 0.9), ("짜증", "나다"): ("anger", 1.0),
    ("짜증", "내다"): ("anger", 0.9), ("열", "받다"): ("anger", 1.0), ("기분", "나쁘다"): ("anger", 0.7),
    ("기분", "더럽다"): ("anger", 0.8), ("눈물", "나다"): ("sadness", 0.85), ("눈물", "흘리다"): ("sadness", 0.9),
    ("마음", "아프다"): ("sadness", 0.9), ("가슴", "아프다"): ("sadness", 0.9), ("겁", "나다"): ("fear", 1.0),
    ("겁", "먹다"): ("fear", 1.0), ("겁", "질리다"): ("fear", 1.0), ("소름", "돋다"): ("fear", 0.9),
    ("소름", "끼치다"): ("fear", 1.0), ("식은땀", "흘리다"): ("fear", 1.0), ("식은땀", "나다"): ("fear", 0.9),
    ("마음", "놓이다"): ("calm", 1.0), ("기분", "좋다"): ("joy", 1.0), ("정신", "없다"): ("confusion", 0.8),
    ("어이", "없다"): ("confusion", 1.0), ("땀", "나다"): ("fear", 0.6), ("마음", "무겁다"): ("sadness", 0.9),
    ("신", "나다"): ("joy", 1.0),
}
# '걱정이 사라졌다', '긴장이 풀렸다' 는 안도(평온)다.
PAIRS.update({(noun, verb): ("calm", 0.9) for noun in ("걱정", "불안", "긴장", "두려움")
              for verb in ("사라지다", "없다", "풀리다", "가시다")})

# 두근거림·소름은 무서울 때도 설렐 때도 생긴다. 방향은 꿈의 다른 말을 보고 정한다(emotion.py).
PAIRS.update({(noun, verb): ("arousal", 0.8) for noun in ("심장", "가슴")
              for verb in ("뛰다", "두근거리다", "쿵쾅거리다", "쿵쾅대다", "두근대다")})
AROUSAL_WORDS = {"두근거리다", "두근대다", "쿵쾅거리다", "소름"}

# 감정을 말하는 명사는 꿈속 '사물'이 아니다. '신'은 '신 나다'가 아니면 신(神)이다.
EMOTION_NOUNS = frozenset(w for words in WORDS.values() for w in words if not w.endswith("다")) | \
    frozenset(("화", "짜증", "소름", "겁", "식은땀", "어이", "눈물", "땀", "정신", "기분", "마음"))

INTENSIFIERS = {
    "너무": 1.5, "정말": 1.4, "진짜": 1.4, "엄청": 1.4, "완전": 1.45, "매우": 1.4, "아주": 1.35,
    "되게": 1.3, "몹시": 1.45, "넘": 1.4, "겁나": 1.4, "개": 1.4, "정말로": 1.4, "굉장히": 1.4,
    "무척": 1.35, "펑펑": 1.3, "완전히": 1.4, "조금": 0.6, "약간": 0.6, "살짝": 0.55, "좀": 0.75,
    "다소": 0.7,
}


@dataclass(frozen=True)
class Hit:
    family: str
    weight: float
    word: str
    start: int
    end: int
    negated: bool


def negated(morphs, i) -> bool:
    """i번째 말이 부정됐는가: '안 X', 'X지(만은) 않다', 'X거나 하진 않다', '지각 안 했어', '겁은 없었다'."""
    if any(m.lemma in ("안", "못") and m.tag == "MAG" for m in morphs[max(0, i - 2):i]):
        return True
    linked = False
    for m in morphs[i + 1:i + 8]:
        if m.lemma == "지":
            linked = True
        elif m.lemma in ("않다", "못하다"):
            return linked
        elif m.tag in ("VV", "VA") and m.lemma != "하다":
            break
    if not morphs[i].tag.startswith("N"):
        return False
    following = [m.lemma for m in morphs[i + 1:i + 4]]
    return "없다" in following[:2] or (following[:1] in (["안"], ["못"]) and following[1:2] == ["하다"])


def _boost(morphs, i) -> float:
    factor = 1.0
    for m in morphs[max(0, i - 3):i]:
        if m.tag in ("MAG", "XPN", "NNG", "VA") and m.lemma in INTENSIFIERS:
            factor *= INTENSIFIERS[m.lemma]
    return min(factor, 2.0)


def find(sentence) -> list:
    """한 문장에서 감정 표현(부정된 것 포함)을 찾는다."""
    morphs = sentence.morphs
    hits, used = [], set()
    for i, morph in enumerate(morphs):
        if morph.tag not in ("VV", "VA"):
            continue
        for j in range(max(0, i - 4), i):
            key = (morphs[j].lemma, morph.lemma)
            if key in PAIRS and morphs[j].tag.startswith("NN"):
                family, weight = PAIRS[key]
                hits.append(Hit(family, weight * _boost(morphs, j), f"{key[0]} {key[1]}", morphs[j].start, morph.end,
                                negated(morphs, i)))
                used.update((i, j))
                break
    for i, morph in enumerate(morphs):
        if i in used or morph.tag not in ("VV", "VA", "NNG", "XR"):
            continue
        if morph.lemma in AROUSAL_WORDS:
            hits.append(Hit("arousal", 0.8 * _boost(morphs, i), morph.lemma, morph.start, morph.end, negated(morphs, i)))
            continue
        for family, words in WORDS.items():
            if morph.lemma in words:
                # '긴장감', '행복 마을'처럼 다른 명사를 꾸미는 말은 감정 표현이 아니다.
                if morph.tag == "NNG" and i + 1 < len(morphs) and morphs[i + 1].tag in ("NNG", "XSN"):
                    break
                hits.append(Hit(family, words[morph.lemma] * _boost(morphs, i), morph.lemma, morph.start, morph.end,
                                negated(morphs, i)))
                break
    return sorted(hits, key=lambda h: h.start)


def score(hits) -> dict:
    """부정을 반영한 계열별 점수.

    '안 좋았어'는 약한 아쉬움이지만, '안 무서웠어'가 곧 평온은 아니므로 아무것도 더하지 않는다.
    """
    totals = dict.fromkeys(FAMILIES, 0.0)
    for hit in hits:
        if hit.family not in totals:
            continue  # 아직 방향이 정해지지 않은 신체 반응
        if not hit.negated:
            totals[hit.family] += hit.weight
        elif hit.family in ("joy", "calm"):
            totals["sadness"] += 0.3 * hit.weight
    return totals
