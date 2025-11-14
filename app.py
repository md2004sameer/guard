"""
app.py
Simple Flask app exposing a /predict endpoint and serving a static frontend.
"""
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from model_utils import load_model, load_all_models, preprocess_single, MODEL_PATH
import db_utils

# ensure DB exists
db_utils.init_db()

app = Flask(__name__, static_folder="static")


models = load_all_models()
model = models.get('logreg') or next(iter(models.values()), None)
print(f"Available models: {list(models.keys())}")
if model:
    print("Default model loaded.")
else:
    print("No model loaded. Run train.py first.")


@app.route("/", methods=["GET"])
def index():
    # Serve the static frontend
    return send_from_directory(app.static_folder, "index.html")


@app.route("/predict", methods=["POST"])
def predict():
    global model
    if model is None:
        return jsonify({"error": "Model not found. Run train.py first."}), 500

    payload = request.get_json() or {}
    # If user_age missing and method is upi, try to fetch from UPI profiles
    if payload.get("user_age") is None:
        if payload.get("method") == "upi" and payload.get("receiver_id"):
            prof = db_utils.get_profile(payload.get("receiver_id"))
            if prof and prof.get("age"):
                payload["user_age"] = prof.get("age")
    try:
        X = preprocess_single(payload)
        # run all available models and combine
        model_probs = {}
        for name, m in models.items():
            try:
                p = float(m.predict_proba(X)[0, 1])
            except Exception:
                # some models may not implement predict_proba
                p = float(m.predict(X)[0])
            model_probs[name] = p

        # ensemble probability: average of model probabilities (if multiple models)
        if model_probs:
            ensemble_prob = sum(model_probs.values()) / len(model_probs)
        else:
            return jsonify({"error": "No models available"}), 500

        prob = float(ensemble_prob)
        # If frontend sent very sparse payload (no behavioral features),
        # lower confidence for card payments to avoid marking minimal checkouts as fraud.
        features_provided = any(k in payload for k in [
            "merchant_risk",
            "transactions_24h",
            "location_distance",
            "time_delta",
            "user_age",
        ])
        low_confidence = not features_provided
        if low_confidence and payload.get("method") == "card":
            # scale down probability to be conservative for minimal card payloads
            prob = prob * 0.5
        # Map probability (0..1) to a 1..100 integer score for UI
        score = int(round(prob * 100))
        if score < 1:
            score = 1
        if score > 100:
            score = 100
        label = int(prob > 0.5)
        verdict = "FRAUD" if label == 1 else "OK"

        # Echo back some of the original transaction metadata if provided
        transaction = {
            "transaction_id": payload.get("transaction_id"),
            "timestamp": payload.get("timestamp"),
            "receiver_name": payload.get("receiver_name"),
            "receiver_id": payload.get("receiver_id"),
            "method": payload.get("method"),
            "amount": payload.get("amount"),
            "location_distance": payload.get("location_distance"),
        }

        resp = {
            "probability": prob,
            "score": score,
            "is_fraud": label,
            "verdict": verdict,
            "transaction": transaction,
            "per_model": model_probs,
        }
        if low_confidence:
            resp["confidence"] = "low"
        return jsonify(resp)
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/upi_profile", methods=["POST"])
def upi_profile():
    data = request.get_json() or {}
    upi_id = data.get("upi_id")
    if not upi_id:
        return jsonify({"error": "upi_id required"}), 400
    try:
        db_utils.upsert_profile(upi_id=upi_id, name=data.get("name"), age=data.get("age"), location=data.get("location"))
        return jsonify({"status": "ok"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    # Run dev server. Try to bind to FD_PORT (env) or 5000; if port is busy, try next few ports.
    import os

    start_port = int(os.environ.get("FD_PORT", "5000"))
    max_tries = 10
    for p in range(start_port, start_port + max_tries):
        try:
            print(f"Starting server on port {p}...")
            app.run(host="0.0.0.0", port=p, debug=True)
            break
        except OSError as e:
            print(f"Port {p} unavailable: {e}")
            if p == start_port + max_tries - 1:
                print(f"Could not bind to any port between {start_port} and {start_port+max_tries-1}. Exiting.")
                raise
