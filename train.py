"""
train.py
Generate a small synthetic transaction dataset, train a LogisticRegression fraud detector,
evaluate it, and save the model to disk as `model.joblib`.
"""

from pathlib import Path
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
import joblib


MODEL_PATH = Path(__file__).parent / "model.joblib"
MODEL_DT_PATH = Path(__file__).parent / "model_dt.joblib"


def make_synthetic_data(n=10000, random_state=42):
    rng = np.random.RandomState(random_state)
    # amount in rupees, skewed
    amount = rng.exponential(scale=2000, size=n)
    # payment method: upi or card (one-hot-ish)
    methods = rng.choice(["upi", "card"], size=n, p=[0.5, 0.5])
    method_upi = (methods == "upi").astype(int)
    method_card = (methods == "card").astype(int)
    merchant_risk = rng.beta(2, 8, size=n)  # 0..1
    transactions_24h = rng.poisson(lam=2, size=n)
    location_distance = rng.exponential(scale=5, size=n)  # km
    time_delta = rng.exponential(scale=60, size=n)  # minutes since last tx
    user_age = rng.randint(18, 80, size=n)

    # Simple rule to create labels: high amount + risky merchant or many txs -> fraud
    base_score = (
        0.0003 * amount
        + 2.5 * merchant_risk
        + 0.05 * transactions_24h
        + 0.02 * (location_distance > 20).astype(int)
    )
    # UPI has slightly lower fraud baseline here; card slightly higher
    base_score += 0.3 * method_card - 0.2 * method_upi

    prob = 1 / (1 + np.exp(-base_score))
    # Add noise
    prob = 0.1 * rng.rand(n) + 0.9 * prob
    labels = (prob > 0.5).astype(int)

    df = pd.DataFrame(
        {
            "amount": amount,
            "method_upi": method_upi,
            "method_card": method_card,
            "merchant_risk": merchant_risk,
            "transactions_24h": transactions_24h,
            "location_distance": location_distance,
            "time_delta": time_delta,
            "user_age": user_age,
            "is_fraud": labels,
        }
    )
    return df


def train_and_save(df, output_path=MODEL_PATH):
    X = df[
        [
            "amount",
            "method_upi",
            "method_card",
            "merchant_risk",
            "transactions_24h",
            "location_distance",
            "time_delta",
            "user_age",
        ]
    ]
    y = df["is_fraud"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = LogisticRegression(max_iter=1000, class_weight="balanced")
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, preds)
    try:
        auc = roc_auc_score(y_test, probs)
    except Exception:
        auc = float("nan")

    print(f"Trained model: accuracy={acc:.4f}, auc={auc:.4f}")

    joblib.dump(model, output_path)
    print(f"Saved model to: {output_path}")


def train_and_save_dt(df, output_path=MODEL_DT_PATH):
    X = df[
        [
            "amount",
            "method_upi",
            "method_card",
            "merchant_risk",
            "transactions_24h",
            "location_distance",
            "time_delta",
            "user_age",
        ]
    ]
    y = df["is_fraud"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    dt = DecisionTreeClassifier(random_state=42, class_weight="balanced")
    dt.fit(X_train, y_train)

    preds = dt.predict(X_test)
    probs = dt.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, preds)
    try:
        auc = roc_auc_score(y_test, probs)
    except Exception:
        auc = float("nan")

    print(f"Trained DecisionTree: accuracy={acc:.4f}, auc={auc:.4f}")
    joblib.dump(dt, output_path)
    print(f"Saved DecisionTree to: {output_path}")


def main():
    print("Generating synthetic dataset...")
    df = make_synthetic_data(n=12000)
    train_and_save(df)
    # also train a Decision Tree model and save it
    train_and_save_dt(df)


if __name__ == "__main__":
    main()
