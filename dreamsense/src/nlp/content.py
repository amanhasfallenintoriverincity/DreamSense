"""꿈 내용 코딩. Hall–Van de Castle 분류(인물·장소·사물·상호작용·운)를 참고한 간이 자동 코딩이다."""

from .lexicon import EMOTION_NOUNS, negated

CHARACTERS = {
    "family": "가족 엄마 아빠 어머니 아버지 부모님 동생 언니 오빠 누나 형 할머니 할아버지 이모 삼촌 고모 사촌 남동생 여동생 조카",
    "friend": "친구 친구들 선배 후배 선생님 짝꿍 동료 애인 연인 남자친구 여자친구 팀원 반장 담임 교수 교수님 동창",
    "stranger": "사람 사람들 남자 여자 아저씨 아줌마 누군가 아이 아기 손님 경찰 의사 간호사 도둑 강도",
    "celebrity": "연예인 아이돌 가수 배우 선수 대통령 유튜버",
    "animal": "개 강아지 고양이 뱀 새 호랑이 사자 곰 물고기 고래 상어 말 토끼 쥐 벌레 거미 용 돌고래 늑대 "
              "바퀴벌레 곤충 개미 나비 원숭이 돼지 소 닭 코끼리",
    "supernatural": "귀신 유령 괴물 좀비 악마 천사 외계인 신 요정 마녀 저승사자",
}

# 장소: True = 실내
SETTINGS = {
    True: "집 방 교실 학교 병원 지하철 지하철역 기차역 엘리베이터 화장실 식당 카페 도서관 회사 건물 복도 지하실 아파트 "
          "호텔 가게 독서실 학원 체육관 강당 기숙사 편의점 영화관 공항 창고 지하 교무실 급식실 매점 노래방 피시방 "
          "마트 백화점",
    False: "바다 산 숲 강 하늘 거리 길 공원 운동장 들판 마을 도시 섬 호수 옥상 해변 골목 다리 절벽 사막 우주 "
           "놀이공원 시장 정원 계곡 동굴 바닷가 강가 놀이터 정류장 횡단보도 골목길 콘서트장 경기장",
}

OBJECTS = {
    "nature": "물 불 비 눈 바람 파도 나무 꽃 달 별 해 태양 구름 번개 안개 얼음 홍수 지진 태풍",
    "object": "계단 문 창문 거울 열쇠 휴대폰 전화 시계 시험 시험지 책 자동차 차 버스 기차 비행기 배 자전거 돈 "
              "선물 편지 음식 케이크 칼 총 옷 신발 가방 컴퓨터 노트북 사진 인형 반지 우산 침대 의자 책상 "
              "지갑 카드 게임 약 피 이빨 치아 머리카락 풍선 로봇",
}

# 줄임말·별명은 한 이름으로 모은다.
ALIASES = {"남친": "남자친구", "여친": "여자친구", "쌤": "선생님", "냥이": "고양이", "야옹이": "고양이",
           "댕댕이": "강아지", "멍멍이": "강아지", "부모": "부모님", "선생": "선생님", "핸드폰": "휴대폰", "폰": "휴대폰"}

STOPWORDS = set(
    "꿈 것 때 나 내 저 우리 그 이 수 듯 중 안 밖 위 아래 뒤 앞 옆 속 거 데 번 날 생각 느낌 기분 마음 순간 모습 "
    "사이 동안 정도 처음 마지막 다음 소리 장면 때문 하나 둘 걸 게 쪽 곳 일 말 얘기 이야기 뭔가 무언가 어제 오늘 "
    "내일 밤 아침 낮 저녁 새벽 지금 그때 이번 다시 계속 갑자기 자신 서로 모두 전부 조금 한참 결국 "
    "주변 근처 안쪽 바깥 시간 상황 기억 자기 당신 너 걔 얘 쟤 그것 이것 저것 어디 여기 거기 저기 누구 "
    "혼자 오랜만 평소 진짜 완전 정말 그냥 약간 엄청 아무 아무것 뭐 왜 남 편 만큼 뿐 채 척 줄 뻔".split()
)
# 몸의 일부는 상징 목록에서 뺀다('눈'은 내리는 눈일 때만 남긴다).
BODY = set("몸 손 발 팔 눈물 심장 얼굴 머리 가슴 목 허리 어깨 무릎 손가락 발가락 입 코 귀 등 온몸 숨 땀 피부 손목 "
           "발목 다리털 목소리 정신".split())

# '배'·'다리'는 동음이의어라 뒤따르는 말로 가른다.
_HOMONYMS = {
    "배": {"타다", "침몰하다", "뜨다", "항해하다", "몰다", "젓다", "가라앉다", "출항하다"},
    "다리": {"건너다", "건너가다", "무너지다", "끊어지다", "놓이다", "지나다", "지나가다"},
}

AGGRESSION = set("싸우다 때리다 쫓다 쫓기다 쫓아오다 공격하다 죽이다 찌르다 협박하다 욕하다 괴롭히다 화내다 물다 "
                 "혼내다 밀치다 따돌리다 뺏다 빼앗다 잡아먹다 쏘다".split())
AGGRESSION_PAIRS = {("소리", "지르다"), ("욕", "하다"), ("총", "쏘다"), ("공격", "당하다")}
FRIENDLINESS = set("돕다 도와주다 껴안다 칭찬하다 위로하다 챙기다 구하다 인사하다 선물하다 쓰다듬다 손잡다 "
                   "안아주다 챙겨주다 응원하다 고백하다 화해하다".split())
FRIENDLINESS_PAIRS = {("손", "잡다"), ("선물", "주다"), ("선물", "받다"), ("인사", "하다")}

FORTUNE = {
    "misfortune": set("다치다 잃다 잃어버리다 죽다 부러지다 깨지다 고장나다 갇히다 떨어지다 빠지다 베이다 무너지다 "
                      "돌아가다 아프다".split()),
    "good_fortune": set("줍다 당첨되다 얻다 생기다".split()),
    "success": set("합격하다 성공하다 이기다 해내다 우승하다 통과하다".split()),
    "failure": set("실패하다 망치다 놓치다 지각하다 탈락하다 불합격하다".split()),
}

_CHARACTER_KIND = {word: kind for kind, words in CHARACTERS.items() for word in words.split()}
_SETTING = {word: indoor for indoor, words in SETTINGS.items() for word in words.split()}
_OBJECT = {word: cat for cat, words in OBJECTS.items() for word in words.split()}
_KNOWN = set(_CHARACTER_KIND) | set(_SETTING) | set(_OBJECT) | set(ALIASES)


def _words(sent):
    """이어 쓴 명사를 사전에 있는 한 단어로 합친다: '남자 친구'→'남자친구', '선생+님'→'선생님'."""
    morphs = sent.morphs
    i = 0
    while i < len(morphs):
        m = morphs[i]
        if i + 1 < len(morphs) and m.tag.startswith("N") and morphs[i + 1].start - m.end <= 1:
            joined = m.lemma + morphs[i + 1].lemma
            if joined in _KNOWN:
                yield i + 1, joined, "NNG"
                i += 2
                continue
        yield i, m.lemma, m.tag
        i += 1


def _is_thing(sent, i, word, tag) -> bool:
    morphs = sent.morphs
    nearby = [x.lemma for x in morphs[i + 1:i + 5]]
    if tag not in ("NNG", "NNP", "NP", "NNB"):
        return False
    # '누군가'처럼 대명사로 분류되는 인물어
    if tag in ("NP", "NNB") and word not in _CHARACTER_KIND:
        return False
    if word == "개":
        # '개무서워'의 '개'는 강조어: 용언에 바로 붙어 있다.
        following = morphs[i + 1] if i + 1 < len(morphs) else None
        return not (following and following.start == morphs[i].end and following.tag[:2] in ("VV", "VA", "MA", "XR"))
    if word == "눈":
        return any(x in ("오다", "내리다", "쌓이다") for x in nearby[:3])
    if word == "말":  # 타거나 세는 '말'만 동물
        return any(x in ("타다", "마리", "달리다") for x in nearby[:3])
    if word == "신":  # '신 나다'·'신발'이 아닌 신(神)
        return "나다" not in nearby[:2] and any(x in ("만나다", "보다", "나타나다", "내려오다", "말하다", "되다") for x in nearby)
    if word in _HOMONYMS:
        crossing = morphs[i - 1].lemma in ("강", "위") if i else False
        return bool(set(nearby[:3]) & _HOMONYMS[word]) or (word == "다리" and crossing)
    if word == "이" or word in EMOTION_NOUNS or word in BODY:
        return False
    if word in STOPWORDS and word not in _OBJECT:
        return False
    return len(word) >= 2 or word in _KNOWN


def _nouns(sent):
    for i, word, tag in _words(sent):
        if _is_thing(sent, i, word, tag):
            yield ALIASES.get(word, word)


def code(sents) -> dict:
    counts: dict[str, int] = {}
    for sent in sents:
        for word in _nouns(sent):
            counts[word] = counts.get(word, 0) + 1

    symbols, characters, settings = [], [], []
    for word, count in counts.items():
        if word in _CHARACTER_KIND:
            kind = _CHARACTER_KIND[word]
            characters.append({"word": word, "kind": kind, "count": count})
            category = {"animal": "animal", "supernatural": "being"}.get(kind, "person")
        elif word in _SETTING:
            settings.append({"word": word, "indoor": _SETTING[word], "count": count})
            category = "place"
        else:
            category = _OBJECT.get(word, "other")
        symbols.append({"word": word, "category": category, "count": count})
    order = {"place": 0, "being": 1, "animal": 2, "object": 3, "nature": 4, "person": 5, "other": 6}
    symbols.sort(key=lambda s: (order[s["category"]], -s["count"]))

    interactions = {"aggression": 0, "friendliness": 0}
    fortunes = dict.fromkeys(FORTUNE, 0)
    for sent in sents:
        morphs = sent.morphs
        for i, m in enumerate(morphs):
            if m.tag not in ("VV", "VA") or negated(morphs, i):
                continue
            before = {x.lemma for x in morphs[max(0, i - 3):i]}
            hug = m.lemma == "안다" and any(x.lemma == "주다" for x in morphs[i + 1:i + 3])
            if m.lemma in AGGRESSION or any((n, m.lemma) in AGGRESSION_PAIRS for n in before):
                interactions["aggression"] += 1
            elif hug or m.lemma in FRIENDLINESS or any((n, m.lemma) in FRIENDLINESS_PAIRS for n in before):
                interactions["friendliness"] += 1
            for kind, lemmas in FORTUNE.items():
                if m.lemma in lemmas and not (m.lemma == "돌아가다" and "시" not in {x.lemma for x in morphs[i + 1:i + 2]}):
                    fortunes[kind] += 1

    return {
        "symbols": symbols[:30],
        "characters": characters,
        "settings": settings,
        "interactions": interactions,
        "fortunes": fortunes,
    }
