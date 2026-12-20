
import pytest

from main import create_app
from extensions import db


@pytest.fixture
def app():
    app = create_app("config.TestConfig")

    with app.app_context():
        # Start each test with a clean database
        db.drop_all()
        db.create_all()

        yield app

        # Clean up after each test
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
