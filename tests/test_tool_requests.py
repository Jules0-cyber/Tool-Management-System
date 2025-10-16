from tests.conftest import login
from models import ToolType, ToolUnit, Category, User, ToolRequest, ToolRequestDetail
from database import db


def test_employee_can_create_tool_request(client, app):
    """Prueba que un empleado puede solicitar un tipo de herramienta."""
    login(client, 'employee@test.com', 'password_employee')

    tool_type_id = None
    with app.app_context():
        cat = Category(name="Request Category Create")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Requestable Tool Create", code="REQ-CREATE", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        tool_type_id = tt.id

    response = client.post('/requests/create', data={
        'tool_type_id': tool_type_id,
        'quantity': 1
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Solicitud enviada correctamente." in response.data

    with app.app_context():
        req = ToolRequest.query.order_by(ToolRequest.id.desc()).first()
        assert req is not None
        assert req.status == 'pendiente'
        assert req.details[0].tool_type.name == "Requestable Tool Create"


def test_admin_can_view_and_approve_request(client, app):
    """Prueba que un admin puede ver una solicitud pendiente y aprobarla."""
    with app.app_context():
        cat = Category(name="Approve Test Category")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Approvable Tool", code="APP-001", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        unit = ToolUnit(tool_type_id=tt.id, state='disponible')
        db.session.add(unit)
        employee = User.query.filter_by(email='employee@test.com').first()
        req = ToolRequest(employee_id=employee.id, status='pendiente')
        db.session.add(req)
        db.session.commit()
        detail = ToolRequestDetail(request_id=req.id, tool_type_id=tt.id, quantity=1)
        db.session.add(detail)
        db.session.commit()

        req_id = req.id
        unit_id = unit.id
        employee_id = employee.id

    login(client, 'admin@test.com', 'password_admin')
    response = client.post(f'/requests/{req_id}/approve', follow_redirects=True)

    assert response.status_code == 200
    assert b"Solicitud aprobada y herramientas asignadas." in response.data

    with app.app_context():
        approved_req = db.session.get(ToolRequest, req_id)
        assert approved_req.status == 'aprobada'
        assigned_unit = db.session.get(ToolUnit, unit_id)
        assert assigned_unit.state == 'en uso'
        assert assigned_unit.assigned_to_id == employee_id


def test_admin_can_reject_request(client, app):
    """Prueba que un admin puede rechazar una solicitud pendiente."""
    with app.app_context():
        cat = Category(name="Reject Test Category")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Rejectable Tool", code="REJ-001", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        employee = User.query.filter_by(email='employee@test.com').first()
        req = ToolRequest(employee_id=employee.id, status='pendiente')
        db.session.add(req)
        db.session.commit()
        req_id = req.id

    login(client, 'admin@test.com', 'password_admin')
    response = client.post(f'/requests/{req_id}/reject', follow_redirects=True)

    assert response.status_code == 200
    assert b"Solicitud rechazada." in response.data

    with app.app_context():
        rejected_req = db.session.get(ToolRequest, req_id)
        assert rejected_req.status == 'rechazada'


def test_employee_can_request_return(client, app):
    """Prueba que un empleado puede iniciar el proceso de devolución de una herramienta."""
    unit_id = None
    with app.app_context():
        employee = User.query.filter_by(email='employee@test.com').first()
        cat = Category(name="Return Test Category")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Returnable Tool", code="RET-001", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        unit_to_return = ToolUnit(tool_type_id=tt.id, state='en uso', assigned_to_id=employee.id)
        db.session.add(unit_to_return)
        db.session.commit()
        unit_id = unit_to_return.id

    login(client, 'employee@test.com', 'password_employee')
    response = client.post(f'/requests/return/{unit_id}', follow_redirects=True)

    assert response.status_code == 200
    assert b"Solicitud de devoluci\xc3\xb3n enviada." in response.data

    with app.app_context():
        returned_unit = db.session.get(ToolUnit, unit_id)
        assert returned_unit.state == 'devuelta'
        return_request = ToolRequest.query.filter_by(type='devolucion', status='pendiente').order_by(ToolRequest.id.desc()).first()
        assert return_request is not None


def test_admin_can_confirm_return(client, app):
    """Prueba que un admin puede confirmar la devolución de una herramienta."""
    req_id = None
    unit_id = None
    with app.app_context():
        employee = User.query.filter_by(email='employee@test.com').first()
        cat = Category(name="Confirm Return Category")
        db.session.add(cat)
        db.session.commit()
        tt = ToolType(name="Confirmable Tool", code="CONF-001", category_id=cat.id)
        db.session.add(tt)
        db.session.commit()
        unit = ToolUnit(tool_type_id=tt.id, state='devuelta', assigned_to_id=employee.id)
        db.session.add(unit)
        db.session.commit()
        req = ToolRequest(employee_id=employee.id, type='devolucion', status='pendiente')
        db.session.add(req)
        db.session.commit()
        detail = ToolRequestDetail(request_id=req.id, tool_type_id=tt.id, quantity=1)
        db.session.add(detail)
        db.session.commit()
        req_id = req.id
        unit_id = unit.id

    login(client, 'admin@test.com', 'password_admin')
    response = client.post(f'/requests/{req_id}/confirm-return', follow_redirects=True)

    assert response.status_code == 200
    assert b"Devoluci\xc3\xb3n confirmada." in response.data

    with app.app_context():
        confirmed_req = db.session.get(ToolRequest, req_id)
        assert confirmed_req.status == 'aprobada'
        unit = db.session.get(ToolUnit, unit_id)
        assert unit.state == 'disponible'
        assert unit.assigned_to_id is None
