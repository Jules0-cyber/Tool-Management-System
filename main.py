from flask import Flask
from database import db

app = Flask("Tool Management System")

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tool_management.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    from models import user, category, tool_type, tool_unit, tool_request, movement
    db.create_all()


if __name__ == "__main__":
    app.run()
