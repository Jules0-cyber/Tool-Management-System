from .tool_type import tool_type_bp
from .category import category_bp
from .tool_unit import tool_unit_bp


def register_routes(app):
    blueprints = [tool_type_bp, category_bp, tool_unit_bp]

    for bp in blueprints:
        app.register_blueprint(bp)


__all__ = ['register_routes']
