import json
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    raw_text = db.Column(db.Text, nullable=False)
    name = db.Column(db.String(255))
    email = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    skills = db.Column(db.Text)
    education = db.Column(db.Text)
    experience = db.Column(db.Text)
    predicted_role = db.Column(db.String(100))
    role_confidence = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def skills_list(self):
        return json.loads(self.skills) if self.skills else []

    def education_list(self):
        return json.loads(self.education) if self.education else []

    def experience_list(self):
        return json.loads(self.experience) if self.experience else []

    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "skills": self.skills_list(),
            "education": self.education_list(),
            "experience": self.experience_list(),
            "predicted_role": self.predicted_role,
            "role_confidence": round(self.role_confidence or 0, 3),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
