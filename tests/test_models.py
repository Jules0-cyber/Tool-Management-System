from models import User, Category, ToolType, ToolUnit, ToolRequest, ToolRequestDetail, Movement
from werkzeug.security import check_password_hash


def test_create_user(app):
    """Crea una instancia del modelo User, la guarda y la recupera para verificar."""
    with app.app_context():
        from database import db
        user = User(name="Model Test User", email="model@test.com", password="hashed_password", role="empleado")
        db.session.add(user)
        db.session.commit()

        retrieved_user = User.query.filter_by(email="model@test.com").first()
        assert retrieved_user is not None
        assert retrieved_user.name == "Model Test User"
        assert retrieved_user.role == "empleado"


def test_password_hashing(app):
    """Verifica que la contraseña de un usuario nunca se guarda en texto plano."""
    with app.app_context():
        from database import db
        from werkzeug.security import generate_password_hash

        raw_password = "plain_text_password"
        hashed_password = generate_password_hash(raw_password)

        user = User(name="Hash Test", email="hash@test.com", password=hashed_password, role="empleado")
        db.session.add(user)
        db.session.commit()

        retrieved_user = User.query.filter_by(email="hash@test.com").first()
        assert retrieved_user.password != raw_password
        assert check_password_hash(retrieved_user.password, raw_password)


def test_create_category_and_tool_type(app):
    """Crea una Category, un ToolType, los asocia y verifica la relación."""
    with app.app_context():
        from database import db
        category = Category(name="Model Category", description="Test description")
        db.session.add(category)
        db.session.commit()

        tool_type = ToolType(code="MOD-001", name="Model Tool", category_id=category.id)
        db.session.add(tool_type)
        db.session.commit()

        retrieved_tool = ToolType.query.filter_by(code="MOD-001").first()
        assert retrieved_tool is not None
        assert retrieved_tool.category == category
        assert category.tool_types[0] == retrieved_tool


def test_create_tool_unit(app):
    """Crea una ToolUnit, la asocia a un ToolType y comprueba la relación."""
    with app.app_context():
        from database import db
        
        category = Category.query.filter_by(name="Model Category").first()
        if not category:
            category = Category(name="Model Category", description="Test description")
            db.session.add(category)
            db.session.commit()

        tool_type = ToolType.query.filter_by(code="MOD-001").first()
        if not tool_type:
            tool_type = ToolType(code="MOD-001", name="Model Tool", category_id=category.id)
            db.session.add(tool_type)
            db.session.commit()

        unit = ToolUnit(tool_type_id=tool_type.id, state="disponible")
        db.session.add(unit)
        db.session.commit()

        retrieved_unit = db.session.get(ToolUnit, unit.id)
        assert retrieved_unit is not None
        assert retrieved_unit.type == tool_type
        assert tool_type.units[0].state == "disponible"


def test_create_tool_request(app):
    """Crea una ToolRequest asociada a un User y un ToolType."""
    with app.app_context():
        from database import db
        employee = User.query.filter_by(email="employee@test.com").first()
        tool_type = ToolType.query.filter_by(code="MOD-001").first()

        request = ToolRequest(employee_id=employee.id)
        db.session.add(request)
        db.session.commit()

        detail = ToolRequestDetail(request_id=request.id, tool_type_id=tool_type.id, quantity=1)
        db.session.add(detail)
        db.session.commit()

        retrieved_request = db.session.get(ToolRequest, request.id)
        assert retrieved_request is not None
        assert retrieved_request.employee == employee
        assert retrieved_request.details[0].tool_type == tool_type
        assert retrieved_request.details[0].quantity == 1


def test_create_movement(app):
    """Crea un Movement y lo asocia a una ToolUnit y un User."""
    with app.app_context():
        from database import db
        admin = User.query.filter_by(email="admin@test.com").first()
        unit = ToolUnit.query.first()

        movement = Movement(action="test_action", user_id=admin.id, tool_unit_id=unit.id, description="Test movement")
        db.session.add(movement)
        db.session.commit()

        retrieved_movement = db.session.get(Movement, movement.id)
        assert retrieved_movement is not None
        assert retrieved_movement.user == admin
        assert retrieved_movement.tool_unit == unit
        assert retrieved_movement.action == "test_action"
