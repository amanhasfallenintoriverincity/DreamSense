"""사전(직접 말한 감정)과 딥러닝 모델(분위기)을 합쳐 문장·꿈 단위 감정을 정한다.

- 직접 말한 감정이 있으면 그것을 더 믿는다 (0.65 : 0.35).
- 없으면 모델이 충분히 확신할 때만 감정을 붙인다. 모르면 '뚜렷하지 않음'.
"""

from dataclasses import replace

from . import lexicon
from .kote import family_scores, pretty, FAMILY_OF

FAMILIES = lexicon.FAMILIES
LEXICON_SHARE = 0.65
MODEL_MIN = 0.45
_FAMILY_BY_LABEL = {label: family for family, labels in FAMILY_OF.items() for label in labels}


def _normalise(scores: dict, power: float = 1.0) -> dict:
    powered = {f: scores.get(f, 0.0) ** power for f in FAMILIES}
    total = sum(powered.values())
    return {f: (powered[f] / total if total else 0.0) for f in FAMILIES}


def _blend(lex: dict, model: dict | None) -> dict:
    """lex: 사전 점수 합, model: 정규화된 모델 분포(확신이 없으면 None)."""
    has_lex = sum(lex.values()) > 0
    if has_lex and model:
        base = _normalise(lex)
        return {f: LEXICON_SHARE * base[f] + (1 - LEXICON_SHARE) * model[f] for f in FAMILIES}
    if has_lex:
        return _normalise(lex)
    return model or dict.fromkeys(FAMILIES, 0.0)


def _top(distribution: dict):
    family = max(FAMILIES, key=lambda f: distribution[f])
    return family if distribution[family] > 0 else None


def _lexicon_strength(hits, family) -> float:
    """직접 적은 말의 세기. 강조어('너무')와 완화어('조금')가 여기에 반영돼 있다."""
    weights = [h.weight for h in hits if h.family == family and not h.negated]
    if weights:
        return min(1.0, 0.55 * max(weights) + 0.1 * (len(weights) - 1))
    if family == "sadness" and any(h.negated and h.family in ("joy", "calm") for h in hits):
        return 0.35
    return 0.0


def _tone(hits, cues) -> str | None:
    """직접 적은 말(없으면 일어난 일)이 가리키는 방향."""
    spoken = {h.family for h in hits if not h.negated and h.family in FAMILIES}
    if not spoken:
        spoken = {family for cue in cues for family in cue}
    bad, good = spoken & set(lexicon.NEGATIVE), spoken & {"joy", "calm"}
    return "negative" if bad and not good else "positive" if good and not bad else None


def _resolve_arousal(found, cues) -> set:
    """두근거림·소름을 꿈의 다른 표현을 보고 불안이나 설렘으로 정한다. 정해진 문장 번호를 돌려준다."""
    tone = _tone([h for hits in found for h in hits], cues)
    family = {"negative": "fear", "positive": "joy"}.get(tone)
    resolved = set()
    for index, hits in enumerate(found):
        if any(h.family == "arousal" for h in hits):
            found[index] = [replace(h, family=family) if h.family == "arousal" else h
                            for h in hits if h.family != "arousal" or family]
            if family:
                resolved.add(index)
    return resolved


def _settle_positive(hits_per_sentence) -> bool:
    """'고요하고 좋았어'의 '좋다'는 평온을 말한 것이다. 평온 표현이 있으면 '좋다'를 평온으로 옮긴다."""
    spoken = [h for hits in hits_per_sentence for h in hits if not h.negated]
    calm = any(h.family == "calm" for h in spoken)
    if calm:
        for hits in hits_per_sentence:
            for i, h in enumerate(hits):
                if h.word == "좋다":
                    hits[i] = replace(h, family="calm")
    return calm and not any(h.family == "joy" and h.word != "좋다" for h in spoken)


def _calm_over_joy(model: dict | None) -> dict | None:
    # KOTE 는 평온 라벨이 3개, 행복 라벨이 11개라 '편안함'을 행복으로 읽는 편향이 있다.
    return {**model, "calm": model["calm"] + model["joy"], "joy": 0.0} if model else None


def _with_cues(model: dict | None, cue: dict) -> dict | None:
    if not cue:
        return model
    cue = {f: cue.get(f, 0.0) for f in FAMILIES}
    return {f: 0.5 * model[f] + 0.5 * cue[f] for f in FAMILIES} if model else cue


def analyse(sents, text: str, model=None, cues=()) -> dict:
    predictions = model.predict([s.text for s in sents] + [text]) if model and sents else []
    found = [lexicon.find(s) for s in sents]
    explained = _resolve_arousal(found, cues)  # 이 문장들은 모델의 추측이 필요 없다.
    only_calm = _settle_positive(found)
    spoken_any = any(not h.negated for hits in found for h in hits)
    used = []  # 세부 감정 칩에 쓸 모델 결과
    cue_total = dict.fromkeys(FAMILIES, 0.0)
    if not spoken_any:
        for cue in cues:
            for family, weight in cue.items():
                cue_total[family] += weight
    negated_families = set()
    rows, all_hits = [], []
    model_weighted = dict.fromkeys(FAMILIES, 0.0)
    model_weight = 0.0
    model_peak = dict.fromkeys(FAMILIES, 0.0)

    def absorb(probs, scale):
        nonlocal model_weight
        scores = family_scores(probs)
        strength = max(scores.values())
        if strength < MODEL_MIN or (probs.get("없음", 0) > 0.6 and strength < 0.6):
            return None
        share = _normalise(scores, power=2.0)
        for f in FAMILIES:
            model_weighted[f] += share[f] * strength * scale
            model_peak[f] = max(model_peak[f], scores[f])
        model_weight += strength * scale
        return share

    for index, sent in enumerate(sents):
        hits = found[index]
        all_hits.extend(hits)
        negated_families.update(h.family for h in hits if h.negated)
        lex = lexicon.score(hits)
        share = None
        if predictions and index not in explained:
            share = absorb(predictions[index], 1.0)
            used.append(predictions[index])
        if only_calm:
            share = _calm_over_joy(share)
        said = any(not h.negated for h in hits)
        cue = cues[index] if cues and not said else {}
        dist = _blend(lex, _with_cues(share, cue) if not said else share)
        primary = _top(dist)
        strength = 0.0
        if primary:
            strength = _lexicon_strength(hits, primary) or max(
                family_scores(predictions[index])[primary] * 0.9 if predictions else 0.0,
                0.4 if cue.get(primary) else 0.0)
        rows.append({
            "text": sent.text,
            "start": sent.start,
            "end": sent.end,
            "primary": primary,
            "intensity": round(min(1.0, strength), 3),
            "families": {f: round(dist[f], 3) for f in FAMILIES},
            "evidence": [
                {"word": h.word, "family": h.family, "start": h.start, "end": h.end, "negated": h.negated}
                for h in hits
            ],
        })

    if predictions:
        # 글 전체를 본 추측이 직접 적은 감정과 정반대면 쓰지 않는다(문장별 변화는 위에서 이미 반영).
        whole = family_scores(predictions[-1])
        tone = _tone(all_hits, ())
        leaning = "positive" if max(whole, key=whole.get) in ("joy", "calm") else "negative"
        if not tone or tone == leaning or max(whole, key=whole.get) == "confusion":
            absorb(predictions[-1], 1.0)
            used.append(predictions[-1])

    lex_total = lexicon.score(all_hits)
    model_dist = {f: model_weighted[f] / model_weight for f in FAMILIES} if model_weight else None
    # '안 무서웠다'고 말했는데 모델이 '무섭'이라는 글자에 끌리지 않게 한다.
    if model_dist:
        spoken = {h.family for h in all_hits if not h.negated}
        for family in negated_families - spoken:
            model_dist[family] = 0.0
        model_dist = _normalise(model_dist) if sum(model_dist.values()) else None
    if only_calm:
        model_dist = _calm_over_joy(model_dist)
    cue_dist = _normalise(cue_total) if sum(cue_total.values()) else {}
    model_dist = _with_cues(model_dist, cue_dist)

    document = _blend(lex_total, model_dist)
    primary = _top(document)
    intensity, basis = 0.0, None
    if primary:
        intensity = _lexicon_strength(all_hits, primary) or max(model_peak[primary] * 0.9,
                                                               0.4 if cue_dist.get(primary) else 0.0)
        basis = "words" if spoken_any else "events" if cue_dist.get(primary) else "mood"
    ranked = sorted((f for f in FAMILIES if document[f] > 0), key=lambda f: -document[f])
    mixed = [f for f in ranked if document[f] >= 0.25 and document[f] >= 0.5 * document[ranked[0]]]

    return {
        "families": {f: round(document[f], 3) for f in FAMILIES},
        "primary": primary,
        "basis": basis,  # words: 직접 말한 감정, events: 일어난 일에서 추정, mood: 글 분위기 추정
        "intensity": round(min(1.0, intensity), 3),
        "valence": round(document["joy"] + document["calm"] - sum(document[f] for f in lexicon.NEGATIVE), 3),
        "mixed": mixed if len(mixed) > 1 else [],
        "top_emotions": _fine(used, all_hits, document),
        "sentences": rows,
    }


def _fine(predictions, hits, document) -> list:
    """세부 감정 칩. 모델이 있으면 모델의 세부 라벨, 없으면 직접 말한 단어.

    꿈 전체에서 비중이 작은 계열의 라벨은 보여 주지 않는다(악몽 옆에 '즐거움'이 붙지 않게).
    """
    if predictions:
        best = {}
        for probs in predictions:
            for label, p in probs.items():
                if label in _FAMILY_BY_LABEL and p >= 0.5 and document[_FAMILY_BY_LABEL[label]] >= 0.15:
                    best[label] = max(best.get(label, 0.0), p)
        ordered = sorted(best.items(), key=lambda item: -item[1])[:6]
        return [{"label": pretty(k), "score": round(v, 3), "family": _FAMILY_BY_LABEL[k]} for k, v in ordered]
    seen = {}
    for h in hits:
        if not h.negated:
            seen.setdefault(h.word, {"label": h.word, "score": round(min(1.0, h.weight), 3), "family": h.family})
    return list(seen.values())[:6]
