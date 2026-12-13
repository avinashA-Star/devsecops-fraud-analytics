"""Fraud model: logistic regression trained on synthetic data, plus simple rules."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def _training_data(n: int = 5000, seed: int = 42):
    rng = np.random.default_rng(seed)
    amount = rng.exponential(3000, n)
    hour = rng.integers(0, 24, n)
    foreign = rng.binomial(1, 0.1, n)
    recent = rng.poisson(2, n)
    risk = (amount / 5000 + (hour < 5) * 1.5 + foreign * 2 + recent * 0.4
            + rng.normal(0, 0.5, n))
    labels = (risk > 4).astype(int)
    return np.column_stack([amount, hour < 5, foreign, recent]), labels


_model = make_pipeline(StandardScaler(), LogisticRegression())
_model.fit(*_training_data())


def score(amount: float, hour: int, is_foreign: bool, txns_last_hour: int) -> dict:
    features = [[amount, int(hour < 5), int(is_foreign), txns_last_hour]]
    probability = float(_model.predict_proba(features)[0][1])

    reasons = []
    if amount > 10000:
        reasons.append("High amount")
    if hour < 5:
        reasons.append("Night-time transaction")
    if is_foreign:
        reasons.append("Foreign location")
    if txns_last_hour > 5:
        reasons.append("Many transactions in the last hour")

    if probability >= 0.8:
        decision = "BLOCK"
    elif probability >= 0.4:
        decision = "REVIEW"
    else:
        decision = "APPROVE"

    return {"probability": round(probability, 3), "decision": decision, "reasons": reasons}
