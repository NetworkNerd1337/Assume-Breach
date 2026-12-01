# Lab 06 — Incident Response

The IR playbook: contain, eradicate, recover, lessons learned —
and writing the incident report.

> **Purpose:** detection tells you something happened. Response is
> what you do about it. This lab is the part most people skip, and
> the part that matters most when it is real.

| Time | Level | You need first |
| --- | --- | --- |
| About 2 hours | Intermediate | Lab 05 — you can hunt and triage |

## The playbook

Incident response has four phases, in order, and the order
matters:

1. **Contain** — stop the bleeding. Isolate the affected host so
   the attacker cannot do more damage and cannot move to another
   host. Do not destroy evidence while you do it.
2. **Eradicate** — remove the attacker's foothold. Delete the
   persistence mechanism, revoke the access, close the hole.
3. **Recover** — bring the host back to a known-good state and
   prove it is clean. Restore service, then watch it.
4. **Lessons learned** — write down what happened, what worked,
   what did not, and what changes. Then make the changes.

The most common mistake is doing them out of order: eradicating
before containing (the attacker re-establishes the foothold while
you are cleaning), or recovering before eradicating (you restore a
host that is still compromised).

## Steps

### 1. The incident

Run the persistence test from Lab 03's family — the one Lab 04
wrote a rule for:

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1543.002 -TestNumbers 1"
```

T1543.002 test 1, "Create Systemd Service" (GUID
`d9e4f24f-aa67-4c6e-bcbf-85622b697a7c`), writes a service unit to
`/etc/systemd/system/art-systemd-service.service`, reloads
systemd, and enables and starts the service. It needs elevation,
and it needs systemd as PID 1 — which is why the victim runs
systemd, and why a plain container would not work for this test.

Treat it as a real incident. From this point on, you are the
responder, not the attacker. The test's cleanup command is your
eradication step — but do not run it yet.

### 2. Contain

First, confirm the detection fired. The new unit file is only
found when a FIM scan runs, and the default interval is 12 hours
— so force one by restarting the agent (a scan runs on start),
then check the dashboard:

```bash
docker exec victim systemctl restart wazuh-agent
```

In the dashboard you should see two things: the FIM alert for
the new file (rule 554), and your custom rule 100002 ("Custom:
new systemd service unit created", level 12). If the 554 alert
is missing, check that `<alert_new_files>` is set to `yes` in the
victim's syscheck config (Lab 02, step 3) before assuming the
detection failed.

Then contain the host. In a real environment that means
disconnecting it from the network — a Wazuh active-response
action, a firewall rule, or physically unplugging it. In the lab,
the equivalent is stopping the attacker's route in and out: take
the victim off the lab network.

```bash
docker network disconnect assumebreach victim
```

The victim is now isolated: it cannot reach the attacker, and
the attacker cannot reach it. The Wazuh agent inside it can no
longer report either — that is the real tradeoff of isolation,
and it is why you confirm the detection *before* you isolate.

### 3. Eradicate

With the host contained, remove the foothold. The test's own
cleanup command does this — it stops and disables the service,
removes the unit file, and reloads systemd:

```bash
docker exec victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1543.002 -TestNumbers 1 -Cleanup"
```

Then verify the removal by hand, from inside the victim:

```bash
docker exec victim ls /etc/systemd/system/art-systemd-service.service
docker exec victim systemctl status art-systemd-service
```

The file should be gone, and the service should report as not
found. If either check fails, the foothold is still there — do
not move on.

### 4. Recover

Reconnect the victim to the lab network and confirm it is
healthy and reporting again:

```bash
docker network connect assumebreach victim
docker exec victim systemctl is-system-running
```

In the dashboard, check that the agent is Active again and that
no new alerts for the persistence rule have appeared since the
reconnect. Watch it for ten minutes. Recovery is not "the host
is back up" — it is "the host is back up, and nothing bad has
happened since".

### 5. Write the incident report

Fill in `templates/incident-report.md` for this incident. Then
fill in `templates/postmortem.md` — the lessons-learned document.
Both templates are in this lab's `templates/` directory. The
report is the record of what happened; the postmortem is the
record of what changes because of it. The postmortem should name
at least one concrete change: a rule to write, a watch list to
extend, a step in the playbook to fix.

## Expected output

- The dashboard shows the FIM alert and the rule 100002 alert for
  the new systemd service.
- The victim was disconnected from the lab network, the service
  was removed, and the victim was reconnected — in that order.
- The file and the service are gone, verified by hand.
- The agent is Active again after recovery, with no new
  persistence alerts.
- A completed incident report and a completed postmortem.

## Check your work

- [ ] You can point to the two alerts (554 and 100002) for the
      persistence test.
- [ ] The victim was isolated before the cleanup ran.
- [ ] `ls` confirms the unit file is gone and `systemctl status`
      confirms the service is gone.
- [ ] The agent is Active again after reconnect, and ten minutes
      of watching produced no new persistence alerts.
- [ ] The incident report and postmortem are filled in, and the
      postmortem names at least one concrete change.

## Gotchas

- **Do not clean up before you contain.** Running the test's
  cleanup command while the host is still connected destroys the
  evidence of what the attacker did after establishing
  persistence. Contain first.
- **Isolation cuts off your own visibility.** The agent stops
  reporting the moment you disconnect the network. That is
  expected — and it is why the detection is confirmed first.
- **A service that is stopped but not disabled will come back.**
  The cleanup command stops, disables, *and* removes the unit.
  If you remove the file by hand without disabling the service,
  systemd may still try to start it.
- **The report is not optional.** An incident without a written
  record is an incident that will be re-investigated from scratch
  the next time it happens. Write it while the details are fresh.
