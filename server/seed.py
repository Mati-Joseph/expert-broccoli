# server/seed.py
# from flask_bcrypt import Bcrypt

from app import app
from models import db
from models.user import User

# bcrypt = Bcrypt()

with app.app_context():
    print("Clearing old database innit...")
    User.query.delete()

    print("Seeding sample users init.")
    users = [
        User(
            name="Alice",
            email="alice@test.com",
            # password_hash=bcrypt.generate_password_hash("password123").decode("utf-8"),
            image_url=None,
        ),
        User(
            name="Bob",
            email="bob@test.com",
            # password_hash=bcrypt.generate_password_hash("password123").decode("utf-8"),
            image_url=None,
        ),
    ]

    db.session.add_all(users)
    db.session.commit()
    print("Seeding successful innit")
