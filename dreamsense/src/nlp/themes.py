"""'흔히 꾸는 꿈' 테마 감지.

보유율(prevalence)은 Nielsen 외(2003), "The Typical Dreams of Canadian University Students",
Dreaming 13(4) 표 1의 수치다(캐나다 대학 1학년 1,181명 중 그 꿈을 꾼 적이 있다고 답한 비율, %).
해몽(길몽·흉몽) 해석은 하지 않는다.

글자 패턴이 아니라 형태소(기본형)로 판정한다. 그래야 '빠짐'·'빠졌어'·'빠진다'가 같게 보이고,
'안 빠졌어' 같은 부정문을 걸러 낼 수 있다.
"""

import re

from . import lexicon

SOURCE = "Nielsen 외(2003), 캐나다 대학생 1,181명 설문. 꿈의 의미를 뜻하지는 않아요."

FAMILY = {"엄마", "아빠", "어머니", "아버지", "부모", "동생", "언니", "오빠", "누나", "형", "할머니", "할아버지", "가족"}
PEOPLE = FAMILY | {"친구", "선생", "선배", "후배", "남친", "여친", "애인", "남자친구", "여자친구"}
BEINGS = {"남자", "여자", "사람", "아저씨", "아줌마", "누구", "누군가", "누", "뭔가", "무엇", "무언가", "그림자", "귀신",
          "괴물", "좀비", "도둑", "강도", "살인마", "악마", "유령", "놈", "것"}
SELF = {"나", "저"}
EXAM = {"시험", "수능", "면접", "오디션", "대학", "자격증", "성적", "합격", "모의고사", "중간고사", "기말고사"}
HEIGHT = {"절벽", "낭떠러지", "옥상", "하늘", "계단", "건물", "다리", "나무", "비행기", "엘리베이터", "지붕", "창문", "밑",
          "아래", "구멍", "끝없이", "한참", "높다", "깊다"}
BIRDS = {"새", "비행기", "나비", "풍선", "공", "연", "드론", "종이", "잠자리", "낙엽", "먼지"}


class View:
    def __init__(self, sent):
        self.text = sent.text
        self.morphs = sent.morphs
        self.words = {m.lemma for m in sent.morphs}

    def has(self, *words):
        return bool(self.words & set(words))

    def at(self, *words):
        return [i for i, m in enumerate(self.morphs) if m.lemma in words]

    def negated(self, i):
        return lexicon.negated(self.morphs, i)

    def happens(self, *words):
        """부정되지 않은 채 일어난 일의 위치."""
        return [i for i in self.at(*words) if not self.negated(i)]

    def seen(self, *nouns):
        """'뱀 안 나왔음'처럼 없었다고 한 경우를 뺀 위치."""
        return [i for i in self.at(*nouns) if not self._denied(i)]

    def _denied(self, i):
        for j in range(i + 1, min(i + 5, len(self.morphs))):
            m = self.morphs[j]
            if m.lemma == "없다":
                return True
            if m.tag in ("VV", "VA", "VX"):
                return m.lemma in ("나오다", "나타나다", "보이다", "있다") and self.negated(j)
        return False

    def before(self, i, words, window=5):
        return any(m.lemma in words and m.tag[:1] in "NVM" for m in self.morphs[max(0, i - window):i])

    def after(self, i, words, window=4):
        return any(m.lemma in words for m in self.morphs[i + 1:i + 1 + window])

    def tag(self, i):
        return self.morphs[i].tag if 0 <= i < len(self.morphs) else ""

    def lemma(self, i):
        return self.morphs[i].lemma if 0 <= i < len(self.morphs) else ""

    def search(self, pattern):
        return bool(re.search(pattern, self.text))

    def idiom(self, i):
        """'배고파 죽겠어', '죽는 줄 알았다', '죽을 뻔'은 죽음이 아니다."""
        return self.lemma(i + 1) == "겠" or (self.tag(i + 1) == "ETM" and self.lemma(i + 2) in ("줄", "뻔", "것"))


def _rx(pattern):
    compiled = re.compile(pattern)
    return lambda v: bool(compiled.search(v.text))


def _seen(*nouns):
    return lambda v: bool(v.seen(*nouns))


def _chased(v):
    if v.happens("쫓기다", "쫓아오다", "도망치다", "도망가다", "도망다니다", "추격하다", "추격", "도망"):
        return True
    # '강아지가 따라와서'는 쫓기는 게 아니다. 낯선 존재가 따라올 때만.
    return any(v.before(i, BEINGS, 6) for i in v.happens("따라오다", "쫓아다니다", "쫓다"))


def _falling(v):
    if v.words & EXAM:
        return False
    if v.has("추락", "추락하다"):
        return True
    return any(v.before(i, HEIGHT, 6) or v.after(i, {"꿈", "느낌"}, 3) for i in v.happens("떨어지다", "굴러떨어지다"))


def _late(v):
    if v.happens("지각", "지각하다", "늦잠"):
        return True
    if any(v.before(i, {"기차", "버스", "비행기", "지하철", "전철", "약속", "시간", "차", "배", "수업", "면접", "시험"})
           for i in v.happens("놓치다")):
        return True
    for i in v.happens("늦다"):
        if v.tag(i + 1) == "ETM" and v.after(i, {"밤", "시간", "저녁", "오후", "새벽", "가을", "봄", "겨울", "시각"}, 2):
            continue  # '늦은 밤'
        if v.lemma(i + 1) == "게" and not v.after(i, {"도착하다", "도착", "일어나다", "깨다", "가다", "오다", "출발하다"}, 3):
            continue  # '늦게 움직였다'
        return True
    return False


def _death_of_living(v):
    for i in v.happens("죽다", "돌아가다"):
        if v.lemma(i) == "돌아가다" and v.lemma(i + 1) != "시":
            continue
        if not v.idiom(i) and v.before(i, PEOPLE, 4) and not v.before(i, SELF, 2):
            return True
    return False


def _own_death(v):
    return any(v.before(i, SELF, 3) and not v.idiom(i) for i in v.happens("죽다"))


def _flying(v):
    for i in v.happens("날다", "날아다니다", "날아오르다", "날아가다"):
        bird = any(
            v.lemma(k) in BIRDS and v.tag(k).startswith("N") and (k + 1 == i or v.tag(k + 1) in ("JKS", "JX"))
            for k in range(max(0, i - 5), i)
        )
        if bird or (v.lemma(i) == "날아가다" and not v.before(i, SELF | {"몸"}, 5)):
            continue
        return True
    return v.search(r"(?:몸이|몸은)\s*(?:붕\s*|둥둥\s*|하늘로\s*)?(?:떠|날아)")


def _exam_fail(v):
    if v.words & EXAM:
        if v.happens("망치다", "망하다", "떨어지다", "비다") or v.has("백지", "빵점"):
            return True
        if any(v.negated(i) for i in v.at("풀다", "보다", "쓰다")):
            return True
        if v.has("하얗다") and v.has("시험지", "답안지"):
            return True
    if v.has("답안지", "시험지"):
        return bool(v.happens("비다")) or any(v.negated(i) for i in v.at("풀다", "보이다"))
    return False


def _attacked(v):
    if v.happens("찔리다", "물리다", "공격당하다", "습격당하다"):
        return True
    if v.has("공격", "습격") and v.happens("당하다", "받다"):
        return True
    return any(v.before(i, SELF, 4) for i in v.happens("때리다", "찌르다", "물다", "공격하다", "패다"))


def _frozen(v):
    if any(v.negated(i) and v.before(i, {"몸", "다리", "발", "팔", "손"}, 4) for i in v.at("움직이다", "움직여지다")):
        return True
    if v.happens("얼어붙다"):
        return True
    return any(v.before(i, {"몸", "다리", "발"}, 3) for i in v.happens("굳다", "얼다"))


def _smothered(v):
    if not v.has("숨"):
        return False
    if any(v.lemma(i + 1) != "게" for i in v.happens("막히다", "멎다")):  # '숨막히게 아름다웠다'
        return True
    return any(v.negated(i) for i in v.at("쉬다", "쉬어지다"))


def _money(v):
    if v.has("당첨", "당첨되다"):
        return True
    gained = {"줍다", "발견하다", "생기다", "받다", "얻다"}
    return any(
        v.lemma(j) in gained and not v.negated(j)
        for i in v.at("돈", "지폐", "현금", "동전", "금화")
        for j in range(i + 1, min(i + 6, len(v.morphs)))
    )


def _fire(v):
    if v.has("화재", "불길", "불타다", "불나다"):
        return True
    return any(v.lemma(j) in ("나다", "타다", "붙다", "지르다", "번지다") and not v.negated(j)
               for i in v.at("불") for j in range(i + 1, min(i + 4, len(v.morphs))))


def _toilet(v):
    if not v.has("화장실", "변기"):
        return False
    if v.has("헤매다", "급하다", "참다", "마렵다", "더럽다", "막히다", "넘치다", "민망하다", "창피하다", "부끄럽다", "없다"):
        return True
    return any(v.negated(i) for i in v.at("찾다", "가다", "쓰다", "닫히다", "잠기다", "잠그다", "싸다", "누다", "보다"))


def _mirror(v):
    for i in v.seen("거울"):
        following = v.lemma(i + 1)
        if following in ("을", "를", "보다") and v.after(i, {"보다", "들여다보다"}, 3):
            return True
        if v.after(i, {"비치다", "비추다"}, 4) or (following in ("속", "안") and v.after(i, SELF, 4)):
            return True
    return False


def _killing(v):
    pests = {"벌레", "모기", "바퀴벌레", "파리", "거미", "개미"}
    return any(v.before(i, SELF, 6) and not v.before(i, pests, 4) for i in v.happens("죽이다"))


def _tied(v):
    anchors = {"몸", "손", "발", "팔", "다리", "밧줄", "끈", "줄", "쇠사슬"} | SELF
    return any(v.before(i, anchors, 4) for i in v.happens("묶이다"))


def _teeth(v):
    return any(
        v.lemma(k) in ("이", "이빨", "치아", "앞니", "어금니") and v.tag(k).startswith("N")  # '이 사람'의 이는 MM
        for i in v.happens("빠지다", "부러지다", "흔들리다")
        for k in range(max(0, i - 4), i)
    )


# (id, 이름, 보유율, 판정)
THEMES = [
    ("chased", "쫓기는 꿈", 81.5, _chased),
    ("falling", "떨어지는 꿈", 73.8, _falling),
    ("school", "학교·공부 꿈", 67.1, lambda v: v.has("학교", "교실", "수업", "시험", "공부", "공부하다", "학원", "수능", "과제", "숙제", "선생", "선생님", "담임", "급식")),
    ("late", "지각하거나 놓치는 꿈", 59.5, _late),
    ("death_of_living", "가까운 사람이 죽는 꿈", 54.1, _death_of_living),
    ("trying_again", "아무리 해도 안 되는 꿈", 53.5,
     _rx(r"(?:아무리|계속|몇\s*번[을이]?)[^.!?]*?(?:안\s*(?:됨|됐|돼|되|움직|열|켜|눌|닫|나와|나옴|나왔)|못\s*(?:함|하|했|가|갔|감|움직|열|찾)|끝이?\s*(?:없|안))")),
    ("flying", "하늘을 나는 꿈", 48.3, _flying),
    ("presence", "누가 있는 것 같은 꿈", 48.3,
     _rx(r"(?:누군가|누가|뭔가|무언가)[^.!?]*(?:있는\s*(?:것|거)\s*같|느낌|느껴|기척|지켜[보봄봤]|쳐다[보봄봤])|인기척")),
    ("exam_fail", "시험을 망치는 꿈", 45.0, _exam_fail),
    ("attacked", "공격당하는 꿈", 42.4, _attacked),
    ("frozen", "몸이 얼어붙는 꿈", 40.7, _frozen),
    ("dead_alive", "돌아가신 분이 살아 있는 꿈", 38.4,
     _rx(r"(?:돌아가신|죽은|죽었던|세상을\s*떠난|하늘나라(?:에)?\s*(?:계신|간))\s*(?:우리\s*)?"
         r"(?:할머니|할아버지|엄마|아빠|어머니|아버지|친구|동생|언니|오빠|누나|형|가족|사람|분|선생님|이모|삼촌|고모|강아지|고양이|개(?![가-힣])|햄스터)")),
    ("child", "어린 시절로 돌아간 꿈", 36.7,
     _rx(r"(?:어[렸릴]을?\s*(?:때|적)|어린\s*시절)(?:의\s*나)?(?:으?로)\s*(?:돌아|감|갔)|어려(?:졌|짐|져)|"
         r"(?:아이|어린애|초등학생|유치원생|꼬마)(?:가|이)?\s*(?:돼|되|됐|됨|된)")),
    ("killed", "죽임을 당하는 꿈", 34.5, _rx(r"(?:죽임|살해)\s*(?:을\s*)?당")),
    ("swimming", "수영하는 꿈", 34.3, _seen("수영", "수영하다", "헤엄", "헤엄치다")),
    ("insects", "벌레·거미 꿈", 33.8, _seen("벌레", "거미", "바퀴벌레", "바퀴", "곤충", "지네")),
    ("naked", "옷차림이 민망한 꿈", 32.5, _rx(r"속옷|알몸|벌거|옷을\s*(?:안\s*입|못\s*입|벗)|옷이\s*없|잠옷\s*(?:차림|바람)")),
    ("new_room", "새로운 방을 발견하는 꿈", 32.3, _rx(r"(?:새로운|모르는|처음\s*보는|숨겨진|비밀)\s*(?:의\s*)?(?:방|공간|통로)")),
    ("vehicle", "탈것이 말을 안 듣는 꿈", 32.0, _rx(r"브레이크|(?:차|자동차|버스|자전거|기차)(?:가|는|를)?[^.!?]*(?:멈추지\s*않|안\s*멈|미끄러|통제)")),
    ("food", "맛있는 것을 먹는 꿈", 30.7, _rx(r"맛있[^.!?]*(?:먹|음식)|(?:먹|음식)[^.!?]*맛있")),
    ("paralysis", "가위눌림", 27.2, lambda v: (v.has("가위") and bool(v.happens("눌리다"))) or v.search(r"가위(?:에)?\s*눌")),
    ("fire", "불이 나는 꿈", 27.3, _fire),
    ("money", "돈이 생기는 꿈", 25.7, _money),
    ("superpower", "초능력 꿈", 24.9, _seen("초능력", "마법", "순간이동", "투명인간")),
    ("killing", "누군가를 해치는 꿈", 24.3, _killing),
    ("smothered", "숨이 막히는 꿈", 24.2, _smothered),
    ("locked", "갇히는 꿈", 24.0, lambda v: bool(v.happens("갇히다"))),
    ("own_death", "내가 죽는 꿈", 23.8, _own_death),
    ("snakes", "뱀 꿈", 22.1, _seen("뱀")),
    ("tied", "묶여서 못 움직이는 꿈", 21.4, _tied),
    ("toilet", "화장실이 곤란한 꿈", 19.2, _toilet),
    ("teeth", "이가 빠지는 꿈", 18.8, _teeth),
    ("tornado", "태풍·회오리 꿈", 17.7, _seen("태풍", "토네이도", "회오리", "회오리바람", "폭풍")),
    ("mirror", "거울 속 나를 보는 꿈", 15.9, _mirror),
    ("plane_crash", "비행기가 추락하는 꿈", 12.8, lambda v: v.has("비행기") and (v.has("추락") or bool(v.happens("추락하다", "떨어지다")))),
    ("flood", "홍수·해일 꿈", 12.4, _seen("홍수", "해일", "쓰나미")),
    ("earthquake", "지진 꿈", 10.8, _seen("지진")),
    ("alien", "외계인·UFO 꿈", 9.5, _seen("외계인", "UFO", "유에프오")),
]

# 감정 단어가 하나도 없을 때만 참고하는 단서. 꿈 내용이 대체로 동반하는 정서를 약하게 반영한다.
FEELING_OF = {
    "fear": ("chased", "falling", "attacked", "exam_fail", "late", "trying_again", "frozen", "paralysis", "killed",
             "own_death", "smothered", "locked", "tied", "vehicle", "plane_crash", "fire", "flood", "earthquake", "teeth"),
    "sadness": ("death_of_living",),
    "joy": ("flying",),
}
_BIZARRE = re.compile(r"(?:으)?로\s*(?:바뀌|바뀐|바뀜|변하|변했|변해|변한)|인지\s*(?:모르|헷갈)|(?:뭐지|뭐야)\s*싶|거꾸로")


def cues(sent) -> dict:
    """한 문장의 단서를 계열별 비중으로."""
    view = View(sent)
    matched = {ident for ident, _, _, test in THEMES if test(view)}
    weights = {family: float(bool(matched & set(ids))) for family, ids in FEELING_OF.items()}
    if _BIZARRE.search(sent.text):
        weights["confusion"] = 1.0
    total = sum(weights.values())
    return {f: w / total for f, w in weights.items() if w} if total else {}


def detect(sents) -> list:
    found = {}
    for index, sent in enumerate(sents):
        view = View(sent)
        for ident, name, prevalence, test in THEMES:
            if ident not in found and test(view):
                found[ident] = {"id": ident, "name": name, "prevalence": prevalence, "sentence": index}
    return sorted(found.values(), key=lambda t: t["sentence"])
