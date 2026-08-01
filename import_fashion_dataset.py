"""
Import the FashionDataset.csv into the ecommerce SQLite database.
Reads the CSV, cleans data (like the notebook does), and maps it to the Product model.

Usage:
  1. Place FashionDataset.csv in the same folder as this script (or PP folder)
  2. Run: python import_fashion_dataset.py
"""
import sys
import os
import re
import random

sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd
from app import create_app
from models.models import db, Product


def clean_dataset(csv_path):
    """Clean the dataset the same way the notebook does."""
    df = pd.read_csv(csv_path)

    # Drop unnamed index column if present
    if "Unnamed: 0" in df.columns:
        df.drop(columns=["Unnamed: 0"], inplace=True)

    # Replace string "Nan" with actual NaN
    import numpy as np
    df.replace("Nan", np.nan, inplace=True)

    # Drop rows with any NaN
    df.dropna(axis=0, inplace=True)

    # Clean MRP: remove "Rs\n" prefix and convert to int
    df["MRP"] = df["MRP"].str.replace(r"Rs\n", "", regex=True)
    df["MRP"] = pd.to_numeric(df["MRP"], errors="coerce")

    # Clean SellPrice to int
    df["SellPrice"] = pd.to_numeric(df["SellPrice"], errors="coerce")

    # Drop any rows that failed numeric conversion
    df.dropna(subset=["MRP", "SellPrice"], inplace=True)
    df["MRP"] = df["MRP"].astype(int)
    df["SellPrice"] = df["SellPrice"].astype(int)

    # Clean Category: remove "-Women" suffix
    df["Category"] = df["Category"].str.replace("-Women", "", regex=False)

    # Clean Sizes: remove "Size:" prefix
    df["Sizes"] = df["Sizes"].str.replace("Size:", "", regex=False)

    # Remove rows with "Error Size"
    df = df[df["Sizes"] != "Error Size"]

    # Clean Discount: extract numeric % (keep string for display)
    # e.g. "50% off" -> keep as-is for reference

    print(f"Cleaned dataset: {len(df)} rows")
    print(f"Categories: {df['Category'].unique().tolist()}")
    print(f"Sample brands: {df['BrandName'].unique()[:10].tolist()}")
    return df


def map_category(cat):
    """Map dataset categories to our app's product categories."""
    cat_lower = cat.lower().strip()
    mapping = {
        "westernwear": "Dresses",
        "indianwear": "Dresses",
        "sportswear": "T-Shirts",
        "footwear": "Shoes",
        "watches": "Accessories",
        "jewellery": "Accessories",
        "bags": "Accessories",
    }
    return mapping.get(cat_lower, "Dresses")


def extract_gender(details):
    """Try to infer gender from the product details text."""
    details_lower = details.lower() if isinstance(details, str) else ""
    if "women" in details_lower or "womens" in details_lower:
        return "female"
    elif "men" in details_lower or "mens" in details_lower:
        return "male"
    return "unisex"


def extract_color(details):
    """Try to extract a color from details text."""
    colors = [
        "black", "white", "red", "blue", "green", "yellow", "pink",
        "purple", "orange", "brown", "grey", "gray", "navy", "beige",
        "maroon", "cream", "coral", "khaki", "olive", "teal", "gold",
        "silver", "multicolor", "multi", "peach", "lavender", "indigo",
    ]
    details_lower = details.lower() if isinstance(details, str) else ""
    for color in colors:
        if color in details_lower:
            return color.title()
    return "Multicolor"


def generate_tags(row):
    """Generate search/recommendation tags from product data."""
    tags = []
    # Add brand
    if isinstance(row["BrandName"], str):
        tags.append(row["BrandName"].lower())
    # Add category
    tags.append(row["Category"].lower())
    # Extract keywords from details
    if isinstance(row["Deatils"], str):
        words = row["Deatils"].lower().split()
        keywords = ["cotton", "polyester", "denim", "silk", "linen", "casual",
                     "formal", "slim", "regular", "fit", "printed", "solid",
                     "striped", "floral", "neck", "collar", "sleeve"]
        for kw in keywords:
            if kw in words:
                tags.append(kw)
    return ",".join(tags[:8])


def import_data(csv_path, limit=None):
    """Import cleaned dataset into the product table."""
    df = clean_dataset(csv_path)

    if limit:
        df = df.head(limit)
        print(f"Limiting import to {limit} products")

    app = create_app()
    with app.app_context():
        # Clear existing products
        existing_count = Product.query.count()
        if existing_count > 0:
            print(f"Clearing {existing_count} existing products...")
            Product.query.delete()
            db.session.commit()

        imported = 0
        skipped = 0
        for _, row in df.iterrows():
            try:
                # Build product name from brand + shortened details
                brand = str(row["BrandName"]).title()
                details = str(row["Deatils"])
                # Capitalize first letter of details for the name
                name = f"{brand} - {details[:80].title()}"

                product = Product(
                    name=name,
                    description=details,
                    price=float(row["SellPrice"]),
                    category=map_category(row["Category"]),
                    image_url="/static/images/placeholder.jpg",
                    sizes_available=str(row["Sizes"]),
                    gender=extract_gender(details),
                    color=extract_color(details),
                    tags=generate_tags(row),
                    stock=random.randint(10, 200),
                    rating=round(random.uniform(3.5, 5.0), 1),
                    num_reviews=random.randint(5, 300),
                )
                db.session.add(product)
                imported += 1
            except Exception as e:
                skipped += 1
                if skipped <= 5:
                    print(f"  Skipped row: {e}")

        db.session.commit()
        print(f"\n{'='*50}")
        print(f"Import complete!")
        print(f"  Imported: {imported}")
        print(f"  Skipped:  {skipped}")
        print(f"  Total products in DB: {Product.query.count()}")

        # Print category breakdown
        print(f"\nCategory breakdown:")
        from sqlalchemy import func
        cats = db.session.query(Product.category, func.count(Product.id)).group_by(Product.category).all()
        for cat, count in cats:
            print(f"  {cat}: {count}")


if __name__ == "__main__":
    # Look for CSV in common locations
    possible_paths = [
        os.path.join(os.path.dirname(__file__), "FashionDataset.csv"),
        os.path.join(os.path.dirname(__file__), "ml", "FashionDataset.csv"),
        os.path.join(os.path.expanduser("~"), "Downloads", "FashionDataset.csv"),
        os.path.join(os.path.expanduser("~"), "Desktop", "FashionDataset.csv"),
    ]

    csv_path = None
    for p in possible_paths:
        if os.path.exists(p):
            csv_path = p
            break

    if csv_path is None:
        print("FashionDataset.csv not found!")
        print("Please place it in one of these locations:")
        for p in possible_paths:
            print(f"  - {p}")
        print("\nOr pass the path as argument: python import_fashion_dataset.py <path_to_csv>")
        if len(sys.argv) > 1:
            csv_path = sys.argv[1]
        else:
            sys.exit(1)

    print(f"Using CSV: {csv_path}")

    # You can limit products by passing a second argument, e.g.:
    #   python import_fashion_dataset.py FashionDataset.csv 500
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else None

    import_data(csv_path, limit=limit)
