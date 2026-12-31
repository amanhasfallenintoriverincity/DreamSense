"""Kiwi 형태소 분석을 꿈 분석에 쓰기 좋은 단위로 정리한다.

용언은 기본형(lemma)으로 모은다: '무서웠고' → '무섭다', '억울했어' → '억울하다'.
"""

import threading
from dataclasses import dataclass
from functools import lru_cache

from kiwipiepy import Kiwi


@dataclass(frozen=True)
class Morph:
    lemma: str
    tag: str  # NNG, NNP, VV, VA, VX, MAG, EC …(불규칙 표시 '-I' 등은 제거)
    start: int
    end: int


@dataclass(frozen=True)
class Sentence:
    text: str
    start: int
    end: int
    morphs: tuple


@lru_cache(maxsize=1)
def _kiwi() -> Kiwi:
    return Kiwi()


def _merge(tokens) -> list:
    out: list[Morph] = []
    for tok in tokens:
        tag = tok.tag.split("-")[0]
        start, end = tok.start, tok.start + tok.len
        # '행복/NNG 하/XSA', '평화/NNG 롭/XSA' → 형용사 '행복하다', '평화롭다'
        if tag in ("XSA", "XSV") and out and out[-1].tag in ("NNG", "NNP", "XR", "NNB") and out[-1].end >= start - 1:
            head = out.pop()
            out.append(Morph(f"{head.lemma}{tok.form}다", "VA" if tag == "XSA" else "VV", head.start, max(end, head.end)))
            continue
        lemma = f"{tok.form}다" if tag in ("VV", "VA", "VX", "VCP", "VCN") else tok.form
        out.append(Morph(lemma, tag, start, end))
    return out


_LOCK = threading.Lock()


def sentences(text: str) -> list:
    """문장 단위로 나누고 각 문장의 형태소를 원문 좌표로 돌려준다."""
    with _LOCK:
        return _sentences(text)


# 글자 수가 같은 흔한 오타만 고쳐서, 원문 좌표가 그대로 유지되게 한다.
_TYPOS = str.maketrans({"쫒": "쫓", "됬": "됐"})


def _sentences(text: str) -> list:
    text = text.translate(_TYPOS)
    result = []
    for line_start, line in _lines(text):
        for sent in _kiwi().split_into_sents(line):
            start = line_start + sent.start
            end = line_start + sent.end
            piece = text[start:end]
            morphs = tuple(
                Morph(m.lemma, m.tag, m.start + start, m.end + start) for m in _merge(_kiwi().tokenize(piece))
            )
            result.append(Sentence(piece, start, end, morphs))
    return result


def _lines(text: str):
    offset = 0
    for line in text.split("\n"):
        if line.strip():
            yield offset, line
        offset += len(line) + 1
