# Botty Chat — чат-бот поддержки

Учебный чат-бот для вопросов об оплате, заказах и возвратах. Интерфейс написан на HTML, CSS и JavaScript, ответы формирует FastAPI.

## Возможности

- Отправка сообщений кнопкой и клавишей Enter.
- Ответы с сервера через `POST /api/chat`.
- Имитация задержки и индикатор «Бот печатает…».
- Время сообщений, быстрые команды и прокручиваемая переписка.
- История и тема сохраняются в браузере через `localStorage`. Кнопка «Очистить» удаляет сохранённый диалог.
- Светлая и тёмная темы, адаптивный интерфейс с CSS-переменными.
- Проверка входящих сообщений и обработка ошибок.

## Запуск

Требуется Python 3.10 или новее. В Windows дважды щёлкните `start-chat.cmd` в папке проекта. Дождитесь сообщения `Uvicorn running`, затем откройте [127.0.0.1:8000](http://127.0.0.1:8000) в браузере. Оставьте окно сервера открытым, пока пользуетесь чатом.

Для ручного запуска откройте терминал в папке проекта:

```bash
python -m venv .venv
```

Активируйте окружение: Windows PowerShell — `.\.venv\Scripts\Activate.ps1`, macOS/Linux — `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Откройте [127.0.0.1:8000](http://127.0.0.1:8000). По адресу `file:///…/index.html` браузер блокирует загрузку модулей, а запросы чата требуют работающего FastAPI.

## Структура

```text
botty-chat/
├── main.py
├── static/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   ├── api.js
│   └── storage.js
├── tests/test_chat.py
├── start-chat.cmd
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## API

`POST /api/chat` принимает JSON `{"message": "Привет"}` и возвращает JSON с полем `reply`. Swagger: `http://127.0.0.1:8000/docs`.

## Тестирование

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Демонстрация

Для демонстрации отправьте «Оплата» через Enter, затем выберите «Возврат». Обновите страницу, чтобы проверить сохранение диалога, и нажмите «Очистить».
