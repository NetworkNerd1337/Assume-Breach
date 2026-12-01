# Lab 05 — Hunting & Triage

Threat hunting with Wazuh queries, a triage workflow, severity decisions, and notes an analyst can actually hand off.

| Time | Level | You need first |
| --- | --- | --- |
| About 1.5 hours | Intermediate | Lab 04 — you have rules firing and know how they are built |

## Purpose

Alerts come to you. Hunting is going to them. This lab is the difference between watching a dashboard and working an investigation.

## Concepts

- **An alert is a rule's opinion about one event.** Hunting is a human asking a question across many events: "show me every login from an address that has never logged in before", "what did this host do in the ten minutes before the alert fired".
- **A good hunt starts with a hypothesis** and ends with evidence for or against it — not with a feeling. Write down the query you used and the number of events it returned; a hunt without a written query is not repeatable, and a hunt that is not repeatable is not evidence.
- **Severity is a decision, not a field.** The rule's level is a starting point. A level-10 brute-force alert from your own lab host is not a level-10 incident. A level-5 alert for a sudo command you did not run is not a level-5 problem.
- **Closing an alert means explaining it in writing.** An analyst who closes an alert without writing why has not closed it — they have hidden it.
- **A baseline is numbers, not feelings.** How many SSH logins per hour, from where? How many sudo invocations? How many new files under `/etc` per day? Every detection in this repo is a deviation from that baseline.

## Checkpoints

- You found the sudo event from T1003.008-2 by querying, not by clicking an alert.
- You can say what happened in the ten minutes before it — or that nothing was recorded, and why.
- Three triage notes exist, each with a severity decision and an escalate-or-close call.
- Your baseline fits on one screen and names numbers, not feelings.

## Gotchas

- **The dashboard's time range is the most common mistake.** If a query returns nothing, widen the time range before assuming the event is not there.
- **Grouping by a field that does not exist returns nothing.** `data.srcip` exists on SSH events; it does not exist on FIM events.
- **A triage note is not a novel.** One page per alert, maximum.

Full steps: [labs/05-hunting-and-triage/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/05-hunting-and-triage/README.md)

**Next:** [Lab 06 — Incident Response](Lab-06-Incident-Response)
