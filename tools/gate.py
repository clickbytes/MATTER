#!/usr/bin/env python3
"""The gate before a commit or a merge: one command, one exit code, nothing piped.

    python tools/gate.py            build.py --check, then build.py --test (under WSL on Windows, for the Linux-only suites)
    python tools/gate.py --no-wsl   the same, with --test run on this machine

Exit 0 only if every step exits 0. Each step is its own process; the exit code of that process is the only thing read.
Standard library only. The Linux-only suites (Q-0002 and after) need Linux x86-64 and gcc; on Windows they run in WSL.
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WSL_DISTRO = "Ubuntu-24.04"


def wsl_path(path):
    drive, rest = path[0].lower(), path[3:].replace("\\", "/")
    return "/mnt/%s/%s" % (drive, rest)


def step(label, argv):
    print("\n### gate: %s" % label, flush=True)
    code = subprocess.run(argv, cwd=ROOT).returncode
    print("### gate: %s exit %d" % (label, code), flush=True)
    return code


def main(argv):
    no_wsl = "--no-wsl" in argv
    if step("check", [sys.executable, "build.py", "--check"]) != 0:
        return 1
    if no_wsl or not sys.platform.startswith("win"):
        return step("test", [sys.executable, "build.py", "--test"])
    cmd = "cd %s && python3 build.py --test" % wsl_path(ROOT)
    return step("test (WSL %s)" % WSL_DISTRO, ["wsl", "-d", WSL_DISTRO, "--", "bash", "-lc", cmd])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
