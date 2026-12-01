# Lab 04 — Sigma Rules

Write a Sigma rule from scratch, convert it for Wazuh, deploy it, and tune it — and learn the difference between a rule that fires and a rule you can trust.

| Time | Level | You need first |
| --- | --- | --- |
| About 2 hours | Intermediate | Lab 03 — you have run attacks and seen what Wazuh missed |

## Purpose

This is the lab where you stop consuming detections and start writing them. A detection is a hypothesis about what an attack looks like, written down precisely enough for a machine to test it.

## Concepts

- **Sigma is a vendor-neutral format for detection rules** — one rule, many backends. The current specification is 2.1.0, and the rules in this repo validate with sigma-cli 3.1.0.
- **Wazuh does not speak Sigma.** There is no native Sigma engine and no official Sigma backend. Conversion is a hand translation, taught here in two directions: Sigma → OpenSearch Lucene query (to test the logic), and Sigma → native Wazuh XML rule (to actually alert).
- **A correlation rule counts events.** The brute-force correlation has no `detection` section — it uses a `correlation` section with `event_count`, `group-by: srcip`, `timespan: 5m`, and `condition: gte: 5`. The OpenSearch backend cannot convert correlation rules, so their deployable form is the hand-translated Wazuh frequency rule (rule 100001).
- **Tuning is choosing which mistake to make.** A rule that never fires is useless; a rule that fires all day is worse. Five failures in five minutes catches the slow attacker the eight-in-two-minutes rule missed — and also catches the user who mistyped five times. There is no threshold that catches one and not the other.

```mermaid
flowchart LR
    classDef code fill:#1A1A1A,stroke:#4ADE80,stroke-width:2px,color:#E5E5E5
    classDef gate fill:#1A1A1A,stroke:#C9A86A,stroke-width:2px,color:#E5E5E5
    classDef live fill:#0F2A4A,stroke:#38BDF8,stroke-width:2px,color:#E5E5E5
    SIGMA[Sigma rule — what to detect]:::code --> CHECK[sigma check — is it valid?]:::gate
    CHECK --> TEST[rule_tester.py — does it match the sample logs?]:::gate
    TEST --> LUCENE[OpenSearch Lucene query — test the logic]:::live
    LUCENE --> XML[Native Wazuh XML — deploy it]:::live
    XML --> TUNE[Change the threshold, redeploy, observe]:::code
```

## Checkpoints

- `sigma check` passes on all five shipped rules and on your new rule.
- The rule tester reports the sudo rule matching the `/etc/shadow` line in the sample log.
- Rule 100001 fired in the dashboard after five failed logins, and you can explain why rule 5712 did not.
- You changed a threshold, redeployed, and observed the difference — then changed it back.

## Gotchas

- **Wazuh has no OR.** A Sigma rule with `condition: selection_a or selection_b` becomes two Wazuh rules. Do not try to force it into one.
- **One `<regex>` per Wazuh rule.** Two patterns means two rules, or a `<match>` for the simpler one.
- **The manager reads rules at startup.** Editing `local_rules.xml` on the manager does nothing until the manager restarts.
- **A field the decoder did not extract does not exist for the rule.** The sudo rule matches on the raw log line because there is no separate `Command` field in a Wazuh sudo event.

Full steps: [labs/04-sigma-rules/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/04-sigma-rules/README.md)

**Next:** [Lab 05 — Hunting & Triage](Lab-05-Hunting-and-Triage)
