# Generators & Requests Library

## 1. Generators

### What are Generators?
Generators are special Python functions that return values one at a time instead of storing all values in memory.

### Key Concepts
- `yield`: Returns a value and pauses the function.
- `next()`: Gets the next value from a generator.
- `iter()`: Creates an iterator.
- Generators are memory-efficient.
- Generator functions resume from where they stopped.

### Example

```python
def numbers():
    yield 1
    yield 2
    yield 3

for num in numbers():
    print(num)
```

**Output:**
```text
1
2
3
```

### Generator vs Normal Function

| Normal Function | Generator |
|---|---|
| Uses `return` | Uses `yield` |
| Returns a value | Produces values one at a time |
| Usually completes execution | Can pause and resume |
| May store a complete list | Memory efficient |

---

## 2. Requests Library

### What is Requests?
Requests is a Python library used to send HTTP requests and communicate with web servers and APIs.

### Installation

```bash
pip install requests
```

### Common HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve data |
| POST | Send new data |
| PUT | Update existing data |
| PATCH | Partially update data |
| DELETE | Delete data |

### Important Concepts
- `requests.get()` – Fetch data from a URL.
- `requests.post()` – Send data to a server.
- `response.status_code` – Check the HTTP status.
- `response.json()` – Convert JSON response into Python data.
- `response.text` – Read response as text.
- `response.headers` – Access response headers.
- `response.raise_for_status()` – Raise an error for unsuccessful HTTP responses.
- `timeout` – Prevent requests from waiting indefinitely.

### Example

```python
import requests

url = "https://jsonplaceholder.typicode.com/posts/1"

response = requests.get(url, timeout=10)

print("Status:", response.status_code)
print(response.json())
```

---

## 3. Important HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Internal Server Error |

---

## 4. Key Takeaways

- Generators produce values one at a time using `yield`.
- Generators help save memory when handling large amounts of data.
- Requests is used to communicate with APIs and web servers.
- GET retrieves data, while POST sends data.
- Always check status codes and handle request errors.
- Use timeouts to avoid waiting indefinitely.

## 5. Before Hands-on Practice

- Understand `yield`, `next()` and generator iteration.
- Understand the difference between generators and normal functions.
- Learn the basic HTTP methods.
- Practice sending GET and POST requests.
- Understand JSON responses and HTTP status codes.