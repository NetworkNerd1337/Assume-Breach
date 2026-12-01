# Lab 01 — First Detection

Read your first alert, field by field, and learn what a detection
actually is.

> **Purpose:** an alert is not a wall of text. It is a structured
> event with a rule, a severity, an agent, and a story — and reading
> one properly is the whole job.

| Time | Level | You need first |
| --- | --- | --- |
| About 45 minutes | Novice | Lab 00 — the stack is up and the victim agent is Active |

## What a detection is

Wazuh watches the victim's logs. A **decoder** reads a raw log line
and pulls out fields (who, what, when). A **rule** matches a pattern
over those fields and, when it matches, writes an **alert** with a
level from 0 to 15. The alert is what lands in the dashboard.

```mermaid
flowchart LR
    classDef code fill:#1A1A1A,stroke:#4ADE80,stroke-width:2px,color:#E5E5E5
    classDef gate fill:#1A1A1A,stroke:#C9A86A,stroke-width:2px,color:#E5E5E5
    classDef live fill:#0F2A4A,stroke:#38BDF8,stroke-width:2px,color:#E5E5E5
    LOG[Log line on the victim]:::code --> AGENT[Wazuh agent ships it]:::code
    AGENT --> DEC[Decoder extracts fields]:::gate
    DEC --> RULE[Rule matches a pattern]:::gate
    RULE --> ALERT[Alert, level 0-15]:::live
    ALERT --> DASH[Dashboard shows it]:::live
```

Levels are a rough scale, not a verdict. Wazuh's own guidance:
0–4 is mostly noise (successful logins, routine events), 5–9 is
worth a look, 10–12 is a real problem, 13–15 is an attack in
progress or a system about to fall over. You will calibrate your own
judgement against this scale all through the labs — the number is
the start of the decision, not the end of it.

## Steps

### 1. Make something happen

A quiet lab produces no alerts, so make a small, harmless noise.
On the victim, run eight failed SSH logins as a user that does not
exist — eight attempts inside two minutes is exactly what Wazuh's
brute-force rule is counting:

```bash
docker exec victim bash -c 'for i in $(seq 1 8); do sshpass -p wrongpass ssh -o StrictHostKeyChecking=no -o ConnectTimeout=3 nosuchuser@localhost exit 2>/dev/null; done; echo done'
```

`sshpass` may not be installed on the victim. If the command fails
with "command not found", install it first:

```bash
docker exec victim apt-get update && docker exec victim apt-get install -y sshpass
```

Each failed login for a non-existent user fires rule 5710 ("sshd:
Attempt to login using a non-existent user", level 5). Eight of
them from the same source inside 120 seconds fires rule 5712
("sshd: brute force trying to get access to the system", level 10)
— the threshold is 8 failures in 120 seconds, with a 60-second
ignore window afterwards. If you log in as a real user instead
(`analyst`, for example), the failures fire rule 5720 instead,
which counts authentication failures for existing accounts. The
distinction is worth noticing: Wazuh treats "wrong user" and
"wrong password" as different signals.

### 2. Find the alert

In the dashboard, open **Discover** (left menu, under
**Threat hunting**) and search for the victim's hostname. Filter to
the last 15 minutes. You should see the failed SSH events, and —
if the rule fired — an alert with a level and a rule ID.

Click one alert to open it. Read it slowly, field by field. The
fields that matter most:

| Field | What it tells you |
| --- | --- |
| `rule.level` | How severe Wazuh thinks this is (0–15) |
| `rule.id` | Which rule fired — look it up in the Ruleset |
| `rule.description` | What the rule thinks happened, in one line |
| `rule.groups` | The rule's categories (for example, `authentication_failed`) |
| `agent.name` | Which machine it happened on |
| `data.srcip` | Where the attempt came from |
| `data.srcuser` | Which account was tried |
| `full_log` | The raw log line, exactly as the agent sent it |
| `@timestamp` | When the manager recorded it |

### 3. Read the rule that fired

In the dashboard, open **Ruleset** (left menu, under **Server
management**), search for the rule ID from your alert, and read it.
A Wazuh rule is a small XML block: an ID, a level, a parent rule it
builds on, a pattern to match, and a description. Note two things:

- **Rules build on each other.** A brute-force rule does not look
  for one failure; it counts failures and fires when the count
  passes a threshold. The counting is the detection.
- **The rule only sees decoded fields.** If the decoder did not
  pull a field out of the log line, the rule cannot use it. That is
  why Lab 02 is about decoders and log sources.

### 4. Triage it — out loud, in writing

An alert is not a verdict; it is a question. Write down, in a
sentence each:

1. **What happened?** (Eight failed SSH logins for a non-existent
   user, from the victim itself, inside two minutes — rule 5712,
   level 10.)
2. **Is it expected?** (Yes — you just did it on purpose. In a
   real environment, three failures from an internal host at
   lunchtime is usually a mistyped password; three hundred at 3 a.m.
   is not.)
3. **What would you do next?** (Here: nothing. In a real
   environment: check whether the source is a known host, whether
   the account exists, and whether the attempts are still going.)

Save the note. Lab 05 turns this into a triage template you will
reuse for every alert in the capstone.

## Expected output

- The dashboard shows failed SSH events from the victim, with
  `data.srcuser` set to `nosuchuser` and `data.srcip` set to the
  victim's own address.
- At least one alert with a rule ID and a level appears for the
  burst of failures.
- You can open a rule in the Ruleset and explain, in your own
  words, what pattern it matches and why it fired.

## Check your work

- [ ] You can find the failed logins in Discover by searching the
      victim's hostname.
- [ ] You can open one alert and name its rule ID, level,
      description, source IP, and source user without scrolling.
- [ ] You can open that rule in the Ruleset and explain what it
      matches.
- [ ] You wrote a three-sentence triage note for the alert.

## Gotchas

- **No alert yet?** Rules that count events need the count. Rule
  5712 needs 8 invalid-user attempts from the same source inside
  120 seconds — run the loop again with more iterations (ten, not
  eight) and watch again. The threshold is a tuning decision, and
  Lab 04 is where you change it.
- **The timestamp is the manager's time, not yours.** If the
  victim's clock and the manager's clock disagree, events land in
  the wrong time bucket. Both containers use the host clock, so
  this should not happen in the lab — but if your searches come up
  empty, widen the time range before assuming nothing fired.
- **A level is not a verdict.** A level-10 alert for an event you
  caused on purpose is still a level-10 alert. Severity says how
  the rule feels about the pattern; triage says whether it matters
  here.
