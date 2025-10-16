from tests.conftest import login
from models import ToolType, ToolUnit, Category, User
from database import db


def test_employee_can_view_my_tools(client, app):
    """Prueba que un empleado puede ver las herramientas que tiene asignadas."""
    login(client, 'employee@test.com', 'password_employee')

    with app.app_context():
        cat = Category(name="Category for Units")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Tool for Units", code="UNIT-001", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        employee = User.query.filter_by(email='employee@test.com').first()
        unit = ToolUnit(tool_type_id=tt.id, state='en uso', assigned_to_id=employee.id)
        db.session.add(unit)
        db.session.commit()

    response = client.get('/my')
    assert response.status_code == 200
    assert b"Mis Herramientas" in response.data
    assert b"Tool for Units" in response.data


def test_admin_can_change_unit_state(client, app):
    """Prueba que un admin puede cambiar el estado de una unidad."""
    login(client, 'admin@test.com', 'password_admin')

    unit_id = None
    tool_type_id = None
    with app.app_context():
        cat = Category(name="Temp Cat for State Change")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Temp Tool State", code="TEMP-STATE", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        unit = ToolUnit(tool_type_id=tt.id, state='disponible')
        db.session.add(unit)
        db.session.commit()
        unit_id = unit.id
        tool_type_id = unit.tool_type_id

    response = client.post(f'/units/{unit_id}/update/{tool_type_id}', data={
        'state': 'en mantenimiento'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Se actualiz\xc3\xb3 el estado de la unidad" in response.data

    with app.app_context():
        updated_unit = db.session.get(ToolUnit, unit_id)
        assert updated_unit.state == 'en mantenimiento'


def test_employee_can_report_damaged_tool(client, app):
    """Prueba que un empleado puede reportar una herramienta asignada como dañada."""
    login(client, 'employee@test.com', 'password_employee')

    unit_id = None
    with app.app_context():
        cat = Category(name="Category for Damage Report")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Tool for Damage", code="DMG-001", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        employee = User.query.filter_by(email='employee@test.com').first()
        unit_to_damage = ToolUnit(tool_type_id=tt.id, state='en uso', assigned_to_id=employee.id)
        db.session.add(unit_to_damage)
        db.session.commit()
        unit_id = unit_to_damage.id

    response = client.post(f'/{unit_id}/report-damaged', follow_redirects=True)

    assert response.status_code == 200
    assert b"Herramienta reportada como da\xc3\xb1ada." in response.data

    with app.app_context():
        damaged_unit = db.session.get(ToolUnit, unit_id)
        assert damaged_unit.state == 'dañada'
        assert damaged_unit.assigned_to_id is None


def test_employee_can_report_lost_tool(client, app):
    """Prueba que un empleado puede reportar una herramienta asignada como perdida."""
    login(client, 'employee@test.com', 'password_employee')

    unit_id = None
    with app.app_context():
        cat = Category(name="Category for Lost Report")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Tool for Lost", code="LST-001", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        employee = User.query.filter_by(email='employee@test.com').first()
        unit_to_lose = ToolUnit(tool_type_id=tt.id, state='en uso', assigned_to_id=employee.id)
        db.session.add(unit_to_lose)
        db.session.commit()
        unit_id = unit_to_lose.id

    response = client.post(f'/{unit_id}/report-lost', follow_redirects=True)

    assert response.status_code == 200
    assert b"Herramienta reportada como perdida o robada." in response.data

    with app.app_context():
        lost_unit = db.session.get(ToolUnit, unit_id)
        assert lost_unit.state == 'perdida/robada'
        assert lost_unit.assigned_to_id is None
