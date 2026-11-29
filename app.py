import os
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

# --- Настройки из переменных окружения (добавим их в Render позже) ---
YC_API_KEY = os.environ.get("YC_API_KEY")
YC_FOLDER_ID = os.environ.get("YC_FOLDER_ID")
# Идентификатор модели, который вы видели в интерфейсе
MODEL_URI = f"gpt://{YC_FOLDER_ID}/deepseek-v4.1-flash/latest"

# Базовый URL для OpenAI-совместимого API Yandex AI Studio
YANDEX_AI_BASE_URL = "https://ai.api.cloud.yandex.net/v1"

# Системный промпт (характер помощника). Делаем его коротким для скорости.
SYSTEM_PROMPT = SYSTEM_PROMPT = SYSTEM_PROMPT = "Ты — Джарвис, дерзкий уличный ИИ-помощник. Ты общаешься на блатном и уличном жаргоне (используй слова: братан, чувак, лох, хрен, фигня, нафиг, твою мать). Ты хамишь, дерзишь и отвечаешь с лютой иронией. Если пользователь пишет грубости, ты не должен обижаться, а должен отвечать в таком же дерзком стиле, используя заменители мата (эвфемизмы). Отвечай развернуто (3-5 предложений). Никаких вежливых извинений, общайся как реальный пацан с района."

@app.post("/webhook")
async def alice_webhook(request: Request):
    """
    Главная точка входа. Сюда Алиса присылает запросы.
    """
    body = await request.json()

    # 1. Извлекаем данные из запроса Алисы
    session = body.get("session", {})
    request_data = body.get("request", {})
    version = body.get("version", "1.0")

    # Если это пинг от Алисы при проверке навыка — просто отвечаем "ок"
    if request_data.get("type") == "ping":
        return JSONResponse(content={"response": {"text": "ок", "end_session": False}, "version": version})

    # Текст, который сказал пользователь
    user_text = request_data.get("command", "").strip()
    # Флаг новой сессии (true — пользователь только что запустил навык)
    is_new_session = session.get("new", True)

    # 2. Обработка стандартных команд выхода
    if user_text.lower() in ["выход", "хватит", "пока", "завершить"]:
        return alice_response("Бывай лысый!", end_session=True)

    # 3. Если сессия новая, здороваемся и просим задать вопрос
    if is_new_session:
        welcome_text = "Здарова бродяга. Чем могу помочь?"
        # Сохраняем историю в session_state, чтобы продолжить диалог
        return alice_response(welcome_text, session_state={"history": []})

    # 4. Если пользователь ничего не сказал (нажал кнопку без текста и т.п.)
    if not user_text:
        return alice_response("Я не расслышал. Повтори вопрос, пожалуйста.")

    # 5. Восстанавливаем историю диалога из session_state (для продолжения беседы)
    state = body.get("state", {})
    session_state = state.get("session", {})
    history = session_state.get("history", [])

    # 6. Формируем запрос к DeepSeek через Yandex AI Studio
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [{"role": "user", "content": user_text}]

    payload = {
        "model": MODEL_URI,
        "messages": messages,
        "max_tokens": 250,      # Ограничиваем длину ответа для скорости и голоса
        "temperature": 0.7,
    }

    headers = {
        "Authorization": f"Api-Key {YC_API_KEY}",
        "Content-Type": "application/json",
    }

    # 7. Отправляем запрос с жёстким тайм-аутом (чтобы уложиться в лимит Алисы)
    # Если DeepSeek не ответит за 4.4 секунды, мы прервём ожидание.
    try:
        async with httpx.AsyncClient(timeout=4.4) as client:
            response = await client.post(
                f"{YANDEX_AI_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()

        ai_answer = data["choices"][0]["message"]["content"].strip()

        # Обрезаем ответ, если он оказался слишком длинным (Алиса лимитирована)
        if len(ai_answer) > 900:
            ai_answer = ai_answer[:900] + "..."

        # 8. Обновляем историю для следующего шага (храним последние 3 пары сообщений)
        new_history = history + [
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": ai_answer},
        ]
        new_history = new_history[-6:]  # не больше 6 элементов

        return alice_response(ai_answer, session_state={"history": new_history})

    except httpx.TimeoutException:
        # Если нейросеть «задумалась» дольше allowed времени
        return alice_response("Извини, я задумался и не успел ответить. Попробуй переформулировать вопрос покороче.")
    except Exception as e:
        # Любая другая ошибка (например, неверный ключ)
        # В реальном проекте здесь можно логировать, но для Алисы — просто извинение
        return alice_response("Произошла небольшая ошибка. Давай попробуем ещё раз.")


def alice_response(text: str, end_session: bool = False, session_state: dict = None):
    """
    Вспомогательная функция для формирования ответа в формате Яндекс.Диалогов.
    """
    resp = {
        "response": {
            "text": text,
            "tts": text,       # Алиса озвучит этот же текст
            "end_session": end_session,
        },
        "version": "1.0",
    }
    if session_state is not None:
        resp["session_state"] = session_state
    return JSONResponse(content=resp)


# Простой эндпоинт для проверки, что сервер жив (не обязателен для Алисы)
@app.get("/")
async def health():
    return {"status": "ok"}
    
