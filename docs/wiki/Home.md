# Assume Breach

Blue-team detection: attack your own lab, then write the rules that catch you.

You stand up a Wazuh manager watching a Linux machine you control, attack it yourself with Atomic Red Team, and write Sigma rules to catch what you did. Then you hunt through the evidence, triage what turns up, and run a full incident response. It's written for novice to intermediate folks. Everything runs on real tools, nothing is simulated, and it costs $0.

[![License](https://img.shields.io/badge/license-Apache--2.0-blue?style=flat)](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/LICENSE) [![CI](https://img.shields.io/github/actions/workflow/status/NetworkNerd1337/Assume-Breach/ci.yml?branch=main&label=CI&style=flat)](https://github.com/NetworkNerd1337/Assume-Breach/actions)

## The series

This is one of six labs in the [Cloud Ops Series](https://ryanthomashuff.com/learning-labs/cloud-ops/). Same formula every time: one thing, built up lab by lab, on your laptop, for $0. Pick one, start at Lab 00, and go in order.

1. [Breaking Prod](https://github.com/NetworkNerd1337/Breaking-Prod): network automation with Python, Netmiko and Ansible
2. [Deploy on Friday](https://github.com/NetworkNerd1337/Deploy-on-Friday): CI/CD, shipping a Flask app through a real pipeline
3. [State of Confusion](https://github.com/NetworkNerd1337/State-of-Confusion): Terraform and infrastructure as code, against LocalStack
4. [Hallucination Station](https://github.com/NetworkNerd1337/Hallucination-Station): LLM apps on local models (RAG, evals, prompt injection)
5. **Assume Breach** (this repo): blue-team detection with Wazuh, Atomic Red Team and Sigma
6. [CrashLoopBackOff](https://github.com/NetworkNerd1337/CrashLoopBackOff): Kubernetes, broken on purpose

## Who this is for

- Anyone who has stared at a SIEM dashboard and wondered what a detection actually is, and how one gets written.
- System administrators who run Linux servers and want to know when someone is doing something strange on them.
- Anyone curious about security who would rather learn it by breaking into their own lab and catching themselves than by reading about it.

You do not need a cloud account, a server, or any hardware beyond a laptop. You need a laptop with enough memory to run a SIEM (8 GB minimum, 16 GB recommended) and an internet connection for the one-time downloads.

## Pick a path

| If you are… | Start here |
| --- | --- |
| New to detection entirely | [Lab 00: Setup](Lab-00-Setup) (do it first, then [Lab 01: First Detection](Lab-01-First-Detection)) |
| Curious what a detection looks like | [Lab 01: First Detection](Lab-01-First-Detection) |
| Want to run attacks and watch them get caught | [Lab 03: Atomic Red Team](Lab-03-Atomic-Red-Team) |
| Want to write your own detection rules | [Lab 04: Sigma Rules](Lab-04-Sigma-Rules) |
| Want to understand the lab before touching anything | [The Reference Environment](The-Reference-Environment) |
| Looking something up | [Glossary](Glossary) or [Troubleshooting](Troubleshooting) |
| Want the whole journey in order | [Reading Order](Reading-Order) |

## The labs

One environment, progressively defended. Every lab after Lab 00 defends the same lab network.

| Lab | What you do | What you learn |
| --- | --- | --- |
| [00: Setup](Lab-00-Setup) | Deploy Wazuh, build the victim and attacker, enroll the agent | The stack, and how to prove it works |
| [01: First Detection](Lab-01-First-Detection) | Read your first alert, field by field | Alerts, rules, severity, triage |
| [02: Logs](Lab-02-Logs) | See what telemetry the lab collects, and where it is blind | Log sources, decoders, blind spots |
| [03: Atomic Red Team](Lab-03-Atomic-Red-Team) | Run real attack tests against the victim | MITRE ATT&CK, test IDs, detection coverage |
| [04: Sigma Rules](Lab-04-Sigma-Rules) | Write a Sigma rule, convert it, deploy it as a Wazuh rule | Detection-as-code, tuning, false positives |
| [05: Hunting & Triage](Lab-05-Hunting-and-Triage) | Hunt through the evidence, triage what you find | Queries, severity decisions, handoff notes |
| [06: Incident Response](Lab-06-Incident-Response) | Contain, eradicate, recover, write it up | The IR playbook, the incident report |
| [Capstone](Capstone) | A six-stage breach, end to end | Everything, under pressure |

## The workflow

One loop, every lab: attack it, see what the SIEM saw, write down what it missed, and close the gap with a rule or a playbook change.

```mermaid
flowchart LR
    classDef code fill:#1A1A1A,stroke:#4ADE80,stroke-width:2px,color:#E5E5E5
    classDef gate fill:#1A1A1A,stroke:#C9A86A,stroke-width:2px,color:#E5E5E5
    classDef live fill:#0F2A4A,stroke:#38BDF8,stroke-width:2px,color:#E5E5E5
    classDef you fill:#14532D,stroke:#22C55E,stroke-width:2px,color:#E5E5E5
    YOU[You: attack the victim]:::you --> SEE[Wazuh shows what it saw]:::live
    SEE --> GAP[Write down what it missed]:::gate
    GAP --> FIX[Close the gap; a rule, a playbook change]:::code
    FIX --> YOU
```

See [The Reference Environment](The-Reference-Environment) for the lab itself: its pieces, its log flow, and what "healthy" looks like.

## Free, and not for sale

This project exists because the knowledge to defend a network should not be locked behind a paywall or a certification. Nothing here is sold. If it helps you, the best way to pay it back is to share it with someone who needs it, or to open an issue when something is wrong.

## Where this wiki comes from

These pages live in the repository under `docs/wiki/`, and a workflow (`.github/workflows/wiki.yml`) publishes them here on every push to `main`. That means edits made in the wiki editor are overwritten. To fix a page, edit the file in `docs/wiki/` and open a pull request. See [Maintaining This Wiki](Maintaining-This-Wiki).

**Next:** [The Reference Environment](The-Reference-Environment)
