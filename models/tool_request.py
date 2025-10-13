from datetime import datetime

from database import db


class ToolRequest(db.Model):
    __tablename__ = "tool_requests"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(20), default="pendiente")
    type = db.Column(db.String(20), default="prestamo")

    employee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    employee = db.relationship("User", back_populates="requests")

    details = db.relationship("ToolRequestDetail", back_populates="request", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<ToolRequest {self.id} - {self.status}>"


class ToolRequestDetail(db.Model):
    __tablename__ = "tool_request_details"

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("tool_requests.id"), nullable=False)
    tool_type_id = db.Column(db.Integer, db.ForeignKey("tool_types.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

    request = db.relationship("ToolRequest", back_populates="details")
    tool_type = db.relationship("ToolType")

    def __repr__(self):
        return f"<RequestDetail req={self.request_id} type={self.tool_type_id} qty={self.quantity}>"
