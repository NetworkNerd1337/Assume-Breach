# Lab 00 — Setup

Deploy the Wazuh stack, build the victim and the attacker, enroll
the agent, and prove the whole thing works.

> **Purpose:** nothing in this repo works without the stack, so the
> first lab is the stack. By the end of it you have a SIEM watching
> a machine you own, and you can see the agent reporting in.

| Time | Level | You need first |
| --- | --- | --- |
| About 1 hour | Novice | Docker, 8 GB of free RAM, 50 GB of free disk |

## What you are building

Three pieces, on one Docker network called `assumebreach`:

- **The Wazuh stack** — manager, indexer, dashboard, from the
  official `wazuh-docker` repository, tag `v4.14.9`. You clone it;
  this repo does not copy it, because upstream maintains it and
  your copy would go stale.
- **The victim** — an Ubuntu 24.04 container running systemd, with
  a Wazuh agent, SSH, sudo, curl, and PowerShell Core with
  Invoke-AtomicRedTeam installed. This is the machine every later
  lab attacks and defends. Its Dockerfile is in `victim/`.
- **The attacker** — a small Ubuntu container running an SSH
  server. It stands in for the outside world in the capstone's
  exfiltration stage. Its Dockerfile is in `attacker/`.

```text
                    +------------------+
                    |  Wazuh dashboard |  https://localhost:443
                    |  (admin / admin) |
                    +--------^---------+
                             |
                    +--------+---------+
                    |  Wazuh manager   |  agent enrollment :1515
                    |  Wazuh indexer   |  API :55000
                    +--------^---------+
                             |  Docker network "assumebreach"
              +--------------+--------------+
              |                             |
       +------+-------+              +-------+------+
       |   victim     |  ssh         |   attacker   |
       |  Ubuntu 24.04|------------->|  sshd :22    |
       |  systemd,    |  scp pull    |              |
       |  Wazuh agent |              |              |
       +--------------+              +--------------+
```

## Steps

### 1. Check the machine

Run the check script from this directory. It has ten checks and
tells you what is missing:

```bash
bash check-env.sh
```

All ten must pass before you go on. The two that catch people most:

- **RAM.** The Wazuh stack alone wants 8 GB. On an 8 GB laptop,
  close other heavy programs first. On 16 GB, you are comfortable.
- **`vm.max_map_count`.** The Wazuh indexer (an OpenSearch fork)
  creates a large number of memory-mapped areas and refuses to
  start unless the host allows at least 262144. On Linux, set it
  persistently:

  ```bash
  echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
  sudo sysctl -p
  ```

  On Docker Desktop (macOS or Windows), check the value inside the
  Docker VM first — `docker run --rm alpine sysctl vm.max_map_count`
  — and if it is below 262144, apply the setting in the Docker
  Desktop VM before continuing.

### 2. Create the shared network

```bash
docker network create assumebreach
```

### 3. Clone the Wazuh stack

```bash
git clone https://github.com/wazuh/wazuh-docker.git -b v4.14.9
cd wazuh-docker/single-node
```

### 4. Generate the indexer certificates

The three Wazuh components talk to each other over mutual TLS, and
none of them starts without the generated certificates:

```bash
docker compose -f generate-indexer-certs.yml run --rm generator
```

### 5. Attach the stack to the lab network

The stack's own compose file puts its containers on a private
network. The victim needs to reach the manager by name, so copy
this repo's override file into the stack directory — it attaches
all three Wazuh containers to the `assumebreach` network as well:

```bash
cp ../../labs/00-setup/wazuh-network-override.yml docker-compose.override.yml
```

(The `../../` path is from inside `wazuh-docker/single-node/`;
adjust it if you cloned the stack somewhere else.)

### 6. Start the stack

```bash
docker compose up -d
```

First start takes a few minutes while the indexer initializes. Watch
it:

```bash
docker compose ps
docker compose logs -f wazuh.manager
```

When all three containers show healthy, open the dashboard at
<https://localhost:443>. The default login is `admin` / `admin` —
**change the password before you do anything else** (user menu, top
right). The dashboard is self-signed, so your browser will warn you
about the certificate; that is expected on a local lab.

### 7. Generate the SSH key pair

Back in this lab directory, generate the key the victim uses to
reach the attacker in the capstone:

```bash
bash generate-ssh-key.sh
```

This writes `keys/id_ed25519` and `keys/id_ed25519.pub` under this
directory. The private key never leaves your machine and is never
committed — `keys/` is in `.gitignore`.

### 8. Build and start the victim and the attacker

```bash
docker compose up -d --build
```

The victim build takes several minutes: it installs systemd,
PowerShell Core, the Invoke-AtomicRedTeam module with the atomic
test definitions, and the Wazuh agent (4.14.9). The build is the
slow part; everything after it is fast.

Check both containers are up and that systemd is running inside
the victim:

```bash
docker compose ps
docker exec victim systemctl is-system-running
```

`systemctl is-system-running` should print `running` or
`degraded` (degraded is normal in a container — a few units that
need hardware will fail, and that is fine). If it prints
`offline`, the container did not start systemd; see
Troubleshooting in the wiki.

### 9. Confirm the agent enrolled

In the dashboard, go to **Endpoint Summary** (left menu, under
**Server management**). You should see one agent, `victim`, with
status **Active**. If it is not there after a couple of minutes,
enroll it by hand from inside the victim:

```bash
docker exec victim /var/ossec/bin/agent-auth -m wazuh.manager -A victim
docker exec victim systemctl restart wazuh-agent
```

Then check again. The agent's first check-in can take a minute.

### 10. Confirm the agent is shipping logs

Still in the dashboard, open **Discover** and search for the
victim's hostname. You should see events arriving — at minimum the
agent's own startup events. If the index is empty, the agent is
connected but nothing has happened yet; Lab 01 will fix that by
making something happen.

## Expected output

- `docker compose ps` (in `wazuh-docker/single-node/`) shows
  `wazuh.manager`, `wazuh.indexer`, and `wazuh.dashboard` running.
- The dashboard loads at <https://localhost:443> and you are logged
  in with a password you chose.
- `docker compose ps` (in this directory) shows `victim` and
  `attacker` running.
- `docker exec victim systemctl is-system-running` prints `running`
  or `degraded`.
- The dashboard's Endpoint Summary shows agent `victim`, Active.
- Discover shows events from the victim.

## Check your work

- [ ] `bash check-env.sh` — all 10 checks PASS.
- [ ] `docker network ls` shows `assumebreach`.
- [ ] Dashboard reachable, password changed from the default.
- [ ] `victim` agent is Active in Endpoint Summary.
- [ ] `docker exec victim pwsh -c '$PSVersionTable.PSVersion'` prints
      a PowerShell 7 version.
- [ ] `docker exec -u analyst victim ls ~/AtomicRedTeam/atomics/T1082` lists the
      T1082 atomic test folder (the definitions downloaded at build).

## Gotchas

- **The indexer is the slow starter.** If the dashboard shows a
  connection error on first load, wait two minutes and reload. Do
  not restart the stack first.
- **`vm.max_map_count` is the most common first-boot failure.**
  The indexer exits immediately if it is too low, and the log line
  says so plainly — read it before changing anything else.
- **The victim must be privileged.** Systemd as PID 1 needs
  `--privileged` and `/sys/fs/cgroup` mounted; the compose file
  sets both. A victim started without them will not run systemd,
  and the persistence tests in the capstone will fail.
- **Do not edit the Wazuh stack's own compose file.** Put any
  change in `docker-compose.override.yml`, so a future `git pull`
  of the stack does not wipe it.
- **Everything here is local.** The Wazuh stack, the victim, and
  the attacker all run on your machine. Nothing in these labs ever
  touches a machine you do not own.

## Stopping and starting

Stop everything when you are done for the day — the stack uses
about 8 GB of RAM while it runs:

```bash
docker compose down        # in labs/00-setup/ — stops victim and attacker
docker compose down        # in wazuh-docker/single-node/ — stops the stack
```

Volumes keep the data, so starting again with `docker compose up -d`
brings the same stack, agents, and history back.
