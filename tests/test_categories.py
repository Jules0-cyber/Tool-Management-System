from tests.conftest import login
from models import Category
from database import db


def test_category_permissions(client):
    """Verifica que un admin puede gestionar categorías y un empleado no."""
    login(client, 'employee@test.com', 'password_employee')
    res_create = client.post('/categories/create', data={'name': 'From Employee'}, follow_redirects=True)
    assert res_create.status_code == 403

    res_edit = client.post('/categories/1/edit', data={'name': 'Edited by Employee'}, follow_redirects=True)
    assert res_edit.status_code == 403

    res_delete = client.post('/categories/1/delete', follow_redirects=True)
    assert res_delete.status_code == 403
    client.get('/logout')


def test_admin_can_create_category(client, app):
    """Prueba que un admin puede crear una nueva categoría."""
    login(client, 'admin@test.com', 'password_admin')
    response = client.post('/categories/create', data={
        'name': 'Test Category',
        'description': 'A category for testing'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Categor\xc3\xada creada correctamente." in response.data
    assert b"Test Category" in response.data

    with app.app_context():
        cat = Category.query.filter_by(name='Test Category').first()
        assert cat is not None
        assert cat.description == 'A category for testing'


def test_admin_can_edit_category(client, app):
    """Prueba que un admin puede editar una categoría existente."""
    login(client, 'admin@test.com', 'password_admin')

    cat_id = None
    with app.app_context():
        cat_to_edit = Category(name="Category To Edit", description="Initial Desc")
        db.session.add(cat_to_edit)
        db.session.commit()
        cat_id = cat_to_edit.id

    response = client.post(f'/categories/{cat_id}/edit', data={
        'name': 'Edited Category Name',
        'description': 'An edited description'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Categor\xc3\xada actualizada correctamente." in response.data
    assert b"Edited Category Name" in response.data

    with app.app_context():
        edited_cat = db.session.get(Category, cat_id)
        assert edited_cat.name == 'Edited Category Name'
        assert edited_cat.description == 'An edited description'


def test_admin_can_delete_category(client, app):
    """Prueba que un admin puede eliminar una categoría."""
    login(client, 'admin@test.com', 'password_admin')

    cat_id = None
    with app.app_context():
        cat_to_delete = Category(name="Category To Delete")
        db.session.add(cat_to_delete)
        db.session.commit()
        cat_id = cat_to_delete.id

    response = client.post(f'/categories/{cat_id}/delete', follow_redirects=True)

    assert response.status_code == 200
    assert b"Categor\xc3\xada eliminada correctamente." in response.data
    assert b"Category To Delete" not in response.data

    with app.app_context():
        deleted_cat = db.session.get(Category, cat_id)
        assert deleted_cat is None
