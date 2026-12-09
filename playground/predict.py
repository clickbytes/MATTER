#!/usr/bin/env python3
"""Lock the predictions before a run, and check that they were not changed after.

    python playground/predict.py lock [FILE]   stamp FILE (default predictions.json) with its date and sha256 (writes FILE with .lock.json)
    python playground/predict.py check         say whether every predictions*.json still has its locked hash

A locked file is never rewritten: a new round of nodes gets a new file (predictions-2.json, ...), written and locked before those nodes run.
"""
import datetime, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PRED, LOCK = os.path.join(HERE, "predictions.json"), os.path.join(HERE, "predictions.lock.json")


def files():
    return sorted(f for f in os.listdir(HERE) if f.startswith("predictions") and f.endswith(".json") and not f.endswith(".lock.json"))


def lock_of(name):
    return os.path.join(HERE, name[:-len(".json")] + ".lock.json")


def sha(name="predictions.json"):
    return hashlib.sha256(open(os.path.join(HERE, name), "rb").read()).hexdigest()


def all_nodes():
    nodes = {}
    for name in files():
        nodes.update(json.load(open(os.path.join(HERE, name), encoding="utf-8"))["nodes"])
    return nodes


def status():
    parts = []
    for name in files():
        if not os.path.exists(lock_of(name)):
            parts.append("%s not locked" % name)
            continue
        lock = json.load(open(lock_of(name)))
        parts.append(("%s unchanged since %s" % (name, lock["date"])) if lock["sha256"] == sha(name) else "%s CHANGED AFTER THE LOCK of %s" % (name, lock["date"]))
    return "; ".join(parts)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "lock":
        name = sys.argv[2] if len(sys.argv) > 2 else "predictions.json"
        if os.path.exists(lock_of(name)):
            sys.exit("%s is already locked. A locked prediction is not rewritten; add a new file for a new round." % name)
        json.dump({"date": datetime.date.today().isoformat(), "sha256": sha(name)}, open(lock_of(name), "w"), indent=1)
    print(status())
