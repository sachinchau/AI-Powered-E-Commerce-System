from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.models import db, Product, BrowsingHistory, Review
from recommendation.engine import get_recommendations, get_trending_products

products_bp = Blueprint("products", __name__)


@products_bp.route("/")
@products_bp.route("/products")
def catalog():
    """Product listing page with optional category filter."""
    category = request.args.get("category", "")
    sort_by = request.args.get("sort", "newest")
    page = request.args.get("page", 1, type=int)

    query = Product.query

    if category:
        query = query.filter_by(category=category)

    if sort_by == "price_low":
        query = query.order_by(Product.price.asc())
    elif sort_by == "price_high":
        query = query.order_by(Product.price.desc())
    elif sort_by == "rating":
        query = query.order_by(Product.rating.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    products = query.paginate(page=page, per_page=12, error_out=False)

    # Get categories for filter
    categories = db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories]

    # Recommendations
    recommendations = []
    if current_user.is_authenticated:
        recommendations = get_recommendations(current_user, limit=4)
    if not recommendations:
        recommendations = get_trending_products(limit=4)

    return render_template(
        "products.html",
        products=products,
        categories=categories,
        current_category=category,
        current_sort=sort_by,
        recommendations=recommendations,
    )


@products_bp.route("/product/<int:product_id>")
def product_detail(product_id):
    """Product detail page with 3D viewer and reviews."""
    product = Product.query.get_or_404(product_id)

    # Track browsing history
    if current_user.is_authenticated:
        entry = BrowsingHistory(user_id=current_user.id, product_id=product.id)
        db.session.add(entry)
        db.session.commit()

    # Get reviews
    reviews = Review.query.filter_by(product_id=product.id).order_by(Review.created_at.desc()).all()

    # Related products
    related = (
        Product.query
        .filter(Product.category == product.category, Product.id != product.id)
        .order_by(Product.rating.desc())
        .limit(4)
        .all()
    )

    # Predicted size for current user
    predicted_size = None
    if current_user.is_authenticated and current_user.predicted_size:
        predicted_size = current_user.predicted_size

    return render_template(
        "product_detail.html",
        product=product,
        reviews=reviews,
        related=related,
        predicted_size=predicted_size,
    )


@products_bp.route("/product/<int:product_id>/review", methods=["POST"])
@login_required
def add_review(product_id):
    """Add a review for a product."""
    product = Product.query.get_or_404(product_id)
    rating = request.form.get("rating", type=int)
    comment = request.form.get("comment", "").strip()

    if not rating or rating < 1 or rating > 5:
        flash("Please select a rating between 1 and 5.", "danger")
        return redirect(url_for("products.product_detail", product_id=product_id))

    # Check if user already reviewed
    existing = Review.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if existing:
        existing.rating = rating
        existing.comment = comment
    else:
        review = Review(user_id=current_user.id, product_id=product_id, rating=rating, comment=comment)
        db.session.add(review)

    # Update product rating
    all_reviews = Review.query.filter_by(product_id=product_id).all()
    if all_reviews:
        avg = sum(r.rating for r in all_reviews) / len(all_reviews)
        product.rating = round(avg, 1)
        product.num_reviews = len(all_reviews)

    db.session.commit()
    flash("Review submitted!", "success")
    return redirect(url_for("products.product_detail", product_id=product_id))
