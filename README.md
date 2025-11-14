# Fraud detector demo (synthetic)

you can access the website using this link : https://guard-0lbi.onrender.com

This is a minimal demo that trains a small logistic regression model on a synthetic dataset to detect likely fraudulent transactions. It includes:

- `train.py` - generate data, train model and save `model.joblib`
- `app.py` - Flask app exposing `/predict` and serving a small frontend
- `static/index.html` and `static/app.js` - simple UI to try the model
- `model_utils.py` - helper functions for loading and preprocessing

Quick start (macOS / zsh):

1. Create a virtualenv (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Train the model:

```bash
python train.py
```

3. Run the app (in the same env):

```bash
python app.py
```

Open http://localhost:5000 in a browser and try the form.

Notes and next steps:
- This uses a synthetic dataset. For real fraud detection, collect labeled transactions and add richer features.
- Consider using stronger models, feature engineering, and careful evaluation (ROC, precision@k, calibration).

Deployment (Docker)
-------------------
This repository includes a simple Dockerfile that installs dependencies, trains a small synthetic model during image build, and exposes the Flask app via Gunicorn.

Build the image:

```bash
docker build -t fraud-demo:latest .
```

Run locally (port 8000):

```bash
docker run -p 8000:8000 -e PORT=8000 fraud-demo:latest
```

Notes:
- The Docker build runs `python train.py` during image creation to produce `model.joblib`. For production, produce and package a validated model separately.
- You can deploy the app with any container platform (Kubernetes, ECS, Heroku container registry). For Heroku, the provided `Procfile` runs Gunicorn.
