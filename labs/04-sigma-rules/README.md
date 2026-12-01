# Lab 04 — Sigma Rules

Write a Sigma rule from scratch, convert it for Wazuh, deploy it,
and tune it — and learn the difference between a rule that fires
and a rule you can trust.

> **Purpose:** this is the lab where you stop consuming detections
> and start writing them. A detection is a hypothesis about what an
> attack looks like, written down precisely enough for a machine to
> test it.

| Time | Level | You need first |
| --- | --- | --- |
| About 2 hours | Intermediate | Lab 03 — you have run attacks and seen what Wazuh missed |

## What Sigma is

Sigma is an open, vendor-neutral format for writing detection
rules — the same idea as YARA for files, but for log events. A
Sigma rule is a YAML document: a title, a log source, a detection
(what to match), and metadata (severity, MITRE ATT&CK tags, false
positives). The rule says *what* to detect; a backend plugin
translates it into the query language of whatever SIEM you run.

Sigma's current specification is **2.1.0** (August 2025). The
rules in this repo follow it, and they validate with sigma-cli
3.1.0 — the official command-line tool, which checks rule syntax
and converts rules to backend queries.

## The honest part: Wazuh does not speak Sigma

Wazuh has no native Sigma engine and no official Sigma backend.
There is no button that imports a Sigma rule into Wazuh. The
community has built converters, but none of them is official, and
the Wazuh rule engine itself lacks OR logic — a Sigma rule that
says "A or B" cannot become one Wazuh rule.

So this lab teaches conversion as a **hand translation**, in two
directions, and both are real skills:

1. **Sigma → OpenSearch Lucene query.** Wazuh's indexer is
   OpenSearch-based, so a Sigma rule converts to a Lucene query
   you can run directly against the indexed alerts. This is the
   fast way to test a rule's logic before deploying it.
2. **Sigma → native Wazuh XML rule.** The same logic, rewritten
   by hand as a Wazuh rule in `local_rules.xml`, deployed on the
   manager. This is the rule that actually alerts.

The field names are the bridge between the two. See
[Field mapping](field-mapping.md) — it explains which Sigma field
becomes which Wazuh field, and why the sudo rule matches on the
raw log line instead of a clean field.

## Steps

### 1. Read the rules that ship with the lab

The `rules/` directory has five rules. Read each one before you
change anything:

| Rule | What it detects |
| --- | --- |
| `sigma-sudo-command-executed.yml` | `sudo cat /etc/shadow` — credential access (T1003.008) |
| `sigma-failed-ssh-login.yml` | One failed SSH login, excluding the lab's own management host |
| `sigma-multiple-failed-ssh-logins.yml` | Five failures from one source in five minutes — a correlation rule (T1110) |
| `sigma-new-systemd-service.yml` | A new service unit under `/etc/systemd/system/` — persistence (T1543.002) |
| `sigma-rule-template.yml` | A deliberately broad sudo rule — the starting point for your own rule |

The correlation rule is the one to study. It has no `detection`
section — correlation rules use a `correlation` section instead —
and it references the single-event rule by its UUID. Its
`event_count` type, `group-by: srcip`, `timespan: 5m`, and
`condition: gte: 5` say: count the base rule's events per source
IP, and fire when one source reaches five in five minutes.

### 2. Validate them

```bash
pip install sigma-cli==3.1.0
sigma check rules/
```

`sigma check` validates the rules against the Sigma 2.1.0
specification — required fields, valid modifiers, a condition
that references a detection that exists. All five rules in this
repo pass. If you edit one and it stops passing, `sigma check`
tells you what is wrong, in the rule's own terms.

### 3. Write your own rule

Copy the template, give it a fresh UUID, and write a rule for
something Lab 03 showed you Wazuh misses. The best candidate is
the T1082 discovery test: Wazuh has no built-in rule for "someone
read the system information", and it is a real detection gap.

```bash
cp rules/sigma-rule-template.yml rules/sigma-system-info-read.yml
python3 -c "import uuid; print(uuid.uuid4())"
```

Then edit the new file: a new UUID, a specific title and
description, and a detection that matches the T1082 test's
footprint. The test writes to `/tmp/T1082.txt` — a file event
under `/tmp`, which is not a watched FIM path, so a file rule
will not fire. What *is* visible? The `uname` command itself
does not log. Think about what the test actually leaves behind,
and be honest if the answer is "nothing Wazuh can see" — that
honest answer is a valid outcome of this step, and it is why
detection engineering starts from the telemetry, not from the
rule.

Validate your rule with `sigma check`, then test it against the
sample logs without a running stack:

```bash
python3 ../../tools/rule_tester.py --rule rules/sigma-sudo-command-executed.yml --log ../../labs/02-logs/fixtures/sample-auth.log
```

`tools/rule_tester.py` evaluates a Sigma rule's detection
against each line of a log file and reports which lines match.
It supports the subset of Sigma this repo uses — `contains`,
`startswith`, `endswith`, plain equality, and `|all`/`|any`
lists. It does not evaluate correlation rules (those need a
stream of events with timestamps, not a static file); the
correlation rule is tested in step 5, live.

### 4. Convert to an OpenSearch query

```bash
pip install pysigma-backend-opensearch
sigma convert --without-pipeline -t opensearch_lucene rules/sigma-sudo-command-executed.yml
```

Read the Lucene query that comes out. The field names in it must
match the field names in the Wazuh index — if they do not, the
query matches nothing, and the rule is not broken, the conversion
is. This is the step most people skip, and it is the step that
catches most mistakes.

One limit to know: the OpenSearch backend **cannot convert
correlation rules**. If you try it on
`sigma-multiple-failed-ssh-logins.yml`, it fails with "Backend
does not support correlation rules." That is a backend limit, not
a problem with the rule — and it is exactly why the lab teaches
the hand translation to native Wazuh XML in the next step. A
correlation's deployable form, for this backend, is a Wazuh
frequency rule.

### 5. Deploy the native rules and prove they fire

The native translations of the Sigma rules live in
`wazuh/local_rules.xml`. Deploy them to the manager:

```bash
docker cp wazuh/local_rules.xml wazuh.manager:/var/ossec/etc/rules/local_rules.xml
docker compose restart wazuh.manager
```

(Run the restart from `wazuh-docker/single-node/`. The manager
reads its rules at startup, so a restart is the reload.)

Then prove the tuned brute-force rule fires. Rule 100001 counts
five invalid-user failures in five minutes — lower than the
built-in 5712's eight in two minutes. Run the Lab 01 loop with
five attempts instead of eight:

```bash
docker exec victim bash -c 'for i in $(seq 1 5); do sshpass -p wrongpass ssh -o StrictHostKeyChecking=no -o ConnectTimeout=3 nosuchuser@localhost exit 2>/dev/null; done; echo done'
```

Within a minute, the dashboard should show an alert from rule
**100001** — your rule, firing on a threshold the built-in rule
would have missed. That is tuning: the same signal, at a
threshold you chose, for a reason you can state.

### 6. Tune it — false positives vs false negatives

A rule that never fires is useless; a rule that fires all day is
worse, because analysts learn to ignore it. The tradeoff has a
name on each side:

- **False positive:** the rule fires on something legitimate.
  (Five failed logins because a user mistyped their password
  after a password change.)
- **False negative:** the rule does not fire on something real.
  (An attacker who tries four passwords, waits six minutes, and
  tries four more — staying under both the count and the window.)

Your rule at five-in-five-minutes catches the slow attacker the
eight-in-two-minutes rule missed, and it also catches the user
who mistyped five times. There is no threshold that catches one
and not the other. Tuning is choosing which mistake you would
rather make, and writing the choice down in the rule's
`falsepositives` field so the next person knows it was a
decision, not an accident.

Try it: change rule 100001's `frequency` to 3 and its
`timeframe` to 600, redeploy, and run three failed logins. Then
change it back. The point is not the number — the point is that
changing it is a one-line edit, a restart, and a test, and that
you can do all three in under five minutes.

## Expected output

- `sigma check rules/` passes on all five shipped rules and on
  your new rule.
- `tools/rule_tester.py` reports matches for the sudo rule against
  the sample auth log — and you can say which lines matched and why.
- The dashboard shows an alert from rule 100001 after five failed
  logins, and you can explain why rule 5712 did not fire.
- Your new rule exists, validates, and has its false positives
  written down.

## Check your work

- [ ] You can explain what each of the five shipped rules detects
      and which MITRE technique it maps to.
- [ ] `sigma check` passes on your new rule.
- [ ] The rule tester reports the sudo rule matching the
      `/etc/shadow` line in the sample log.
- [ ] Rule 100001 fired in the dashboard after five failed logins.
- [ ] You changed a threshold, redeployed, and observed the
      difference — then changed it back.

## Gotchas

- **Correlation rules do not convert with this backend.** The
  OpenSearch backend fails on correlation rules with "Backend does
  not support correlation rules." Their deployable form is the
  hand-translated Wazuh frequency rule (rule 100001), not a Lucene
  query. Do not try to work around it by copying the base rule
  into the correlation file — `sigma check` will flag the
  duplicated rule ID and title.
- **Wazuh has no OR.** A Sigma rule with `condition: selection_a
  or selection_b` becomes two Wazuh rules. Do not try to force it
  into one.
- **One `<regex>` per Wazuh rule.** Two patterns means two rules,
  or a `<match>` for the simpler one.
- **The manager reads rules at startup.** Editing
  `local_rules.xml` on the manager does nothing until the manager
  restarts. If your rule does not fire, check whether you
  restarted — and check the manager log for a ruleset error, which
  means the XML did not parse.
