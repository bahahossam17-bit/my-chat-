import os, time, requests
from flask import Flask, request, jsonify, send_file
KEY = os.environ.get("GROQ_API_KEY")
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
LIMIT, WINDOW, hits = 20, 3600, {}
app = Flask(__name__)
def ask(msgs):
    if not KEY:
        return "[demo mode - no API key] you said: " + msgs[-1]["content"]
    r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": "Bearer " + KEY}, json={"model": MODEL, "messages": msgs}, timeout=90)
    return r.json()["choices"][0]["message"]["content"]
@app.get("/")
def home():
    return send_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html"))
@app.post("/chat")
def chat():
    ip = request.headers.get("CF-Connecting-IP") or request.headers.get("X-Forwarded-For") or request.remote_addr
    now = time.time()
    h = [x for x in hits.get(ip, []) if now - x < WINDOW]
    if len(h) >= LIMIT:
        return jsonify(reply="وصلت للحد المسموح، جرب بعد شوية.")
    h.append(now); hits[ip] = h
    msgs = [{"role": m["role"], "content": str(m["content"])[:4000]} for m in request.json.get("messages", [])][-20:]
    try:
        reply = ask(msgs)
    except Exception as e:
        print("ERROR:", e)
        reply = "حصل خطأ، جرب تاني."
    if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
