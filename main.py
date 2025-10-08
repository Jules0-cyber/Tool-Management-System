from flask import Flask
from database import db
from routes import register_routes

app = Flask("Tool Management System")

app.config['SECRET_KEY'] = 'supersecretkey' # Posteriormente se usará un archivo .env para contener la verdadera clave secreta

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tool_management.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    from models import user, category, tool_type, tool_unit, tool_request, movement
    db.create_all()

register_routes(app)

if __name__ == "__main__":
    app.run()
