import os
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

# Эта страница нужна просто для проверки, что сервер включен
@app.route('/', methods=['GET'])
def index():
    return "Сервер работает! Жду запросы на /webhook"

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        # Пытаемся прочитать данные
        data = request.get_json(force=True)
        
        # Достаем текст (если его нет, пишем 'пусто')
        user_text = data.get('request', {}).get('command', 'пусто')
        
        # Просто отвечаем тем же текстом (без нейросети)
        ai_answer = f"Я тебя услышал! Ты сказал: {user_text}"
        
    except Exception as e:
        # Если произошла ошибка, выводим её в логи Render
        print(f"ОШИБКА: {e}")
        ai_answer = "Ошибка сервера при чтении запроса."

    # Возвращаем ответ Алисе
    return jsonify({
        "response": {"text": ai_answer, "end_session": False},
        "version": "1.0"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
