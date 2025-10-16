from tests.conftest import login
from models import Category, ToolType, ToolUnit, User
from database import db


def test_tool_type_permissions(client, app):
    """Verifica los permisos de visualización y gestión para diferentes roles."""
    login(client, 'employee@test.com', 'password_employee')
    response = client.get('/tools/')
    assert response.status_code == 200
    assert b"Inventario de Herramientas" in response.data
    assert b"Gesti\xc3\xb3n de Herramientas" not in response.data

    res_create = client.post('/tools/create', data={'name': 'Tool from Employee'}, follow_redirects=True)
    assert res_create.status_code == 403
    client.get('/logout')

    login(client, 'admin@test.com', 'password_admin')
    response = client.get('/tools/')
    assert response.status_code == 200
    assert b"Gesti\xc3\xb3n de Herramientas" in response.data


def test_admin_can_create_tool_type_with_units(client, app):
    """Prueba que un admin puede crear un tipo de herramienta y sus unidades iniciales."""
    login(client, 'admin@test.com', 'password_admin')

    category_id = None
    with app.app_context():
        cat = Category(name='Category For Create')
        db.session.add(cat)
        db.session.commit()
        category_id = cat.id

    response = client.post('/tools/create', data={
        'code': 'DRILL-CREATE',
        'name': 'Test Drill Create',
        'description': 'A powerful drill',
        'category_id': category_id,
        'cuantity': 5
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Herramienta creada correctamente." in response.data
    assert b"Test Drill Create" in response.data

    with app.app_context():
        tool_type = ToolType.query.filter_by(code='DRILL-CREATE').first()
        assert tool_type is not None
        units = ToolUnit.query.filter_by(tool_type_id=tool_type.id).all()
        assert len(units) == 5
        assert all(unit.state == 'disponible' for unit in units)


def test_admin_can_edit_tool_type(client, app):
    """Prueba que un admin puede editar un tipo de herramienta."""
    login(client, 'admin@test.com', 'password_admin')

    tool_type_id = None
    new_category_id = None
    with app.app_context():
        cat1 = Category(name="Category Before Edit")
        db.session.add(cat1)
        db.session.commit()

        tool_type = ToolType(code='DRILL-EDIT', name='Drill Before Edit', category_id=cat1.id)
        db.session.add(tool_type)
        db.session.commit()
        tool_type_id = tool_type.id

        new_category = Category(name="Category After Edit")
        db.session.add(new_category)
        db.session.commit()
        new_category_id = new_category.id

    response = client.post(f'/tools/{tool_type_id}/edit', data={
        'code': 'DRILL-AFTER-EDIT',
        'name': 'Drill After Edit',
        'description': 'An edited drill description',
        'category_id': new_category_id
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Herramienta actualizada correctamente." in response.data
    assert b"Drill After Edit" in response.data

    with app.app_context():
        edited_tool = db.session.get(ToolType, tool_type_id)
        assert edited_tool.code == 'DRILL-AFTER-EDIT'
        assert edited_tool.name == 'Drill After Edit'
        assert edited_tool.category.name == 'Category After Edit'


def test_delete_tool_type_fails_if_units_in_use(client, app):
    """Prueba que no se puede eliminar un tipo de herramienta si tiene unidades en uso."""
    login(client, 'admin@test.com', 'password_admin')

    tool_type_id = None
    unit_in_use_id = None
    with app.app_context():
        cat = Category(name="Category Delete Fail")
        db.session.add(cat)
        db.session.commit()

        tool_type = ToolType(code='DRILL-DEL-FAIL', name='Drill Delete Fail', category_id=cat.id)
        db.session.add(tool_type)
        db.session.commit()
        tool_type_id = tool_type.id

        employee = User.query.filter_by(email='employee@test.com').first()
        unit_in_use = ToolUnit(tool_type_id=tool_type.id,
                               state='en uso', assigned_to_id=employee.id)
        db.session.add(unit_in_use)
        db.session.commit()
        unit_in_use_id = unit_in_use.id

    response = client.post(f'/tools/{tool_type_id}/delete', follow_redirects=True)

    assert response.status_code == 200
    assert b'No se puede eliminar' in response.data
    assert b'porque tiene' in response.data
    assert b'en uso' in response.data

    with app.app_context():
        assert db.session.get(ToolType, tool_type_id) is not None
        assert db.session.get(ToolUnit, unit_in_use_id) is not None


def test_admin_can_delete_tool_type(client, app):
    """Prueba que un admin puede eliminar un tipo de herramienta si no hay unidades en uso."""
    login(client, 'admin@test.com', 'password_admin')

    tool_type_id = None
    with app.app_context():
        cat = Category(name="Category Delete Success")
        db.session.add(cat)
        db.session.commit()

        tool_type = ToolType(code='DRILL-DEL-SUCCESS', name='Drill Delete Success', category_id=cat.id)
        db.session.add(tool_type)
        db.session.commit()
        tool_type_id = tool_type.id

        unit = ToolUnit(tool_type_id=tool_type.id, state='disponible')
        db.session.add(unit)
        db.session.commit()

    response = client.post(f'/tools/{tool_type_id}/delete', follow_redirects=True)

    assert response.status_code == 200
    assert b'eliminadas correctamente' in response.data

    with app.app_context():
        assert db.session.get(ToolType, tool_type_id) is None
        assert ToolUnit.query.filter_by(tool_type_id=tool_type_id).count() == 0
