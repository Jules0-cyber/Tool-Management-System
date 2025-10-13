from .user import user_bp
from .auth import auth_bp, login_manager
from .home import home_bp
from .category import category_bp
from .tool_type import tool_type_bp
from .tool_unit import tool_unit_bp
from .tool_request import tool_request_bp


def register_routes(app):
    blueprints = [user_bp, auth_bp, home_bp, category_bp,
                  tool_type_bp, tool_unit_bp, tool_request_bp]

    for bp in blueprints:
        app.register_blueprint(bp)


__all__ = ['register_routes', 'login_manager']
