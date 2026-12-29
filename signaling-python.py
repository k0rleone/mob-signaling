# Signaling-сервер для игры «Голос Хацапетовки — Пивной рай» (mob-пульт).
# Вариант для PythonAnywhere (бесплатно, без карты):
#   1. Открой https://www.pythonanywhere.com → Register (email + пароль) → подтверди email.
#   2. Вкладка «Files» → «Upload a file» → загрузи этот файл как signaling.py.
#   3. Вкладка «Web» → «Add a new web app» → «Manual configuration» → Python 3.10 → Next.
#   4. В разделе Web найди «WSGI configuration file» → открой и замени ВСЁ содержимое на:
#
#      import sys
#      path = '/home/ТВОЙ_ЛОГИН/signaling.py'
#      if path not in sys.path:
#          sys.path.insert(0, path)
#      from signaling import app as application
#
#      (ТВОЙ_ЛОГИН — логин, который ты придумал при регистрации.)
#      Сохрани файл (Save).
#   5. Вернись в «Web» → зелёная кнопка «Reload». Открой адрес вида
#      https://твойлогин.pythonanywhere.com/ — должно показать «signaling ok».
#   6. Этот адрес введи в игре в поле «Адрес signaling» на столе и на телефоне.
#
# Сервер хранит временные SDP-сообщения только в памяти (очищаются при перезапуске),
# ничего не пишет на диск и не сохраняет историю.

from flask import Flask, request, jsonify

app = Flask(__name__)
store = {}
seq = {}


@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


def _safe(s):
    return "".join(c for c in (s or "") if c.isalnum() or c in "_-")[:40]


@app.route("/", methods=["GET"])
def index():
    return "signaling ok"


@app.route("/post", methods=["POST", "OPTIONS"])
def post():
    if request.method == "OPTIONS":
        return "", 204
    room = _safe(request.args.get("room", ""))
    ch = _safe(request.args.get("ch", ""))
    body = request.get_data(as_text=True) or ""
    if not room or not ch or len(body) > 100000:
        return "bad params", 400
    key = (room, ch)
    seq[key] = seq.get(key, 0) + 1
    store.setdefault(key, []).append((seq[key], body))
    # держим не больше 20 последних сообщений на канал
    if len(store[key]) > 20:
        store[key] = store[key][-20:]
    return str(seq[key])


@app.route("/poll", methods=["GET", "OPTIONS"])
def poll():
    if request.method == "OPTIONS":
        return "", 204
    room = _safe(request.args.get("room", ""))
    ch = _safe(request.args.get("ch", ""))
    if not room or not ch:
        return "bad params", 400
    try:
        since = int(request.args.get("since", "0") or 0)
    except ValueError:
        since = 0
    out = [b for (s, b) in store.get((room, ch), []) if s > since]
    return jsonify(out)
