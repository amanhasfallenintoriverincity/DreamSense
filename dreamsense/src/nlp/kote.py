"""KOTE(한국어 감정 43종 + 없음) 딥러닝 모델. 내려받은 뒤에는 네트워크 없이 이 컴퓨터에서만 돈다.

모델: searle-j/kote_for_easygoing_people (KcELECTRA-base, MIT)
"""

import threading

from .. import config

# 43개 세부 감정 → 앱의 6계열. 죄책감·부끄러움을 '불안'에 두는 것은
# Hall–Van de Castle 의 apprehension 정의를 따랐다.
FAMILY_OF = {
    "joy": ["환영/호의", "감동/감탄", "고마움", "뿌듯함", "기대감", "흐뭇함(귀여움/예쁨)", "즐거움/신남",
            "행복", "기쁨", "아껴주는", "존경"],
    "calm": ["편안/쾌적", "안심/신뢰", "깨달음"],
    "fear": ["공포/무서움", "불안/걱정", "부담/안_내킴", "경악", "부끄러움", "죄책감"],
    "sadness": ["슬픔", "안타까움/실망", "절망", "패배/자기혐오", "힘듦/지침", "서러움", "불쌍함/연민"],
    "anger": ["불평/불만", "지긋지긋", "화남/분노", "짜증", "증오/혐오", "우쭐댐/무시함", "한심함",
              "역겨움/징그러움"],
    "confusion": ["의심/불신", "신기함/관심", "당황/난처", "어이없음", "놀람"],
}
# 서술문에도 자주 튀는 약한 신호는 낮춰 잡는다.
DAMPEN = {"힘듦/지침": 0.7, "깨달음": 0.5, "신기함/관심": 0.8, "불평/불만": 0.85, "기대감": 0.8}
THRESHOLD = 0.3


def family_scores(probs: dict) -> dict:
    scores = {}
    for family, labels in FAMILY_OF.items():
        values = sorted(
            (probs.get(label, 0.0) * DAMPEN.get(label, 1.0) for label in labels if probs.get(label, 0.0) >= THRESHOLD),
            reverse=True,
        )
        scores[family] = min(1.0, values[0] + 0.15 * sum(values[1:2])) if values else 0.0
    return scores


def pretty(label: str) -> str:
    return label.split("/")[0].split("(")[0].replace("_", " ")


def is_downloaded() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return all(
        isinstance(try_to_load_from_cache(config.MODEL_ID, name, revision=config.MODEL_REVISION), str)
        for name in config.MODEL_FILES
    )


class KoteModel:
    name = "kote"

    def __init__(self):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        kwargs = {"revision": config.MODEL_REVISION, "local_files_only": True}
        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(config.MODEL_ID, **kwargs)
        self._model = AutoModelForSequenceClassification.from_pretrained(config.MODEL_ID, **kwargs).eval()
        self._labels = [self._model.config.id2label[i] for i in range(self._model.config.num_labels)]
        self._lock = threading.Lock()

    def predict(self, texts: list) -> list:
        results = []
        with self._lock, self._torch.inference_mode():
            for i in range(0, len(texts), 16):
                batch = self._tokenizer(texts[i:i + 16], padding=True, truncation=True, max_length=512,
                                        return_tensors="pt")
                probs = self._torch.sigmoid(self._model(**batch).logits).tolist()
                results.extend(dict(zip(self._labels, row)) for row in probs)
        return results
