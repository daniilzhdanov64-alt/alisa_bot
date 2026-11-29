import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")
# Используем проверенную модель
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent"

@app.route('/', methods=['GET', 'POST'])
@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        return "Сервер работает! Жду запросы от Алисы."

    try:
        data = request.get_json(force=True)
        user_text = data.get('request', {}).get('command', '')
        
        if not user_text:
            return jsonify({"response": {"text": "Я вас не расслышал.", "end_session": False}, "version": "1.0"})

        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": API_KEY
        }
        
        # Добавляем промпт прямо в текст запроса
        prompt = f"Отвечай кратко, фактологично, максимум 2-3 предложения. Без списков и смайликов. Вопрос: {user_text}"
        
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.3,
                "maxOutputTokens": 200
            }
        }
        
        response = requests.post(API_URL, json=payload, headers=headers, timeout=8)
        
        # Если Google выдал ошибку, мы выведем её в логи
        if response.status_code != 200:
            print(f"ОШИБКА ОТ GOOGLE ({response.status_code}): {response.text}")
            ai_answer = "Ошибка при обращении к нейросети."
        else:
            # Достаем текст ответа
            ai_answer = response.json()['candidates'][0]['content']['parts'][0]['text'].strip()

    except Exception as e:
        print(f"КРИТИЧЕСКАЯ ОШИБКА: {e}")
        ai_answer = "Произошла внутренняя ошибка сервера."

    return jsonify({
        "response": {"text": ai_answer, "end_session": False},
        "version": "1.0"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
