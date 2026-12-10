# Blueprints & App Factory 

## Blueprints

A Blueprint is a way to group related routes and functionality into separate modules.

### Why use Blueprints?
- Keeps code modular and organized
- Makes large applications easier to maintain
- Allows different team members to work on separate modules
- Supports code reuse

### Example

```python
from flask import Blueprint

lot_bp = Blueprint("lots", __name__)

@lot_bp.route("/lots")
def get_lots():
    return {"message": "Lots API"}
```

Register the Blueprint:

```python
app.register_blueprint(lot_bp)
```

## App Factory Pattern

The App Factory Pattern creates a Flask application using a function instead of a global app object.

### Why use the App Factory?
- Better project structure
- Easier testing
- Supports different configurations
- Avoids circular imports
- Scales well for larger projects

### Example

```python
from flask import Flask

def create_app():
    app = Flask(__name__)
    
    @app.route("/")
    def home():
        return {"message": "Traceability API"}

    return app
```

## Using Blueprints with App Factory

Blueprint file:

```python
from flask import Blueprint

lot_bp = Blueprint("lots", __name__)

@lot_bp.route("/lots")
def get_lots():
    return {"status": "success"}
```

App factory file:

```python
from flask import Flask
from api.lots import lot_bp

def create_app():
    app = Flask(__name__)

    app.register_blueprint(lot_bp)

    return app
```

## Benefits

### Blueprints
- Modular routes
- Cleaner codebase
- Easier maintenance
- Better team collaboration

### App Factory
- Flexible configuration
- Easier testing
- Improved scalability
- Cleaner application setup
