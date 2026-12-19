"""Consume one simulator result, never an agent-reported score."""
import json
from pathlib import Path
import re

from client.shop import request

ROOT = Path(__file__).resolve().parent / "runtime"


def score(task, output):
    token = output.extra["task"]["session"]
    if not re.fullmatch("[0-9a-f]{32}", token):
        raise ValueError("invalid WebShop session")
    path = ROOT / "results" / token
    if not path.exists():
        request(ROOT / "public/shop.sock", token=token, close=True)
        return {"score": 0.0, "feedback": "no purchase"}
    result = json.loads(path.read_text())
    if result["goal"] != task["metadata"]["goal"]:
        raise ValueError("wrong WebShop goal")
    path.unlink()
    return {"score": result["score"], "feedback": "episode ended"}
