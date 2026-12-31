from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_CONTENT = 4000
MAX_DREAMS = 20000  # 매일 적어도 50년치
Feeling = Literal["joy", "calm", "fear", "sadness", "anger", "confusion"]


class _Text(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    content: str = Field(min_length=1, max_length=MAX_CONTENT)

    @field_validator("content")
    @classmethod
    def whole_characters(cls, value):
        value.encode("utf-8")  # 반쪽짜리 이모지(lone surrogate)는 ValueError → 422
        return value


class AnalyzeIn(_Text):
    pass


class DreamIn(_Text):
    date: date
    clarity: int = Field(5, ge=1, le=10)
    lucid: bool = False
    nightmare: bool = False
    recurring: bool = False


class BackupDream(DreamIn):
    """백업에서 읽는 항목. 분석 결과는 믿지 않고 다시 계산한다."""

    id: str = Field(pattern=r"^[A-Za-z0-9_-]{4,40}$")
    demo: bool = False
    feeling: Feeling | None = None
    created_at: str = Field(max_length=40, pattern=r"^[0-9T:.+\-Z ]*$")


class BackupIn(BaseModel):
    app: str
    version: int = Field(ge=1, le=1)
    dreams: list[BackupDream] = Field(max_length=MAX_DREAMS)

    @field_validator("app")
    @classmethod
    def ours(cls, value):
        if value != "dreamsense":
            raise ValueError("DreamSense 백업 파일이 아니에요")
        return value


class FeelingIn(BaseModel):
    """자동 분석 대신 본인이 고른 감정. None 이면 자동으로 되돌린다."""

    feeling: Feeling | None


class ConfirmIn(BaseModel):
    confirm: str = Field(max_length=10)
