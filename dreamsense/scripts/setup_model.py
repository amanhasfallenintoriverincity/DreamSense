"""감정 분석 모델(약 500MB)을 한 번만 내려받는다. 이후 앱은 오프라인으로 동작한다."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from huggingface_hub import snapshot_download  # noqa: E402

from src import config  # noqa: E402

if __name__ == "__main__":
    path = snapshot_download(config.MODEL_ID, revision=config.MODEL_REVISION, allow_patterns=config.MODEL_FILES)
    print("모델 준비 완료:", path)
