"""FastAPI 서버. 127.0.0.1 에서만 쓰는 개인용 앱이라 로그인은 없지만,
다른 웹사이트가 브라우저를 통해 내 꿈을 읽거나 지우지 못하게 Host·Origin 을 검사한다."""

import logging
import mimetypes
import threading
import uuid
from contextlib import asynccontextmanager
from datetime import date, datetime
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .. import __version__, config
from ..ml import patterns
from ..models.schema import MAX_DREAMS, AnalyzeIn, BackupIn, ConfirmIn, DreamIn, FeelingIn
from ..nlp import themes
from ..nlp.analyzer import DreamAnalyzer
from ..utils import export
from ..utils.db import DreamStore
from ..utils.sample_dreams import samples

log = logging.getLogger("dreamsense")
mimetypes.add_type("text/javascript", ".js")  # 일부 Windows 설정은 .js 를 text/plain 으로 준다
MAX_BODY = 1024 * 1024
MAX_IMPORT = 256 * 1024 * 1024  # 백업 불러오기만 크게
CSP = ("default-src 'self'; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; "
       "form-action 'self'; frame-ancestors 'none'")


def create_app(db_path=None, analyzer=None, load_model=False, web_dir=None) -> FastAPI:
    state = {"analyzer": analyzer or DreamAnalyzer(), "model": "off"}

    upgrading = threading.Lock()

    def upgrade(store):
        """모델 없이 저장된 꿈을 모델이 준비된 뒤 다시 분석한다."""
        with upgrading:
            _upgrade(store)

    def _upgrade(store):
        current = state["analyzer"]
        for dream in store.all():
            if dream["analysis"].get("engine") != current.engine:
                store.update_analysis(dream["id"], dream["content"], current.analyze(dream["content"]))

    def load(store):
        try:
            from ..nlp.kote import KoteModel

            loaded = DreamAnalyzer(KoteModel())
            loaded.analyze("꿈을 꿨다.")  # 첫 분석이 느리지 않게 예열
            state["analyzer"] = loaded
            upgrade(store)
            upgrade(store)  # 첫 바퀴가 도는 사이에 저장된 꿈
            state["model"] = "ready"
        except Exception:  # 모델이 깨졌어도 사전 분석으로 계속 쓴다
            log.exception("딥러닝 모델을 불러오지 못해 사전 분석만 씁니다")
            state["model"] = "failed"

    @asynccontextmanager
    async def lifespan(app):
        store = DreamStore(db_path or config.DB_PATH)
        app.state.store = store
        if load_model:
            state["model"] = "loading"
            threading.Thread(target=load, args=(store,), daemon=True).start()
        elif getattr(state["analyzer"], "model", None) is not None:
            state["model"] = "ready"
        yield
        if state["model"] != "loading":
            store.close()

    app = FastAPI(title="DreamSense API", version=__version__, lifespan=lifespan, docs_url=None, redoc_url=None)

    @app.middleware("http")
    async def guard(request: Request, call_next):
        response = None
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            origin = request.headers.get("origin")
            if (origin is not None and urlsplit(origin).netloc != request.headers.get("host")) or \
                    request.headers.get("sec-fetch-site") in ("cross-site", "same-site"):
                response = JSONResponse({"detail": "다른 사이트에서 온 요청은 받지 않아요"}, 403)
            else:
                length = request.headers.get("content-length", "0")
                if "transfer-encoding" in request.headers:
                    response = JSONResponse({"detail": "크기를 알 수 없는 요청은 받지 않아요"}, 411)
                elif not length.isdigit() or int(length) > (
                        MAX_IMPORT if request.url.path == "/api/v1/import" else MAX_BODY):
                    response = JSONResponse({"detail": "너무 큰 요청이에요"}, 413)
                elif int(length) and not request.headers.get("content-type", "").startswith("application/json"):
                    response = JSONResponse({"detail": "JSON 요청만 받아요"}, 415)
        if response is None:
            response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        response.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api/") else "no-cache"
        return response

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, error: RequestValidationError):
        # 보낸 내용을 되돌려 보내지 않는다(깨진 글자가 섞이면 응답을 만들 수 없다).
        return JSONResponse({"detail": "입력한 내용을 다시 확인해 주세요"}, 422)

    def store() -> DreamStore:
        return app.state.store

    def not_in_the_future(day: date) -> None:
        if day > date.today():
            raise HTTPException(422, "아직 오지 않은 날짜예요. 꿈 꾼 날짜를 확인해 주세요")

    def record(body: DreamIn, ident: str, demo: bool, created_at: str, analyzer=None) -> dict:
        return {
            "id": ident,
            "date": body.date.isoformat(),
            "content": body.content,
            "clarity": body.clarity,
            "lucid": body.lucid,
            "nightmare": body.nightmare,
            "recurring": body.recurring,
            "demo": demo,
            "created_at": created_at,
            "analysis": (analyzer or state["analyzer"]).analyze(body.content),
            "feeling": getattr(body, "feeling", None),
        }

    def find(ident: str) -> dict:
        dream = store().get(ident)
        if not dream:
            raise HTTPException(404, "그 꿈을 찾을 수 없어요")
        return dream

    def with_similar(dream: dict) -> dict:
        return {**dream, "similar": patterns.similar(dream, store().all())}

    @app.get("/api/v1/status")
    def status():
        dreams = store().all()
        return {
            "version": __version__,
            "model": state["model"],
            "count": len(dreams),
            "demo_count": sum(d["demo"] for d in dreams),
            "themes_source": themes.SOURCE,
        }

    @app.post("/api/v1/dreams/analyze")
    def analyze(body: AnalyzeIn):
        return state["analyzer"].analyze(body.content)

    @app.get("/api/v1/dreams")
    def list_dreams(q: str = Query("", max_length=40), feeling: str = Query("", max_length=12),
                    day: str = Query("", max_length=10), limit: int = Query(MAX_DREAMS, ge=1, le=MAX_DREAMS)):
        """q 는 본문·상징·인물·테마에서 찾는다."""
        needle = q.strip().casefold()
        items = []
        for d in store().all():
            a = d["analysis"]
            if (day and d["date"] != day) or (feeling and a["primary"] != feeling):
                continue
            if needle and needle not in d["content"].casefold() and not any(
                    needle in tag.casefold() for tag in
                    [s["word"] for s in a["symbols"]] + [t["name"] for t in a["themes"]]):
                continue
            if len(items) == limit:
                break
            items.append({"id": d["id"], "date": d["date"], "title": a["title"], "primary": a["primary"],
                          "excerpt": d["content"][:80], "nightmare": d["nightmare"], "lucid": d["lucid"],
                          "recurring": d["recurring"], "demo": d["demo"]})
        return {"items": items}

    @app.post("/api/v1/dreams", status_code=201)
    def create(body: DreamIn):
        not_in_the_future(body.date)
        dream = record(body, uuid.uuid4().hex[:16], False, datetime.now().isoformat(timespec="seconds"))
        store().add(dream)
        return with_similar(dream)

    @app.get("/api/v1/dreams/{ident}")
    def read(ident: str):
        return with_similar(find(ident))

    @app.put("/api/v1/dreams/{ident}")
    def update(ident: str, body: DreamIn):
        not_in_the_future(body.date)
        old = find(ident)
        if not store().replace(record(body, ident, False, old["created_at"])):
            raise HTTPException(404, "그 사이에 지워진 꿈이에요")
        return with_similar(find(ident))

    @app.put("/api/v1/dreams/{ident}/feeling")
    def correct(ident: str, body: FeelingIn):
        if not store().set_feeling(ident, body.feeling):
            raise HTTPException(404, "그 꿈을 찾을 수 없어요")
        return with_similar(find(ident))

    @app.delete("/api/v1/dreams/{ident}", status_code=204)
    def delete(ident: str):
        if not store().delete(ident):
            raise HTTPException(404, "그 꿈을 찾을 수 없어요")
        return Response(status_code=204)

    @app.delete("/api/v1/dreams")
    def delete_all(body: ConfirmIn):
        if body.confirm != "삭제":
            raise HTTPException(400, "확인 문구가 달라요")
        return {"deleted": store().delete_all()}

    @app.get("/api/v1/insights")
    def insights(period: int = Query(30, ge=0, le=3660)):
        return patterns.insights(store().all(), period, date.today())

    @app.get("/api/v1/constellation")
    def constellation():
        return patterns.constellation(store().all())

    @app.get("/api/v1/export")
    def backup(format: str = Query("json", pattern="^(json|csv)$")):
        dreams = store().all()
        stamp = date.today().strftime("%Y%m%d")
        headers = {"Content-Disposition": f'attachment; filename="dreamsense-{stamp}.{format}"'}
        if format == "csv":
            return Response(export.to_csv(dreams), media_type="text/csv; charset=utf-8", headers=headers)
        keep = ("id", "date", "content", "clarity", "lucid", "nightmare", "recurring", "demo", "created_at", "feeling")
        return JSONResponse({"app": "dreamsense", "version": 1, "dreams": [{k: d[k] for k in keep} for d in dreams]},
                            headers=headers)

    @app.post("/api/v1/import")
    def restore(body: BackupIn):
        # 수천 편이면 모델 분석이 몇 분 걸린다. 사전 분석으로 먼저 넣고 모델 분석은 뒤에서 한다.
        quick = DreamAnalyzer() if state["analyzer"].model else None
        added = 0
        for item in body.dreams:
            if store().get(item.id):
                continue
            added += store().add(record(item, item.id, item.demo, item.created_at, quick))
        if quick and added:
            threading.Thread(target=upgrade, args=(store(),), daemon=True).start()
        return {"added": added}

    @app.post("/api/v1/demo")
    def add_demo():
        added = 0
        for item in samples(datetime.now()):
            if store().get(item["id"]):
                continue
            added += store().add({**item, "analysis": state["analyzer"].analyze(item["content"])})
        return {"added": added}

    @app.delete("/api/v1/demo")
    def clear_demo():
        return {"deleted": store().delete_where_demo()}

    app.mount("/", StaticFiles(directory=web_dir or config.WEB_DIR, html=True), name="web")
    return app
