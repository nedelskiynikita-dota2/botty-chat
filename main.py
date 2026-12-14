from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="Botty Chat")

RESPONSES = {
    "привет": "Привет! Я бот поддержки. Чем могу помочь?",
    "здравствуй": "Здравствуйте! Чем могу помочь?",
    "как дела": "Отлично! Я готов помочь вам.",
    "помощь": "Я могу рассказать об оплате, заказах, возврате и контактах поддержки.",
    "что ты умеешь": "Отвечаю на частые вопросы. Напишите «помощь», чтобы увидеть темы.",
    "оплата": "Проверьте реквизиты и статус платежа. Если возникла ошибка, обратитесь в поддержку.",
    "заказ": "Чтобы уточнить статус заказа, подготовьте его номер и обратитесь к оператору.",
    "возврат": "Для возврата подготовьте номер заказа и описание причины. Оператор подскажет дальнейшие шаги.",
    "контакты": "Это учебный чат. Реальные контакты службы поддержки пока не подключены.",
    "спасибо": "Пожалуйста! Обращайтесь, если будут вопросы.",
    "пока": "До свидания! Хорошего дня!",
}

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)

    @field_validator("message")
    @classmethod
    def non_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Сообщение не должно быть пустым")
        return value

class ChatResponse(BaseModel):
    reply: str

@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    message = request.message.lower().strip(" .!?,…")
    return ChatResponse(reply=RESPONSES.get(message, "Я пока не знаю ответа на этот вопрос. Напишите «помощь», чтобы узнать доступные темы."))

app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="static")
