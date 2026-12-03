## Generators

### What is it?
A generator is a function that uses `yield` to produce values one at a time.

### Why use it?
- Memory efficient
- Useful for large datasets
- Supports lazy evaluation

### Example

```python
def numbers():
    yield 1
    yield 2
    yield 3
```

### Real-time Use Cases
- Reading large files
- Processing logs
- Data streaming

---

## Requests Library

### What is it?
The `requests` library is used to send HTTP requests and interact with APIs.

### Why use it?
- Fetch data from websites
- Work with REST APIs
- Send and receive data

### Example

```python
import requests

response = requests.get("https://api.example.com")
print(response.status_code)
```

### Common Methods
- GET → Retrieve data
- POST → Send data
- PUT → Update data
- DELETE → Remove data

### Real-time Use Cases
- Weather apps
- Payment systems
- Inventory management
- External API integration

---

## Key Learning

- Generators use `yield` and generate values on demand.
- Requests simplifies API communication using HTTP methods.
- Both are widely used in real-world Python applications.