# Lab 05 — Hunting & Triage

Threat hunting with Wazuh queries, a triage workflow, severity
decisions, and notes an analyst can actually hand off.

> **Purpose:** alerts come to you. Hunting is going to them. This
> lab is the difference between watching a dashboard and working
> an investigation.

| Time | Level | You need first |
| --- | --- | --- |
| About 1.5 hours | Intermediate | Lab 04 — you have rules firing and know how they are built |

## Hunting vs alerting

An alert is a rule's opinion about one event. Hunting is a
human asking a question across many events: "show me every login
from an address that has never logged in before", "show me every
process that ran from /tmp", "show me what this host did in the
ten minutes before the alert fired". The dashboard's Discover view
is the hunting surface — the same events, queried instead of
counted.

The questions matter more than the tool. A good hunt starts with
a hypothesis ("if someone is on this host, they will look around
first") and ends with evidence for or against it — not with a
feeling.

## Steps

### 1. Hunt the Lab 03 attacks

Re-run two Lab 03 tests so there is fresh evidence to hunt
through, then hunt for them without looking at the alerts:

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1082 -TestNumbers 1; Invoke-AtomicTest T1003.008 -TestNumbers 2"
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1082 -TestNumbers 1 -Cleanup; Invoke-AtomicTest T1003.008 -TestNumbers 2 -Cleanup"
```

Now, in Discover, answer these three questions using only queries
— no clicking on alerts:

1. **Which sudo commands ran on the victim in the last hour?**
   Search for `sudo` in the auth log events. You should find the
   `cat /etc/shadow` invocation from T1003.008-2.
2. **Which hosts did the victim talk to?** Group the events by
   `data.srcip`. One source will stand out — the address the
   tests ran from.
3. **What happened in the ten minutes before the sudo event?**
   Narrow the time range to the ten minutes before it. The T1082
   discovery commands ran in that window — and if you find no
   events for them, that is itself a finding: discovery is a blind
   spot (Lab 03), and you have just measured it.

Write each answer down with the query you used and the number of
events it returned. A hunt without a written query is not
repeatable, and a hunt that is not repeatable is not evidence.

### 2. Triage three alerts

The dashboard will be holding alerts from Labs 01, 03, and 04.
Pick three — one low level, one medium, one high — and triage
each one with the template in `templates/triage-note.md`. Copy
the template once per alert. For each alert, decide:

- **What happened?** One sentence, in your own words, from the
  alert's fields — not from the rule's description.
- **Is it expected?** Who was doing it, and were they supposed to?
- **Severity: keep, raise, or lower?** The rule's level is a
  starting point. A level-10 brute-force alert from your own lab
  host is not a level-10 incident. A level-5 alert for a sudo
  command you did not run is not a level-5 problem.
- **Escalate or close?** Escalate means: hand it to someone with
  more context, with the note attached. Close means: it is
  explained, and the explanation is written down so the next
  person does not re-investigate it.

The decision matters more than the form. An analyst who closes
an alert without writing why has not closed it — they have hidden
it.

### 3. Decide what "normal" looks like

Open Discover and look at a quiet hour on the victim — a period
with no tests running. Write down what normal is, in five lines
or fewer:

- How many SSH logins per hour, and from where?
- How many sudo invocations per hour, and which commands?
- How many new files under `/etc` per day?
- What does the agent's own heartbeat traffic look like?

This is your baseline. Every detection in this repo is a
deviation from it, and every false positive in Lab 04 was a
deviation that turned out to be normal. A baseline you have
written down is the difference between "this looks odd" and
"this is odd, and here is the number that proves it".

## Expected output

- Three answered hunt questions, each with the query used and the
  event count it returned.
- Three completed triage notes, one per alert, each with an
  escalate-or-close decision.
- A five-line baseline for the victim, written down.

## Check your work

- [ ] You found the sudo event from T1003.008-2 by querying, not
      by clicking an alert.
- [ ] You can say what happened in the ten minutes before it — or
      that nothing was recorded, and why.
- [ ] Three triage notes exist, each with a severity decision and
      an escalate-or-close call.
- [ ] Your baseline fits on one screen and names numbers, not
      feelings.

## Gotchas

- **The dashboard's time range is the most common mistake.**
  If a query returns nothing, widen the time range before
  assuming the event is not there.
- **Grouping by a field that does not exist returns nothing.**
  `data.srcip` exists on SSH events; it does not exist on FIM
  events. If a query is empty, check whether the field exists on
  the events you are querying.
- **A triage note is not a novel.** One page per alert, maximum.
  If it takes longer to write than the alert took to investigate,
  the template is doing the work and you are not.
