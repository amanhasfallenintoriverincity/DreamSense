"""경로와 모델 버전. 모델은 커밋 해시로 고정해 결과가 바뀌지 않게 한다."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
DB_PATH = Path(os.environ.get("DREAMSENSE_DB") or ROOT / "data" / "dreamsense.db")

MODEL_ID = "searle-j/kote_for_easygoing_people"
MODEL_REVISION = "0d493bc0cbd30923751a1ae7aa34ccfbee08b88d"
MODEL_FILES = ["config.json", "pytorch_model.bin", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "vocab.txt"]
