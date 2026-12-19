from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, field_validator

SessionId = Annotated[int, Field(gt=0, le=2**63 - 1)]


class Credentials(BaseModel):
    username: Annotated[str, StringConstraints(
        strip_whitespace=True, min_length=3, max_length=32,
        pattern=r"^[a-zA-Zа-яА-ЯёЁ0-9_-]+$",
    )]
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Введите пароль")
        return value


class Account(BaseModel):
    username: str
    session_id: SessionId | None = None


class SessionOut(BaseModel):
    session_id: SessionId


class ChatRequest(SessionOut):
    message: Annotated[str, StringConstraints(
        strip_whitespace=True, min_length=1, max_length=1000,
    )]


class ChatResponse(BaseModel):
    reply: str


class MessageOut(BaseModel):
    sender: Literal["user", "bot"]
    text: str
    sent_at: datetime

    @field_validator("sent_at")
    @classmethod
    def mark_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc)
