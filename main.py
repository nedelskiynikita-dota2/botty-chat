import logging
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app import auth, chat, database
from app.database import ROOT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("botty")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield
    await database.engine.dispose()


app = FastAPI(title="Botty Chat", lifespan=lifespan, description=(
    "Зарегистрируйтесь, выполните /auth/login и создайте диалог через /chat/session. "
    "Браузер отправляет JWT в cookie автоматически."
))


@app.middleware("http")
async def log_request(request: Request, call_next: Callable) -> Response:
    method, path = request.method, request.url.path
    try:
        response = await call_next(request)
    except Exception as error:
        logger.error("%s %s 500 %s", method, path, type(error).__name__)
        return JSONResponse({"detail": "Ошибка сервера"}, status_code=500)
    level = logging.WARNING if response.status_code >= 400 else logging.INFO
    logger.log(level, "%s %s %d", method, path, response.status_code)
    if path.startswith(("/auth/", "/chat/")):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, error: RequestValidationError) -> JSONResponse:
    messages = {
        "username": "Логин должен содержать от 3 до 32 букв, цифр, дефисов или подчёркиваний.",
        "password": "Введите пароль длиной от 8 до 128 символов.",
        "message": "Введите сообщение длиной от 1 до 1000 символов.",
        "session_id": "Некорректный номер диалога.",
    }
    field = error.errors()[0]["loc"][-1]
    return JSONResponse({"detail": messages.get(field, "Проверьте данные запроса.")}, status_code=422)


app.include_router(auth.router)
app.include_router(chat.router)
app.mount("/", StaticFiles(directory=ROOT / "static", html=True), name="static")
