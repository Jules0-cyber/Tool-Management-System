from datetime import datetime
from database import db


class Movement(db.Model):
    __tablename__ = "movements"

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.now)
    action = db.Column(db.String(50), nullable=False)

    description = db.Column(db.Text)

    tool_unit_id = db.Column(db.Integer, db.ForeignKey("tool_units.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    tool_unit = db.relationship("ToolUnit")
    user = db.relationship("User")

    def __repr__(self):
        return f"<Movement {self.action} unit={self.tool_unit_id} by={self.user_id}>"
