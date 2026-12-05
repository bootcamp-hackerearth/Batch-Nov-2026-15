# HTTP GET and POST requests with timeout and status code checks
import requests

try:
    get_res = requests.get("https://httpbin.org/get", params={"lot": "LOT-001"}, timeout=5)
    print("GET status:", get_res.status_code, "| Args:", get_res.json()["args"])

    post_res = requests.post(
        "https://httpbin.org/post",
        json={"lot_id": "LOT-001", "status": "released"},
        timeout=5,
    )
    print("POST status:", post_res.status_code, "| Sent:", post_res.json()["json"])
except requests.RequestException as err:
    print("Network check skipped:", err)