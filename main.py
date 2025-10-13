from flask import Flask
from dotenv import load_dotenv

from database import db
from routes import register_routes, login_manager

import os

load_dotenv()

app = Flask("Tool Management System")

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev_secret_key')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tool_management.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = "Debe iniciar sesión para acceder a esta página."
login_manager.login_message_category = "warning"

with app.app_context():
    from models import user, category, tool_type, tool_unit, tool_request, movement

    db.create_all()

    from models import User

    admin_name = os.getenv('ADMIN_NAME')
    admin_email = os.getenv('ADMIN_EMAIL')
    admin_password = os.getenv('ADMIN_PASSWORD')

    if admin_email:
        existing = User.query.filter_by(email=admin_email).first()
        if not existing:
            admin = User(name=admin_name, email=admin_email, password=admin_password, role="admin")
            db.session.add(admin)
            db.session.commit()
            print(f"Usuario admin creado: {admin_email}")

register_routes(app)

if __name__ == "__main__":
    app.run(debug=True)
