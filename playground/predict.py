#!/usr/bin/env python3
"""Lock the predictions before a run, and check that they were not changed after.

    python playground/predict.py lock      stamp predictions.json with its date and sha256 (writes predictions.lock.json)
    python playground/predict.py check     say whether predictions.json still has the locked hash
"""
import datetime, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRED, LOCK = os.path.join(HERE, "predictions.json"), os.path.join(HERE, "predictions.lock.json")


def sha():
    return hashlib.sha256(open(PRED, "rb").read()).hexdigest()


def status():
    if not os.path.exists(LOCK):
        return "not locked"
    lock = json.load(open(LOCK))
    return ("unchanged since %s" % lock["date"]) if lock["sha256"] == sha() else "CHANGED AFTER THE LOCK of %s" % lock["date"]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "lock":
        if os.path.exists(LOCK):
            sys.exit("already locked: %s. A locked prediction is not rewritten; add a new file for a new round." % status())
        json.dump({"date": datetime.date.today().isoformat(), "sha256": sha()}, open(LOCK, "w"), indent=1)
    print(status())
