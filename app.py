import os
import json
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

SYSTEM_PROMPT = """
Ты — голосовой ассистент в умной колонке. Твои ответы будут озвучены.
Отвечай кратко, фактологично и по делу. Максимум 2-8предложения.
Избегай длинных перечислений, списков, смайликов и форматирования.
Если ты не знаешь ответа, честно скажи "Я не знаю", не выдумывай.
"""

API_KEY = os.environ.get("GEMINI_API_KEY")
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent"

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    user_text = data['request']['command']
    
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": API_KEY
    }
    
    payload = {
        "system_instruction": {
            "parts": {"text": SYSTEM_PROMPT}
        },
        "contents": [
            {
                "parts": [
                    {"text": user_text}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 200
        }
    }
    
    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=8)
        response.raise_for_status()
        ai_answer = response.json()['candidates'][0]['content']['parts'][0]['text'].strip()
    except Exception as e:
        print(f"Ошибка: {e}")
        ai_answer = "Не удалось получить ответ от нейросети. Попробуйте позже."
    
    return jsonify({
        "response": {"text": ai_answer, "end_session": False},
        "version": "1.0"
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
