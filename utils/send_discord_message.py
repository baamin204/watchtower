import requests
from config import config


def send_discord_message(message):
    url = (config().get("WEBHOOK_URL") or "").strip()

    # No real webhook configured -> stay quiet instead of failing every call.
    if not url or "example.com" in url or url.startswith("YOUR"):
        return

    data = {"content": message}
    try:
        response = requests.post(url, json=data, timeout=15)

        if response.status_code not in (200, 204):
            print(f"Failed to send message. Status code: {response.status_code}")
    except Exception as exc:
        print(f"Failed to send message: {exc}")
