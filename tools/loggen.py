#!/usr/bin/env python3
"""Generate and parse sample auth.log lines for the Assume Breach labs.

Two modes:

    python3 tools/loggen.py --generate 20
        Print 20 realistic auth.log lines to stdout. The mix is
        deterministic for a given --seed (default 42), so the same
        command always produces the same lines.

    python3 tools/loggen.py --parse labs/02-logs/fixtures/sample-auth.log
        Read an auth.log-style file and print a summary: how many
        lines of each type, which users and source IPs appear, and
        which source IPs crossed five failed logins (the threshold
        Lab 04's brute-force rule uses).

The generated lines use only fictional, lab-local addresses
(10.20.0.0/24) and fictional usernames. They are examples for
practice, not a record of any real system.

Usage from the repository root:
    python3 tools/loggen.py --generate 20
    python3 tools/loggen.py --parse labs/02-logs/fixtures/sample-auth.log
"""

import argparse
import random
import re
import sys
from collections import Counter, defaultdict

FAILED_PASSWORD = re.compile(
    r"Failed password for (\S+) from (\S+) port \d+ ssh2"
)
INVALID_USER = re.compile(r"Invalid user (\S+) from (\S+) port \d+")
ACCEPTED = re.compile(
    r"Accepted (?:password|publickey) for (\S+) from (\S+) port \d+ ssh2"
)
SUDO = re.compile(r"sudo:\s+(\S+) : .*COMMAND=(.*)$")
SESSION = re.compile(r"pam_unix\(sshd:session\): session opened for user (\S+)")

LEGIT_HOSTS = ["10.20.0.5"]
ATTACK_HOSTS = ["10.20.0.9"]
USERS = ["analyst", "root", "deploy", "backup"]
ATTACK_USERS = ["nosuchuser", "admin", "test", "oracle"]
COMMANDS = [
    "/usr/bin/cat /etc/shadow",
    "/usr/bin/systemctl status sshd",
    "/usr/bin/id",
    "/bin/ls /var/log",
]


def _line(month_day, host, service, message):
    return f"{month_day} {host} {service}: {message}"


def generate(count, seed=42):
    """Generate `count` realistic auth.log lines (deterministic per seed)."""
    rng = random.Random(seed)
    lines = []
    minute = 8 * 60 + 14  # start at 08:14
    for i in range(count):
        minute += rng.randint(1, 4)
        stamp = f"Dec  1 {minute // 60:02d}:{minute % 60:02d}:{rng.randint(0, 59):02d}"
        kind = rng.choices(
            ["failed", "invalid", "accepted", "sudo", "session"],
            weights=[5, 3, 2, 1, 1],
        )[0]
        if kind == "failed":
            user = rng.choice(USERS)
            host = rng.choice(LEGIT_HOSTS + ATTACK_HOSTS)
            lines.append(
                _line(stamp, "victim", f"sshd[{4100 + i}]",
                      f"Failed password for {user} from {host} "
                      f"port {rng.randint(50000, 61000)} ssh2")
            )
        elif kind == "invalid":
            user = rng.choice(ATTACK_USERS)
            host = rng.choice(ATTACK_HOSTS)
            lines.append(
                _line(stamp, "victim", f"sshd[{4100 + i}]",
                      f"Invalid user {user} from {host} "
                      f"port {rng.randint(60000, 61000)}")
            )
        elif kind == "accepted":
            user = rng.choice(USERS)
            host = rng.choice(LEGIT_HOSTS)
            lines.append(
                _line(stamp, "victim", f"sshd[{4100 + i}]",
                      f"Accepted password for {user} from {host} "
                      f"port {rng.randint(50000, 52000)} ssh2")
            )
        elif kind == "sudo":
            lines.append(
                _line(stamp, "victim", "sudo",
                      f"analyst : TTY=pts/0 ; PWD=/home/analyst ; "
                      f"USER=root ; COMMAND={rng.choice(COMMANDS)}")
            )
        else:
            lines.append(
                _line(stamp, "victim", f"sshd[{4100 + i}]",
                      "pam_unix(sshd:session): session opened for "
                      "user analyst by (uid=0)")
            )
    return lines


def parse(lines):
    """Summarize auth.log-style lines into counts and per-source stats."""
    kinds = Counter()
    users = Counter()
    sources = Counter()
    failed_by_source = defaultdict(int)
    for line in lines:
        line = line.rstrip("\n")
        if not line:
            continue
        m = FAILED_PASSWORD.search(line)
        if m:
            kinds["failed_password"] += 1
            users[m.group(1)] += 1
            sources[m.group(2)] += 1
            failed_by_source[m.group(2)] += 1
            continue
        m = INVALID_USER.search(line)
        if m:
            kinds["invalid_user"] += 1
            users[m.group(1)] += 1
            sources[m.group(2)] += 1
            continue
        m = ACCEPTED.search(line)
        if m:
            kinds["accepted"] += 1
            users[m.group(1)] += 1
            sources[m.group(2)] += 1
            continue
        m = SUDO.search(line)
        if m:
            kinds["sudo"] += 1
            users[m.group(1)] += 1
            continue
        m = SESSION.search(line)
        if m:
            kinds["session_opened"] += 1
            users[m.group(1)] += 1
            continue
        kinds["other"] += 1
    return {
        "total": sum(kinds.values()),
        "kinds": dict(kinds),
        "users": dict(users),
        "sources": dict(sources),
        "failed_by_source": dict(failed_by_source),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate or parse sample auth.log lines."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--generate", type=int, metavar="N",
                       help="print N generated auth.log lines")
    group.add_argument("--parse", metavar="FILE",
                       help="summarize an auth.log-style file")
    parser.add_argument("--seed", type=int, default=42,
                        help="random seed for --generate (default 42)")
    args = parser.parse_args(argv)

    if args.generate is not None:
        for line in generate(args.generate, seed=args.seed):
            print(line)
        return 0

    with open(args.parse) as f:
        summary = parse(f.readlines())

    print(f"Lines: {summary['total']}")
    print("By type:")
    for kind, count in sorted(summary["kinds"].items()):
        print(f"  {kind}: {count}")
    print("Users seen:")
    for user, count in sorted(summary["users"].items()):
        print(f"  {user}: {count}")
    print("Source IPs seen:")
    for source, count in sorted(summary["sources"].items()):
        print(f"  {source}: {count}")
    print("Failed logins by source (brute-force threshold is 5):")
    for source, count in sorted(summary["failed_by_source"].items()):
        flag = "  <-- 5+ failures" if count >= 5 else ""
        print(f"  {source}: {count}{flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
