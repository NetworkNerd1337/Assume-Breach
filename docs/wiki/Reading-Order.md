# Reading Order

Read the labs in order. They build on each other — each one defends the environment the previous one built.

| Time | Level | You need first |
| --- | --- | --- |
| About 11 hours total | Novice to intermediate | A laptop with 8 GB of RAM, Docker, and an internet connection |

## The order

1. [The Reference Environment](The-Reference-Environment) — what the lab is, before you build it.
2. [Lab 00 — Setup](Lab-00-Setup) — deploy Wazuh, build the victim and attacker, enroll the agent. About 1 hour.
3. [Lab 01 — First Detection](Lab-01-First-Detection) — read your first alert, field by field. About 45 minutes.
4. [Lab 02 — Logs](Lab-02-Logs) — what telemetry the lab collects, and where it is blind. About 1 hour.
5. [Lab 03 — Atomic Red Team](Lab-03-Atomic-Red-Team) — run real attack tests, map them to MITRE ATT&CK. About 1.5 hours.
6. [Lab 04 — Sigma Rules](Lab-04-Sigma-Rules) — write a Sigma rule, convert it, deploy it, tune it. About 2 hours.
7. [Lab 05 — Hunting & Triage](Lab-05-Hunting-and-Triage) — hunt the evidence, triage what you find. About 1.5 hours.
8. [Lab 06 — Incident Response](Lab-06-Incident-Response) — contain, eradicate, recover, write it up. About 2 hours.
9. [Capstone](Capstone) — a six-stage breach, end to end. About 3 hours.

## If you are short on time

Do Labs 00, 01, and 03. You will have a working SIEM, you will have read an alert, and you will have attacked your own machine and seen what got caught. That is the core of the whole series. Labs 04–06 and the capstone are where the skill becomes a practice.

## If you already know SIEMs

Skim Lab 00 for the environment layout, then start at Lab 03. The Atomic Red Team coverage table and the Lab 04 Sigma-to-Wazuh translation are the parts most likely to be new.

**Next:** [The Reference Environment](The-Reference-Environment)
