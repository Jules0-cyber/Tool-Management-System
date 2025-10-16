from tests.conftest import login


def test_login_page_loads(client):
    """Verifica que la página /login se carga correctamente (devuelve un código 200)."""
    response = client.get('/login')
    assert response.status_code == 200
    assert b"Iniciar sesi\xc3\xb3n" in response.data


def test_successful_admin_login(client):
    """Prueba que un usuario con rol `admin` puede iniciar sesión y acceder a rutas de admin."""
    response = login(client, 'admin@test.com', 'password_admin')
    assert response.status_code == 200
    assert b"Bienvenido, Test" in response.data

    response_users = client.get('/users')
    assert response_users.status_code == 200
    assert b"Gesti\xc3\xb3n de Usuarios" in response_users.data


def test_successful_employee_login(client):
    """Prueba que un usuario con rol `empleado` puede iniciar sesión y acceder a sus rutas."""
    response = login(client, 'employee@test.com', 'password_employee')
    assert response.status_code == 200
    assert b"Bienvenido, Test" in response.data

    response_my_tools = client.get('/my')
    assert response_my_tools.status_code == 200

    assert b"Mis Herramientas Asignadas" in response_my_tools.data


def test_login_with_wrong_password(client):
    """Intenta iniciar sesión con una contraseña incorrecta y verifica que se muestra un mensaje de error."""
    response = login(client, 'admin@test.com', 'wrongpassword')
    assert response.status_code == 200
    assert b"Credenciales inv\xc3\xa1lidas." in response.data


def test_login_with_nonexistent_user(client):
    """Intenta iniciar sesión con un email que no existe y comprueba el error."""
    response = login(client, 'nonexistent@user.com', 'password')
    assert response.status_code == 200
    assert b"Credenciales inv\xc3\xa1lidas." in response.data


def test_logout(client):
    """Inicia sesión y luego cierra la sesión, verificando que el usuario es redirigido al login."""
    login(client, 'admin@test.com', 'password_admin')
    response = client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b"Sesi\xc3\xb3n cerrada." in response.data
    assert b"Iniciar sesi\xc3\xb3n" in response.data


def test_access_protected_route_unauthenticated(client):
    """Intenta acceder a una ruta protegida sin haber iniciado sesión y verifica que es redirigido a /login."""
    response = client.get('/users', follow_redirects=True)
    assert response.status_code == 200
    assert b"Debe iniciar sesi\xc3\xb3n para acceder a esta p\xc3\xa1gina." in response.data


def test_login_and_create_password_flow(client):
    """Prueba el flujo para un usuario que inicia sesión por primera vez sin contraseña."""
    response = login(client, 'nopass@test.com', '')
    assert response.status_code == 200
    assert b"Acceso temporal. Por favor crea tu contrase\xc3\xb1a." in response.data
    assert b"Guardar contrase\xc3\xb1a" in response.data

    response = client.post('/create-password', data={
        'password': 'new_password',
        'confirm': 'new_password'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Contrase\xc3\xb1a creada correctamente." in response.data

    client.get('/logout', follow_redirects=True)
    response = login(client, 'nopass@test.com', 'new_password')
    assert response.status_code == 200
    assert b"Bienvenido, No" in response.data
