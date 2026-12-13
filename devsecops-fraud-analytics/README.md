# DevSecOps Fraud Analytics

A simple base project: a fraud-scoring REST API with security built into the pipeline.

## Structure
- `app/model.py`: fraud model (logistic regression + reason rules)
- `app/main.py`: API, authentication, validation, audit log
- `tests/`: unit tests
- `Dockerfile`, `docker-compose.yml`: hardened container
- `.github/workflows/devsecops.yml`: test, SAST, dependency, secret and image scans

## Run locally (Python 3.12+)
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements-dev.txt
    export API_KEY=my-secret-key     # PowerShell: $env:API_KEY="my-secret-key"
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000/docs, click **Authorize**, enter your key and try `/predict`.

## Run with Docker
    cp .env.example .env             # then edit the key
    docker compose up --build

## Test
    python -m pytest -q

## Limitations
The model is trained on synthetic data, so it is for demonstration only.
Analytics counts are kept in memory and reset on restart.
