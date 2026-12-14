# Flask – Blueprints & Application Factory

## 1. Blueprints

### What is a Blueprint?
- A Blueprint is a way to organize Flask routes into separate, reusable modules.
- It helps divide a large application into smaller components.
- Instead of writing every route inside `app.py`, we can group related routes together.

### Why use Blueprints?
- Better code organization.
- Separates different application features.
- Makes applications easier to maintain.
- Allows code reuse.
- Supports team development.

### Creating a Blueprint

```python
from flask import Blueprint, jsonify

student_bp = Blueprint("students", __name__)

@student_bp.route("/", methods=["GET"])
def get_students():
    return jsonify({"message": "All students"})

@student_bp.route("/add", methods=["POST"])
def add_student():
    return jsonify({"message": "Student added"})
```

### Registering a Blueprint

Inside `app.py`:

```python
from flask import Flask
from students import student_bp

app = Flask(__name__)

app.register_blueprint(student_bp, url_prefix="/students")
```

### Understanding `url_prefix`

The `url_prefix` adds a common prefix to every route in the Blueprint.

For example:

- `/` becomes `/students/`
- `/add` becomes `/students/add`

---

## 2. Application Factory Pattern

### What is an Application Factory?

An Application Factory is a function that creates and returns a Flask application instance.

Instead of creating the Flask application directly in `app.py`, we create it inside a function, usually named `create_app()`.

### Why use it?
- Makes applications easier to test.
- Supports multiple application configurations.
- Improves modularity.
- Avoids tightly coupling application components.
- Makes large projects easier to maintain.

### Basic implementation

```python
from flask import Flask

def create_app():
    app = Flask(__name__)

    @app.route("/")
    def hello():
        return "Hello Flask!"

    return app
```

### Running the application

Use:

```bash
flask --app "app:create_app" run --debug
```

Flask calls `create_app()` to create the application.

---

## 3. Combining Blueprints and App Factory

This is the common structure used in modular Flask applications.

### Project structure

```text
flask_project/
│
├── app/
│   ├── __init__.py
│   └── students.py
│
└── run.py
```

### File 1: app/students.py

```python
from flask import Blueprint, jsonify

student_bp = Blueprint("students", __name__)

@student_bp.route("/", methods=["GET"])
def get_students():
    return jsonify({"message": "Student list"})

@student_bp.route("/add", methods=["POST"])
def add_student():
    return jsonify({"message": "Student added"}), 201
```

### File 2: app/__init__.py

```python
from flask import Flask

def create_app():
    app = Flask(__name__)

    from app.students import student_bp

    app.register_blueprint(
        student_bp,
        url_prefix="/students"
    )

    return app
```

### File 3: run.py

```python
from app import create_app

app = create_app()
```

Run:

```bash
flask --app run run --debug
```

---

## 4. Important Differences

| Blueprints | Application Factory |
|---|---|
| Organizes routes into modules | Creates the Flask application |
| Helps structure application features | Controls application initialization |
| Registered using `register_blueprint()` | Usually implemented using `create_app()` |
| Can be reused across applications | Allows multiple app instances |

## 5. Important Terms

- **Blueprint:** A collection of routes and related functionality.
- **Registration:** Connecting a Blueprint to a Flask application.
- **URL Prefix:** A common URL path added to Blueprint routes.
- **Application Instance:** The actual Flask application object.
- **Factory Function:** A function that creates and returns an application.
- **Configuration:** Settings that control application behavior.

## 6. Quick Revision

1. Blueprints help organize a Flask application into smaller modules.
2. A Blueprint does not work independently; it must be registered with an application.
3. `url_prefix` defines a common URL prefix for Blueprint routes.
4. `create_app()` creates and returns a Flask application instance.
5. Application Factory makes testing and configuration easier.
6. Blueprints and Application Factory are commonly used together in larger Flask projects.

**Remember:** Blueprints organize the application; the Application Factory creates and configures it.