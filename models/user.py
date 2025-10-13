from flask_login import UserMixin

from database.connection import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(20), nullable=False)

    requests = db.relationship("ToolRequest", back_populates="employee", lazy=True)

    assigned_units = db.relationship("ToolUnit", back_populates="assigned_to", lazy=True)

    def __repr__(self):
        return f"<User {self.name} ({self.role})>"
