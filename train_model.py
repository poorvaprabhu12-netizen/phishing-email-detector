import os
import re
import pickle

import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

print("Loading dataset...")
df = pd.read_csv("Phishing_Email.csv")
df = df.drop(columns=["Unnamed: 0"])
df = df.dropna(subset=["Email Text"])
df = df.reset_index(drop=True)

df["label"] = (df["Email Type"] == "Phishing Email").astype(int)

# Cap extreme outlier length (one row in the raw file is ~17M characters —
# a parsing artifact, not a real email)
MAX_CHARS = 5000
df["Email Text"] = df["Email Text"].str.slice(0, MAX_CHARS)

print("Shape after cleaning:", df.shape)
print(df["label"].value_counts())


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"<.*?>", " ", text)               # remove HTML tags
    text = re.sub(r"http\S+|www\.\S+", " ", text)     # remove URLs
    # remove punctuation & numbers
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


print("\nCleaning text...")
df["clean_text"] = df["Email Text"].apply(clean_text)

# -------------------------------
# Handcrafted structural/metadata features
# -------------------------------
URL_PATTERN = re.compile(r"http\S+|www\.\S+")
URGENCY_WORDS = [
    "urgent", "verify", "suspended", "act now", "limited time", "click here",
    "confirm", "password", "account", "immediately", "winner", "congratulations",
    "free", "click", "bank", "security", "update your", "log in", "login",
    "restricted", "expire", "click below"
]
FEATURE_NAMES = ["url_count", "exclaim_count",
                 "digit_count", "upper_words", "length", "urgency_count"]


def extract_features(text):
    text = str(text)
    lower = text.lower()

    url_count = len(URL_PATTERN.findall(text))
    exclaim_count = text.count("!")
    digit_count = sum(c.isdigit() for c in text)
    upper_words = sum(1 for w in text.split() if w.isupper() and len(w) > 1)
    length = len(text)
    urgency_count = sum(lower.count(word) for word in URGENCY_WORDS)

    return [url_count, exclaim_count, digit_count, upper_words, length, urgency_count]


print("\nExtracting handcrafted features...")
feature_rows = df["Email Text"].apply(extract_features)
handcrafted = pd.DataFrame(feature_rows.tolist(), columns=FEATURE_NAMES)

# Log-scale to tame skew, then min-max to [0, 1] (non-negative, required for Naive Bayes)
handcrafted_log = np.log1p(handcrafted)
log_min = handcrafted_log.min()
log_max = handcrafted_log.max()
handcrafted_scaled = (handcrafted_log - log_min) / (log_max - log_min + 1e-9)

print("\nBuilding TF-IDF...")
vectorizer = TfidfVectorizer(max_features=3000, stop_words="english", min_df=3)
X_tfidf = vectorizer.fit_transform(df["clean_text"])

X_handcrafted = csr_matrix(handcrafted_scaled.values.astype(np.float32))
X = hstack([X_tfidf, X_handcrafted]).tocsr()
y = df["label"].values

print("Combined feature matrix shape:", X.shape)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print("Train:", X_train.shape, " Test:", X_test.shape)

results = []
models = {}

print("\n=== Training Logistic Regression ===")
models["logistic"] = LogisticRegression(max_iter=1000)
models["logistic"].fit(X_train, y_train)

print("=== Training Random Forest ===")
models["random_forest"] = RandomForestClassifier(
    n_estimators=150, random_state=42, n_jobs=-1)
models["random_forest"].fit(X_train, y_train)

print("=== Training Naive Bayes ===")
models["naive_bayes"] = MultinomialNB()
models["naive_bayes"].fit(X_train, y_train)

print("=== Training Neural Network (MLP) ===")
models["neural_network"] = MLPClassifier(
    hidden_layer_sizes=(64, 32), max_iter=200, early_stopping=True, random_state=42
)
models["neural_network"].fit(X_train, y_train)

print("\n=== FINAL RESULTS ===")
for name, model in models.items():
    pred = model.predict(X_test)
    acc = accuracy_score(y_test, pred)
    prec = precision_score(y_test, pred)
    rec = recall_score(y_test, pred)
    f1 = f1_score(y_test, pred)
    print(f"{name:15s} Acc={acc*100:.2f}%  Prec={prec*100:.2f}%  Rec={rec*100:.2f}%  F1={f1*100:.2f}%")
    results.append({"model": name, "accuracy": acc,
                   "precision": prec, "recall": rec, "f1": f1})

artifacts = {
    "vectorizer": vectorizer,
    "logistic": models["logistic"],
    "random_forest": models["random_forest"],
    "naive_bayes": models["naive_bayes"],
    "neural_network": models["neural_network"],
    "feature_names": FEATURE_NAMES,
    "urgency_words": URGENCY_WORDS,
    "max_chars": MAX_CHARS,
    "log_min": log_min.values,
    "log_max": log_max.values,
    "results": results,
}

try:
    output_path = os.path.abspath("phishing_artifacts.pkl")
    print(f"\nSaving model artifacts to: {output_path}")
    with open("phishing_artifacts.pkl", "wb") as f:
        pickle.dump(artifacts, f)
    print("SUCCESS: phishing_artifacts.pkl saved.")
    print("Keys saved:", list(artifacts.keys()))
except Exception as e:
    print("FAILED TO SAVE phishing_artifacts.pkl")
    print("Error:", repr(e))
    raise
