from flask import Blueprint, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from config import Config
from models.models import Resume, db
from parser import allowed_file, process_resume, save_upload

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    recent = Resume.query.order_by(Resume.created_at.desc()).limit(6).all()
    return render_template("index.html", recent=recent)


@main_bp.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files.get("resume")
        if not file or file.filename == "":
            flash("Please select a PDF file to upload.", "warning")
            return redirect(request.url)
        if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
            flash("Only PDF files are supported.", "danger")
            return redirect(request.url)
        original_name = secure_filename(file.filename)
        _, filepath = save_upload(file, Config.UPLOAD_FOLDER)
        try:
            data = process_resume(filepath, original_name)
            resume = Resume(**data)
            db.session.add(resume)
            db.session.commit()
            flash("Resume parsed successfully!", "success")
            return redirect(url_for("main.result", resume_id=resume.id))
        except ValueError as exc:
            flash(str(exc), "danger")
        except Exception:
            flash("Something went wrong while parsing the resume.", "danger")
        return redirect(request.url)
    return render_template("upload.html")


@main_bp.route("/result/<int:resume_id>")
def result(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    return render_template("result.html", resume=resume)


@main_bp.route("/history")
def history():
    page = request.args.get("page", 1, type=int)
    pagination = Resume.query.order_by(Resume.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template("history.html", pagination=pagination)


@main_bp.route("/delete/<int:resume_id>", methods=["POST"])
def delete(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    db.session.delete(resume)
    db.session.commit()
    flash("Resume deleted.", "info")
    return redirect(url_for("main.history"))
