# Assume Breach

Blue-team detection: attack your own lab, then write the rules that catch you.

You stand up a Wazuh manager watching a Linux machine you control, attack it yourself with Atomic Red Team, and write Sigma rules to catch what you did. Then you hunt through the evidence, triage what turns up, and run a full incident response. It's written for novice to intermediate folks. Everything runs on real tools, nothing is simulated, and it costs $0.

## The series

This is one of six labs in the Cloud Ops Series. Same formula every time: one thing, built up lab by lab, on your laptop, for $0. Pick any of them, start at Lab 00, and go in order inside that repo. You don't need to have done the others first.

- [Breaking Prod](https://github.com/NetworkNerd1337/Breaking-Prod): network automation with Python, Netmiko and Ansible
- [Deploy on Friday](https://github.com/NetworkNerd1337/Deploy-on-Friday): CI/CD, shipping a Flask app through a real pipeline
- [State of Confusion](https://github.com/NetworkNerd1337/State-of-Confusion): Terraform and infrastructure as code, against LocalStack
- [Hallucination Station](https://github.com/NetworkNerd1337/Hallucination-Station): LLM apps on local models (RAG, evals, prompt injection)
- **Assume Breach** (this repo): blue-team detection with Wazuh, Atomic Red Team and Sigma
- [CrashLoopBackOff](https://github.com/NetworkNerd1337/CrashLoopBackOff): Kubernetes, broken on purpose

More series live on the [Learning Labs](https://ryanthomashuff.com/learning-labs/) page.

## Who this is for

- Anyone who has stared at a SIEM dashboard and wondered what a
  detection actually is, and how one gets written.
- System administrators who run Linux servers and want to know when
  someone is doing something strange on them.
- Anyone curious about security who would rather learn it by
  breaking into their own lab and catching themselves than by
  reading about it.

You do not need a cloud account, a server, or any hardware beyond a
laptop. You need a laptop with enough memory to run a SIEM, see the
limit below, and an internet connection for the one-time
downloads.

## How it fits together

There is one lab environment, and every lab after Lab 00 defends it:

- **Wazuh**: a free, open-source SIEM and XDR platform. Three
  central pieces (manager, indexer, dashboard) run as containers,
  and an agent on the victim machine ships its logs to the manager.
  The manager applies decoders and rules; the dashboard shows the
  alerts.
- **The victim**: an Ubuntu container running systemd, with a
  Wazuh agent, SSH, and the tools an attacker would use. It is the
  machine you attack, and the machine you defend. It is yours, it
  is isolated on its own Docker network, and nothing in these labs
  ever touches a machine you do not own.
- **The attacker**: a second small container, running an SSH server
  so the victim can copy files to it. It stands in for the outside
  world during the exfiltration stage of the capstone.

The labs follow one spine; the same environment, progressively
defended:

| Lab | What you do | What you learn |
| --- | --- | --- |
| [00: Setup](labs/00-setup/README.md) | Deploy Wazuh, build the victim and attacker, enroll the agent | The stack, and how to prove it works |
| [01: First Detection](labs/01-first-detection/README.md) | Read your first alert, field by field | Alerts, rules, severity, triage |
| [02: Logs](labs/02-logs/README.md) | See what telemetry the lab collects, and where it is blind | Log sources, decoders, blind spots |
| [03: Atomic Red Team](labs/03-atomic-red-team/README.md) | Run real attack tests against the victim | MITRE ATT&CK, test IDs, detection coverage |
| [04: Sigma Rules](labs/04-sigma-rules/README.md) | Write a Sigma rule, convert it, deploy it as a Wazuh rule | Detection-as-code, tuning, false positives |
| [05: Hunting & Triage](labs/05-hunting-and-triage/README.md) | Hunt through the evidence, triage what you find | Queries, severity decisions, handoff notes |
| [06: Incident Response](labs/06-incident-response/README.md) | Contain, eradicate, recover, write it up | The IR playbook, the incident report |
| [Capstone](labs/capstone/README.md) | A six-stage breach, end to end | Everything, under pressure |

Each lab is self-contained: its own README, its own files, and a
a closing check so you know when you are done.

## Prerequisites

| Tool | Version | Notes |
| --- | --- | --- |
| Linux (or WSL2 on Windows) | Ubuntu 22.04+ / Debian 12+ recommended | Docker runs natively on Linux; macOS needs Docker Desktop |
| Docker Engine | 24+ | `docker run hello-world` must work |
| Docker Compose | v2 | The `docker compose` plugin |
| Python | 3.11+ | `python3 --version`; only for the helper tools |
| PowerShell Core | 7+ | `pwsh --version`; runs the Atomic Red Team tests on Linux |
| RAM | 8 GB minimum, 16 GB recommended | The Wazuh stack alone wants 8 GB, see below |
| Disk | 50 GB free | Wazuh images and data volumes |
| Git | any recent | For cloning |

Lab 00 walks through all of this and includes a script that checks
each item and tells you what is missing.

## Cost: $0

Everything here is free. Wazuh, Atomic Red Team, Sigma, and Python
are free software on your own machine. There is no cloud bill, no
license server, no trial that expires. The reading and the exercises
are free and always will be.

One limit up front: **this is the heaviest lab in the
series.** The Wazuh single-node stack is three containers (manager,
indexer, dashboard) and the documented floor is 4 CPU cores, 8 GB of
RAM, and 50 GB of disk, for the stack alone, before the victim and
attacker containers. On an 8 GB laptop it runs, but only just; close
other heavy programs first. On a 16 GB machine it is comfortable.
There is no lighter way to run the real stack, and this repo does not
pretend otherwise: the labs teach the real Wazuh, not a cut-down
substitute.

A second limit: **the attacks in this repo run on Linux.**
Atomic Red Team has Windows, macOS, and Linux tests, but the lab
victim is a Linux container, so every test in Labs 03 and the
capstone is a Linux test, verified against the Atomic Red Team
repository. Windows-only techniques are named where they matter and
left out where they do not run here.

## How to start

```bash
git clone https://github.com/NetworkNerd1337/Assume-Breach.git
cd Assume-Breach
```

Then open [Lab 00: Setup](labs/00-setup/README.md) and go in order.
The labs build on each other; skipping ahead works, but you will miss
the part where the pieces connect.

## Safety

You are the attacker and the defender in these labs, against
machines you own, on an isolated Docker network. That boundary is
the whole point of a lab, and it is a hard rule:

- Run the Atomic Red Team tests **only** against the lab victim.
- Never run them against a work machine, a cloud server, or any
  system you do not own and control.
- Never paste credentials, tokens, private keys, account names, real
  public IP addresses, or real hostnames into an issue. The labs use
  only local, fictional machines, keep it that way.

## Free, and not for sale

This project exists because the knowledge to defend a network should
not be locked behind a paywall or a certification. Nothing here is
sold. If it helps you, the best way to pay it back is to share it
with someone who needs it, or to open an issue when something is
wrong: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Answers

**Spoiler warning.** This repo has no answer key, so there is no file to avoid. The finished Sigma rules sit in `labs/04-sigma-rules/rules/` and the lab has you read them, and the capstone README walks the attack chain and shows sample output to check yourself against.

Reading ahead in a lab's README can still give away its steps, so work through the labs in order.

Try each lab on your own first. Using these when you are truly stuck is fine.

## Contributing

Found a mistake, a command that failed, or a confusing explanation?
Open an issue: that is how the labs get better. See
[CONTRIBUTING.md](CONTRIBUTING.md) for how. Never paste credentials,
tokens, or real IP addresses or hostnames into an issue.

## License

Apache License 2.0, see [LICENSE](LICENSE).

Copyright 2026 Ryan Thomas Huff.
