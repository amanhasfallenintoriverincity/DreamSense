"""감정 분류 정확도 비교: 원래(main 브랜치) 엔진 · 사전 분석 · 사전+딥러닝.

    python scripts/benchmark.py tests/data/dev.json [--errors]
"""

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.nlp import kote  # noqa: E402
from src.nlp.analyzer import DreamAnalyzer  # noqa: E402

OLD_LABELS = {"행복": "joy", "평온": "calm", "불안": "fear", "슬픔": "sadness", "분노": "anger", "혼란": "confusion"}


def old_engine(ref: str):
    """git 에서 원래 정밀 분석기를 꺼내 그대로 실행한다."""
    source = subprocess.run(["git", "show", f"{ref}:dreamsense/src/nlp/precision_emotion_analyzer.py"],
                            cwd=ROOT, capture_output=True, text=True, check=True).stdout
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "old_precision.py"
        path.write_text(source, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("old_precision", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    analyzer = module.PrecisionEmotionAnalyzer()
    return lambda text: OLD_LABELS.get(analyzer.analyze_emotion(text)["primary_emotion"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data")
    parser.add_argument("--errors", action="store_true")
    parser.add_argument("--old-ref", default="main")
    args = parser.parse_args()
    items = json.loads(Path(args.data).read_text(encoding="utf-8"))

    lexicon_only = DreamAnalyzer()
    engines = {"원래 엔진": old_engine(args.old_ref), "사전 분석": lambda t: lexicon_only.analyze(t)["primary"]}
    if kote.is_downloaded():
        full = DreamAnalyzer(kote.KoteModel())
        engines["사전+딥러닝"] = lambda t: full.analyze(t)["primary"]

    print(f"{Path(args.data).name}: {len(items)}문장")
    for name, run in engines.items():
        wrong = [(i, got) for i in items if (got := run(i["text"])) != i["label"]]
        total = Counter(i["label"] for i in items)
        missed = Counter(i["label"] for i, _ in wrong)
        detail = " ".join(f"{k}:{total[k] - missed[k]}/{total[k]}" for k in sorted(total))
        print(f"  {name:8} {1 - len(wrong) / len(items):6.1%}  ({detail})")
        if args.errors and name == list(engines)[-1]:
            for item, got in wrong:
                print(f"    정답 {item['label']:9} 예측 {got!s:9} {item['text']}")


if __name__ == "__main__":
    main()
