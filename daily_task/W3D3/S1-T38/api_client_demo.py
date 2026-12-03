"""W3D3 - S1-T38 (Part 4): Call a public JSON API with requests and handle errors."""

import requests


def fetch_post_summary(post_id: int, timeout: float = 5.0) -> dict | None:
    """Fetch a post from JSONPlaceholder and return selected fields."""
    url = f"https://jsonplaceholder.typicode.com/posts/{post_id}"
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        return {
            "id": data.get("id"),
            "userId": data.get("userId"),
            "title": data.get("title"),
        }
    except requests.exceptions.Timeout:
        print(f"[Timeout] Request timed out after {timeout}s for {url}")
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        print(f"[HTTP {status}] Failed request for {url}")
    except requests.exceptions.RequestException as exc:
        print(f"[Network Error] Could not reach {url}: {exc}")
    except ValueError:
        print(f"[Parse Error] Invalid JSON received from {url}")
    return None


if __name__ == "__main__":
    print("Valid post fetch:")
    summary = fetch_post_summary(1)
    if summary:
        print(f"  ID: {summary['id']} | User: {summary['userId']} | Title: {summary['title']}")

    print("\nError handling test (non-existent post 999999):")
    missing = fetch_post_summary(999999)
    print("  Result:", missing)