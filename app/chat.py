from fastapi import APIRouter, HTTPException
from sqlalchemy import delete, select

from .auth import CurrentUser
from .bot import answer
from .database import DB
from .models import ChatSession, Message
from .schemas import ChatRequest, ChatResponse, MessageOut, SessionId, SessionOut

router = APIRouter(prefix="/chat", tags=["Чат"])


async def check_owner(db: DB, user_id: int, session_id: int) -> None:
    query = select(ChatSession.id).where(
        ChatSession.id == session_id, ChatSession.user_id == user_id
    )
    if await db.scalar(query) is None:
        raise HTTPException(404, "Диалог не найден")


@router.post("/session", status_code=201, summary="Создать диалог")
async def create_session(user: CurrentUser, db: DB) -> SessionOut:
    session = ChatSession(user_id=user.id)
    db.add(session)
    await db.commit()
    return SessionOut(session_id=session.id)


@router.post("/message", summary="Сохранить сообщение и ответ бота")
async def send_message(data: ChatRequest, user: CurrentUser, db: DB) -> ChatResponse:
    await check_owner(db, user.id, data.session_id)
    reply = answer(data.message)
    db.add_all([
        Message(session_id=data.session_id, sender="user", text=data.message),
        Message(session_id=data.session_id, sender="bot", text=reply),
    ])
    await db.commit()
    return ChatResponse(reply=reply)


@router.get("/history/{session_id}", summary="Загрузить переписку")
async def history(session_id: SessionId, user: CurrentUser, db: DB) -> list[MessageOut]:
    await check_owner(db, user.id, session_id)
    query = select(Message).where(Message.session_id == session_id).order_by(Message.id)
    messages = await db.scalars(query)
    return [MessageOut.model_validate(item, from_attributes=True) for item in messages]


@router.delete("/history/{session_id}", status_code=204, summary="Очистить переписку")
async def clear_history(session_id: SessionId, user: CurrentUser, db: DB) -> None:
    await check_owner(db, user.id, session_id)
    await db.execute(delete(Message).where(Message.session_id == session_id))
    await db.commit()
