# Glossary

Terms used in these labs, in plain language.

| Time | Level | You need first |
| --- | --- | --- |
| — | — | — |

- **Agent** — the Wazuh program running on a monitored machine (here, the victim). It ships logs to the manager and runs file integrity monitoring and rootcheck.
- **Alert** — a structured event the manager writes when a rule matches. It carries a rule ID, a level (0–15), the agent, and the fields the decoder extracted.
- **Atomic Red Team** — a library of small, focused attack tests, one YAML file per MITRE ATT&CK technique, run by the Invoke-AtomicRedTeam PowerShell module.
- **Baseline** — what "normal" looks like on a host, written down with numbers: how many logins per hour, which commands run, how many files change. Every detection is a deviation from it.
- **Blind spot** — something the monitoring cannot see, because no log source covers it. A blind spot is normal; the skill is knowing where yours are.
- **Contain** — the first phase of incident response: isolate the affected host so the attacker cannot do more damage or move to another host.
- **Correlation rule** — a Sigma rule that counts events over time instead of matching one event: for example, five failed logins from one source in five minutes.
- **Decoder** — a pattern the manager applies to a raw log line to pull out fields (who, what, from where). If the decoder did not extract a field, no rule can use it.
- **Detection** — a rule's opinion that something happened, written down precisely enough for a machine to test it.
- **Eradicate** — the second phase of incident response: remove the attacker's foothold — the persistence mechanism, the access, the hole.
- **False negative** — the rule did not fire on something real. The attacker stayed under the threshold.
- **False positive** — the rule fired on something legitimate. A user mistyped their password five times.
- **FIM (file integrity monitoring)** — Wazuh's syscheck component: it watches chosen paths, records hashes and attributes, and alerts when a file is created, changed, or deleted.
- **Hunting** — asking questions across many events in the dashboard, starting from a hypothesis, instead of waiting for an alert.
- **Indexer** — the Wazuh component that stores events and alerts (OpenSearch-based) so the dashboard can search them.
- **Invoke-AtomicRedTeam** — the PowerShell module that runs Atomic Red Team tests. On Linux it runs under PowerShell Core (`pwsh`).
- **IR (incident response)** — the playbook for a confirmed incident: contain, eradicate, recover, lessons learned.
- **Level** — a Wazuh rule's severity, 0–15. A rough scale, not a verdict: 0–4 is mostly noise, 5–9 is worth a look, 10–12 is a real problem, 13–15 is an attack in progress.
- **Manager** — the Wazuh component that receives events from agents, applies decoders and rules, and writes alerts.
- **MITRE ATT&CK** — a public catalogue of attacker techniques, each with an ID (for example, T1059.004 for Unix Shell). The labs map every test to its technique.
- **Postmortem** — the lessons-learned document written after an incident: what went well, what went badly, and what changes because of it.
- **Recover** — the third phase of incident response: bring the host back to a known-good state and prove it is clean.
- **Rootcheck** — the agent's scheduled checks for rootkit signs and policy violations.
- **Rule** — a pattern the manager matches against decoded events. When it matches, it writes an alert.
- **SIEM** — security information and event management: a system that collects logs from many machines, matches them against rules, and shows alerts. Wazuh is one.
- **Sigma** — an open, vendor-neutral format for writing detection rules as YAML. One rule, many backends — with a translation step per backend.
- **Triage** — deciding what an alert means: what happened, whether it is expected, what severity it really is, and whether to escalate or close it.
- **Victim** — the lab's Ubuntu container. The machine you attack and defend.
- **XDR** — extended detection and response: a SIEM plus endpoint telemetry and response actions. Wazuh describes itself as SIEM and XDR.

**Next:** [Roadmap](Roadmap)
