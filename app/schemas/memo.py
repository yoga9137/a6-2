"""화면과 서비스 사이를 오가는 값. ORM 모델을 템플릿에 직접 넘기지 않는다."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MemoInput(BaseModel):
    """폼 입력값과 검증 규칙."""

    title: str = Field(max_length=100)
    content: str = Field(max_length=5000)

    @field_validator("title", "content")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("blank")
        return value


class MemoView(BaseModel):
    """화면에 보여 줄 값."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime
