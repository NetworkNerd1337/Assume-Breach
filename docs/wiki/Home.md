# Assume Breach

Blue-team detection: attack your own lab, then write the rules that catch you.

This wiki is the map: where to start, what each lab covers, and a few reference pages. The full overview, prerequisites and setup notes are in the [README](https://github.com/NetworkNerd1337/Assume-Breach#readme).

[![License](https://img.shields.io/badge/license-Apache--2.0-blue?style=flat)](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/LICENSE) [![CI](https://img.shields.io/github/actions/workflow/status/NetworkNerd1337/Assume-Breach/ci.yml?branch=main&label=CI&style=flat)](https://github.com/NetworkNerd1337/Assume-Breach/actions)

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

## Answers

**Spoiler warning.** This repo has no answer key, so there is no file to avoid. The finished Sigma rules sit in `labs/04-sigma-rules/rules/` and the lab has you read them, and the capstone README walks the attack chain and shows sample output to check yourself against.

Reading ahead in a lab's README can still give away its steps, so work through the labs in order.

Try each lab on your own first. Using these when you are truly stuck is fine.

## The series

This is one of six labs in the Cloud Ops Series. Same formula every time: one thing, built up lab by lab, on your laptop, for $0. Pick any of them, start at Lab 00, and go in order inside that repo. You don't need to have done the others first.

- [Breaking Prod](https://github.com/NetworkNerd1337/Breaking-Prod): network automation with Python, Netmiko and Ansible
- [Deploy on Friday](https://github.com/NetworkNerd1337/Deploy-on-Friday): CI/CD, shipping a Flask app through a real pipeline
- [State of Confusion](https://github.com/NetworkNerd1337/State-of-Confusion): Terraform and infrastructure as code, against LocalStack
- [Hallucination Station](https://github.com/NetworkNerd1337/Hallucination-Station): LLM apps on local models (RAG, evals, prompt injection)
- **Assume Breach** (this repo): blue-team detection with Wazuh, Atomic Red Team and Sigma
- [CrashLoopBackOff](https://github.com/NetworkNerd1337/CrashLoopBackOff): Kubernetes, broken on purpose

More series live on the [Learning Labs](https://ryanthomashuff.com/learning-labs/) page.
