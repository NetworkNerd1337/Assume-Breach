"""Tests for tools/rule_tester.py."""

import os
import subprocess
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import rule_tester

REPO_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
RULES = os.path.join(REPO_ROOT, "labs", "04-sigma-rules", "rules")
FIXTURE = os.path.join(
    REPO_ROOT, "labs", "02-logs", "fixtures", "sample-auth.log"
)


def _load(name):
    import yaml

    with open(os.path.join(RULES, name)) as f:
        return yaml.safe_load(f)


def _fixture_lines():
    with open(FIXTURE) as f:
        return [line for line in f if line.strip()]


def test_sudo_rule_matches_only_the_shadow_line():
    rule = _load("sigma-sudo-command-executed.yml")
    matches = [
        line
        for line in _fixture_lines()
        if rule_tester.evaluate_rule(rule, rule_tester.extract_fields(line))
    ]
    assert len(matches) == 1
    assert "COMMAND=/usr/bin/cat /etc/shadow" in matches[0]


def test_failed_ssh_rule_excludes_the_legitimate_host():
    rule = _load("sigma-failed-ssh-login.yml")
    matches = [
        line
        for line in _fixture_lines()
        if rule_tester.evaluate_rule(rule, rule_tester.extract_fields(line))
    ]
    # Eight failed-password lines, six from the filtered host 10.20.0.5.
    assert len(matches) == 2
    assert all("10.20.0.9" in line for line in matches)


def test_systemd_rule_matches_nothing_in_auth_log():
    rule = _load("sigma-new-systemd-service.yml")
    matches = [
        line
        for line in _fixture_lines()
        if rule_tester.evaluate_rule(rule, rule_tester.extract_fields(line))
    ]
    assert matches == []  # TargetFilename is not an auth.log field


def test_template_rule_matches_sudo_lines():
    rule = _load("sigma-rule-template.yml")
    matches = [
        line
        for line in _fixture_lines()
        if rule_tester.evaluate_rule(rule, rule_tester.extract_fields(line))
    ]
    assert len(matches) == 1


def test_correlation_rule_is_refused_with_exit_code_2():
    result = subprocess.run(
        [
            sys.executable,
            "tools/rule_tester.py",
            "--rule",
            os.path.join(RULES, "sigma-multiple-failed-ssh-logins.yml"),
            "--log",
            FIXTURE,
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "correlation" in result.stderr


def test_cli_sudo_rule_exits_0_with_one_match():
    result = subprocess.run(
        [
            sys.executable,
            "tools/rule_tester.py",
            "--rule",
            os.path.join(RULES, "sigma-sudo-command-executed.yml"),
            "--log",
            FIXTURE,
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "1 of 21 lines matched" in result.stdout


def test_condition_and_not_parses():
    fields = {"full_log": "Failed password for root from 10.20.0.9 port 1 ssh2",
              "srcip": "10.20.0.9"}
    rule = {
        "detection": {
            "selection": {"full_log|contains": "Failed password"},
            "filter": {"srcip": "10.20.0.5"},
            "condition": "selection and not filter",
        }
    }
    assert rule_tester.evaluate_rule(rule, fields) is True
    fields["srcip"] = "10.20.0.5"
    assert rule_tester.evaluate_rule(rule, fields) is False
