"""
Train a Random Forest classifier to predict clothing size from body measurements.
Input features: height, weight, chest, waist, gender
Target: size (S, M, L, XL)
"""
import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder
import joblib

def train():
    # Load dataset
    data_path = os.path.join(os.path.dirname(__file__), "dataset.csv")
    if not os.path.exists(data_path):
        print("Dataset not found. Generating...")
        from generate_dataset import main as gen
        gen()

    df = pd.read_csv(data_path)
    print(f"Dataset loaded: {df.shape[0]} samples, {df.shape[1]} features")
    print(f"\nSize distribution:\n{df['size'].value_counts()}")

    # Features and labels
    X = df[["height", "weight", "chest", "waist", "gender"]].values
    le = LabelEncoder()
    y = le.fit_transform(df["size"])  # S=2, M=1, L=0, XL=3

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train Random Forest
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n--- Model Evaluation ---")
    print(f"Accuracy: {acc:.4f}")
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    # Feature importance
    importances = model.feature_importances_
    feature_names = ["height", "weight", "chest", "waist", "gender"]
    print("Feature Importances:")
    for name, imp in sorted(zip(feature_names, importances), key=lambda x: -x[1]):
        print(f"  {name}: {imp:.4f}")

    # Save model and label encoder
    model_path = os.path.join(os.path.dirname(__file__), "size_model.pkl")
    joblib.dump({"model": model, "label_encoder": le}, model_path)
    print(f"\nModel saved to: {model_path}")

    return model, le

if __name__ == "__main__":
    train()
