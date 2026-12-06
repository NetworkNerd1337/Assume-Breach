# Assume Breach

Learn blue-team detection by attacking your own lab — and catching yourself doing it.

Assume Breach is a set of hands-on labs for **novice to intermediate** learners. You stand up a small lab network — a Wazuh manager watching a Linux machine you control — then you attack that machine yourself with Atomic Red Team tests, watch the alerts fire, write your own Sigma detection rules, hunt through the evidence, and run a real incident response. Every lab runs against real tools. Nothing here is simulated, and nothing here costs money.

Part of the Breaking Prod lab venture. Each series stands alone — pick any one, in any order. [Breaking Prod](https://github.com/NetworkNerd1337/Breaking-Prod) (network automation) automated a network, [Deploy on Friday](https://github.com/NetworkNerd1337/Deploy-on-Friday) (CI/CD) automated shipping, [State of Confusion](https://github.com/NetworkNerd1337/State-of-Confusion) (Terraform) automated the cloud, and [Hallucination Station](https://github.com/NetworkNerd1337/Hallucination-Station) (LLM apps) built the app that answers questions; this one defends all of it.

[![Labs](https://img.shields.io/badge/labs-8-brightgreen?style=flat)](Contents) [![Cost](https://img.shields.io/badge/cost-%240-brightgreen?style=flat)](Contents) [![License](https://img.shields.io/badge/license-Apache--2.0-blue?style=flat)](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/LICENSE) [![CI](https://img.shields.io/github/actions/workflow/status/NetworkNerd1337/Assume-Breach/ci.yml?branch=main&label=CI&style=flat)](https://github.com/NetworkNerd1337/Assume-Breach/actions)

## Who this is for

- Anyone who has stared at a SIEM dashboard and wondered what a detection actually is, and how one gets written.
- System administrators who run Linux servers and want to know when someone is doing something strange on them.
- Anyone curious about security who would rather learn it by breaking into their own lab and catching themselves than by reading about it.

You do not need a cloud account, a server, or any hardware beyond a laptop. You need a laptop with enough memory to run a SIEM — 8 GB minimum, 16 GB recommended — and an internet connection for the one-time downloads.

## Pick a path

| If you are… | Start here |
| --- | --- |
| New to detection entirely | [Lab 00 — Setup](Lab-00-Setup) (do it first, then [Lab 01 — First Detection](Lab-01-First-Detection)) |
| Curious what a detection looks like | [Lab 01 — First Detection](Lab-01-First-Detection) |
| Want to run attacks and watch them get caught | [Lab 03 — Atomic Red Team](Lab-03-Atomic-Red-Team) |
| Want to write your own detection rules | [Lab 04 — Sigma Rules](Lab-04-Sigma-Rules) |
| Want to understand the lab before touching anything | [The Reference Environment](The-Reference-Environment) |
| Looking something up | [Glossary](Glossary) or [Troubleshooting](Troubleshooting) |
| Want the whole journey in order | [Reading Order](Reading-Order) |

## The labs

One environment, progressively defended. Every lab after Lab 00 defends the same lab network.

| Lab | What you do | What you learn |
| --- | --- | --- |
| [00 — Setup](Lab-00-Setup) | Deploy Wazuh, build the victim and attacker, enroll the agent | The stack, and how to prove it works |
| [01 — First Detection](Lab-01-First-Detection) | Read your first alert, field by field | Alerts, rules, severity, triage |
| [02 — Logs](Lab-02-Logs) | See what telemetry the lab collects, and where it is blind | Log sources, decoders, blind spots |
| [03 — Atomic Red Team](Lab-03-Atomic-Red-Team) | Run real attack tests against the victim | MITRE ATT&CK, test IDs, detection coverage |
| [04 — Sigma Rules](Lab-04-Sigma-Rules) | Write a Sigma rule, convert it, deploy it as a Wazuh rule | Detection-as-code, tuning, false positives |
| [05 — Hunting & Triage](Lab-05-Hunting-and-Triage) | Hunt through the evidence, triage what you find | Queries, severity decisions, handoff notes |
| [06 — Incident Response](Lab-06-Incident-Response) | Contain, eradicate, recover, write it up | The IR playbook, the incident report |
| [Capstone](Capstone) | A six-stage breach, end to end | Everything, under pressure |

## The workflow

One loop, every lab: attack it, see what the SIEM saw, write down what it missed, and close the gap with a rule or a playbook change.

```mermaid
flowchart LR
    classDef code fill:#1A1A1A,stroke:#4ADE80,stroke-width:2px,color:#E5E5E5
    classDef gate fill:#1A1A1A,stroke:#C9A86A,stroke-width:2px,color:#E5E5E5
    classDef live fill:#0F2A4A,stroke:#38BDF8,stroke-width:2px,color:#E5E5E5
    classDef you fill:#14532D,stroke:#22C55E,stroke-width:2px,color:#E5E5E5
    YOU[You — attack the victim]:::you --> SEE[Wazuh shows what it saw]:::live
    SEE --> GAP[Write down what it missed]:::gate
    GAP --> FIX[Close the gap — a rule, a playbook change]:::code
    FIX --> YOU
```

See [The Reference Environment](The-Reference-Environment) for the lab itself: its pieces, its log flow, and what "healthy" looks like.

## Current state

| Item | State |
| --- | --- |
| Labs | v1 shipped — Labs 00–06 and the capstone, all eight |
| Reference environment | Wazuh 4.14.9 single-node stack, Ubuntu 24.04 victim with systemd, attacker container — all on your laptop |
| CI | Passing on `main` |
| Wiki | This wiki — pages live in `docs/wiki/`, published on push to `main` |

## Free, and not for sale

This project exists because the knowledge to defend a network should not be locked behind a paywall or a certification. Nothing here is sold. If it helps you, the best way to pay it back is to share it with someone who needs it, or to open an issue when something is wrong.

## Where this wiki comes from

These pages live in the repository under `docs/wiki/`, and a workflow (`.github/workflows/wiki.yml`) publishes them here on every push to `main`. That means edits made in the wiki editor are overwritten — to fix a page, edit the file in `docs/wiki/` and open a pull request. See [Maintaining This Wiki](Maintaining-This-Wiki).

**Next:** [The Reference Environment](The-Reference-Environment)
