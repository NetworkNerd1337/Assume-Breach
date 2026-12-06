# Roadmap

Planned work for Assume Breach. Everything here is **planned, not done**; it is a public list of what comes next, not a promise of when.

| Time | Level | You need first |
| --- | --- | --- |
| none | none | none |

## Next

- **Suricata / Zeek network detection**: add a network sensor to the lab: mirror the victim's traffic through Suricata, write a rule for the capstone's exfiltration stage, and compare what the network sees with what the endpoint sees.
- **Detection-as-code with CI**: the Sigma rules in `labs/04-` already validate in this repo's CI; extend that into a full pipeline: rule tests against the sample logs, conversion checks, and a changelog entry per rule, the way a real detection team ships content.

## Later

- **SOAR-style response playbooks**: automate the Lab 06 playbook: a Wazuh active-response action that isolates the victim when a high-severity rule fires, then a scripted evidence collection step, with a human approval in between.
- **Cloud detection track**: a second environment in the same style, aimed at a cloud control plane: AWS CloudTrail events into Wazuh, detections for console logins, key creation, and public bucket changes.
- **Purple-team exercises**: structured attack-and-detect rounds: one learner attacks, another defends, both score the same timeline, and the debrief is a detection-coverage map.

## Suggesting something

If you want a lab that is not listed here, open an issue describing who it is for and what the learner can do afterwards that they could not do before. A lab idea needs a learner outcome, not just a topic.

**Next:** [Maintaining This Wiki](Maintaining-This-Wiki)
