from datetime import date, datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Equipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    total_qty = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, default="")
    condition_notes = db.Column(db.String(255), default="Good")
    lines = db.relationship("RequestItem", back_populates="equipment")

    @property
    def checked_out(self):
        return sum(line.quantity for line in self.lines if line.is_out)

    @property
    def available(self):
        return self.total_qty - self.checked_out


class GearRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    borrower_name = db.Column(db.String(100), nullable=False)
    project = db.Column(db.String(255), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default="Pending", nullable=False)
    requested_at = db.Column(db.DateTime, default=datetime.now)
    approved_at = db.Column(db.DateTime)
    items = db.relationship("RequestItem", back_populates="request",
                            cascade="all, delete-orphan")

    @property
    def display_status(self):
        if self.status != "Approved":
            return self.status
        if all(line.returned_at for line in self.items):
            return "Returned"
        if self.due_date < date.today():
            return "Overdue"
        return "Checked Out"


class RequestItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("gear_request.id"), nullable=False)
    equipment_id = db.Column(db.Integer, db.ForeignKey("equipment.id"), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    returned_at = db.Column(db.DateTime)
    request = db.relationship("GearRequest", back_populates="items")
    equipment = db.relationship("Equipment", back_populates="lines")

    @property
    def is_out(self):
        return self.request.status == "Approved" and self.returned_at is None