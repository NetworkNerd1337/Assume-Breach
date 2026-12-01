# Lab 03 — Atomic Red Team

Run real attack tests against the victim, watch the alerts fire,
and map each test to its MITRE ATT&CK technique.

> **Purpose:** this is the lab where you become the attacker. Every
> test you run is a real technique from MITRE ATT&CK, and every one
> of them leaves evidence in Wazuh. Your job is to see both sides
> of the same event.

| Time | Level | You need first |
| --- | --- | --- |
| About 1.5 hours | Intermediate | Lab 02 — you know what the lab collects |

## What Atomic Red Team is

Atomic Red Team is a library of small, focused attack tests,
maintained by Red Canary on GitHub
(`redcanaryco/atomic-red-team`). Each test is a YAML file named
for its MITRE ATT&CK technique — `T1082` for System Information
Discovery, `T1059.004` for Unix Shell, and so on — and each file
lists the commands to run, what platforms they run on, and how to
clean up afterwards.

The tests are executed by **Invoke-AtomicRedTeam**, a PowerShell
module. It works on Windows, macOS, and Linux — on Linux and
macOS it needs PowerShell Core (`pwsh`), which the victim already
has, and the module and the test definitions were installed when
the victim was built in Lab 00.

**The platform matters, and this lab is honest about it.** The
victim is a Linux container, so this lab runs only the tests that
list `linux` as a supported platform. Windows-only tests — and
there are many, because Atomic Red Team started on Windows — do
not run here, and this lab does not pretend they do. Where a
technique has both a Windows test and a Linux test, you run the
Linux one. The technique is the same; the commands are different.

## Steps

### 1. Look at a test before you run it

Every test is a YAML file you can read. Open the first one:

```bash
docker exec -u analyst victim cat ~/AtomicRedTeam/atomics/T1082/T1082.yaml | head -60
```

Read it the way an analyst reads it: the `attack_technique` (the
MITRE ID), the `display_name`, the `supported_platforms` (confirm
`linux` is listed), and the test's `executor` block — the actual
commands. **Never run a test you have not read.** The cleanup
commands matter as much as the attack commands: a test that leaves
a file behind is a test that pollutes the next lab.

### 2. Run the first test: system information discovery (T1082)

From inside the victim, as the analyst user:

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1082 -TestNumbers 1"
```

Test 1 of T1082, "List OS Information", runs `uname -a` and reads
the release files, writing the output to `/tmp/T1082.txt`. Its
GUID is `cccb070c-df86-4216-a5bc-9fb60c74e27c`.

Watch the dashboard while it runs. This test is quiet — reading
system information is something legitimate programs do all day —
and you may see nothing at all. That is the first lesson of this
lab: **not every attack technique is detectable by default.**
Discovery techniques like T1082 are often invisible to a SIEM
unless you have a specific rule for them. Lab 04 is where you
write one.

### 3. Run the execution test: Unix shell (T1059.004)

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1059.004 -TestNumbers 1"
```

Test 1, "Create and Execute Bash Shell Script" (GUID
`7e7ac3ed-f795-4fa5-b711-09d6fbe9b873`), writes a small shell
script to `/tmp` and executes it. Then run test 2:

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1059.004 -TestNumbers 2"
```

Test 2, "Command-Line Interface" (GUID
`d0c88567-803d-4dca-99b4-7ce65e7b257c`), downloads a script with
curl and pipes it straight into bash — the classic
`curl | bash` pattern. Watch the dashboard: the script creation
in `/tmp` is a blind spot (Lab 02), but the network fetch and the
new process are visible in the system log and the agent's process
data.

### 4. Run the discovery pair (T1016, T1057)

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1016 -TestNumbers 1; Invoke-AtomicTest T1057 -TestNumbers 1"
```

- T1016 test 1, "System Network Configuration Discovery" (GUID
  `c141bbdb-7fca-4254-9fd6-f47e79447e17`), runs `arp -a`,
  `ifconfig`, `ip addr`, and `netstat -ant`. Its prerequisite
  command installs `net-tools` if `arp` and `ifconfig` are
  missing — the victim image already includes it.
- T1057 test 1, "Process Discovery - ps" (GUID
  `4ff64f0b-aaf2-4866-b39d-38d9791407cc`), runs `ps` and `ps aux`
  and writes the output to `/tmp/loot.txt`.

Both are discovery, both are quiet, and both are the kind of
thing an attacker does in the first minute on a new machine. Note
what Wazuh sees and what it does not.

### 5. Run the credential access test (T1003.008)

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1003.008 -TestNumbers 1"
```

Test 1, "Access /etc/passwd (Local)" (GUID
`60e860b6-8ae6-49db-ad07-5e73edd88f5d`), reads `/etc/passwd` with
`cat` and writes it to `/tmp/T1003.008.txt`. It needs no elevation
— `/etc/passwd` is world-readable, which is exactly why it is a
useful test: it shows that credential access does not always look
like an attack. The elevated twin, test 2 ("Access /etc/shadow",
GUID `3723ab77-c546-403c-8fb4-bb577033b235`), needs sudo and reads
`/etc/shadow` — run it too, and compare what the two look like in
the logs:

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1003.008 -TestNumbers 2"
```

The sudo invocation in test 2 is the visible part: it appears in
the auth log as a sudo event, and Wazuh has built-in rules for
sudo use. The `cat` itself is invisible. The difference between
the two tests is the difference between "the attacker did
something" and "the attacker did something we can see".

### 6. Map what you ran to MITRE ATT&CK

Fill in this table from what you observed — not from what you
expected to observe:

| Test | Technique | What Wazuh saw | What it missed |
| --- | --- | --- | --- |
| T1082-1 | System Information Discovery | | |
| T1059.004-1 | Unix Shell | | |
| T1059.004-2 | Command-Line Interface | | |
| T1016-1 | System Network Configuration Discovery | | |
| T1057-1 | Process Discovery | | |
| T1003.008-1 | /etc/passwd access | | |
| T1003.008-2 | /etc/shadow access (sudo) | | |

The empty cells are the point. A coverage map with honest gaps
is worth more than a coverage map that claims everything is
covered. Lab 04 closes two of these gaps with rules you write
yourself.

### 7. Clean up

Every test you ran has a cleanup command. Run them all, and
confirm the artefacts are gone:

```bash
docker exec -u analyst victim pwsh -NoProfile -Command "Import-Module Invoke-AtomicRedTeam; Invoke-AtomicTest T1082 -TestNumbers 1 -Cleanup; Invoke-AtomicTest T1059.004 -TestNumbers 1 -Cleanup; Invoke-AtomicTest T1059.004 -TestNumbers 2 -Cleanup; Invoke-AtomicTest T1016 -TestNumbers 1 -Cleanup; Invoke-AtomicTest T1057 -TestNumbers 1 -Cleanup; Invoke-AtomicTest T1003.008 -TestNumbers 1 -Cleanup; Invoke-AtomicTest T1003.008 -TestNumbers 2 -Cleanup"
docker exec victim ls /tmp/T1082.txt /tmp/T1003.008.txt /tmp/loot.txt 2>&1
```

The `ls` should report that the files do not exist. If a file
remains, remove it by hand — a leftover test artefact is a false
positive waiting to happen in the next lab.

## Expected output

- All seven tests ran without errors under `pwsh` on the victim.
- The dashboard shows events for the sudo invocation (T1003.008-2)
  and the script execution (T1059.004).
- Your coverage table has an entry for every test, including the
  ones Wazuh did not see.
- The cleanup step removed every artefact the tests created.

## Check your work

- [ ] You read a test YAML file before running it, and can say what
      its cleanup command does.
- [ ] T1082-1, T1059.004-1, T1059.004-2, T1016-1, T1057-1,
      T1003.008-1, and T1003.008-2 all ran.
- [ ] You can find the sudo event from T1003.008-2 in the dashboard.
- [ ] Your coverage table lists at least one technique Wazuh did not
      detect, with the reason why.
- [ ] `/tmp/T1082.txt`, `/tmp/T1003.008.txt`, and `/tmp/loot.txt`
      are gone after cleanup.

## Gotchas

- **Windows-only tests will fail on the victim.** If a test errors
  with a missing binary or a PowerShell cmdlet that does not exist
  on Linux, check its `supported_platforms` first — it is almost
  certainly a Windows test. Do not force it.
- **The tests run as the analyst user.** Some tests need elevation
  and will prompt or fail without it; the T1003.008-2 test uses
  sudo, which is passwordless for analyst in the lab.
- **Invoke-AtomicRedTeam needs the module imported first.**
  `Import-Module Invoke-AtomicRedTeam` in every `pwsh` invocation,
  or the `Invoke-AtomicTest` command will not be found.
- **The atomics folder lives in the analyst user's home.**
  `~/AtomicRedTeam/atomics/<technique>/<technique>.yaml` is the
  path — if a test is missing, the `Install-AtomicRedTeam
  -getAtomics` step in the victim build did not complete, and the
  fix is to re-run it inside the container.
