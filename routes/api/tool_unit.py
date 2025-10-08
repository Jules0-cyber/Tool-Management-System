from flask import Blueprint, jsonify, request
from database import db
from models import ToolUnit, ToolType

api_unit_bp = Blueprint('api_tool_unit', __name__, url_prefix='/api/units')


@api_unit_bp.route('/tool/<int:tool_id>', methods=['GET'])
def list_units_by_tool(tool_id):
    tool = ToolType.query.get_or_404(tool_id)
    units = ToolUnit.query.filter_by(tool_type_id=tool.id).all()

    data = [{
        "id": u.id,
        "tool_type_id": u.tool_type_id,
        "status": u.state
    } for u in units]

    return jsonify({
        "tool_id": tool.id,
        "tool_name": tool.name,
        "units": data
    }), 200


@api_unit_bp.route('/<int:unit_id>', methods=['GET'])
def get_unit(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)
    data = {
        "id": unit.id,
        "tool_type_id": unit.tool_type_id,
        "status": unit.state
    }
    return jsonify(data), 200


@api_unit_bp.route('/<int:unit_id>', methods=['PUT'])
def update_unit(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)
    data = request.get_json()

    status = data.get('status')
    if not status:
        return jsonify({"error": "El estado es obligatorio"}), 400

    valid_status = ["disponible", "en uso", "dañada", "en mantenimiento", "perdida"]
    if status not in valid_status:
        return jsonify({"error": "Estado no válido"}), 400

    unit.state = status
    db.session.commit()

    return jsonify({"message": "Unidad actualizada correctamente"}), 200


@api_unit_bp.route('/<int:unit_id>', methods=['DELETE'])
def delete_unit(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)

    if unit.state != "disponible":
        return jsonify({"error": "Solo se pueden eliminar unidades en estado disponible"}), 400

    tool = ToolType.query.get_or_404(unit.tool_type_id)
    db.session.delete(unit)
    tool.stock_max -= 1
    db.session.commit()

    return jsonify({"message": "Unidad eliminada correctamente"}), 200
