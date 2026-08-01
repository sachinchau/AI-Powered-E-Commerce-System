from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models.models import db, User
import joblib
import os
import numpy as np

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("products.catalog"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.register"))

        if password != confirm:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(username=username).first():
            flash("Username already taken.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.register"))

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
        )
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Registration successful! Complete your profile for size predictions.", "success")
        return redirect(url_for("auth.profile"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("products.catalog"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Welcome back!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("products.catalog"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        current_user.gender = request.form.get("gender", "").strip()
        current_user.height = float(request.form.get("height", 0) or 0)
        current_user.weight = float(request.form.get("weight", 0) or 0)
        current_user.chest = float(request.form.get("chest", 0) or 0)
        current_user.waist = float(request.form.get("waist", 0) or 0)

        # Predict size if all measurements are given
        if current_user.height and current_user.weight and current_user.chest and current_user.waist:
            predicted = predict_size(
                current_user.height, current_user.weight,
                current_user.chest, current_user.waist,
                current_user.gender
            )
            current_user.predicted_size = predicted

        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("auth.profile"))

    return render_template("profile.html")


def predict_size(height, weight, chest, waist, gender):
    """Use the trained ML model to predict clothing size."""
    from flask import current_app
    model_path = current_app.config.get("ML_MODEL_PATH")

    if not model_path or not os.path.exists(model_path):
        # Fallback heuristic if model not available
        bmi = weight / ((height / 100) ** 2)
        if bmi < 20:
            return "S"
        elif bmi < 24:
            return "M"
        elif bmi < 28:
            return "L"
        else:
            return "XL"

    data = joblib.load(model_path)
    model = data["model"]
    le = data["label_encoder"]

    gender_val = 1 if gender and gender.lower() == "male" else 0
    features = np.array([[height, weight, chest, waist, gender_val]])
    prediction = model.predict(features)
    return le.inverse_transform(prediction)[0]
