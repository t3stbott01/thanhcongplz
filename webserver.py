from flask import Flask, request
from threading import Thread
import asyncio
import os

app = Flask('')

DISCORD_CHANNEL_ID = 1418954649410601085
client_ref = None  

@app.route('/')
def home():
    return "Alive"

@app.route('/notify', methods=['POST'])
def notify():
    try:
        data = request.get_json(silent=True) or request.form.to_dict()

        if not data:
            return {"status": "no data"}, 400

        try:
            temperature = float(data.get("field1", 0))
            humidity = float(data.get("field2", 0))
            msg = f"Cảnh báo! 🌡 {temperature:.2f}°C - 💧 {humidity:.2f}%"
        except Exception:
            msg = f"Cảnh báo! 🌡 {data.get('field1')}°C - 💧 {data.get('field2')}%"

        if client_ref:
            channel = client_ref.get_channel(DISCORD_CHANNEL_ID)
            if channel:
                asyncio.run_coroutine_threadsafe(channel.send(msg), client_ref.loop)
            else:
                print("❌ Không tìm thấy channel.")
    except Exception as e:
        print("🔥 Lỗi notify:", e)

    return {"status": "ok"}, 200


def run():
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)))

def keep_alive(client=None):
    global client_ref
    client_ref = client
    t = Thread(target=run)
    t.start()
