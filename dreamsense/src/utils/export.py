import csv
import io

from ..ml.patterns import FAMILY_KO

FIELDS = ["날짜", "내용", "대표 감정", "감정 세기", "선명도", "자각몽", "악몽", "반복되는 꿈", "상징", "테마", "예시"]
_FORMULA = ("=", "+", "-", "@", "\t", "\r")


def _safe(value):
    """엑셀에서 수식으로 실행되지 않게 앞에 작은따옴표를 붙인다."""
    text = str(value)
    return "'" + text if text.startswith(_FORMULA) else text


def to_csv(dreams) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for d in dreams:
        a = d["analysis"]
        row = [
            d["date"], d["content"], FAMILY_KO.get(a["primary"], ""), a["intensity"], d["clarity"],
            *("예" if d[key] else "아니오" for key in ("lucid", "nightmare", "recurring")),
            " ".join(s["word"] for s in a["symbols"]),
            ", ".join(t["name"] for t in a["themes"]),
            "예" if d["demo"] else "아니오",
        ]
        writer.writerow([_safe(value) for value in row])
    return buffer.getvalue().encode("utf-8-sig")
