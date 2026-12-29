import os
import socket
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Quiz Score Lab")

@app.get("/")
def home():
    return {"version": os.getenv("VERSION", "v1"), "server": socket.gethostname(),
            "try": "/score?correct=8&total=10"}

@app.get("/score")
def score(correct: int, total: int):
    if total <= 0 or not 0 <= correct <= total:
        raise HTTPException(400, "Use total > 0 and 0 <= correct <= total")
    return {"percentage": round(100 * correct / total, 2), **home()}

@app.get("/health")
def health():
    return {"status": "ok"}
