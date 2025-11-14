"""
model_utils.py
Helpers for saving/loading the model and preprocessing single transaction inputs.
"""
from pathlib import Path
import numpy as np
import joblib
import pandas as pd


MODEL_PATH = Path(__file__).parent / "model.joblib"
MODEL_DT_PATH = Path(__file__).parent / "model_dt.joblib"


def load_model(path: str | Path = MODEL_PATH):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Model file not found at {path}. Run train.py first.")
    return joblib.load(path)


def load_all_models():
    """Load available models and return a dict: {'logreg': model, 'dt': model} if present."""
    models = {}
    if MODEL_PATH.exists():
        try:
            models['logreg'] = joblib.load(MODEL_PATH)
        except Exception:
            pass
    if MODEL_DT_PATH.exists():
        try:
            models['dt'] = joblib.load(MODEL_DT_PATH)
        except Exception:
            pass
    return models


def preprocess_single(payload: dict):
    """Turn a JSON-like payload into a 2D numpy array for model.predict/_proba.

    Expected keys: amount, method ("upi" or "card") or method_upi/method_card,
    merchant_risk, transactions_24h, location_distance, time_delta, user_age
    """
    # Accept either method name or explicit one-hot fields
    if "method" in payload:
        method = payload.get("method")
        method_upi = 1 if str(method).lower() == "upi" else 0
        method_card = 1 if str(method).lower() == "card" else 0
    else:
        method_upi = int(payload.get("method_upi", 0))
        method_card = int(payload.get("method_card", 0))

    amount = float(payload.get("amount", 0.0))
    # sensible defaults when features are not provided by the caller/front-end
    merchant_risk = float(payload.get("merchant_risk", 0.0))
    transactions_24h = float(payload.get("transactions_24h", 0.0))
    # use a moderate default location distance and time delta to avoid marking
    # missing values as suspicious (e.g., time_delta=0 implies immediate repeat)
    location_distance = float(payload.get("location_distance", 5.0))
    time_delta = float(payload.get("time_delta", 60.0))
    # user_age should be provided by the caller (e.g., via UPI profile). If missing, fall back to 30.
    user_age = float(payload.get("user_age", 30.0))

    # Build a DataFrame with the same column names used during training so
    # scikit-learn receives valid feature names and avoids warnings.
    cols = [
        "amount",
        "method_upi",
        "method_card",
        "merchant_risk",
        "transactions_24h",
        "location_distance",
        "time_delta",
        "user_age",
    ]
    values = [
        amount,
        method_upi,
        method_card,
        merchant_risk,
        transactions_24h,
        location_distance,
        time_delta,
        user_age,
    ]
    df = pd.DataFrame([values], columns=cols)
    return df
