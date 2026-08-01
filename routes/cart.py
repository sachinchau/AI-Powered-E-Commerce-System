from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models.models import db, CartItem, Product, Order, OrderItem

cart_bp = Blueprint("cart", __name__)


@cart_bp.route("/cart")
@login_required
def view_cart():
    """View shopping cart."""
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(item.product.price * item.quantity for item in items)
    return render_template("cart.html", items=items, total=total)


@cart_bp.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    """Add product to cart."""
    product = Product.query.get_or_404(product_id)
    size = request.form.get("size", "M")
    quantity = request.form.get("quantity", 1, type=int)

    # Check if item already in cart with same size
    existing = CartItem.query.filter_by(
        user_id=current_user.id, product_id=product_id, size=size
    ).first()

    if existing:
        existing.quantity += quantity
    else:
        item = CartItem(
            user_id=current_user.id,
            product_id=product_id,
            quantity=quantity,
            size=size,
        )
        db.session.add(item)

    db.session.commit()
    flash(f"{product.name} added to cart!", "success")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/cart/update/<int:item_id>", methods=["POST"])
@login_required
def update_cart(item_id):
    """Update cart item quantity."""
    item = CartItem.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        flash("Unauthorized.", "danger")
        return redirect(url_for("cart.view_cart"))

    quantity = request.form.get("quantity", 1, type=int)
    if quantity <= 0:
        db.session.delete(item)
    else:
        item.quantity = quantity

    db.session.commit()
    flash("Cart updated.", "info")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/cart/remove/<int:item_id>", methods=["POST"])
@login_required
def remove_from_cart(item_id):
    """Remove item from cart."""
    item = CartItem.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        flash("Unauthorized.", "danger")
        return redirect(url_for("cart.view_cart"))

    db.session.delete(item)
    db.session.commit()
    flash("Item removed from cart.", "info")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    """Checkout page and order placement."""
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash("Your cart is empty.", "info")
        return redirect(url_for("products.catalog"))

    total = sum(item.product.price * item.quantity for item in items)

    if request.method == "POST":
        address = request.form.get("address", "").strip()
        if not address:
            flash("Please provide a shipping address.", "danger")
            return render_template("checkout.html", items=items, total=total)

        # Create order
        order = Order(
            user_id=current_user.id,
            total_amount=total,
            shipping_address=address,
            status="confirmed",
        )
        db.session.add(order)
        db.session.flush()

        # Create order items
        for cart_item in items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity,
                size=cart_item.size,
                price=cart_item.product.price,
            )
            db.session.add(order_item)

        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()

        flash(f"Order #{order.id} placed successfully! Total: ₹{total:,.2f}", "success")
        return redirect(url_for("products.catalog"))

    return render_template("checkout.html", items=items, total=total)
