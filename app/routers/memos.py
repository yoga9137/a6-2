"""요청을 받아 서비스에 맡기고, 화면이나 리다이렉트로 답한다."""
from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.memo_repository import MemoRepository
from app.schemas.memo import MemoInput
from app.services.memo_service import MemoService
from app.templating import templates

router = APIRouter(prefix="/memos")

LABELS = {"title": "제목", "content": "내용"}


def get_service(session: Annotated[Session, Depends(get_db)]) -> MemoService:
    """세션 → 저장소 → 서비스 순서로 조립한다."""
    return MemoService(MemoRepository(session))


Service = Annotated[MemoService, Depends(get_service)]
# 빈 값도 받아서 직접 안내해야 하므로 기본값을 둔다
Text = Annotated[str, Form()]


def redirect(path: str) -> RedirectResponse:
    """303은 '다음 요청은 GET으로 하라'는 뜻이다. 새로고침해도 POST가 반복되지 않는다."""
    return RedirectResponse(path, status_code=303)


def render_form(request: Request, action: str, cancel: str, heading: str, values: dict, errors: dict | None = None):
    return templates.TemplateResponse(
        request, "memos/form.html",
        {"action": action, "cancel": cancel, "heading": heading, "values": values, "errors": errors or {}},
        status_code=422 if errors else 200,
    )


def validate(title: str, content: str) -> tuple[MemoInput | None, dict]:
    """(입력값, 필드별 오류 문구)"""
    try:
        return MemoInput(title=title, content=content), {}
    except ValidationError as error:
        messages = {}
        for item in error.errors():
            field = item["loc"][0]
            if item["type"] == "string_too_long":
                messages[field] = f"{LABELS[field]}은 {item['ctx']['max_length']}자 이내로 입력하세요."
            else:
                messages[field] = f"{LABELS[field]}을 입력하세요."
        return None, messages


@router.get("")
def list_memos(request: Request, service: Service, q: str = ""):
    return templates.TemplateResponse(request, "memos/list.html", {"memos": service.list(q), "q": q})


@router.get("/new")
def new_memo(request: Request):
    return render_form(request, "/memos", "/memos", "새 메모 작성", {})


@router.post("")
def create_memo(request: Request, service: Service, title: Text = "", content: Text = ""):
    data, errors = validate(title, content)
    if data is None:
        return render_form(request, "/memos", "/memos", "새 메모 작성", {"title": title, "content": content}, errors)
    return redirect(f"/memos/{service.create(data)}")


@router.get("/{memo_id}")
def show_memo(request: Request, memo_id: int, service: Service):
    return templates.TemplateResponse(request, "memos/detail.html", {"memo": service.get(memo_id)})


@router.get("/{memo_id}/edit")
def edit_memo(request: Request, memo_id: int, service: Service):
    path = f"/memos/{memo_id}"
    return render_form(request, path, path, "메모 수정", service.get(memo_id).model_dump())


@router.post("/{memo_id}")
def update_memo(request: Request, memo_id: int, service: Service, title: Text = "", content: Text = ""):
    path = f"/memos/{memo_id}"
    service.get(memo_id)  # 없는 메모면 입력 오류보다 '없음'을 먼저 알린다
    data, errors = validate(title, content)
    if data is None:
        return render_form(request, path, path, "메모 수정", {"title": title, "content": content}, errors)
    service.update(memo_id, data)
    return redirect(path)


@router.post("/{memo_id}/delete")
def delete_memo(memo_id: int, service: Service):
    service.delete(memo_id)
    return redirect("/memos")
