# 🌊 TradeWave — AI-Powered Personalized Fashion E-Commerce

<p align="center">
  <strong>An intelligent e-commerce platform that leverages Machine Learning for personalized clothing size prediction and smart product recommendations.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/Scikit--learn-1.3-F7931E?logo=scikit-learn&logoColor=white" alt="Scikit-learn">
  <img src="https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white" alt="Bootstrap">
  <img src="https://img.shields.io/badge/Three.js-3D_Viewer-000000?logo=three.js&logoColor=white" alt="Three.js">
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white" alt="SQLite">
</p>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Tech Stack](#-tech-stack)
- [Project Architecture](#-project-architecture)
- [Project Structure](#-project-structure)
- [Machine Learning Pipeline](#-machine-learning-pipeline)
- [Recommendation Engine](#-recommendation-engine)
- [Database Schema](#-database-schema)
- [API Endpoints](#-api-endpoints)
- [Installation & Setup](#-installation--setup)
- [Usage Guide](#-usage-guide)
- [Screenshots](#-screenshots)
- [Future Enhancements](#-future-enhancements)
- [License](#-license)

---

## 🔍 Overview

**TradeWave** is a full-stack AI/ML-based personalized e-commerce web application focused on the fashion domain. The platform integrates a trained **Random Forest Classifier** to predict the best-fitting clothing size (S, M, L, XL) based on a user's body measurements (height, weight, chest, and waist). It also features a **content-based recommendation engine** that analyzes browsing history, user preferences, and product attributes to deliver personalized product suggestions.

The application is built with **Python Flask** on the backend, uses **SQLite** (with optional MySQL support) for data persistence, and renders a modern, responsive UI using **Bootstrap 5**, custom CSS with glassmorphism design, and **Three.js** for 3D product visualization.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| **🤖 ML Size Prediction** | Random Forest model predicts optimal clothing size from body measurements (height, weight, chest, waist) with confidence scores |
| **📊 Personalized Recommendations** | Content-based filtering engine recommends products based on browsing history, preferred categories, tags, and predicted size |
| **🔍 Smart Search** | Real-time AJAX-powered product search with auto-suggestions across name, category, tags, and description |
| **🛒 Full Shopping Cart** | Add to cart, update quantities, select sizes, and proceed through checkout with order tracking |
| **👤 User Profiles** | Registration, login, body measurement input, and automatic size prediction on profile update |
| **⭐ Product Reviews & Ratings** | Users can rate (1–5 stars) and review products; average ratings are dynamically computed |
| **📂 Category Filtering & Sorting** | Browse by category (T-Shirts, Jeans, Jackets, Dresses, Shoes) with sort options (newest, price, rating) |
| **📄 Pagination** | Server-side pagination (12 products per page) for efficient catalog browsing |
| **🕐 Browsing History Tracking** | Automatically tracks viewed products per user for powering recommendations |
| **🌙 Dark Mode UI** | Modern dark theme with glassmorphism effects, smooth gradients, and micro-animations |
| **🧊 3D Product Viewer** | Interactive Three.js-based 3D product visualization on product detail pages |
| **📱 Responsive Design** | Fully responsive layout that works across desktop, tablet, and mobile devices |
| **🔐 Secure Authentication** | Password hashing via Werkzeug, Flask-Login session management, and CSRF protection via Flask-WTF |

---

## 🛠 Tech Stack

### Backend
| Technology | Version | Purpose |
|---|---|---|
| **Python** | 3.10+ | Core programming language |
| **Flask** | 3.0.0 | Lightweight web framework |
| **Flask-SQLAlchemy** | 3.1.1 | ORM for database operations |
| **Flask-Login** | 0.6.3 | User session & authentication management |
| **Flask-WTF** | 1.2.1 | Form handling and CSRF protection |
| **Werkzeug** | 3.0.1 | Password hashing & HTTP utilities |

### Machine Learning
| Technology | Version | Purpose |
|---|---|---|
| **Scikit-learn** | 1.3.2 | Random Forest Classifier for size prediction |
| **Pandas** | 2.1.4 | Data manipulation and preprocessing |
| **NumPy** | 1.26.2 | Numerical computation |
| **Joblib** | 1.3.2 | Model serialization (pickle `.pkl`) |

### Frontend
| Technology | Version | Purpose |
|---|---|---|
| **HTML5** | — | Page structure and semantic markup |
| **CSS3** (Custom) | — | Glassmorphism, gradients, animations |
| **JavaScript (ES6)** | — | Client-side interactivity and AJAX |
| **Bootstrap** | 5.3.2 | Responsive grid, components, and utilities |
| **Bootstrap Icons** | 1.11.2 | Icon library |
| **Three.js** | — | 3D product visualization |
| **Google Fonts** | — | Inter & Outfit typography |

### Database
| Technology | Purpose |
|---|---|
| **SQLite** (default) | Zero-config local database for development |
| **MySQL** (optional) | Production-grade database (via `DATABASE_URL` env var) |

---

## 🏗 Project Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      CLIENT (Browser)                   │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌────────┐ │
│  │ Bootstrap │  │ Custom   │  │ Three.js  │  │ Search │ │
│  │    5.3    │  │   CSS    │  │ 3D Viewer │  │   JS   │ │
│  └──────────┘  └──────────┘  └───────────┘  └────────┘ │
└───────────────────────┬─────────────────────────────────┘
                        │ HTTP / AJAX
┌───────────────────────▼─────────────────────────────────┐
│                    FLASK APPLICATION                     │
│  ┌──────────────────────────────────────────────────┐   │
│  │              Blueprints (Routes)                  │   │
│  │  ┌──────┐  ┌──────────┐  ┌──────┐  ┌──────────┐ │   │
│  │  │ Auth │  │ Products │  │ Cart │  │   API    │ │   │
│  │  └──┬───┘  └────┬─────┘  └──┬───┘  └────┬─────┘ │   │
│  └─────┼───────────┼───────────┼───────────┼────────┘   │
│        │           │           │           │            │
│  ┌─────▼───────────▼───────────▼───────────▼────────┐   │
│  │              SQLAlchemy ORM (Models)              │   │
│  │  User │ Product │ CartItem │ Order │ Review │ ... │   │
│  └──────────────────────┬───────────────────────────┘   │
│                         │                               │
│  ┌──────────────────────▼───────────────────────────┐   │
│  │            ML Module & Recommendation            │   │
│  │  ┌────────────────┐  ┌─────────────────────────┐ │   │
│  │  │  Random Forest │  │ Content-Based Filtering │ │   │
│  │  │  (size_model)  │  │  (Recommendation Engine)│ │   │
│  │  └────────────────┘  └─────────────────────────┘ │   │
│  └──────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────┘
                        │
              ┌─────────▼─────────┐
              │   SQLite / MySQL   │
              │   (ecommerce.db)   │
              └───────────────────┘
```

---

## 📁 Project Structure

```
TradeWave/
├── app.py                      # Application factory & entry point
├── config.py                   # Configuration (DB URI, secret key, ML model path)
├── requirements.txt            # Python dependencies
├── ecommerce.db                # SQLite database file (auto-generated)
├── seed_data.py                # Seed script with 20 sample products
├── create_test_user.py         # Script to create a test user
├── import_fashion_dataset.py   # Import products from Kaggle fashion dataset
├── import_kaggle_images.py     # Import product images from Kaggle
├── create_images.py            # Generate placeholder product images
├── check_tables.py             # Utility to inspect database tables
│
├── models/
│   ├── __init__.py
│   └── models.py               # SQLAlchemy models (User, Product, Cart, Order, Review, etc.)
│
├── routes/
│   ├── __init__.py
│   ├── auth.py                 # Authentication routes (register, login, logout, profile)
│   ├── products.py             # Product catalog, detail page, reviews
│   ├── cart.py                 # Shopping cart & checkout
│   └── api.py                  # REST API (size prediction, product search)
│
├── ml/
│   ├── generate_dataset.py     # Generate synthetic training data (500 samples)
│   ├── train_model.py          # Train Random Forest classifier
│   ├── dataset.csv             # Training dataset (height, weight, chest, waist, gender, size)
│   └── size_model.pkl          # Serialized trained model
│
├── recommendation/
│   ├── __init__.py
│   └── engine.py               # Content-based recommendation engine
│
├── templates/
│   ├── base.html               # Base layout (navbar, footer, flash messages)
│   ├── login.html              # Login page
│   ├── register.html           # Registration page
│   ├── profile.html            # User profile & body measurements
│   ├── products.html           # Product catalog listing
│   ├── product_detail.html     # Product detail with 3D viewer & reviews
│   ├── cart.html               # Shopping cart page
│   └── checkout.html           # Checkout & order placement
│
├── static/
│   ├── css/
│   │   └── style.css           # Custom CSS (glassmorphism, dark theme, animations)
│   ├── js/
│   │   ├── search.js           # AJAX live search functionality
│   │   └── three-viewer.js     # Three.js 3D product viewer
│   └── images/                 # Product images
│
└── ecommerce products/         # Raw product data / Kaggle dataset
```

---

## 🤖 Machine Learning Pipeline

### 1. Dataset Generation (`ml/generate_dataset.py`)

A synthetic dataset of **500 samples** (125 per size class) is generated with the following features:

| Feature | Type | Range | Description |
|---|---|---|---|
| `height` | Float | 150–200 cm | User's height |
| `weight` | Float | 45–120 kg | User's weight |
| `chest` | Float | 78–130 cm | Chest circumference |
| `waist` | Float | 60–115 cm | Waist circumference |
| `gender` | Binary | 0 (Female) / 1 (Male) | User's gender |
| `size` | Categorical | S, M, L, XL | **Target label** |

Size boundaries are defined with overlapping ranges to simulate real-world measurement variability.

### 2. Model Training (`ml/train_model.py`)

```
Algorithm:       Random Forest Classifier
Estimators:      100 trees
Max Depth:       10
Test Split:      80/20 (stratified)
Random State:    42
Parallelism:     All CPU cores (n_jobs=-1)
```

**Training Steps:**
1. Load the CSV dataset
2. Encode target labels using `LabelEncoder` (S=2, M=1, L=0, XL=3)
3. Split into 80% training / 20% testing (stratified by class)
4. Train a `RandomForestClassifier` with 100 estimators
5. Evaluate using accuracy score and classification report
6. Compute and display feature importances
7. Serialize the model + label encoder to `size_model.pkl` using Joblib

### 3. Prediction at Runtime

When a user submits body measurements on the **Profile** page:
1. Measurements are sent to the `predict_size()` function
2. The serialized model is loaded from `size_model.pkl`
3. Features are vectorized: `[height, weight, chest, waist, gender_val]`
4. The model predicts the size class and returns it
5. The predicted size is stored on the user record and displayed on their profile

**Fallback:** If the ML model file is unavailable, a BMI-based heuristic is used:
- BMI < 20 → S
- BMI < 24 → M
- BMI < 28 → L
- BMI ≥ 28 → XL

---

## 🎯 Recommendation Engine

The recommendation engine (`recommendation/engine.py`) uses **content-based filtering** with the following scoring strategy:

| Signal | Weight | Description |
|---|---|---|
| Category match | +3.0 per match | Matches user's most-browsed categories |
| Tag match | +2.0 per tag | Matches tags from previously viewed products |
| Size availability | +5.0 | Product has the user's predicted size in stock |
| Product rating | +0.5 × rating | Higher-rated products get a bonus |

**Algorithm Flow:**
1. Retrieve the user's last 50 browsed products
2. Count category and tag frequencies from browsing history
3. Exclude already-viewed products from candidates
4. Filter by user's gender (including unisex products)
5. Score each candidate based on the signals above
6. Sort by score (descending), then by rating
7. Fill remaining slots with top-rated products as fallback

---

## 🗄 Database Schema

```mermaid
erDiagram
    User ||--o{ CartItem : has
    User ||--o{ Order : places
    User ||--o{ BrowsingHistory : tracks
    User ||--o{ Review : writes
    Product ||--o{ CartItem : "added to"
    Product ||--o{ OrderItem : "ordered as"
    Product ||--o{ BrowsingHistory : "viewed in"
    Product ||--o{ Review : receives
    Order ||--o{ OrderItem : contains

    User {
        int id PK
        string username UK
        string email UK
        string password_hash
        string gender
        float height
        float weight
        float chest
        float waist
        string predicted_size
        datetime created_at
    }

    Product {
        int id PK
        string name
        text description
        float price
        string category
        string image_url
        string sizes_available
        string gender
        string color
        string tags
        int stock
        float rating
        int num_reviews
        datetime created_at
    }

    CartItem {
        int id PK
        int user_id FK
        int product_id FK
        int quantity
        string size
        datetime added_at
    }

    Order {
        int id PK
        int user_id FK
        float total_amount
        string status
        text shipping_address
        datetime created_at
    }

    OrderItem {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        string size
        float price
    }

    BrowsingHistory {
        int id PK
        int user_id FK
        int product_id FK
        datetime viewed_at
    }

    Review {
        int id PK
        int user_id FK
        int product_id FK
        int rating
        text comment
        datetime created_at
    }
```

---

## 🔌 API Endpoints

### Web Routes

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/` | ❌ | Product catalog (home page) |
| `GET` | `/products` | ❌ | Product catalog with filters & pagination |
| `GET` | `/product/<id>` | ❌ | Product detail page |
| `POST` | `/product/<id>/review` | ✅ | Submit a product review |
| `GET/POST` | `/register` | ❌ | User registration |
| `GET/POST` | `/login` | ❌ | User login |
| `GET` | `/logout` | ✅ | User logout |
| `GET/POST` | `/profile` | ✅ | View/update profile & body measurements |
| `GET` | `/cart` | ✅ | View shopping cart |
| `POST` | `/cart/add/<id>` | ✅ | Add product to cart |
| `POST` | `/cart/update/<id>` | ✅ | Update cart item quantity |
| `POST` | `/cart/remove/<id>` | ✅ | Remove item from cart |
| `GET/POST` | `/checkout` | ✅ | Checkout and place order |

### REST API

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/predict-size` | Predict clothing size from body measurements |
| `GET` | `/api/search?q=<query>` | Search products (returns JSON for auto-suggest) |

#### Size Prediction API — Request

```json
POST /api/predict-size
Content-Type: application/json

{
    "height": 175,
    "weight": 72,
    "chest": 96,
    "waist": 82,
    "gender": "male"
}
```

#### Size Prediction API — Response

```json
{
    "size": "M",
    "confidence": 0.87,
    "method": "ml_model",
    "probabilities": {
        "S": 0.05,
        "M": 0.87,
        "L": 0.06,
        "XL": 0.02
    }
}
```

---

## 🚀 Installation & Setup

### Prerequisites

- **Python 3.10+** installed ([Download](https://www.python.org/downloads/))
- **pip** package manager (comes with Python)
- **Git** (optional, for cloning)

### Step-by-Step Setup

#### 1. Clone the Repository

```bash
git clone https://github.com/your-username/tradewave.git
cd tradewave
```

#### 2. Create a Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

The `requirements.txt` includes:
```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-WTF==1.2.1
Werkzeug==3.0.1
scikit-learn==1.3.2
pandas==2.1.4
numpy==1.26.2
joblib==1.3.2
email-validator==2.1.0
```

#### 4. Generate the ML Dataset & Train the Model

```bash
# Generate synthetic training data (500 samples)
python ml/generate_dataset.py

# Train the Random Forest model
python ml/train_model.py
```

This will create:
- `ml/dataset.csv` — Training data
- `ml/size_model.pkl` — Serialized trained model

#### 5. Seed the Database with Sample Products

```bash
python seed_data.py
```

This populates the database with **20 curated products** across 5 categories (T-Shirts, Jeans, Jackets, Dresses, Shoes).

#### 6. (Optional) Create a Test User

```bash
python create_test_user.py
```

#### 7. Run the Application

```bash
python app.py
```

The application will start on **http://localhost:5000**

### Environment Variables (Optional)

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `dev-secret-key-change-in-production` | Flask secret key for sessions |
| `DATABASE_URL` | `sqlite:///ecommerce.db` | Database connection string |

**Example for MySQL:**
```bash
export DATABASE_URL="mysql+pymysql://user:password@localhost/ecommerce_db"
```

---

## 📖 Usage Guide

### 1. Register & Login
- Visit `http://localhost:5000/register` to create an account
- Provide username, email, and password

### 2. Complete Your Profile
- Navigate to **Profile & Size** from the dropdown menu
- Enter your body measurements: height (cm), weight (kg), chest (cm), waist (cm)
- Select your gender
- Click **Save** — the ML model will automatically predict your ideal clothing size

### 3. Browse & Shop
- Browse the product catalog with category filters and sorting options
- Use the **live search bar** to find specific products instantly
- View product details with the **3D product viewer**
- Check your **predicted size** displayed on each product page

### 4. Personalized Recommendations
- As you browse products, the system tracks your history
- The recommendation engine learns your preferences
- Personalized picks appear on the catalog page

### 5. Cart & Checkout
- Add products to cart with your preferred size and quantity
- Review your cart, update quantities, or remove items
- Proceed to checkout with a shipping address to place your order

### 6. Reviews
- On any product detail page, submit a star rating (1–5) and optional comment
- Average ratings update in real-time

---

## 🔮 Future Enhancements

- [ ] **Collaborative Filtering** — Combine with content-based for hybrid recommendations
- [ ] **Deep Learning Size Prediction** — Upgrade from Random Forest to a neural network
- [ ] **Image-Based Search** — Upload a photo to find similar products
- [ ] **Payment Gateway Integration** — Razorpay / Stripe integration
- [ ] **Order Tracking Dashboard** — Real-time order status updates
- [ ] **Admin Panel** — Product management, analytics, and user management
- [ ] **Email Notifications** — Order confirmation and shipping updates
- [ ] **Wishlist Feature** — Save products for later
- [ ] **Multi-language Support** — Internationalization (i18n)
- [ ] **Deploy to Cloud** — Docker containerization + deployment on AWS/GCP/Azure

---

## 📄 License

This project is developed for educational and academic purposes.

---

<p align="center">
  Built with ❤️ using <strong>Flask</strong>, <strong>Scikit-learn</strong>, <strong>Bootstrap 5</strong> & <strong>Three.js</strong>
</p>
