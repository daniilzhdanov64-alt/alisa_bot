import os
from flask import Flask, request, jsonify

app = Flask(__name__)

# Обработчик и для главной страницы, и для /webhook
@app.route('/', methods=['GET', 'POST'])
@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        return "Сервер работает! Жду POST-запросы от Алисы."

    try:
        data = request.get_json(force=True)
        user_text = data.get('request', {}).get('command', 'пусто')
        ai_answer = f"Я тебя услышал! Ты сказал: {user_text}"
    except Exception as e:
        print(f"ОШИБКА: {e}")
        ai_answer = "Ошибка сервера при чтении запроса."

    return jsonify({
        "response": {"text": ai_answer, "end_session": False},
        "version": "1.0"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
