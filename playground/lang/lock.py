"""Lock the tasks, the rule, the contract, the runner and the prediction of the tournament, and check that they are unchanged.

    python playground/lang/lock.py lock     writes LOCK.json (refuses if it exists)
    python playground/lang/lock.py          says whether every locked file still has its hash
"""
import datetime, glob, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.path.join(HERE, "LOCK.json")


def files():
    names = ["RULE.md", "CONTRACT.md", "PREDICTION.md", "runner.py", "tasks.py"] + sorted("tasks/" + os.path.basename(p) for p in glob.glob(os.path.join(HERE, "tasks", "*")))
    return names


def digest(name):
    data = open(os.path.join(HERE, name), "rb").read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def status():
    if not os.path.exists(LOCK):
        return ["not locked"]
    lock = json.load(open(LOCK))
    bad = [n for n, h in lock["files"].items() if not os.path.exists(os.path.join(HERE, n)) or digest(n) != h]
    extra = [n for n in files() if n not in lock["files"]]
    return ["CHANGED AFTER THE LOCK of %s: %s" % (lock["date"], n) for n in bad + extra] or ["unchanged since %s (%d files)" % (lock["date"], len(lock["files"]))]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "lock":
        if os.path.exists(LOCK):
            sys.exit("already locked; a locked rule is not rewritten")
        json.dump({"date": datetime.date.today().isoformat(), "files": {n: digest(n) for n in files()}}, open(LOCK, "w", newline="\n"), indent=1)
    print("\n".join(status()))
