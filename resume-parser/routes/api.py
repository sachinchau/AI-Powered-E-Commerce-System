from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from config import Config
from models.models import Resume, db
from parser import allowed_file, process_resume, save_upload

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/resumes", methods=["GET"])
def list_resumes():
    resumes = Resume.query.order_by(Resume.created_at.desc()).all()
    return jsonify([r.to_dict() for r in resumes])


@api_bp.route("/resumes/<int:resume_id>", methods=["GET"])
def get_resume(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    return jsonify(resume.to_dict())


@api_bp.route("/parse", methods=["POST"])
def parse_upload():
    file = request.files.get("resume")
    if not file or file.filename == "":
        return jsonify({"error": "No file provided"}), 400
    if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
        return jsonify({"error": "Only PDF files are supported"}), 400
    original_name = secure_filename(file.filename)
    _, filepath = save_upload(file, Config.UPLOAD_FOLDER)
    try:
        data = process_resume(filepath, original_name)
        resume = Resume(**data)
        db.session.add(resume)
        db.session.commit()
        return jsonify(resume.to_dict()), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 422
    except Exception:
        return jsonify({"error": "Failed to parse resume"}), 500
