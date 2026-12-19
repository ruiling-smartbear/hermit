"""Start an episode and bind the simulator client into a Codex workspace."""
from pathlib import Path
import shutil

from shop import request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "runtime"


def prepare(task, work):
    session = request(ROOT / "public/shop.sock", goal=task["metadata"]["goal"])
    if session["instruction"] != task["instruction"]:
        request(ROOT / "public/shop.sock", token=session["token"], close=True)
        raise ValueError("WebShop goal changed, rebuild tasks with this catalogue")
    (work / ".session").write_text(session["token"])
    work.with_suffix(".token").write_text(session["token"])
    shutil.copyfile(HERE / "shop.py", work / "shop.py")
    return [{"source": ROOT / "public", "at": "store"}]


def collect(task, work, log):
    key = work.with_suffix(".token")
    token = key.read_text()
    key.unlink()
    return {"session": token}
