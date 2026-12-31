"""쌓인 꿈에서 패턴 찾기. 모든 비교는 '이 사람의 평소'가 기준이며, 진단이 아니다."""

import math
from collections import Counter
from datetime import date, timedelta

from ..nlp.lexicon import FAMILIES, NEGATIVE

FAMILY_KO = {"joy": "행복", "calm": "평온", "fear": "불안", "sadness": "슬픔", "anger": "분노", "confusion": "혼란"}
RECENT_DAYS = 14
MIN_EXAMPLES = 5  # 이보다 적은 사례로는 비율을 말하지 않는다.
MAX_STARS = 600  # 별자리 배치 계산이 화면을 멈추지 않는 크기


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


def constellation(dreams, max_symbols=36) -> dict:
    total = len(dreams)
    dreams = dreams[:MAX_STARS]  # 저장소는 최신 꿈부터 준다.
    counts = Counter(w for d in dreams for w in {s["word"] for s in d["analysis"]["symbols"]})
    category = {s["word"]: s["category"] for d in dreams for s in d["analysis"]["symbols"]}
    chosen = [w for w, c in counts.most_common() if c >= 2 and category[w] != "other"][:max_symbols]
    chosen += [w for w, c in counts.most_common() if c >= 3 and category[w] == "other"][: max(0, max_symbols - len(chosen))]
    links, keep = [], set(chosen)
    for d in dreams:
        words = [s["word"] for s in d["analysis"]["symbols"]]
        mine = [w for w in words if w in keep]
        if not mine:  # 혼자인 별에도 이름표 하나는 달아 준다.
            mine = words[:1]
            keep.update(mine)
        links.extend([d["id"], w] for w in dict.fromkeys(mine))
    return {
        "dreams": [{"id": d["id"], "date": d["date"], "title": d["analysis"]["title"],
                    "primary": d["analysis"]["primary"], "intensity": d["analysis"]["intensity"]} for d in dreams],
        "symbols": [{"word": w, "count": counts[w]} for w in sorted(keep, key=lambda w: (-counts[w], w))],
        "links": links,
        "total": total,
    }
