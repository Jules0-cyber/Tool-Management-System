import pytest
from main import app as flask_app
from database import db
from models import User
from werkzeug.security import generate_password_hash
import os
import sys

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture(scope='session')
def app():
    """Instancia de la aplicación Flask para toda la sesión de pruebas."""
    flask_app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test_secret_key"
    })

    with flask_app.app_context():
        db.create_all()

        hashed_pw_admin = generate_password_hash("password_admin")
        admin = User(name="Test Admin", email="admin@test.com", password=hashed_pw_admin, role="admin")

        hashed_pw_employee = generate_password_hash("password_employee")
        employee = User(name="Test Employee", email="employee@test.com", password=hashed_pw_employee, role="empleado")

        user_no_password = User(name="No Password User", email="nopass@test.com", role="empleado", password=None)

        db.session.add(admin)
        db.session.add(employee)
        db.session.add(user_no_password)
        db.session.commit()

    yield flask_app

    with flask_app.app_context():
        db.drop_all()


@pytest.fixture()
def client(app):
    """Un cliente de pruebas para la aplicación."""
    return app.test_client()


@pytest.fixture()
def runner(app):
    """Un runner para ejecutar comandos CLI de la app."""
    return app.test_cli_runner()


@pytest.fixture(autouse=True)
def _db(app):
    """
    Fixture para asegurar que la base de datos se limpie después de cada prueba,
    excepto los datos iniciales creados en el fixture 'app'.
    """
    with app.app_context():
        yield db
        db.session.rollback()


def login(client, email, password):
    """Función helper para iniciar sesión."""
    return client.post('/login', data=dict(
        email=email,
        password=password
    ), follow_redirects=True)
