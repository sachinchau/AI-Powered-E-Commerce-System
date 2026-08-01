from flask import Blueprint, jsonify, request
from flask_login import current_user
from models.models import Product
import joblib
import os
import numpy as np

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/predict-size", methods=["POST"])
def predict_size():
    """
    Predict clothing size from body measurements.
    Expects JSON: {height, weight, chest, waist, gender}
    Returns JSON: {size, confidence}
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    required = ["height", "weight", "chest", "waist"]
    for field in required:
        if field not in data:
            return jsonify({"error": f"Missing field: {field}"}), 400

    try:
        height = float(data["height"])
        weight = float(data["weight"])
        chest = float(data["chest"])
        waist = float(data["waist"])
        gender_str = data.get("gender", "male")
        gender_val = 1 if gender_str.lower() == "male" else 0
    except (ValueError, TypeError) as e:
        return jsonify({"error": f"Invalid data: {str(e)}"}), 400

    from flask import current_app
    model_path = current_app.config.get("ML_MODEL_PATH")

    if not model_path or not os.path.exists(model_path):
        # Fallback heuristic
        bmi = weight / ((height / 100) ** 2)
        if bmi < 20:
            size = "S"
        elif bmi < 24:
            size = "M"
        elif bmi < 28:
            size = "L"
        else:
            size = "XL"
        return jsonify({"size": size, "confidence": 0.7, "method": "heuristic"})

    model_data = joblib.load(model_path)
    model = model_data["model"]
    le = model_data["label_encoder"]

    features = np.array([[height, weight, chest, waist, gender_val]])
    prediction = model.predict(features)
    probabilities = model.predict_proba(features)[0]
    confidence = float(max(probabilities))
    predicted_size = le.inverse_transform(prediction)[0]

    return jsonify({
        "size": predicted_size,
        "confidence": round(confidence, 2),
        "method": "ml_model",
        "probabilities": {
            label: round(float(prob), 3)
            for label, prob in zip(le.classes_, probabilities)
        }
    })


@api_bp.route("/search")
def search():
    """
    Search products by keyword.
    Returns JSON array of matching products for auto-suggest.
    """
    q = request.args.get("q", "").strip().lower()
    if not q or len(q) < 2:
        return jsonify([])

    # Search in name, category, tags, description
    results = Product.query.filter(
        (Product.name.ilike(f"%{q}%"))
        | (Product.category.ilike(f"%{q}%"))
        | (Product.tags.ilike(f"%{q}%"))
        | (Product.description.ilike(f"%{q}%"))
    ).limit(10).all()

    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "image_url": p.image_url,
            "rating": p.rating,
        }
        for p in results
    ])
