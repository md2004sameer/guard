"""
Simple smoke test: ensure a trained model can be loaded and returns a probability.

Run after `python train.py` completes.
"""
from model_utils import load_model, preprocess_single
import db_utils


def main():
    # ensure DB and insert a sample UPI profile to supply age
    db_utils.init_db()
    db_utils.upsert_profile(upi_id="sample@upi", name="Test User", age=40, location="Mumbai")

    m = load_model()
    sample = {
        "amount": 3500,
        "method": "upi",
        "merchant_risk": 0.8,
        "transactions_24h": 5,
        "location_distance": 25,
        "time_delta": 10,
        # do NOT provide user_age; it should be filled from UPI profile via app/db_utils in real flow
        "receiver_id": "sample@upi",
    }
    X = preprocess_single(sample)
    prob = float(m.predict_proba(X)[0, 1])
    score = int(round(prob * 100))
    if score < 1:
        score = 1
    if score > 100:
        score = 100
    label = int(prob > 0.5)
    verdict = 'FRAUD' if label == 1 else 'OK'
    print(f"Sample probability: {prob:.4f}, score: {score}, verdict: {verdict}")


if __name__ == "__main__":
    main()
