# The Reference Environment

The lab environment: a Wazuh manager watching a Linux machine you own, on an isolated Docker network.

| Time | Level | You need first |
| --- | --- | --- |
| 15 minutes to read | Novice | Nothing — this is the map, not the build |

## The pieces

Three pieces, on one Docker network called `assumebreach`:

| Piece | What it is | Version |
| --- | --- | --- |
| Wazuh stack | Manager, indexer, dashboard — the SIEM | 4.14.9 (current stable, October 2026) |
| Victim | Ubuntu 24.04 container running systemd, with a Wazuh agent, SSH, sudo, and PowerShell Core with Invoke-AtomicRedTeam | Ubuntu 24.04 |
| Attacker | Small Ubuntu container running an SSH server | Ubuntu 24.04 |

The Wazuh stack comes from the official `wazuh-docker` repository (tag `v4.14.9`) — this repo does not copy it. The victim and attacker are defined in `labs/00-setup/` and built by Docker Compose.

```mermaid
flowchart TB
    classDef code fill:#1A1A1A,stroke:#4ADE80,stroke-width:2px,color:#E5E5E5
    classDef gate fill:#1A1A1A,stroke:#C9A86A,stroke-width:2px,color:#E5E5E5
    classDef live fill:#0F2A4A,stroke:#38BDF8,stroke-width:2px,color:#E5E5E5
    classDef you fill:#14532D,stroke:#22C55E,stroke-width:2px,color:#E5E5E5
    VIC[Victim — Ubuntu 24.04, systemd, Wazuh agent]:::you --> MGR[Wazuh manager — decoders and rules]:::live
    MGR --> IDX[Wazuh indexer — stores the events]:::live
    IDX --> DASH[Wazuh dashboard — https://localhost:443]:::live
    VIC -->|ssh / scp| ATK[Attacker — sshd]:::code
    MGR -.->|enrollment :1515| VIC
    DASH -.->|API :55000| MGR
```

## Log flow

1. Something happens on the victim — a login, a sudo command, a file change.
2. The Wazuh agent ships the event to the manager (port 1514).
3. A decoder pulls fields out of the raw line (who, what, from where).
4. A rule matches a pattern over those fields and writes an alert, level 0–15.
5. The alert is indexed and shown in the dashboard.

If any step is missing, the detection does not exist. That is why Lab 02 is about log sources and decoders before Lab 04 is about rules.

## What "healthy" looks like

- All three Wazuh containers are running, and the dashboard loads at <https://localhost:443>.
- The victim and attacker containers are running.
- `systemctl is-system-running` inside the victim prints `running` or `degraded` (degraded is normal in a container).
- The dashboard's Endpoint Summary shows agent `victim`, status **Active**.
- Discover shows events arriving from the victim.

## The honest limits

- **The stack wants 8 GB of RAM.** On an 8 GB laptop it runs, but only just; close other heavy programs first. On 16 GB it is comfortable. There is no lighter way to run the real stack.
- **The attacks run on Linux.** Atomic Red Team has Windows, macOS, and Linux tests, but the victim is a Linux container, so every test in these labs is a Linux test, verified against the Atomic Red Team repository. Windows-only techniques are named where they matter and left out where they do not run here.
- **The victim must run systemd.** The persistence test (T1543.002) creates a real systemd service, so the victim runs systemd as PID 1 — privileged, with `/sys/fs/cgroup` mounted. A plain container would not work for that test.

The full build instructions are in [Lab 00 — Setup](Lab-00-Setup).

**Next:** [Lab 00 — Setup](Lab-00-Setup)
