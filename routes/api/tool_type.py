from flask import Blueprint, jsonify, request
from database import db
from models import ToolType, ToolUnit

api_tool_bp = Blueprint('api_tool_type', __name__, url_prefix='/api/tools')


@api_tool_bp.route('', methods=['GET'])
def get_tools():
    tools = ToolType.query.all()
    data = []
    for t in tools:
        data.append({
            "id": t.id,
            "code": t.code,
            "name": t.name,
            "description": t.description,
            "category_id": t.category_id,
            "stock_max": t.stock_max,
            "available_units": len([u for u in t.units if u.state == "disponible"])
        })
    return jsonify(data), 200


@api_tool_bp.route('/<int:id>', methods=['GET'])
def get_tool(id):
    tool = ToolType.query.get_or_404(id)
    data = {
        "id": tool.id,
        "code": tool.code,
        "name": tool.name,
        "description": tool.description,
        "category_id": tool.category_id,
        "stock_max": tool.stock_max,
        "units": [{"id": u.id, "status": u.state} for u in tool.units]
    }
    return jsonify(data), 200


@api_tool_bp.route('', methods=['POST'])
def create_tool():
    data = request.get_json()
    required_fields = ['code', 'name', 'category_id', 'stock_max']

    if not data or any(field not in data for field in required_fields):
        return jsonify({"error": "Faltan campos obligatorios"}), 400

    tool = ToolType(
        code=data['code'],
        name=data['name'],
        description=data.get('description'),
        category_id=data['category_id'],
        stock_max=data['stock_max']
    )
    db.session.add(tool)
    db.session.flush()

    for _ in range(tool.stock_max):
        db.session.add(ToolUnit(tool_type_id=tool.id, state="disponible"))

    db.session.commit()

    return jsonify({"message": "Herramienta creada correctamente", "id": tool.id}), 201


@api_tool_bp.route('/<int:id>', methods=['PUT'])
def update_tool(id):
    tool = ToolType.query.get_or_404(id)
    data = request.get_json()

    tool.code = data.get('code', tool.code)
    tool.name = data.get('name', tool.name)
    tool.description = data.get('description', tool.description)
    tool.category_id = data.get('category_id', tool.category_id)

    db.session.commit()
    return jsonify({"message": "Herramienta actualizada correctamente"}), 200


@api_tool_bp.route('/<int:id>', methods=['DELETE'])
def delete_tool(id):
    tool = ToolType.query.get_or_404(id)
    active_units = [u for u in tool.units if u.state != "disponible"]
    if active_units:
        return jsonify({"error": "No se puede eliminar la herramienta: tiene unidades no disponibles"}), 400

    for unit in tool.units:
        db.session.delete(unit)
    db.session.delete(tool)
    db.session.commit()

    return jsonify({"message": "Herramienta eliminada correctamente"}), 200
