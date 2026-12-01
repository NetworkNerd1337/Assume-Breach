# Lab 03 — Atomic Red Team

Run real attack tests against the victim, watch the alerts fire, and map each test to its MITRE ATT&CK technique.

| Time | Level | You need first |
| --- | --- | --- |
| About 1.5 hours | Intermediate | Lab 02 — you know what the lab collects |

## Purpose

This is the lab where you become the attacker. Every test you run is a real technique from MITRE ATT&CK, and every one of them leaves evidence in Wazuh. Your job is to see both sides of the same event.

## Concepts

- **Atomic Red Team is a library of small attack tests**, one YAML file per MITRE ATT&CK technique, run by the Invoke-AtomicRedTeam PowerShell module. The tests run under `pwsh` on Linux.
- **The platform matters.** The victim is a Linux container, so this lab runs only the tests that list `linux` as a supported platform. Windows-only tests do not run here, and this lab does not pretend they do.
- **Not every technique is detectable by default.** Reading system information (T1082) is something legitimate programs do all day — Wazuh may see nothing at all. That is the first lesson: discovery techniques are often invisible unless you have a specific rule for them.
- **The visible part is the difference.** Reading `/etc/passwd` leaves no auth event; reading `/etc/shadow` with sudo does. The `cat` itself is invisible — the sudo invocation is what you see.

```mermaid
flowchart LR
    classDef code fill:#1A1A1A,stroke:#4ADE80,stroke-width:2px,color:#E5E5E5
    classDef gate fill:#1A1A1A,stroke:#C9A86A,stroke-width:2px,color:#E5E5E5
    classDef live fill:#0F2A4A,stroke:#38BDF8,stroke-width:2px,color:#E5E5E5
    classDef you fill:#14532D,stroke:#22C55E,stroke-width:2px,color:#E5E5E5
    READ[Read the test YAML]:::gate --> RUN[Run the test on the victim]:::you
    RUN --> WATCH[Watch the dashboard]:::live
    WATCH --> MAP[Map it to MITRE ATT&CK]:::code
    MAP --> CLEAN[Run the cleanup command]:::gate
    CLEAN --> READ
```

## Checkpoints

- T1082-1, T1059.004-1, T1059.004-2, T1016-1, T1057-1, T1003.008-1, and T1003.008-2 all ran.
- You can find the sudo event from T1003.008-2 in the dashboard.
- Your coverage table lists at least one technique Wazuh did not detect, with the reason why.
- `/tmp/T1082.txt`, `/tmp/T1003.008.txt`, and `/tmp/loot.txt` are gone after cleanup.

## Gotchas

- **Never run a test you have not read.** The cleanup commands matter as much as the attack commands: a test that leaves a file behind pollutes the next lab.
- **Windows-only tests will fail on the victim.** Check `supported_platforms` first — it is almost certainly a Windows test. Do not force it.
- **The module must be imported first.** `Import-Module Invoke-AtomicRedTeam` in every `pwsh` invocation, or `Invoke-AtomicTest` will not be found.

Full steps: [labs/03-atomic-red-team/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/03-atomic-red-team/README.md)

**Next:** [Lab 04 — Sigma Rules](Lab-04-Sigma-Rules)
