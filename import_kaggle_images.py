"""
Import product images from the Kaggle ecommerce-products-image-dataset
into the Flask app and seed the database with real product entries.

Dataset structure:
  ecommerce products/
    jeans/   (199 images)
    tshirt/  (199 images)
    sofa/    (skip - not fashion)
    tv/      (skip - not fashion)
"""
import sys
import os
import shutil
import random

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models.models import db, Product

# Paths
DATASET_BASE = os.path.join(
    os.path.expanduser("~"),
    ".cache", "kagglehub", "datasets",
    "sunnykusawa", "ecommerce-products-image-dataset",
    "versions", "1", "ecommerce products"
)
STATIC_IMAGES = os.path.join(os.path.dirname(__file__), "static", "images")

# Fashion categories to import (skip sofa, tv)
CATEGORY_MAP = {
    "jeans": {
        "app_category": "Jeans",
        "names": [
            "Classic Straight Fit Denim", "Slim Fit Stretch Jeans", "Relaxed Boyfriend Jeans",
            "High-Waist Skinny Jeans", "Bootcut Vintage Wash Jeans", "Tapered Ankle Jeans",
            "Distressed Ripped Jeans", "Dark Wash Regular Fit Jeans", "Light Blue Mom Jeans",
            "Cropped Wide Leg Jeans", "Raw Hem Skinny Jeans", "Acid Wash Denim Jeans",
            "Black Slim Denim", "Indigo Classic Fit Jeans", "Stone Wash Straight Jeans",
            "Faded Blue Slim Jeans", "Stretch Comfort Jeans", "Baggy Cargo Jeans",
            "Button Fly Relaxed Jeans", "Premium Selvedge Denim"
        ],
        "descriptions": [
            "Premium quality denim with comfortable stretch for everyday wear.",
            "Crafted from 100% organic cotton denim with a modern silhouette.",
            "Classic five-pocket design with durable construction and soft hand feel.",
            "Featuring a flattering high-rise waist and slim tapered leg.",
            "Vintage-inspired wash with subtle fading for a lived-in look.",
            "Modern ankle-length jeans with a clean, tapered fit.",
            "Edgy distressed details with reinforced stitching for durability.",
            "Rich dark wash denim perfect for smart-casual occasions.",
            "Relaxed mom-fit jeans in a light blue wash for effortless style.",
            "Wide leg cropped jeans with a retro-inspired silhouette.",
        ],
        "colors": ["Indigo", "Dark Wash", "Light Blue", "Black", "Stone Wash", "Raw Denim", "Faded Blue", "Grey"],
        "price_range": (1299, 3999),
        "gender_options": ["male", "female", "unisex"],
        "tags_pool": ["denim", "jeans", "casual", "classic", "stretch", "comfortable", "everyday", "cotton"],
    },
    "tshirt": {
        "app_category": "T-Shirts",
        "names": [
            "Classic Crew Neck Tee", "V-Neck Essential Tee", "Oversized Drop Shoulder Tee",
            "Graphic Print Street Tee", "Slim Fit Premium Tee", "Henley Button Tee",
            "Polo Collar Tee", "Striped Cotton Tee", "Solid Color Basic Tee",
            "Round Neck Sport Tee", "Pocket Detail Tee", "Acid Wash Vintage Tee",
            "Long Sleeve Layering Tee", "Raglan Sleeve Baseball Tee", "Muscle Fit Gym Tee",
            "Tie Dye Festival Tee", "Boxy Crop Tee", "Organic Cotton Essential Tee",
            "Performance Dry Fit Tee", "Printed Logo Tee"
        ],
        "descriptions": [
            "Ultra-soft cotton tee with a relaxed fit for all-day comfort.",
            "Premium fabric blend with superior breathability and lasting shape.",
            "Modern oversized silhouette with dropped shoulders for street-style appeal.",
            "Bold graphic print on heavyweight cotton jersey for statement dressing.",
            "Tailored slim fit in premium Pima cotton for a polished look.",
            "Classic Henley style with button placket and soft ribbed collar.",
            "Smart-casual polo with contrast collar detail and pique fabric.",
            "Timeless striped pattern in breathable cotton for effortless style.",
            "Wardrobe essential in solid color, pre-shrunk cotton.",
            "Moisture-wicking sport tee engineered for active performance.",
        ],
        "colors": ["White", "Black", "Navy", "Grey", "Red", "Green", "Blue", "Olive", "Cream", "Burgundy"],
        "price_range": (499, 1999),
        "gender_options": ["male", "female", "unisex"],
        "tags_pool": ["tshirt", "casual", "cotton", "basic", "everyday", "comfortable", "summer", "trendy"],
    },
}


def copy_images():
    """Copy fashion images from dataset to static/images folder."""
    os.makedirs(STATIC_IMAGES, exist_ok=True)
    copied = 0

    for category_folder in ["jeans", "tshirt"]:
        src_dir = os.path.join(DATASET_BASE, category_folder)
        if not os.path.isdir(src_dir):
            print(f"  [WARN] Source not found: {src_dir}")
            continue

        for fname in os.listdir(src_dir):
            if not fname.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            # Rename to avoid conflicts: jeans_1.jpg, tshirt_1.jpg
            new_name = f"{category_folder}_{fname}"
            dst = os.path.join(STATIC_IMAGES, new_name)
            if not os.path.exists(dst):
                shutil.copy2(os.path.join(src_dir, fname), dst)
                copied += 1

    print(f"Copied {copied} images to {STATIC_IMAGES}")
    return copied


def seed_products():
    """Create product entries in the database using the imported images."""
    app = create_app()
    with app.app_context():
        # Clear existing products
        existing = Product.query.count()
        if existing > 0:
            print(f"Clearing {existing} existing products...")
            Product.query.delete()
            db.session.commit()

        total = 0
        for category_folder, config in CATEGORY_MAP.items():
            src_dir = os.path.join(DATASET_BASE, category_folder)
            if not os.path.isdir(src_dir):
                continue

            images = sorted([f for f in os.listdir(src_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
            names = config["names"]
            descriptions = config["descriptions"]

            for i, img_file in enumerate(images):
                # Cycle through names/descriptions
                name = names[i % len(names)]
                # Add a variant number if we cycle
                variant = (i // len(names)) + 1
                if variant > 1:
                    name = f"{name} V{variant}"

                desc = descriptions[i % len(descriptions)]
                color = random.choice(config["colors"])
                gender = random.choice(config["gender_options"])
                price_min, price_max = config["price_range"]
                price = random.randint(price_min // 100, price_max // 100) * 100 - 1  # e.g. 1299, 1599

                # Generate random tags
                tags = random.sample(config["tags_pool"], min(5, len(config["tags_pool"])))
                tags.append(color.lower())
                tags.append(gender)

                image_filename = f"{category_folder}_{img_file}"

                product = Product(
                    name=name,
                    description=desc,
                    price=float(price),
                    category=config["app_category"],
                    image_url=f"/static/images/{image_filename}",
                    sizes_available="S,M,L,XL",
                    gender=gender,
                    color=color,
                    tags=",".join(tags),
                    stock=random.randint(10, 200),
                    rating=round(random.uniform(3.5, 5.0), 1),
                    num_reviews=random.randint(5, 300),
                )
                db.session.add(product)
                total += 1

        db.session.commit()
        print(f"\nSeeded {total} products into database!")

        # Summary
        from sqlalchemy import func
        print(f"\nCategory breakdown:")
        cats = db.session.query(Product.category, func.count(Product.id)).group_by(Product.category).all()
        for cat, count in cats:
            print(f"  {cat}: {count} products")

        print(f"\nTotal products: {Product.query.count()}")
        print(f"\nSample products:")
        for p in Product.query.limit(5).all():
            print(f"  [{p.id}] {p.name} | Rs.{p.price} | {p.category} | img: {p.image_url}")


if __name__ == "__main__":
    print(f"Dataset path: {DATASET_BASE}")
    if not os.path.isdir(DATASET_BASE):
        print("ERROR: Dataset not found! Run kagglehub download first.")
        sys.exit(1)

    print("\n1. Copying images...")
    copy_images()

    print("\n2. Seeding database...")
    seed_products()

    print("\nDone! Restart your Flask app to see the new products.")
