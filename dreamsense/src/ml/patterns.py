"""쌓인 꿈에서 패턴 찾기. 모든 비교는 '이 사람의 평소'가 기준이며, 진단이 아니다."""

import math
from collections import Counter
from datetime import date, timedelta

from ..nlp.lexicon import FAMILIES, NEGATIVE

FAMILY_KO = {"joy": "행복", "calm": "평온", "fear": "불안", "sadness": "슬픔", "anger": "분노", "confusion": "혼란"}
RECENT_DAYS = 14
MIN_EXAMPLES = 5  # 이보다 적은 사례로는 비율을 말하지 않는다.
MAX_STARS = 3000  # 밤하늘에 한 번에 띄우는 별


def pct(value: float) -> str:
    """화면(JavaScript 의 Math.round)과 같은 방식으로 반올림한 백분율."""
    return f"{math.floor(value * 100 + 0.5)}%"


def _day(dream) -> date:
    return date.fromisoformat(dream["date"])


def _window(dreams, start: date, end: date) -> list:
    return [d for d in dreams if start <= _day(d) <= end]


def _negative_share(dreams):
    felt = [d for d in dreams if d["analysis"]["primary"]]
    if not felt:
        return None
    return sum(d["analysis"]["primary"] in NEGATIVE for d in felt) / len(felt)


def _ratio(part, whole):
    return round(part / whole, 3) if whole else None


def streak(dreams, today: date) -> int:
    days = {_day(d) for d in dreams}
    cursor = today if today in days else today - timedelta(days=1)
    count = 0
    while cursor in days:
        count += 1
        cursor -= timedelta(days=1)
    return count


def alerts(dreams, today: date) -> list:
    start = today - timedelta(days=RECENT_DAYS - 1)
    recent = _window(dreams, start, today)
    before = [d for d in dreams if _day(d) < start]
    found = []
    now, base = _negative_share(recent), _negative_share(before)
    if len(recent) >= 4 and len(before) >= 6 and now is not None and base is not None:
        if now - base >= 0.2:
            found.append({
                "level": "watch",
                "kind": "mood",
                "title": "최근 2주는 그 전보다 불안·슬픔·분노 꿈이 많아요",
                "detail": f"그 전에는 {pct(base)}, 최근 2주는 {pct(now)}예요. 잠과 스트레스를 한번 돌아봐도 좋아요.",
            })
        elif base - now >= 0.2:
            found.append({
                "level": "good",
                "kind": "mood",
                "title": "최근 2주는 그 전보다 편안한 꿈이 많아요",
                "detail": f"불안·슬픔·분노 꿈이 그 전 {pct(base)}에서 최근 2주 {pct(now)}로 줄었어요.",
            })
    nightmares = sum(d["nightmare"] for d in recent)
    if nightmares >= 3 and nightmares / len(recent) >= 0.4:
        found.append({
            "level": "watch",
            "title": f"최근 2주에 악몽이 {nightmares}번 있었어요",
            "detail": "악몽이 계속되고 낮에도 힘들다면 상담 선생님이나 전문가와 이야기해 보세요.",
        })
    repeats = Counter(t["name"] for d in recent for t in d["analysis"]["themes"])
    for name, count in repeats.most_common(2):
        if count >= 3:
            found.append({
                "level": "info",
                "title": f"‘{name}’이 반복되고 있어요",
                "detail": f"최근 2주 동안 {count}번. 깨어 있을 때 비슷한 긴장감이 있었는지 떠올려 보세요.",
            })
    return found


def _top_symbols(dreams, limit=10):
    counts, category = Counter(), {}
    for d in dreams:
        for s in {s["word"]: s for s in d["analysis"]["symbols"]}.values():
            counts[s["word"]] += 1
            category[s["word"]] = s["category"]
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], category[kv[0]] == "other", kv[0]))
    return [{"word": w, "count": c, "category": category[w]} for w, c in ranked[:limit]]


def _top_themes(dreams, limit=6):
    counts, info = Counter(), {}
    for d in dreams:
        for t in d["analysis"]["themes"]:
            counts[t["id"]] += 1
            info[t["id"]] = t
    return [
        {"id": i, "name": info[i]["name"], "count": c, "prevalence": info[i]["prevalence"]}
        for i, c in counts.most_common(limit)
    ]


def _indices(dreams):
    people = Counter()
    for d in dreams:
        for c in d["analysis"]["characters"]:
            people[c["kind"]] += 1
    known = people["family"] + people["friend"]
    humans = known + people["stranger"] + people["celebrity"]
    every = humans + people["animal"] + people["supernatural"]
    places = [s for d in dreams for s in d["analysis"]["settings"]]
    social = Counter()
    fortune = Counter()
    for d in dreams:
        social.update(d["analysis"]["interactions"])
        fortune.update(d["analysis"]["fortunes"])
    rows = [
        ("familiar", "사람 중 가족·친구", known, humans),
        ("animal", "등장한 존재 중 동물", people["animal"], every),
        ("aggression", "남과 얽힌 일 중 다툼", social["aggression"], social["aggression"] + social["friendliness"]),
        ("indoor", "장소 중 실내", sum(s["indoor"] for s in places), len(places)),
        ("misfortune", "우연히 생긴 일 중 안 좋은 일", fortune["misfortune"],
         fortune["misfortune"] + fortune["good_fortune"]),
    ]
    return [
        {"key": key, "label": label, "total": whole, "value": _ratio(part, whole) if whole >= MIN_EXAMPLES else None}
        for key, label, part, whole in rows
    ]


def _summary(count, families, share, previous, symbols, themes, nightmares, period):
    span = f"최근 {period}일" if period else "지금까지"
    if not count:
        return [f"{span}에는 기록한 꿈이 없어요. 눈 뜨자마자 떠오르는 장면 하나만 적어도 충분해요."]
    lines = [f"{span} 동안 꿈 {count}편을 기록했어요." if period else f"지금까지 꿈 {count}편을 기록했어요."]
    ranked = sorted((f for f in FAMILIES if families[f] >= 0.08), key=lambda f: -families[f])
    if ranked:
        rest = f" 그다음은 {FAMILY_KO[ranked[1]]}({pct(families[ranked[1]])})이었어요." if len(ranked) > 1 else ""
        lines.append(f"가장 자주 감돈 감정은 {FAMILY_KO[ranked[0]]}({pct(families[ranked[0]])}).{rest}")
    if share is not None:
        change = ""
        if previous is not None:
            diff = round((share - previous) * 100)
            change = f" 바로 앞 {period}일보다 {abs(diff)}%p {'늘었어요' if diff > 0 else '줄었어요'}." if diff else f" 바로 앞 {period}일과 비슷해요."
        lines.append(f"불안·슬픔·분노가 중심이었던 꿈은 {pct(share)}였어요.{change}")
    if symbols:
        lines.append("자주 등장한 것은 " + ", ".join(f"‘{s['word']}’({s['count']}번)" for s in symbols[:3]) + "이에요.")
    if themes:
        lines.append(f"가장 자주 꾼 테마는 ‘{themes[0]['name']}’({themes[0]['count']}번)이에요.")
    if nightmares:
        lines.append(f"악몽으로 표시한 꿈은 {nightmares}편이에요.")
    return lines


def insights(dreams, period: int, today: date) -> dict:
    """period=0 이면 전체. 직접 적은 꿈이 하나라도 있으면 예시 꿈은 통계에서 뺀다."""
    mine = [d for d in dreams if not d.get("demo")]
    demo_only = bool(dreams) and not mine
    excluded = len(dreams) - len(mine) if mine else 0
    dreams = mine or list(dreams)
    if period:
        start = today - timedelta(days=period - 1)
        chosen = _window(dreams, start, today)
        previous = _window(dreams, start - timedelta(days=period), start - timedelta(days=1))
    else:
        chosen, previous = list(dreams), []
    chosen.sort(key=lambda d: (d["date"], d["id"]))
    felt = [d for d in chosen if d["analysis"]["primary"]]
    families = {
        f: round(sum(d["analysis"]["families"][f] for d in felt) / len(felt), 3) if felt else 0.0 for f in FAMILIES
    }
    share, before = _negative_share(chosen), _negative_share(previous) if len(previous) >= 3 else None
    symbols, found_themes = _top_symbols(chosen), _top_themes(chosen)
    nightmares = sum(d["nightmare"] for d in chosen)
    found_alerts = alerts(dreams, today)
    # 알림(최근 2주 vs 그 전)과 요약(바로 앞 기간)은 기준이 달라 서로 반대로 보일 수 있다. 하나만 말한다.
    compared = None if any(a.get("kind") == "mood" for a in found_alerts) else before
    return {
        "period": period,
        "demo_only": demo_only,
        "demo_excluded": excluded,
        "count": len(chosen),
        "total": len(dreams),
        "range": {"from": chosen[0]["date"], "to": chosen[-1]["date"]} if chosen else None,
        "families": families,
        "primary_counts": dict(Counter(d["analysis"]["primary"] for d in felt)),
        "negative_share": None if share is None else round(share, 3),
        "negative_delta": None if share is None or before is None else round(share - before, 3),
        "nightmare_rate": _ratio(nightmares, len(chosen)),
        "nightmares": nightmares,
        "lucid": sum(d["lucid"] for d in chosen),
        "recurring": sum(d["recurring"] for d in chosen),
        "streak": streak(dreams, today),
        "top_symbols": symbols,
        "top_themes": found_themes,
        "indices": _indices(chosen),
        "series": [
            {"id": d["id"], "date": d["date"], "primary": d["analysis"]["primary"],
             "intensity": d["analysis"]["intensity"], "families": d["analysis"]["families"],
             "title": d["analysis"]["title"], "nightmare": d["nightmare"]}
            for d in chosen
        ],
        "alerts": found_alerts,
        "summary": _summary(len(chosen), families, share, compared, symbols, found_themes, nightmares, period),
    }


def _tokens(dream) -> set:
    return {s["word"] for s in dream["analysis"]["symbols"]} | {t["name"] for t in dream["analysis"]["themes"]}


def _cosine(a, b) -> float:
    dot = sum(a[f] * b[f] for f in FAMILIES)
    norm = math.sqrt(sum(a[f] ** 2 for f in FAMILIES)) * math.sqrt(sum(b[f] ** 2 for f in FAMILIES))
    return dot / norm if norm else 0.0


def similar(target, dreams, limit=3) -> list:
    mine = _tokens(target)
    found = []
    for other in dreams:
        if other["id"] == target["id"]:
            continue
        theirs = _tokens(other)
        shared = mine & theirs
        if not shared:
            continue
        score = 0.65 * len(shared) / len(mine | theirs) + 0.35 * _cosine(
            target["analysis"]["families"], other["analysis"]["families"])
        if score >= 0.25:
            found.append({"id": other["id"], "date": other["date"], "title": other["analysis"]["title"],
                          "primary": other["analysis"]["primary"], "shared": sorted(shared), "score": round(score, 3)})
    return sorted(found, key=lambda f: (-f["score"], f["date"]))[:limit]


# 별자리 이름. 테마는 짧게, 상징은 그 말 그대로 붙인다.
STAR_NAMES = {
    "chased": "쫓김", "falling": "추락", "school": "학교", "late": "지각", "death_of_living": "이별",
    "trying_again": "헛걸음", "flying": "비행", "presence": "인기척", "exam_fail": "시험", "attacked": "습격",
    "frozen": "얼음", "dead_alive": "재회", "child": "어린 날", "killed": "그늘", "swimming": "헤엄",
    "insects": "벌레", "naked": "민낯", "new_room": "비밀 방", "vehicle": "폭주", "food": "만찬",
    "paralysis": "가위", "fire": "불꽃", "money": "행운", "superpower": "마법", "killing": "칼날",
    "smothered": "숨", "locked": "자물쇠", "own_death": "마지막", "snakes": "뱀", "tied": "매듭",
    "toilet": "화장실", "teeth": "이빨", "tornado": "회오리", "mirror": "거울", "plane_crash": "불시착",
    "flood": "해일", "earthquake": "지진", "alien": "외계",
}
_NOT_A_NAME = {"사람", "사람들", "남자", "여자", "누군가", "아저씨", "아줌마", "손님",
               "공간", "장소", "모양", "크기", "색깔", "부분", "상태", "방향", "방법"}
_IDEAL_SIZE = 7  # 실제 별자리에서 모양을 이루는 별 수쯤


def _star_names(dream) -> dict:
    """꿈 한 편이 속할 수 있는 별자리 이름 → (종류, 우선순위)."""
    found = {STAR_NAMES[t["id"]]: ("theme", 0) for t in dream["analysis"]["themes"] if t["id"] in STAR_NAMES}
    for s in dream["analysis"]["symbols"]:
        if s["word"] not in _NOT_A_NAME:
            found.setdefault(s["word"], ("symbol", {"person": 1, "other": 2}.get(s["category"], 0)))
    return found


def _by_token(dreams, smallest) -> dict:
    """겹치는 상징·테마로 묶는다. 흔한 말 하나가 하늘을 다 차지하지 않게, 크기가 별자리에 가까운 말부터 고른다."""
    tokens = {d["id"]: _star_names(d) for d in dreams}
    count = Counter(name for found in tokens.values() for name in found)
    banned = {name for name, c in count.items() if c < smallest}

    # 같은 이름이 어떤 꿈에선 테마, 어떤 꿈에선 상징이어도 별자리는 하나다.
    kinds = {name: kind for found in tokens.values() for name, (kind, _) in found.items() if kind == "symbol"}
    kinds.update({name: kind for found in tokens.values() for name, (kind, _) in found.items() if kind == "theme"})

    def choose(ident):
        options = [(rank, abs(math.log(count[name] / _IDEAL_SIZE)), kinds[name] != "theme", name)
                   for name, (_, rank) in tokens[ident].items() if name not in banned]
        if not options:
            return None
        name = min(options)[3]
        return name, kinds[name]

    groups: dict = {}

    def place(dream):
        chosen = choose(dream["id"])
        if chosen:
            groups.setdefault(chosen, []).append(dream)

    for dream in dreams:
        place(dream)
    while True:
        small = [key for key, members in groups.items() if len(members) < smallest]
        if not small:
            return groups
        victim = min(small, key=lambda key: (len(groups[key]), key))
        banned.add(victim[0])
        for dream in groups.pop(victim):
            place(dream)


def _leftovers(rest, smallest, many_years) -> dict:
    """겹치는 말이 없는 꿈은 같은 감정끼리, 그래도 남으면 같은 달끼리 잇는다."""
    groups: dict = {}
    by_feeling: dict = {}
    for d in rest:
        if d["analysis"]["primary"]:
            by_feeling.setdefault(d["analysis"]["primary"], []).append(d)
    for family, members in by_feeling.items():
        if len(members) >= smallest:
            groups[(FAMILY_KO[family], "emotion")] = members
    placed = {d["id"] for members in groups.values() for d in members}
    by_month: dict = {}
    for d in rest:
        if d["id"] not in placed:
            by_month.setdefault(d["date"][:7], []).append(d)
    for month, members in by_month.items():
        if len(members) >= 2:
            year, number = month.split("-")
            name = f"{int(number)}월"
            groups[(f"{year}년 {name}" if many_years else name, "month")] = members
    return groups


def constellation(dreams) -> dict:
    """밤하늘 데이터: 꿈마다 별 하나, 각 별은 많아야 한 별자리에 속한다."""
    total = len(dreams)
    dreams = dreams[:MAX_STARS]  # 저장소는 최신 꿈부터 준다.
    smallest = 2 if len(dreams) < 24 else 3
    groups = _by_token(dreams, smallest)
    placed = {d["id"] for members in groups.values() for d in members}
    many_years = len({d["date"][:4] for d in dreams}) > 1
    groups.update(_leftovers([d for d in dreams if d["id"] not in placed], smallest, many_years))

    def brightness(d):  # 선명하게 기억한 꿈일수록 밝은 별
        return d["clarity"], d["analysis"]["intensity"], d["date"], d["id"]

    ordered = sorted(groups.items(), key=lambda item: (-len(item[1]), item[0]))
    group_of = {d["id"]: index for index, (_, members) in enumerate(ordered) for d in members}
    return {
        "dreams": [{"id": d["id"], "date": d["date"], "title": d["analysis"]["title"],
                    "primary": d["analysis"]["primary"], "intensity": d["analysis"]["intensity"],
                    "clarity": d["clarity"], "group": group_of.get(d["id"])} for d in dreams],
        "groups": [{"name": f"{name}자리", "kind": kind,
                    "members": [d["id"] for d in sorted(members, key=brightness, reverse=True)]}
                   for (name, kind), members in ordered],
        "total": total,
    }
