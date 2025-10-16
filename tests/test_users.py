from tests.conftest import login
from models import User
from database import db


def test_users_list_permissions(client):
    """
    Verifica que un admin puede ver la lista de usuarios y un empleado no.
    """
    login(client, 'admin@test.com', 'password_admin')
    response = client.get('/users')
    assert response.status_code == 200
    assert b"Gesti\xc3\xb3n de Usuarios" in response.data
    assert b"admin@test.com" in response.data
    client.get('/logout')

    login(client, 'employee@test.com', 'password_employee')
    response = client.get('/users')
    assert response.status_code == 403


def test_admin_can_create_user(client, app):
    """Prueba que un admin puede crear un nuevo usuario."""
    login(client, 'admin@test.com', 'password_admin')
    response = client.post('/users/create', data={
        'name': 'New Test User',
        'email': 'new.user@test.com',
        'role': 'empleado'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Usuario creado correctamente." in response.data
    assert b"new.user@test.com" in response.data

    with app.app_context():
        user = User.query.filter_by(email='new.user@test.com').first()
        assert user is not None
        assert user.name == 'New Test User'


def test_create_user_with_duplicate_email_fails(client):
    """Intenta crear un usuario con un email que ya existe y verifica el error."""
    login(client, 'admin@test.com', 'password_admin')
    response = client.post('/users/create', data={
        'name': 'Another User',
        'email': 'admin@test.com',
        'role': 'empleado'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"El correo ya est\xc3\xa1 registrado." in response.data


def test_admin_can_edit_user(client, app):
    """Prueba que un admin puede actualizar los datos de un usuario."""
    login(client, 'admin@test.com', 'password_admin')

    with app.app_context():
        user_to_edit = User.query.filter_by(email='employee@test.com').first()
        user_id = user_to_edit.id

    response = client.post(f'/users/{user_id}/edit', data={
        'name': 'Edited Employee Name',
        'email': 'edited.employee@test.com',
        'role': 'almacenista'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Usuario actualizado correctamente." in response.data
    assert b"Edited Employee Name" in response.data
    assert b"almacenista" in response.data

    with app.app_context():
        edited_user = db.session.get(User, user_id)
        assert edited_user.email == 'edited.employee@test.com'
        assert edited_user.role == 'almacenista'


def test_admin_can_delete_user(client, app):
    """Prueba que un admin puede eliminar un usuario."""
    login(client, 'admin@test.com', 'password_admin')

    with app.app_context():
        user_to_delete = User(name="ToDelete", email="todelete@test.com", role="empleado")
        db.session.add(user_to_delete)
        db.session.commit()
        user_id = user_to_delete.id

    response = client.post(f'/users/{user_id}/delete', follow_redirects=True)

    assert response.status_code == 200
    assert b"Usuario eliminado correctamente." in response.data
    assert b"todelete@test.com" not in response.data

    with app.app_context():
        deleted_user = db.session.get(User, user_id)
        assert deleted_user is None


def test_employee_cannot_create_or_edit_user(client):
    """Verifica que un empleado no puede realizar acciones de creación o edición."""
    login(client, 'employee@test.com', 'password_employee')

    response_create = client.post('/users/create', data={}, follow_redirects=False)
    assert response_create.status_code == 302

    response_edit = client.post('/users/1/edit', data={}, follow_redirects=False)
    assert response_edit.status_code == 302

    response_delete = client.post('/users/1/delete', follow_redirects=False)
    assert response_delete.status_code == 302
