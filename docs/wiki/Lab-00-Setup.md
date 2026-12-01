# Lab 00 — Setup

Deploy the Wazuh stack, build the victim and the attacker, enroll the agent, and prove the whole thing works.

| Time | Level | You need first |
| --- | --- | --- |
| About 1 hour | Novice | Docker, 8 GB of free RAM, 50 GB of free disk |

## Purpose

Nothing in this repo works without the stack, so the first lab is the stack. By the end of it you have a SIEM watching a machine you own, and you can see the agent reporting in.

## Concepts

- **The Wazuh stack is three containers** — manager (decoders and rules), indexer (stores the events), dashboard (shows them). It comes from the official `wazuh-docker` repository at tag `v4.14.9`; this repo does not copy it.
- **The victim runs systemd as PID 1.** The persistence test in Lab 06 creates a real systemd service, so the victim needs a real init system — privileged mode and `/sys/fs/cgroup` mounted.
- **The agent enrolls itself** against the manager's enrollment service (port 1515) when it first starts, using the manager's container name on the shared Docker network.
- **`vm.max_map_count=262144` is not optional.** The indexer refuses to start without it. It is the most common first-boot failure, and the check script catches it before you start.

## Checkpoints

- `bash check-env.sh` — all 10 checks PASS.
- The dashboard loads at <https://localhost:443>, and you changed the default `admin` / `admin` password.
- Endpoint Summary shows agent `victim`, Active.
- `docker exec -u analyst victim pwsh -c '$PSVersionTable.PSVersion'` prints a PowerShell 7 version.
- `docker exec -u analyst victim ls ~/AtomicRedTeam/atomics/T1082` lists the T1082 test folder.

## Gotchas

- **The indexer is the slow starter.** If the dashboard shows a connection error on first load, wait two minutes and reload. Do not restart the stack first.
- **Stop everything when you are done for the day** — the stack uses about 8 GB of RAM while it runs. Volumes keep the data, so starting again brings the same stack, agents, and history back.
- **Everything here is local.** Nothing in these labs ever touches a machine you do not own.

Full steps: [labs/00-setup/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/00-setup/README.md)

**Next:** [Lab 01 — First Detection](Lab-01-First-Detection)
