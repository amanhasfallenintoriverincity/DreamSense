"""DreamSense 실행: python run.py  →  http://127.0.0.1:8501"""

import argparse
import os
import sys
import threading
import webbrowser


def main() -> None:
    parser = argparse.ArgumentParser(description="DreamSense - 내 컴퓨터 안의 AI 꿈 일기장")
    parser.add_argument("--port", type=int, default=8501)
    parser.add_argument("--db", help="꿈을 저장할 파일 (기본: data/dreamsense.db)")
    parser.add_argument("--no-model", action="store_true", help="딥러닝 모델 없이 사전 분석만")
    parser.add_argument("--no-open", action="store_true", help="브라우저를 자동으로 열지 않기")
    args = parser.parse_args()

    # 실행 중에는 모델 서버에 접속하지 않는다(꿈은 이 컴퓨터 밖으로 나가지 않음).
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

    import uvicorn

    from src.api.server import create_app
    from src.nlp import kote

    use_model = not args.no_model and kote.is_downloaded()
    if not args.no_model and not use_model:
        print("딥러닝 모델이 아직 없어 사전 분석만 사용해요. 받으려면: python scripts/setup_model.py", file=sys.stderr)

    url = f"http://127.0.0.1:{args.port}/"
    if not args.no_open:
        threading.Timer(1.2, webbrowser.open, [url]).start()
    print(f"DreamSense → {url}  (끄려면 Ctrl+C)")
    uvicorn.run(create_app(db_path=args.db, load_model=use_model), host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
