"""Tests for tools/loggen.py."""

import os
import subprocess
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import loggen

REPO_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
FIXTURE = os.path.join(
    REPO_ROOT, "labs", "02-logs", "fixtures", "sample-auth.log"
)


def test_generate_returns_requested_count():
    lines = loggen.generate(20)
    assert len(lines) == 20


def test_generate_is_deterministic_for_a_seed():
    assert loggen.generate(20, seed=7) == loggen.generate(20, seed=7)
    assert loggen.generate(20, seed=7) != loggen.generate(20, seed=8)


def test_generated_lines_are_parseable():
    summary = loggen.parse(loggen.generate(50))
    assert summary["total"] == 50
    assert summary["kinds"]["failed_password"] > 0
    assert summary["kinds"]["invalid_user"] > 0


def test_generated_lines_use_only_lab_addresses():
    # Any IP address in a generated line must be a lab-local one.
    # (sudo and session lines carry no IP address at all.)
    import re

    ip_pattern = re.compile(r"\b\d+\.\d+\.\d+\.\d+\b")
    for line in loggen.generate(50):
        for address in ip_pattern.findall(line):
            assert address.startswith("10.20.0."), line


def test_parse_sample_fixture_counts():
    with open(FIXTURE) as f:
        summary = loggen.parse(f.readlines())
    assert summary["total"] == 21
    assert summary["kinds"]["failed_password"] == 8
    assert summary["kinds"]["invalid_user"] == 8
    assert summary["kinds"]["accepted"] == 2
    assert summary["kinds"]["sudo"] == 1
    assert summary["kinds"]["session_opened"] == 1


def test_parse_flags_brute_force_source():
    with open(FIXTURE) as f:
        summary = loggen.parse(f.readlines())
    # Six failed logins from the lab host, two from the attacker host.
    assert summary["failed_by_source"]["10.20.0.5"] == 6
    assert summary["failed_by_source"]["10.20.0.9"] == 2


def test_cli_parse_runs():
    result = subprocess.run(
        [sys.executable, "tools/loggen.py", "--parse", FIXTURE],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "Lines: 21" in result.stdout
    assert "10.20.0.5: 6  <-- 5+ failures" in result.stdout


def test_cli_generate_runs():
    result = subprocess.run(
        [sys.executable, "tools/loggen.py", "--generate", "5"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert len(result.stdout.strip().splitlines()) == 5
