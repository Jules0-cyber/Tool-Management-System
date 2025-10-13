from functools import wraps
from flask import redirect, url_for, abort, flash
from flask_login import current_user


def role_required(*roles):
    def wrapper(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
            if current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)
        return decorated
    return wrapper


def password_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        from flask_login import current_user
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if not current_user.password:
            flash("Debe crear una contraseña para continuar.", "warning")
            return redirect(url_for('auth.create_password'))
        return f(*args, **kwargs)
    return decorated
