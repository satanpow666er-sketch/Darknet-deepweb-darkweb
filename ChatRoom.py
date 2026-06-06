#!/usr/bin/env python3

import json
import time
import threading
import requests
from datetime import datetime
import random

TOPIC = "pishva_darkweb_onion"
POST_URL = f"https://ntfy.sh/{TOPIC}"
STREAM_URL = f"https://ntfy.sh/{TOPIC}/json"


# ---------- ID ----------
def generate_id():
    return str(random.randint(100000, 999999))


# ---------- IP ----------
def get_public_ip():
    try:
        r = requests.get("https://api.ipify.org?format=json", timeout=5)
        return r.json().get("ip", "unknown")
    except:
        return "unknown"


# ---------- SEND ----------
def send_message(username, ip, text):
    payload = {
        "type": "chat",
        "username": username,
        "ip": ip,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "message": text
    }

    try:
        r = requests.post(
            POST_URL,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        r.raise_for_status()
    except Exception as e:
        print(f"[error] send failed: {e}")


# ---------- HEARTBEAT ----------
def heartbeat(username, ip):
    while True:
        try:
            payload = {
                "type": "heartbeat",
                "username": username,
                "ip": ip,
                "timestamp": time.time()
            }

            requests.post(
                POST_URL,
                data=json.dumps(payload),
                headers={"Content-Type": "application/json"},
                timeout=10
            )
        except:
            pass

        time.sleep(15)


# ---------- PROMPT ----------
def prompt(username, ip):
    return f"┌──({username}@node-{ip})-[~/chat]\n└─$ "


# ---------- SHOW ----------
def show_message(data):
    print(
        f"{data['timestamp']} "
        f"{data['username']} "
        f"({data.get('ip','unknown')}) > "
        f"{data['message']}"
    )


# ---------- RECEIVER (FIXED + STABLE) ----------
def receiver():
    while True:
        try:
            with requests.get(STREAM_URL, stream=True, timeout=30) as r:
                for line in r.iter_lines():
                    if not line:
                        continue

                    try:
                        msg = json.loads(line.decode())

                        if "message" not in msg:
                            continue

                        try:
                            data = json.loads(msg["message"])
                        except:
                            continue

                        if data.get("type") == "chat":
                            show_message(data)

                    except:
                        continue

        except Exception:
            time.sleep(3)


# ---------- MAIN ----------
def main():
    user_id = generate_id()
    username = f"Anonymous#{user_id}"
    ip = get_public_ip()

    print(f"connected as {username} [{ip}]")

    threading.Thread(target=receiver, daemon=True).start()
    threading.Thread(target=heartbeat, args=(username, ip), daemon=True).start()

    while True:
        try:
            msg = input(prompt(username, ip))

            if not msg.strip():
                continue

            send_message(username, ip, msg)

        except KeyboardInterrupt:
            print("\n[!] session closed")
            break


if __name__ == "__main__":
    main()