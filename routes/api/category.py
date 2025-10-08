from flask import Blueprint, jsonify, request
from database import db
from models import Category

api_category_bp = Blueprint('api_category', __name__, url_prefix='/api/categories')


@api_category_bp.route('', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    data = [{"id": c.id, "name": c.name, "description": c.description} for c in categories]
    return jsonify(data), 200


@api_category_bp.route('/<int:id>', methods=['GET'])
def get_category(id):
    category = Category.query.get_or_404(id)
    return jsonify({
        "id": category.id,
        "name": category.name,
        "description": category.description
    }), 200


@api_category_bp.route('', methods=['POST'])
def create_category():
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({"error": "Nombre requerido"}), 400

    new_cat = Category(
        name=data['name'],
        description=data.get('description')
    )
    db.session.add(new_cat)
    db.session.commit()

    return jsonify({
        "message": "Categoría creada exitosamente",
        "category": {"id": new_cat.id, "name": new_cat.name, "description": new_cat.description}
    }), 201


@api_category_bp.route('/<int:id>', methods=['PUT'])
def update_category(id):
    category = Category.query.get_or_404(id)
    data = request.get_json()

    category.name = data.get('name', category.name)
    category.description = data.get('description', category.description)
    db.session.commit()

    return jsonify({"message": "Categoría actualizada correctamente"}), 200


@api_category_bp.route('/<int:id>', methods=['DELETE'])
def delete_category(id):
    category = Category.query.get_or_404(id)

    if category.tool_types and len(category.tool_types) > 0:
        return jsonify({"error": "No se puede eliminar una categoría con herramientas asociadas"}), 400

    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": "Categoría eliminada correctamente"}), 200
