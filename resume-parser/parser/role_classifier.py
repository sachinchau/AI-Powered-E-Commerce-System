from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

MODEL_PATH = Path(__file__).resolve().parent / "role_model.pkl"

TRAINING_SAMPLES = [
    ("python flask django sql mysql rest api backend developer", "Software Developer"),
    ("javascript react angular node html css frontend web developer", "Frontend Developer"),
    ("machine learning deep learning tensorflow pytorch nlp data scientist", "Data Scientist"),
    ("aws docker kubernetes linux devops ci cd jenkins cloud", "DevOps Engineer"),
    ("sql excel power bi tableau data analysis reporting", "Data Analyst"),
    ("project management agile scrum leadership team lead", "Project Manager"),
    ("java spring hibernate microservices backend enterprise", "Backend Developer"),
    ("android ios swift kotlin mobile app developer flutter", "Mobile Developer"),
    ("network security firewall cyber security analyst", "Security Analyst"),
    ("ui ux figma wireframe prototype design product designer", "UI/UX Designer"),
]

_pipeline = None


def get_pipeline() -> Pipeline:
    global _pipeline
    if _pipeline is not None:
        return _pipeline
    if MODEL_PATH.exists():
        _pipeline = joblib.load(MODEL_PATH)
    else:
        texts = [t[0] for t in TRAINING_SAMPLES]
        labels = [t[1] for t in TRAINING_SAMPLES]
        _pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("clf", MultinomialNB()),
        ])
        _pipeline.fit(texts, labels)
        joblib.dump(_pipeline, MODEL_PATH)
    return _pipeline


def predict_role(text: str, skills=None) -> tuple:
    combined = text.lower()
    if skills:
        combined += " " + " ".join(s.lower() for s in skills)
    pipe = get_pipeline()
    proba = pipe.predict_proba([combined[:5000]])[0]
    idx = proba.argmax()
    return pipe.classes_[idx], float(proba[idx])
