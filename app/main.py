"""앱을 조립하는 곳: 테이블 생성, 라우터 연결, 공통 오류 화면."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from app.database import Base, engine
from app.models import memo  # noqa: F401  테이블을 만들려면 모델이 먼저 등록되어야 한다
from app.routers import home, memos
from app.services.memo_service import MemoNotFound
from app.templating import templates


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="나의 메모 앱", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
app.include_router(home.router)
app.include_router(memos.router)


def error_page(request: Request, message: str, status: int):
    return templates.TemplateResponse(request, "error.html", {"message": message}, status_code=status)


@app.exception_handler(MemoNotFound)
@app.exception_handler(RequestValidationError)  # /memos/abc 처럼 숫자가 아닌 번호
async def memo_not_found(request: Request, _: Exception):
    return error_page(request, "해당 데이터를 찾을 수 없습니다.", 404)


@app.exception_handler(HTTPException)
async def http_error(request: Request, error: HTTPException):
    message = "페이지를 찾을 수 없습니다." if error.status_code == 404 else "요청을 처리할 수 없습니다."
    return error_page(request, message, error.status_code)
