"""
The only file in this suite that ever touches /app. Every invocation
of the submitted `changepoints` package -- whether through its module
interface or its CLI -- goes through the helpers here, and every one
of them runs the submitted code as the unprivileged `solver` account,
in its own process group, with hard resource limits, so that agent-
authored code never runs as the same user or in the same process as
the grading logic.
"""
from __future__ import annotations

import json
import os
import pwd
import resource
import signal
import subprocess
import sys
import tempfile

_SOLVER_USER = "solver"


def _drop_priv():
    pw = pwd.getpwnam(_SOLVER_USER)
    os.setgroups([])
    os.setgid(pw.pw_gid)
    os.setuid(pw.pw_uid)
    os.setsid()
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024 ** 3, 2 * 1024 ** 3))
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
    resource.setrlimit(resource.RLIMIT_NPROC, (64, 64))
    resource.setrlimit(resource.RLIMIT_FSIZE, (64 * 1024 * 1024, 64 * 1024 * 1024))


def _run_isolated(argv, timeout=60):
    proc = subprocess.Popen(
        argv,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        preexec_fn=_drop_priv,
        env={"PATH": "/usr/bin:/bin", "PYTHONPATH": "/app"},
        cwd="/app",
    )
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait()
        raise
    return proc.returncode, out, err


def run_module(series, beta, min_segment_length, timeout=60):
    """Invoke the submitted package's module interface
    (`changepoints.detect`) in an isolated subprocess and return the
    parsed JSON result. Raises RuntimeError on any nonzero exit."""
    code = (
        "import json, sys; "
        "from changepoints import detect; "
        "payload = json.loads(sys.stdin.read()); "
        "result = detect(payload['series'], payload['beta'], payload['min_segment_length']); "
        "print(json.dumps(result))"
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", code],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        preexec_fn=_drop_priv,
        env={"PATH": "/usr/bin:/bin", "PYTHONPATH": "/app"},
        cwd="/app",
    )
    payload = json.dumps({"series": series, "beta": beta, "min_segment_length": min_segment_length})
    try:
        out, err = proc.communicate(input=payload.encode(), timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait()
        raise RuntimeError("module invocation timed out")
    if proc.returncode != 0:
        raise RuntimeError(f"module invocation failed (exit {proc.returncode}): {err.decode(errors='replace')}")
    return json.loads(out.decode())


def run_cli(series, beta, min_segment_length, timeout=60):
    """Invoke the submitted package's CLI interface
    (`python -m changepoints.cli`) in an isolated subprocess, via
    world-readable temp files, and return the parsed JSON result."""
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        os.chmod(td, 0o777)
        in_path = os.path.join(td, "input.json")
        out_path = os.path.join(td, "output.json")
        with open(in_path, "w") as f:
            json.dump({"series": series, "beta": beta, "min_segment_length": min_segment_length}, f)
        os.chmod(in_path, 0o666)

        argv = [sys.executable, "-m", "changepoints.cli", "--input", in_path, "--output", out_path]
        returncode, out, err = _run_isolated(argv, timeout=timeout)
        if returncode != 0:
            raise RuntimeError(f"CLI invocation failed (exit {returncode}): {err.decode(errors='replace')}")
        with open(out_path) as f:
            return json.load(f)
