import os
import json
import base64
from flask import Flask, request, jsonify, send_from_directory

BASE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(BASE, "static")
MSG_FILE = os.path.join(BASE, "message.json")

app = Flask(__name__, static_folder=STATIC, static_url_path="")


def _load_msg():
    if not os.path.exists(MSG_FILE):
        return {"active": False, "text": "", "image": ""}
    try:
        with open(MSG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"active": False, "text": "", "image": ""}


def _save_msg(data):
    with open(MSG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


@app.route("/")
def index():
    return send_from_directory(STATIC, "index.html")


@app.route("/api/message", methods=["GET"])
def get_message():
    return jsonify(_load_msg())


@app.route("/api/message", methods=["POST"])
def set_message():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    image = data.get("image", "")   # data:image/...;base64,....
    if not text and not image:
        return jsonify({"ok": False, "error": "Пустое сообщение"}), 400

    _save_msg({"active": True, "text": text, "image": image})
    return jsonify({"ok": True})


@app.route("/api/message", methods=["DELETE"])
def clear_message():
    _save_msg({"active": False, "text": "", "image": ""})
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)