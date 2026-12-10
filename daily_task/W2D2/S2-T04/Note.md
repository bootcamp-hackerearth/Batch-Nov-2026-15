S2-T04 – Blueprints & the App Factory
Sprint: 2
Day: W4D2 (Day 17)
Project: MFG-CP-03

1. What is a Flask Blueprint?
A Blueprint is used to organize related routes in a Flask application.

For example, in MFG-CP-03, we can create separate Blueprints for:
- Lots
- Production Orders
- Traceability
- Health Checks
Why do we use Blueprints?
- To keep code organized.
- To make the application easier to maintain.
- To separate different features.
- To support teamwork.
2. What is an Application Factory?
Application Factory is a design pattern in Flask where the application is created inside a function, usually called create_app().

Example:
from flask import Flaskdef create_app():    app = Flask(__name__)    return app



Why do we use it?
- To create the Flask application in one place.
- To register Blueprints.
- To support different configurations.
- To make testing easier.
3. Important Terms
- Flask: Python web framework.
- Blueprint: Groups related routes.
- Route: URL that handles a request.
- View Function: Function executed when a route is accessed.
- create_app(): Function that creates the Flask application.
- register_blueprint(): Registers a Blueprint with the Flask application.
4. How It Is Used in MFG-CP-03
In our manufacturing traceability project:
- Lots Blueprint handles material lot operations.
- Production Orders Blueprint handles production orders.
- Traceability Blueprint handles backward and forward tracking.
- Health Blueprint checks whether the application is running.
5. How They Work Together
1. The Application Factory creates the Flask application.
2. The application registers the required Blueprints.
3. A user sends an HTTP request.
4. Flask finds the matching route.
5. The route's view function processes the request.
6. Flask returns a response.
6. Difference Between Blueprint and Application Factory
- Blueprint: Organizes related routes.
- Application Factory: Creates and configures the Flask application.
7. Key Learning Points
1. Blueprints help organize large Flask applications.
2. Each Blueprint can manage a specific feature.
3. Application Factory creates the Flask application using create_app().
4. Blueprints must be registered with the application.
5. Both concepts help make MFG-CP-03 modular and maintainable.