"""Create a test user for login."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models.models import db, User
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    # Remove existing test user if any
    existing = User.query.filter_by(username="admin").first()
    if existing:
        db.session.delete(existing)
        db.session.commit()

    user = User(
        username="admin",
        email="admin@tradewave.com",
        password_hash=generate_password_hash("admin123"),
        gender="male",
        height=175.0,
        weight=70.0,
        chest=95.0,
        waist=80.0,
        predicted_size="M"
    )
    db.session.add(user)
    db.session.commit()
    print("✅ Test user created!")
    print("   Username : admin")
    print("   Password : admin123")
    print("   URL      : http://localhost:5000/login")
