
from app import app
from models import db, User
from werkzeug.security import generate_password_hash
from getpass import getpass

with app.app_context():

    print("\nCAMPUS LOST & FOUND - CREATE STAFF ACCOUNT\n")

    name = input("Staff Name: ").strip()
    email = input("Staff Email: ").strip().lower()
    password = getpass("Staff Password: ")

    if not name or not email or len(password) < 6:
        print("Invalid details. Password must be at least 6 characters.")
    elif User.query.filter_by(email=email).first():
        print("This email is already registered.")
    else:
        staff = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role="staff"
        )

        db.session.add(staff)
        db.session.commit()

        print("\nStaff account created successfully!")
