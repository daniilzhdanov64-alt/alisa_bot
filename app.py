import os
import json
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    user_text = data['request']['command']
    
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": API_KEY
    }
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": user_text}
                ]
            }
        ]
    }
    
    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=8)
        
        if response.status_code != 200:
            print(f"ОШИБКА ОТ GOOGLE: {response.text}")
            ai_answer = f"Ошибка API: {response.status_code}"
        else:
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
