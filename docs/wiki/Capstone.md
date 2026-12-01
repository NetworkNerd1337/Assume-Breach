# Capstone

A six-stage breach, end to end: detect each stage, run the IR playbook, and write the incident report and postmortem.

| Time | Level | You need first |
| --- | --- | --- |
| About 3 hours | Intermediate | Labs 00–06 — the stack, the rules, the playbook |

## Purpose

Everything in this repo, in one exercise. You are the attacker and the defender, the breach is real, and the clock is running.

## The attack chain

| Stage | Technique | What to look for |
| --- | --- | --- |
| 1. Recon | T1082 System Information Discovery | Almost nothing — discovery is the blind spot from Lab 03. Note what is missing. |
| 2. Recon | T1016 System Network Configuration Discovery | Network commands in the system log; output in `/tmp`. |
| 3. Execution | T1059.004 Unix Shell | A new script file under `/tmp`, and a new process. |
| 4. Persistence | T1543.002 Systemd Service | FIM alert for the new unit file, and your custom rule 100002. |
| 5. Credential access | T1003.008 /etc/passwd and /etc/shadow | The read itself is invisible; the `cat` leaves no auth event. Note what is missing. |
| 6. Exfiltration | T1105 Ingress Tool Transfer | An SSH connection from the victim to the attacker, and the `scp` process. |

Run the stages one at a time, and after each stage, stop and do the defender's job: find the evidence in the dashboard, write a triage note for it, and update your timeline. Do not run all six stages and then look — that is not how an incident works.

## Concepts

- **The honest gaps are the point.** Stages 1 and 5 are designed to be nearly invisible. If your detection table claims you detected them with a rule that does not exist, you have not detected them — you have invented a detection.
- **Stage 4 is the moment the incident becomes real**, because the attacker now survives a reboot. That is when you contain.
- **The postmortem should close a gap.** At least one of its concrete changes should close a gap you found in stage 1 or stage 5: the stages you could not see.

## Checkpoints

- Every stage has a row in the detection table, including the ones with no detection.
- Rule 100002 fired for stage 4, and you can point to the alert.
- The victim was isolated before any cleanup ran.
- The systemd unit, the service, and the `/tmp` artefacts are all gone, verified by hand.
- The agent is Active again after recovery, with no new persistence alerts in ten minutes.
- The incident report covers all six stages, and the postmortem names two concrete changes, one closing a gap.

## Gotchas

- **Do not run the stages back to back.** The exercise is detecting each stage as it happens.
- **Stage 6 needs the SSH key.** If `scp` fails with a permission error, check `~/.ssh/id_ed25519` inside the victim.
- **The attacker container is evidence, not a toy.** In a real incident the stolen file would be preserved. In the lab, note it in the report, then remove it — and say in the report that you removed it.

Full steps: [labs/capstone/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/capstone/README.md)

**Next:** [Roadmap](Roadmap)
