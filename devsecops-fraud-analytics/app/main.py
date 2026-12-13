"""Fraud Analytics API with API-key authentication and audit logging."""
import logging
import os
import secrets
from collections import Counter

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, Field

from app.model import score

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
audit = logging.getLogger("audit")

app = FastAPI(title="DevSecOps Fraud Analytics", version="1.0.0")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
stats: Counter = Counter()  # in memory: resets on restart


def require_api_key(key: str | None = Security(api_key_header)) -> None:
    expected = os.getenv("API_KEY")  # never hard-code secrets
    if not expected or not key or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transaction_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,40}$")
    amount: float = Field(gt=0, le=1_000_000, allow_inf_nan=False)
    hour: int = Field(ge=0, le=23)
    is_foreign: bool
    txns_last_hour: int = Field(ge=0, le=1000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", dependencies=[Depends(require_api_key)])
def predict(txn: Transaction):
    result = score(txn.amount, txn.hour, txn.is_foreign, txn.txns_last_hour)
    stats[result["decision"]] += 1
    audit.info("txn=%s decision=%s probability=%s",
               txn.transaction_id, result["decision"], result["probability"])
    return {"transaction_id": txn.transaction_id, **result}


@app.get("/analytics", dependencies=[Depends(require_api_key)])
def analytics():
    return {"total": sum(stats.values()), "by_decision": dict(stats)}
