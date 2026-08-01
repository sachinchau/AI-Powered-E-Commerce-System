import json
import os
import uuid

from parser.nlp_parser import parse_resume
from parser.pdf_extractor import extract_text_from_pdf
from parser.role_classifier import predict_role


def allowed_file(filename: str, allowed: set) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


def save_upload(file_storage, upload_folder: str) -> tuple:
    os.makedirs(upload_folder, exist_ok=True)
    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    stored_name = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(upload_folder, stored_name)
    file_storage.save(filepath)
    return stored_name, filepath


def process_resume(filepath: str, original_filename: str) -> dict:
    raw_text = extract_text_from_pdf(filepath)
    if not raw_text:
        raise ValueError("Could not extract text from PDF. The file may be scanned or empty.")
    parsed = parse_resume(raw_text)
    role, confidence = predict_role(raw_text, parsed.get("skills"))
    return {
        "filename": original_filename,
        "raw_text": raw_text,
        "name": parsed.get("name"),
        "email": parsed.get("email"),
        "phone": parsed.get("phone"),
        "skills": json.dumps(parsed.get("skills", [])),
        "education": json.dumps(parsed.get("education", [])),
        "experience": json.dumps(parsed.get("experience", [])),
        "predicted_role": role,
        "role_confidence": confidence,
    }
