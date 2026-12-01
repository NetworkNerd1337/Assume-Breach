# Lab 02 — Logs

What telemetry the lab collects, what good telemetry looks like, and what a blind spot looks like.

| Time | Level | You need first |
| --- | --- | --- |
| About 1 hour | Novice | Lab 01 — you have read an alert |

## Purpose

A detection can only see what the logs show. If a log source is missing, the attack is invisible — not because the attacker was clever, but because nobody was watching.

## Concepts

- **Four telemetry sources.** `/var/log/auth.log` (who got in, and how), `/var/log/syslog` (what ran, and when), file integrity monitoring (did a file change?), and rootcheck (is the system itself trustworthy?).
- **Decoders are the foundation.** If the decoder did not extract `srcip` from a failed login line, the brute-force rule could not count per source, and the detection would not exist. Rules are the house built on decoders.
- **A blind spot is not a bug.** Writing a file under `/tmp` produces no alert, because `/tmp` is not in the FIM watch list. No monitoring covers everything; the question is always which blind spots you have and whether you have decided to accept them.
- **FIM timing is real.** New files only alert when `<alert_new_files>` is set to `yes`, and only when a scan runs — the default interval is 12 hours, with a scan on agent start. Restart the agent to force a scan; do not wait for the schedule.

## Checkpoints

- You can name the four telemetry sources and what each covers.
- You found the `sshd-failed` decoder and can say which fields it extracts.
- The `/etc/assume-breach-test` creation produced an FIM alert (after an agent restart).
- The `/tmp` write produced no alert, and you can say which watch list would need to change to see it.
- The offline parse (`python3 tools/loggen.py --parse`) matches your hand analysis of the sample log.

## Gotchas

- **Decoders are read-only in the shipped ruleset.** Custom decoders go in `/var/ossec/etc/decoders/local_decoder.xml`, exactly like custom rules go in `/var/ossec/etc/rules/local_rules.xml`.
- **New-file alerting does not work with real-time monitoring** — a full scan is required.

Full steps: [labs/02-logs/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/02-logs/README.md)

**Next:** [Lab 03 — Atomic Red Team](Lab-03-Atomic-Red-Team)
