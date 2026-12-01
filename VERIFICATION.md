# Verification

How this repo was checked, what was verified against live sources,
and what was not — because a lab that claims more than it tested
is a lab that will waste your time.

## What was verified from live sources

### Wazuh 4.14.9 — current stable, October 2026

- **Version:** 4.14.9 is the current stable release (October
  2026). 5.0.0 is still a release candidate / beta — the labs do
  not use it.
- **Single-node Docker stack:** cloned from
  `https://github.com/wazuh/wazuh-docker.git` at tag `v4.14.9`,
  then `cd wazuh-docker/single-node/`. Certificate generation runs
  first (`docker compose -f generate-indexer-certs.yml run --rm
  generator`) because the manager, indexer, and dashboard use
  mutual TLS. Three containers: `wazuh.manager`,
  `wazuh.indexer`, `wazuh.dashboard`.
- **Hardware floor:** 4 CPU cores, 8 GB RAM, 50 GB disk for the
  Docker host (documented for up to 25 agents / 90 days
  retention). `vm.max_map_count=262144` is required on Linux or
  the indexer fails its bootstrap check. The indexer heap is 1 GB
  by default in the compose file.
- **Agent install (Debian/Ubuntu):** the `.deb` package URL
  pattern
  `https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.14.9-1_amd64.deb`
  was confirmed for 4.14.6-1, 4.14.7-1, and 4.14.10-1 in the same
  path; the 4.14.9-1 package follows the same pattern. Install
  with `WAZUH_MANAGER` and `WAZUH_AGENT_NAME` set, then enable
  and start the service. The all-in-one installer
  (`https://packages.wazuh.com/4.14/wazuh-install.sh`) is a
  different path, for a VM host rather than Docker, and is not
  used here.
- **Built-in rule IDs used in the labs:** verified against the
  Wazuh ruleset (`0095-sshd_rules.xml`) and Wazuh's own
  documentation. Rule 5700 is the sshd grouping rule; 5710 is
  "Attempt to login using a non-existent user" (level 5); 5712 is
  the brute-force correlation — 8 invalid-user attempts in 120
  seconds from the same source, level 10, with a 60-second ignore
  window; 5715 is "authentication success" (level 3); 5720 counts
  authentication failures for existing accounts. FIM rule 554 is
  "File added to the system."
- **Rule engine limits:** the Wazuh 4.x rule engine has no OR
  logic (a Sigma rule with `or` becomes two Wazuh rules) and one
  `<regex>` per rule. The current field name is `same_srcip`.
- **FIM new-file alerting:** rule 554 ("File added to the
  system", level 5, decoder `syscheck_new_entry`) only fires when
  `<alert_new_files>yes</alert_new_files>` is set in the agent's
  syscheck config, and a new file is only found when a scan runs
  — the default scan interval is 12 hours, with a scan on agent
  start. New-file alerting does not work with real-time
  monitoring; a full scan is required. The labs tell the learner
  to check the setting and restart the agent to force a scan,
  rather than waiting for the schedule.

### Atomic Red Team — Linux tests verified against the repo

- **Framework:** Invoke-AtomicRedTeam runs on Windows, Linux,
  and macOS. On Linux and macOS it needs PowerShell Core (`pwsh`)
  installed first. Install from the PowerShell Gallery:
  `Install-Module -Name invoke-atomicredteam,powershell-yaml`.
  Tests are per-technique YAML files in
  `redcanaryco/atomic-red-team` under
  `atomics/<technique>/<technique>.yaml` on branch `master`.
  (An attempt to fetch `atomics/index.yaml` returned 404 — that
  file does not exist at that path; the individual technique YAMLs
  are the verification source.)
- **Every test ID and GUID in Labs 03 and the capstone was read
  from the actual YAML file in the Atomic Red Team repository
  on 2026-12-01:**
  - T1059.004 test 1 "Create and Execute Bash Shell Script"
    (GUID `7e7ac3ed-f795-4fa5-b711-09d6fbe9b873`) and test 2
    "Command-Line Interface" (GUID
    `d0c88567-803d-4dca-99b4-7ce65e7b257c`) — both Linux/macOS.
  - T1082 test 1 "List OS Information" (GUID
    `cccb070c-df86-4216-a5bc-9fb60c74e27c`) — Linux/macOS.
  - T1016 test 1 "System Network Configuration Discovery" (GUID
    `c141bbdb-7fca-4254-9fd6-f47e79447e17`) — macOS/Linux; needs
    net-tools for `arp`/`ifconfig`, with a prerequisite command
    that installs it.
  - T1057 test 1 "Process Discovery - ps" (GUID
    `4ff64f0b-aaf2-4866-b39d-38d9791407cc`) — Linux/macOS.
  - T1003.008 test 1 "Access /etc/passwd (Local)" (GUID
    `60e860b6-8ae6-49db-ad07-5e73edd88f5d`, no elevation) and test 2
    "Access /etc/shadow (Local)" (GUID
    `3723ab77-c546-403c-8fb4-bb577033b235`, elevation required) —
    both Linux.
  - T1543.002 test 1 "Create Systemd Service" (GUID
    `d9e4f24f-aa67-4c6e-bcbf-85622b697a7c`) — Linux, elevation
    required.
  - T1105 "scp remote file copy (pull)" (GUID
    `b9d22b9a-9778-4426-abf0-568ea64e9c33`) — Linux/macOS, needs a
    remote SSH host; the lab provides one (the attacker container).
- **Platform honesty:** the labs run only Linux tests, because
  the victim is a Linux container. Windows-only techniques are
  named where they matter and left out where they do not run
  here. No lab claims a Windows-only test works on Linux.
- **The systemd consequence:** T1543.002 writes a real systemd
  unit and starts it, so the victim must actually run systemd —
  a plain Ubuntu container has no systemd as PID 1. The victim
  image is built from the repo's own Dockerfile (Ubuntu 24.04 +
  systemd as PID 1, privileged, `/sys/fs/cgroup` mounted) rather
  than depending on a third-party systemd image.

### Sigma 2.1.0 and sigma-cli 3.1.0

- **Specification:** Sigma 2.1.0 (August 2, 2025) is current —
  no v2.2 or later exists in the tags as of the 2026-11 checks.
  Required rule fields: `title`, `logsource`, `detection` (with
  `condition`). Valid `status` values include `test`,
  `experimental`, `stable`, `deprecated`, `unsupported`.
  Correlation rules (spec 2.0+) use a `correlation` section
  instead of `detection`, with `event_count`/`value_count`/
  temporal types and a `timespan` such as `5m`; 2.1 added
  sums/averages/percentiles.
- **sigma-cli 3.1.0** (July 7, 2026, PyPI) is the current official
  CLI, built on pySigma. `sigma check` validates rules; `sigma
  convert -t <backend>` converts them. All five rules in
  `labs/04-sigma-rules/rules/` pass `sigma check` with 0 errors,
  0 condition errors, and 0 issues (verified locally, 2026-12-01).
- **Sigma → Wazuh, honestly:** Wazuh has no native Sigma engine
  and no official pySigma backend. Conversion to a native rule is
  a hand translation, and the labs teach it that way. The
  OpenSearch backend (`pysigma-backend-opensearch`) converts
  single-event rules to Lucene queries — verified locally, the
  sudo rule converts to
  `full_log:*COMMAND\=\/usr\/bin\/cat\ \/etc\/shadow*` — but it
  **cannot convert correlation rules** ("Backend does not support
  correlation rules", verified locally). A correlation's
  deployable form is the hand-translated Wazuh frequency rule
  (rule 100001 in `wazuh/local_rules.xml`).

## What was verified locally (this machine)

- **pytest: 15 passed.** The helper test suite in `tools/tests/`
  passes with no Wazuh or Docker running — all tests use static
  fixtures.
- **Fresh venv install:** `pip install -r requirements.txt`
  (pytest 9.2.0, pyyaml 6.0.4) into a clean virtualenv, then
  `pytest tools/tests -q` — 15 passed.
- **`sigma check`** on all five rules: 0 errors (see above).
- **`sigma convert --without-pipeline -t opensearch_lucene`**
  on the sudo rule: produces the Lucene query above. On the
  correlation rule: fails as documented (backend does not support
  correlations).
- **`yaml.safe_load`** on every YAML file in the repo, including
  the Sigma rules and the workflow files.
- **`bash -n`** on every shell script.
- **`py_compile`** on every Python file.
- **XML well-formedness** of `wazuh/local_rules.xml` (Python
  `xml.etree`).
- **Rule tester against the fixture:** the sudo rule matches
  exactly 1 of 21 lines in `sample-auth.log` (the `/etc/shadow`
  line); the failed-SSH rule matches 2 of 21 (the two root
  failures from 10.20.0.9 — the six from the filtered management
  host 10.20.0.5 are excluded); the systemd-service rule matches
  0 of 21 (it needs file events, not auth lines). `loggen.py
  --parse` on the same fixture reports 8 failed-password, 8
  invalid-user, 2 accepted, 1 sudo, 1 session-opened lines.
- **grep clean:** no unfinished-work markers, placeholder text, or
  AI-attribution strings anywhere in the repo.

## What was NOT verified (honest limits)

- **No Wazuh deployment was run here.** This machine has no
  Docker daemon, so the Wazuh stack, the victim, and the attacker
  were never started, and no live alert was ever observed. Every
  lab step that says "the dashboard shows…" is written from the
  Wazuh documentation and the ruleset, not from a live run. The
  first person to run Lab 00 end to end should treat the steps as
  tested-in-theory and report any divergence as an issue.
- **No live Atomic Red Team run.** The test commands and GUIDs
  were read from the YAML files, not executed. The victim
  Dockerfile's `Install-AtomicRedTeam -getAtomics` step, the
  PowerShell Core install from Microsoft's package repository, and
  the Wazuh agent `.deb` install were not run here.
- **No live Sigma → Wazuh deployment.** The native rules in
  `local_rules.xml` were validated as well-formed XML and checked
  against the documented rule syntax, but they were never loaded
  into a running manager. Rule 100001's parent (5710) and rule
  100002's parent (554) are verified to exist in the ruleset; the
  combination has not been observed firing.
- **The OpenSearch Lucene query was never run against a live
  index.** It was generated by the converter and read, not
  executed. The field names in it (`full_log`, `srcip`) are the
  field names Wazuh's decoder and indexer produce, per the
  Wazuh documentation.
- **The `check-env.sh` script was syntax-checked, not run
  end to end.** Its checks read system state (RAM, disk,
  `vm.max_map_count`, open ports) that varies by machine; on this
  machine several checks would fail for lack of Docker, which is
  expected.
- **FIM default watch paths** (`/etc`, `/usr/bin`, `/bin`, and
  others) are the Wazuh agent defaults per the documentation; the
  exact list on a given install comes from the agent's
  `ossec.conf`, and Lab 02 tells the learner to read it there
  rather than trusting this document.
