from datetime import datetime

from database import db


class ToolUnit(db.Model):
    __tablename__ = "tool_units"

    id = db.Column(db.Integer, primary_key=True)
    state = db.Column(db.String(20), nullable=False, default="disponible")
    purchase_date = db.Column(db.DateTime, default=datetime.now)

    tool_type_id = db.Column(db.Integer, db.ForeignKey("tool_types.id"), nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    type = db.relationship("ToolType", back_populates="units")
    
    assigned_to = db.relationship("User", back_populates="assigned_units")

    def __repr__(self):
        return f"<ToolUnit {self.id} - {self.type.code} - {self.state}>"
