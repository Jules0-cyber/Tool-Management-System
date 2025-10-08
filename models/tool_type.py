from database.connection import db


class ToolType(db.Model):
    __tablename__ = "tool_types"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    category = db.relationship("Category", back_populates="tool_types")

    stock_max = db.Column(db.Integer, default=0)

    units = db.relationship("ToolUnit", back_populates="type", lazy=True)

    def __repr__(self):
        return f"<ToolType {self.code} - {self.name}>"
