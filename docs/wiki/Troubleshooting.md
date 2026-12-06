# Troubleshooting

Failure modes people actually hit in these labs: the symptom, the likely cause, and what to try. If yours isn't here, open an issue; that's how this page grows.

| Time | Level | You need first |
| --- | --- | --- |
| none | none | none |

## The indexer exits immediately on first start

**Symptom:** `wazuh.indexer` stops seconds after `docker compose up -d`, and its log mentions `vm.max_map_count`.

**Cause:** the host's `vm.max_map_count` is below 262144, which the indexer requires.

**Fix:** on Linux, run `echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf && sudo sysctl -p`, then start the stack again. On Docker Desktop, apply the setting in the Docker VM.

## The dashboard shows a connection error on first load

**Symptom:** <https://localhost:443> refuses or shows an error right after starting the stack.

**Cause:** the indexer is still initializing. It is the slow starter.

**Fix:** wait two minutes and reload. Do not restart the stack first.

## The victim agent never shows as Active

**Symptom:** Endpoint Summary has no `victim` agent, or it shows as disconnected.

**Cause:** the agent could not enroll, usually because the Wazuh containers and the victim are not on the same Docker network, so the agent cannot resolve `wazuh.manager`.

**Fix:** check that the `assumebreach` network exists (`docker network ls`), that the override file is in place in `wazuh-docker/single-node/` as `docker-compose.override.yml`, and that all three Wazuh containers are attached to it. If the agent still has not enrolled, enroll it by hand from inside the victim: `docker exec victim /var/ossec/bin/agent-auth -m wazuh.manager -A victim`, then restart the agent.

## No alert for the brute-force loop

**Symptom:** you ran the Lab 01 loop and nothing fired.

**Cause:** rule 5712 needs 8 invalid-user attempts from the same source inside 120 seconds. Fewer attempts, a slower loop, or attempts as a real user (which fire rule 5720 instead) will not trigger it.

**Fix:** run the loop with 8 attempts inside two minutes, as a non-existent user. If you deployed the Lab 04 custom rule 100001, five attempts are enough, and that is the point of the lab.

## No FIM alert for a new file

**Symptom:** you created a file under `/etc` and no alert appeared.

**Cause:** one of three things. New-file alerting needs `<alert_new_files>yes</alert_new_files>` in the agent's syscheck config; a new file is only found when a scan runs (default interval 12 hours); and new-file alerting does not work with real-time monitoring.

**Fix:** check the setting in the victim's `/var/ossec/etc/ossec.conf`, add it if missing, and restart the agent; a scan runs on start.

## A custom rule does not fire after deployment

**Symptom:** you copied `local_rules.xml` to the manager and the rule never alerts.

**Cause:** the manager reads its rules at startup. Editing the file does nothing until the manager restarts, or the XML did not parse.

**Fix:** restart the manager (`docker compose restart wazuh.manager` from `wazuh-docker/single-node/`), then check the manager log for a ruleset error.

## `sigma check` reports errors on a rule you edited

**Symptom:** `sigma check` fails after you changed a rule.

**Cause:** usually a missing required field (`title`, `logsource`, `detection`, `condition`), a condition that references a detection that does not exist, or a YAML syntax error; an unquoted colon in a description is the classic one.

**Fix:** read the error; it names the rule and the problem. Quote descriptions that contain a colon followed by a space, or use a block scalar (`description: >`).

## `sigma convert` fails on the correlation rule

**Symptom:** converting `sigma-multiple-failed-ssh-logins.yml` fails with "Backend does not support correlation rules."

**Cause:** that is a limit of the OpenSearch backend, not a problem with the rule. Correlation rules cannot be converted by it.

**Fix:** none needed: the correlation's deployable form is the hand-translated Wazuh frequency rule (rule 100001 in `wazuh/local_rules.xml`). Test it live, in Lab 04 step 5.

## An Atomic Red Team test fails on the victim

**Symptom:** a test errors with a missing binary or a cmdlet that does not exist.

**Cause:** it is almost certainly a Windows-only test. Check its `supported_platforms` in the YAML file.

**Fix:** do not force it. Run the Linux test for that technique instead, or note the technique as not covered on this platform.

## `systemctl is-system-running` prints `offline`

**Symptom:** the victim container is up, but systemd is not running inside it.

**Cause:** the container was started without privileged mode or without `/sys/fs/cgroup` mounted.

**Fix:** check that `docker-compose.yml` has `privileged: true` and the cgroup volume mount, then recreate the victim (`docker compose up -d --force-recreate victim`).

## `docker compose` cannot find the network

**Symptom:** `network assumebreach declared as external, but could not be found`.

**Cause:** the network was never created, or was created under a different name.

**Fix:** `docker network create assumebreach`, then try again.

**Next:** [Roadmap](Roadmap)
