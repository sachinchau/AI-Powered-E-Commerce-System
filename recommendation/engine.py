"""
Content-based recommendation engine.
Recommends products based on user's browsing history, predicted size, and gender.
"""
from models.models import db, Product, BrowsingHistory
from collections import Counter


def get_recommendations(user, limit=8):
    """
    Get personalized product recommendations for a user.
    Uses content-based filtering:
      1. Analyze user's browsing history for preferred categories/tags
      2. Filter products matching user's predicted size and gender
      3. Score and rank products
    """
    # Get browsing history
    history = (
        BrowsingHistory.query
        .filter_by(user_id=user.id)
        .order_by(BrowsingHistory.viewed_at.desc())
        .limit(50)
        .all()
    )

    viewed_product_ids = set()
    category_counts = Counter()
    tag_counts = Counter()

    for entry in history:
        product = entry.product
        if product:
            viewed_product_ids.add(product.id)
            category_counts[product.category] += 1
            if product.tags:
                for tag in product.tags.split(","):
                    tag_counts[tag.strip().lower()] += 1

    # Base query: exclude already viewed products
    query = Product.query.filter(~Product.id.in_(viewed_product_ids)) if viewed_product_ids else Product.query

    # If user has gender, prefer matching gender products
    if user.gender:
        gender_val = user.gender.lower()
        # Include unisex products too
        candidates = query.filter(
            (Product.gender == gender_val) | (Product.gender == "unisex")
        ).all()
        if not candidates:
            candidates = query.all()
    else:
        candidates = query.all()

    if not candidates:
        # Fallback: return top-rated products
        return Product.query.order_by(Product.rating.desc()).limit(limit).all()

    # Score each candidate
    scored = []
    for product in candidates:
        score = 0.0

        # Category match bonus
        if product.category in category_counts:
            score += category_counts[product.category] * 3.0

        # Tag match bonus
        if product.tags:
            for tag in product.tags.split(","):
                tag_clean = tag.strip().lower()
                if tag_clean in tag_counts:
                    score += tag_counts[tag_clean] * 2.0

        # Size availability bonus
        if user.predicted_size and product.sizes_available:
            sizes = [s.strip() for s in product.sizes_available.split(",")]
            if user.predicted_size in sizes:
                score += 5.0

        # Rating bonus
        score += (product.rating or 0) * 0.5

        scored.append((product, score))

    # Sort by score descending, then by rating
    scored.sort(key=lambda x: (-x[1], -(x[0].rating or 0)))

    recommendations = [item[0] for item in scored[:limit]]

    # If not enough recommendations, fill with top-rated
    if len(recommendations) < limit:
        existing_ids = {p.id for p in recommendations}
        fillers = (
            Product.query
            .filter(~Product.id.in_(existing_ids))
            .order_by(Product.rating.desc())
            .limit(limit - len(recommendations))
            .all()
        )
        recommendations.extend(fillers)

    return recommendations


def get_trending_products(limit=8):
    """Get trending/popular products based on ratings and reviews."""
    return (
        Product.query
        .order_by(Product.rating.desc(), Product.num_reviews.desc())
        .limit(limit)
        .all()
    )
