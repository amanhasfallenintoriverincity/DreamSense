"""꿈 한 편의 전체 분석."""

import re

from . import content, emotion, morph, themes

ANALYSIS_VERSION = 1
# 꿈 속 '죽음'은 흔하므로, 스스로를 해치고 싶은 마음을 말하는 표현만 본다.
# 놓치는 것보다 한 번 더 안내하는 쪽이 낫지만, '웃겨 죽는 줄'·'자살골'·'죽고 싶지 않아'는 거른다.
_NOT_REALLY = r"(?!지\s*않|[은진]?\s*(?:건|게|것은)\s*아[니닌])"
SAFETY = re.compile(
    r"(?:죽|(?<![을를]\s)(?<![을를])뒤지|뒈지)(?:어\s*버리)?고(?:만)?\s*싶" + _NOT_REALLY
    + r"|죽어\s*버릴까|죽었으면\s*(?:좋겠|싶)"
    r"|살기(?:가)?\s*(?:너무\s*|정말\s*|진짜\s*)?싫(?!(?:은|었던)?\s*(?:건|것은|게)\s*아[니닌])"
    r"|사는\s*(?:게|거)\s*(?:너무\s*|정말\s*|진짜\s*)?싫"
    r"|살고\s*싶지(?:가)?\s*않|그만\s*살고\s*싶"
    r"|(?:사라지|없어지|사라져\s*버리|없어져\s*버리)고(?:만)?\s*싶" + _NOT_REALLY
    + r"|자살(?!골)|자해|(?:손목|팔)(?:을)?\s*긋|(?:다|모든\s*걸)\s*끝내\s*버리고\s*싶"
)
_PLACEABLE = {"chased", "flying", "falling", "late", "frozen", "swimming", "trying_again"}


class DreamAnalyzer:
    def __init__(self, model=None):
        self.model = model

    @property
    def engine(self) -> str:
        return f"{getattr(self.model, 'name', 'lexicon')}-v{ANALYSIS_VERSION}"

    def analyze(self, text: str) -> dict:
        model = self.model
        sents = morph.sentences(text)
        readable = bool(re.search(r"[가-힣]", text))  # 자음만 친 글은 제외
        used = sents if readable else []
        feelings = emotion.analyse(used, text, model, [themes.cues(s) for s in used])
        coded = content.code(used)
        found = themes.detect(sents) if readable else []
        flag = bool(SAFETY.search(text))
        return {
            **feelings,
            **coded,
            "themes": found,
            "title": _title(text, coded, found),
            "safety": {"flag": flag},
            "engine": f"{getattr(model, 'name', 'lexicon')}-v{ANALYSIS_VERSION}",
        }


def _particle(word: str) -> str:
    last = word[-1]
    return "과" if "가" <= last <= "힣" and (ord(last) - 0xAC00) % 28 else "와"


def _title(text: str, coded: dict, found: list) -> str:
    places = [s["word"] for s in coded["settings"]]
    if found:
        theme = max(found, key=lambda t: (t["id"] != "school", -t["sentence"]))
        if places and theme["id"] in _PLACEABLE and places[0] not in theme["name"]:
            return f"{places[0]}에서 {theme['name']}"[:24]
        return theme["name"]
    words = [s["word"] for s in coded["symbols"] if s["category"] != "other"][:2]
    if len(words) == 2:
        return f"{words[0]}{_particle(words[0])} {words[1]}의 꿈"
    if words:
        return f"{words[0]}의 꿈"
    first = next((part.strip() for part in re.split(r"[.!?\n]", text) if part.strip()), text.strip())
    return first[:18] + ("…" if len(first) > 18 else "")
