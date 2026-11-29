import os
import json
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")
# Используем проверенную модель
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent"

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        # Пытаемся получить JSON
        data = request.get_json(force=True, silent=True)
        if not data:
            print("ОШИБКА: Не удалось прочитать JSON из запроса")
            return jsonify({"response": {"text": "Ошибка формата запроса", "end_session": False}, "version": "1.0"}), 200

        # Извлекаем текст, с защитой от отсутствия поля
        user_text = ""
        if 'request' in data and 'command' in data['request']:
            user_text = data['request']['command']
        elif 'request' in data and 'original_utterance' in data['request']:
            user_text = data['request']['original_utterance']
        
        if not user_text:
            user_text = "Привет" # Заглушка, если текст не распознан

        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": API_KEY
        }
        
        payload = {
            "contents": [{"parts": [{"text": user_text}]}]
        }
        
        # Запрос к Google
        response = requests.post(API_URL, json=payload, headers=headers, timeout=8)
        
        if response.status_code != 200:
            print(f"ОШИБКА ОТ GOOGLE ({response.status_code}): {response.text}")
            ai_answer = "Ошибка нейросети."
        else:
            ai_answer = response.json()['candidates'][0]['content']['parts'][0]['text'].strip()
            
    except Exception as e:
        print(f"КРИТИЧЕСКАЯ ОШИБКА: {e}")
        ai_answer = "Внутренняя ошибка сервера."

    # Возвращаем ответ Алисе
    return jsonify({
        "response": {"text": ai_answer, "end_session": False},
        "version": "1.0"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
