import httpx


def send_expo_push(token: str, title: str, body: str, data: dict | None = None) -> bool:
    response = httpx.post("https://exp.host/--/api/v2/push/send", json={"to": token, "title": title, "body": body, "data": data or {}}, timeout=10)
    return response.status_code < 300 and response.json().get("data", {}).get("status") != "error"
