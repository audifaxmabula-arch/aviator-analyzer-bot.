
import os
import json
import time
import urllib.request
import urllib.parse
import statistics

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API = f"https://api.telegram.org/bot{TOKEN}"

# Data ya rounds iliyorekodiwa wakati bot inaendelea
rounds = []

def telegram(method, data=None):
    data = data or {}
    req = urllib.request.Request(
        f"{API}/{method}",
        data=urllib.parse.urlencode(data).encode(),
    )
    with urllib.request.urlopen(req, timeout=40) as res:
        return json.loads(res.read().decode())

def send(chat_id, text):
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": text
    })

def analyze():
    if not rounds:
        return "Bado hakuna data. Tumia /record 1.50 kurekodi multiplier."

    recent = rounds[-20:]
    avg = sum(recent) / len(recent)
    median = statistics.median(recent)
    low = sum(x < 2 for x in recent)
    high = sum(x >= 2 for x in recent)

    return (
        "📊 AVIATOR DATA ANALYSIS\n\n"
        f"Rounds recorded: {len(rounds)}\n"
        f"Rounds analyzed: {len(recent)}\n"
        f"Average: {avg:.2f}x\n"
        f"Median: {median:.2f}x\n"
        f"Below 2x: {low}\n"
        f"2x or above: {high}\n\n"
        "⚠️ Hii ni takwimu za rounds zilizopita, "
        "si utabiri wa uhakika wa round inayofuata."
    )

def handle(chat_id, text):
    text = text.strip()

    if text == "/start":
        send(chat_id,
            "👋 Karibu kwenye Aviator Analyzer Bot!\n\n"
            "Commands:\n"
            "/analyze - Angalia takwimu\n"
            "/stats - Muhtasari wa data\n"
            "/record 1.50 - Rekodi multiplier\n"
            "/help - Msaada"
        )

    elif text == "/help":
        send(chat_id,
            "📘 MAELEKEZO\n\n"
            "Andika /record ikifuatiwa na multiplier.\n"
            "Mfano: /record 2.45\n\n"
            "/analyze - Kuchambua rounds 20 za mwisho\n"
            "/stats - Kuona data zilizorekodiwa"
        )

    elif text.startswith("/record"):
        try:
            value = float(text.split()[1])
            if value < 1:
                raise ValueError
            rounds.append(value)
            send(chat_id, f"✅ Round {value:.2f}x imehifadhiwa.")
        except (ValueError, IndexError):
            send(chat_id, "Tumia mfano: /record 1.75")

    elif text in ("/analyze", "/stats"):
        send(chat_id, analyze())

    else:
        send(chat_id, "Sijaelewa. Tumia /help kuona commands.")

def main():
    if not TOKEN:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN secret")

    offset = None
    print("Bot started...")

    while True:
        try:
            params = {"timeout": 30}
            if offset is not None:
                params["offset"] = offset

            updates = telegram("getUpdates", params)

            for update in updates.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message", {})
                chat = message.get("chat", {})
                text = message.get("text", "")

                if chat and text:
                    handle(chat["id"], text)

        except Exception as e:
            print("Error:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
