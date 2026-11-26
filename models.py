
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default="student", nullable=False)

    reported_items = db.relationship(
        "Item",
        back_populates="reporter"
    )

    submitted_claims = db.relationship(
        "Claim",
        foreign_keys="Claim.user_id",
        back_populates="claimant"
    )


class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    item_type = db.Column(db.String(10), nullable=False)

    # Open, Pending Handover, Returned
    status = db.Column(db.String(30), default="Open")

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    reporter = db.relationship(
        "User",
        back_populates="reported_items"
    )

    claims = db.relationship(
        "Claim",
        back_populates="item",
        lazy=True
    )


class Claim(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    message = db.Column(db.Text, nullable=False)

    # Pending, Approved, Rejected
    status = db.Column(db.String(20), default="Pending")

    item_id = db.Column(
        db.Integer,
        db.ForeignKey("item.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    # Claimant's personal details
    claimant_name = db.Column(db.String(120))
    roll_number = db.Column(db.String(40))
    department = db.Column(db.String(100))
    phone = db.Column(db.String(25))
    college_email = db.Column(db.String(120))

    # Staff verification details
    verified_by = db.Column(
        db.Integer,
        db.ForeignKey("user.id")
    )

    rejection_reason = db.Column(db.Text)

    verified_at = db.Column(db.DateTime)
    handed_over_at = db.Column(db.DateTime)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    item = db.relationship(
        "Item",
        back_populates="claims"
    )

    claimant = db.relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="submitted_claims"
    )

    verifier = db.relationship(
        "User",
        foreign_keys=[verified_by]
    )
