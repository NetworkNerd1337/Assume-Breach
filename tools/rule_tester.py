#!/usr/bin/env python3
"""Evaluate a Sigma rule against a log file, offline.

This is a teaching tool, not a Sigma backend. It evaluates the
subset of Sigma this repo's rules use:

- Field conditions: plain equality, and the |contains, |startswith,
  |endswith modifiers.
- |all and |any on a list of values (all values must match / any
  value may match).
- Conditions: a single search identifier, or identifiers joined
  with `and`, `or`, and `not` (parentheses supported).

Each log line is turned into a small set of fields before matching:
full_log (the whole line), srcip and srcuser (extracted from SSH
and sudo lines), and TargetFilename (absent for auth.log lines,
which is why the systemd-service rule matches nothing here — that
rule needs file events, not auth lines).

Correlation rules (a `correlation:` section instead of a
`detection:` section) cannot be evaluated against a static file —
they need a stream of events with timestamps. This tool refuses
them with a clear message; test correlation rules live, in Lab 04
step 5.

Usage from the repository root:
    python3 tools/rule_tester.py --rule labs/04-sigma-rules/rules/sigma-sudo-command-executed.yml --log labs/02-logs/fixtures/sample-auth.log

Exit code is 0 when the rule matched at least one line, 1 when it
matched none, and 2 on an error (unreadable rule, correlation rule,
unsupported construct).
"""

import argparse
import re
import sys

import yaml

FAILED_PASSWORD = re.compile(r"Failed password for (\S+) from (\S+)")
INVALID_USER = re.compile(r"Invalid user (\S+) from (\S+)")
ACCEPTED = re.compile(r"Accepted (?:password|publickey) for (\S+) from (\S+)")
SUDO = re.compile(r"sudo:\s+(\S+) :")


def extract_fields(line):
    """Pull the fields a Sigma rule can match on out of a log line."""
    fields = {"full_log": line.rstrip("\n")}
    m = FAILED_PASSWORD.search(line) or INVALID_USER.search(line)
    if m:
        fields["srcuser"] = m.group(1)
        fields["srcip"] = m.group(2)
    m = ACCEPTED.search(line)
    if m:
        fields["srcuser"] = m.group(1)
        fields["srcip"] = m.group(2)
    m = SUDO.search(line)
    if m:
        fields["srcuser"] = m.group(1)
    return fields


def _split_field(field):
    """Split 'name|modifier|modifier' into (name, [modifiers])."""
    parts = field.split("|")
    return parts[0], parts[1:]


def _match_value(field_value, expected, modifiers):
    """Match one expected value against one field value."""
    if field_value is None:
        return False
    expected = str(expected)
    if "contains" in modifiers:
        return expected in field_value
    if "startswith" in modifiers:
        return field_value.startswith(expected)
    if "endswith" in modifiers:
        return field_value.endswith(expected)
    return field_value == expected


def match_selection(selection, fields):
    """A selection matches when every field condition in it matches."""
    for raw_field, expected in selection.items():
        name, modifiers = _split_field(raw_field)
        value = fields.get(name)
        if isinstance(expected, list):
            if "all" in modifiers:
                if not all(_match_value(value, e, modifiers) for e in expected):
                    return False
            else:  # a list is |any by default in Sigma
                if not any(_match_value(value, e, modifiers) for e in expected):
                    return False
        else:
            if not _match_value(value, expected, modifiers):
                return False
    return True


def evaluate_condition(condition, selections, fields):
    """Evaluate a Sigma condition string over named selections."""
    # Tokenize: identifiers, parentheses, and / or / not.
    tokens = re.findall(r"\(|\)|\b\w+\b", condition)
    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else None

    def parse_or():
        result = parse_and()
        while peek() == "or":
            pos[0] += 1
            rhs = parse_and()
            result = result or rhs
        return result

    def parse_and():
        result = parse_not()
        while peek() == "and":
            pos[0] += 1
            rhs = parse_not()
            result = result and rhs
        return result

    def parse_not():
        if peek() == "not":
            pos[0] += 1
            return not parse_not()
        return parse_atom()

    def parse_atom():
        token = peek()
        if token == "(":
            pos[0] += 1
            result = parse_or()
            if peek() != ")":
                raise ValueError(f"unbalanced parentheses in condition: {condition}")
            pos[0] += 1
            return result
        if token is None:
            raise ValueError(f"empty condition: {condition}")
        pos[0] += 1
        if token not in selections:
            raise ValueError(f"condition references unknown selection: {token}")
        return match_selection(selections[token], fields)

    result = parse_or()
    if pos[0] != len(tokens):
        raise ValueError(f"could not parse condition: {condition}")
    return result


def evaluate_rule(rule, fields):
    """Return True when the rule's detection matches these fields."""
    detection = rule.get("detection")
    if detection is None:
        raise ValueError("rule has no detection section")
    condition = detection.get("condition")
    if condition is None:
        raise ValueError("rule detection has no condition")
    selections = {k: v for k, v in detection.items() if k != "condition"}
    if not selections:
        raise ValueError("rule detection has no selections")
    for name, selection in selections.items():
        if not isinstance(selection, dict):
            raise ValueError(f"selection {name!r} is not a mapping")
    return evaluate_condition(condition, selections, fields)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Evaluate a Sigma rule against a log file."
    )
    parser.add_argument("--rule", required=True, help="Sigma rule YAML file")
    parser.add_argument("--log", required=True, help="log file to test")
    args = parser.parse_args(argv)

    with open(args.rule) as f:
        rule = yaml.safe_load(f)
    if not isinstance(rule, dict):
        print(f"error: {args.rule} is not a YAML mapping", file=sys.stderr)
        return 2
    if "correlation" in rule:
        print(
            f"error: {args.rule} is a correlation rule — it counts events "
            "over time and cannot be evaluated against a static file. "
            "Test it live instead (Lab 04, step 5).",
            file=sys.stderr,
        )
        return 2

    matches = 0
    total = 0
    with open(args.log) as f:
        for lineno, line in enumerate(f, start=1):
            if not line.strip():
                continue
            total += 1
            fields = extract_fields(line)
            try:
                matched = evaluate_rule(rule, fields)
            except ValueError as exc:
                print(f"error: {exc}", file=sys.stderr)
                return 2
            if matched:
                matches += 1
                print(f"line {lineno}: MATCH  {line.rstrip()}")
    print(f"\n{rule.get('title', args.rule)}: {matches} of {total} lines matched.")
    return 0 if matches else 1


if __name__ == "__main__":
    sys.exit(main())
