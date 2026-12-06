# Lab 01: First Detection

Read your first alert, field by field, and learn what a detection actually is.

| Time | Level | You need first |
| --- | --- | --- |
| About 45 minutes | Novice | Lab 00: the stack is up and the victim agent is Active |

## Purpose

An alert is not a wall of text. It is a structured event with a rule, a severity, an agent, and a story, and reading one properly is the whole job.

## Concepts

- **Decoder → rule → alert.** A decoder pulls fields out of a raw log line; a rule matches a pattern over those fields; the match writes an alert with a level from 0 to 15.
- **Levels are a rough scale, not a verdict.** 0 to 4 is mostly noise, 5 to 9 is worth a look, 10 to 12 is a real problem, 13 to 15 is an attack in progress or a system about to fall over. You calibrate your own judgement against this scale all through the labs.
- **Rules build on each other.** The brute-force rule does not look for one failure; it counts failures and fires when the count passes a threshold. Rule 5712 fires on 8 invalid-user attempts in 120 seconds from the same source (level 10). The counting is the detection.
- **A level is not a verdict.** A level-10 alert for an event you caused on purpose is still a level-10 alert. Severity says how the rule feels about the pattern; triage says whether it matters here.

## Checkpoints

- You can find the failed logins in Discover by searching the victim's hostname.
- You can open one alert and name its rule ID, level, description, source IP, and source user without scrolling.
- You can open that rule in the Ruleset and explain what it matches.
- You wrote a three-sentence triage note for the alert.

## Gotchas

- **No alert yet?** Rule 5712 needs 8 invalid-user attempts from the same source inside 120 seconds. Run the loop again with more iterations and watch again.
- **The timestamp is the manager's time, not yours.** If your searches come up empty, widen the time range before assuming nothing fired.

Full steps: [labs/01-first-detection/README.md](https://github.com/NetworkNerd1337/Assume-Breach/blob/main/labs/01-first-detection/README.md)

**Next:** [Lab 02: Logs](Lab-02-Logs)
