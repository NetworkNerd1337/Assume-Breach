# Lab 02 — Logs

What telemetry the lab collects, what good telemetry looks like,
and what a blind spot looks like.

> **Purpose:** a detection can only see what the logs show. If a
> log source is missing, the attack is invisible — not because the
> attacker was clever, but because nobody was watching.

| Time | Level | You need first |
| --- | --- | --- |
| About 1 hour | Novice | Lab 01 — you have read an alert |

## What the lab collects

The victim's agent ships four kinds of telemetry to the manager.
Each one answers a different question:

| Source | What it is | Question it answers |
| --- | --- | --- |
| `/var/log/auth.log` | Authentication events: SSH logins, sudo, session opens | Who got in, and how? |
| `/var/log/syslog` | System log: services starting, cron, kernel messages | What ran, and when? |
| File integrity monitoring (FIM) | Watches chosen paths and reports changes | Did a file change? |
| Rootcheck | Scheduled checks for rootkit signs and policy violations | Is the system itself trustworthy? |

The first two are log files the agent tails. FIM and rootcheck
are collected by the agent itself on a schedule. All four arrive
at the manager as events, and the manager's decoders pull fields
out of them.

(One thing the lab does **not** collect by default: kernel audit
events. The agent can read `auditd` output, but that needs the
audit daemon installed and configured on the victim — it is not
part of the default agent install, and the labs do not rely on
it. If you want it later, the Wazuh documentation's auditd
integration is the place to start.)

## Steps

### 1. See what the agent is watching

On the victim, list the log files the agent tails — they are
`<localfile>` entries in the agent's own configuration:

```bash
docker exec victim grep -A2 '<localfile>' /var/ossec/etc/ossec.conf
```

On the victim, look at what is actually in the auth log right now:

```bash
docker exec victim tail -20 /var/log/auth.log
```

You should see the failed SSH attempts from Lab 01, plus the
agent's own session activity. Every one of those lines became an
event in the dashboard.

### 2. Follow one line through the decoder

Take one line from the auth log — a failed password line — and
find its decoder. Wazuh ships its decoders in
`/var/ossec/ruleset/decoders/`; the SSH decoders live in
`0310-ssh_decoders.xml`. On the manager:

```bash
docker exec wazuh.manager grep -B2 -A8 'sshd-failed' /var/ossec/ruleset/decoders/0310-ssh_decoders.xml | head -40
```

A decoder is a pattern plus a list of fields to extract. For a
failed SSH login, the decoder pulls out the username, the source
IP, and the port — and those fields are exactly what rule 5712
counts in Lab 01. **If the decoder did not extract `srcip`, the
brute-force rule could not count per source, and the detection
would not exist.** Decoders are the foundation; rules are the
house built on it.

### 3. File integrity monitoring — make a file change

FIM is the lab's answer to "did something change on disk?" The
victim's agent watches a small set of paths (the defaults include
`/etc`, `/usr/bin`, and `/usr/sbin`). Two settings decide whether
a new file produces an alert at all, so check them first:

```bash
docker exec victim grep -A15 '<syscheck>' /var/ossec/etc/ossec.conf | head -20
```

You are looking for `<alert_new_files>yes</alert_new_files>` — new
files only alert when that is set — and `<scan_on_start>yes</
scan_on_start>`. If `alert_new_files` is missing or set to `no`,
add it to the `<syscheck>` block in the victim's
`/var/ossec/etc/ossec.conf` and restart the agent. The rule that
fires for a new file is 554 ("File added to the system", level 5).

Now create a file where FIM will see it:

```bash
docker exec victim sudo touch /etc/assume-breach-test
```

A new file is only found when a scan runs. The default scan
interval is 12 hours, so do not wait for it — restart the agent,
which triggers a scan on start:

```bash
docker exec victim systemctl restart wazuh-agent
```

Within a minute or two of the restart, an FIM alert should appear
in the dashboard: a new file in a watched directory. Then remove
it and restart the agent again, so the removal is also recorded:

```bash
docker exec victim sudo rm /etc/assume-breach-test
docker exec victim systemctl restart wazuh-agent
```

That removal is also an event — FIM records deletions, not just
creations. In the capstone, the persistence stage creates a
systemd unit file under `/etc/systemd/system/`; FIM is one of the
two ways you will see it.

### 4. Find a blind spot

Now the important part. Run this on the victim:

```bash
docker exec victim bash -c 'echo hello > /tmp/nothing-to-see-here.txt'
```

Nothing alerts. `/tmp` is not in the FIM watch list, and writing
a file is not, by itself, an authentication event or a system log
line. That is a blind spot — and it is normal. No monitoring
covers everything; the question is always *which* blind spots you
have and whether you have decided to accept them.

List the paths FIM actually watches on the victim:

```bash
docker exec victim grep -A30 '<syscheck>' /var/ossec/etc/ossec.conf | head -40
```

Ask yourself, for each path: if an attacker changed it, would you
know? If the answer is no, that is a coverage decision — and Lab 04
is where you start closing the gaps you care about.

### 5. Work the sample logs offline

The lab ships a small set of sample log lines in `fixtures/`,
so you can practise reading logs without a running stack. Open
`fixtures/sample-auth.log` and, for each line, answer:

1. Which user, from which source IP?
2. Success or failure?
3. Would rule 5710 (invalid user) or 5720 (authentication failure)
   fire for it?
4. Would eight of them in two minutes fire rule 5712?

Then run the helper from the repository root and check your
answers against its output:

```bash
python3 tools/loggen.py --parse fixtures/sample-auth.log
```

`tools/loggen.py` is the same script that generated the sample
lines — it can also generate new ones (`--generate 20`) for
practice, and `tools/rule_tester.py` evaluates a Sigma rule
against a log file, which Lab 04 uses.

## Expected output

- You can list the four telemetry sources on the victim and say
  what question each one answers.
- You can open a decoder on the manager and explain which fields
  it extracts from a failed SSH line.
- A file created under `/etc` produces an FIM alert in the
  dashboard; a file created under `/tmp` produces nothing — and
  you can explain why.
- `python3 tools/loggen.py --parse fixtures/sample-auth.log`
  prints a parsed summary that matches your hand analysis.

## Check your work

- [ ] You can name the four telemetry sources and what each covers.
- [ ] You found the `sshd-failed` decoder and can say which fields
      it extracts.
- [ ] The `/etc/assume-breach-test` creation produced an FIM alert.
- [ ] The `/tmp` write produced no alert, and you can say which
      watch list would need to change to see it.
- [ ] The offline parse matches your hand analysis of the sample log.

## Gotchas

- **FIM is not instant, and new files do not alert by default.**
  The default scan interval is 12 hours, and new-file alerting
  needs `<alert_new_files>yes</alert_new_files>` in the agent's
  syscheck config. If the alert does not appear, restart the agent
  (a scan runs on start) and check the setting before assuming it
  failed. Note also that new-file alerting does not work with
  real-time monitoring — a full scan is required.
- **Decoders are read-only in the shipped ruleset.** Do not edit
  files under `/var/ossec/ruleset/` — they are overwritten on
  upgrade. Custom decoders go in
  `/var/ossec/etc/decoders/local_decoder.xml`, exactly like custom
  rules go in `/var/ossec/etc/rules/local_rules.xml`.
- **A blind spot is not a bug.** Every monitoring setup has them.
  The skill is knowing where yours are and deciding deliberately,
  not discovering them during an incident.
