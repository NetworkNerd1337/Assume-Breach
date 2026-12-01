# Lab 06 — Incident Response

The IR playbook: contain, eradicate, recover, lessons learned — and writing the incident report.

| Time | Level | You need first |
| --- | --- | --- |
| About 2 hours | Intermediate | Lab 05 — you can hunt and triage |

## Purpose

Detection tells you something happened. Response is what you do about it. This lab is the part most people skip, and the part that matters most when it is real.

## Concepts

- **Four phases, in order: contain, eradicate, recover, lessons learned.** The order matters. Eradicating before containing lets the attacker re-establish the foothold while you clean; recovering before eradicating restores a host that is still compromised.
- **Contain first, clean second.** Running a cleanup command while the host is still connected destroys the evidence of what the attacker did after establishing persistence.
- **Isolation cuts off your own visibility.** The agent stops reporting the moment you disconnect the network. That is expected — and it is why the detection is confirmed before you isolate.
- **Recovery is not "the host is back up".** It is "the host is back up, and nothing bad has happened since". Watch it for ten minutes.
- **The report is not optional.** An incident without a written record is an incident that will be re-investigated from scratch the next time it happens. Write it while the details are fresh.

## Checkpoints

- You can point to the two alerts (554 and 100002) for the persistence test.
- The victim was isolated before the cleanup ran.
- `ls` confirms the unit file is gone and `systemctl status` confirms the service is gone.
- The agent is Active again after reconnect, and ten minutes of watching produced no new persistence alerts.
- The incident report and postmortem are filled in, and the postmortem names at least one concrete change.

## Gotchas

- **A service that is stopped but not disabled will come back.** The cleanup command stops, disables, *and* removes the unit. If you remove the file by hand without disabling the service, systemd may still try to start it.
- **The FIM alert needs a scan.** The default interval is 12 hours — restart the agent to force one, and check that `<alert_new_files>` is set to `yes`.

Full steps: [labs/06-incident-response/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/06-incident-response/README.md)

**Next:** [Capstone](Capstone)
