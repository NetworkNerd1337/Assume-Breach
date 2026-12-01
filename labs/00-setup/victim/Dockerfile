# Lab 00 — the victim.
#
# Ubuntu 24.04 running systemd as PID 1, with a Wazuh agent, SSH,
# sudo, and PowerShell Core with Invoke-AtomicRedTeam. This is the
# machine every later lab attacks and defends.
#
# Systemd-in-Docker needs --privileged and /sys/fs/cgroup mounted;
# both are set in docker-compose.yml. The container is built for the
# lab only: the analyst user has passwordless sudo, and the SSH key
# in ./keys/ is generated at setup time, never committed.

FROM ubuntu:24.04

ENV container=docker
ENV DEBIAN_FRONTEND=noninteractive

# Base tools: systemd, SSH server, sudo, and the commands the Atomic
# Red Team Linux tests use (curl, iproute2, net-tools, procps).
RUN apt-get update && apt-get install -y --no-install-recommends \
    systemd systemd-sysv dbus \
    sudo curl wget ca-certificates gnupg \
    openssh-server iproute2 net-tools procps iputils-ping \
    vim less \
  && rm -rf /var/lib/apt/lists/* \
  && mkdir -p /var/run/sshd \
  && ssh-keygen -A

# PowerShell Core, from Microsoft's package repository for Ubuntu 24.04.
# Invoke-AtomicRedTeam runs under pwsh on Linux.
RUN curl -sSL https://packages.microsoft.com/config/ubuntu/24.04/packages-microsoft-prod.deb -o /tmp/packages-microsoft-prod.deb \
  && dpkg -i /tmp/packages-microsoft-prod.deb \
  && rm /tmp/packages-microsoft-prod.deb \
  && apt-get update && apt-get install -y --no-install-recommends powershell \
  && rm -rf /var/lib/apt/lists/*

# Analyst user: passwordless sudo (lab only). Created before the
# Atomic Red Team install, so the module and the test definitions
# land in the analyst user's home and the tests run as analyst.
RUN useradd -m -s /bin/bash analyst \
  && echo 'analyst ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/analyst \
  && chmod 0440 /etc/sudoers.d/analyst \
  && mkdir -p /home/analyst/.ssh \
  && chown analyst:analyst /home/analyst/.ssh \
  && chmod 700 /home/analyst/.ssh

# Invoke-AtomicRedTeam execution framework plus the atomic test
# definitions, installed for the analyst user. The tests run under
# pwsh on the victim in Lab 03 and the capstone.
RUN su - analyst -c "pwsh -NoProfile -Command \"Set-PSRepository -Name PSGallery -InstallationPolicy Trusted; Install-Module -Name invoke-atomicredteam,powershell-yaml -Scope CurrentUser -Force\"" \
  && su - analyst -c "pwsh -NoProfile -Command \"Import-Module Invoke-AtomicRedTeam; Install-AtomicRedTeam -getAtomics -Force\""

# Wazuh agent 4.14.9. WAZUH_MANAGER is the manager's container name
# on the shared Docker network; Docker DNS resolves it. The agent
# enrolls itself against the manager's enrollment service (port 1515)
# when it first starts.
ARG WAZUH_VERSION=4.14.9-1
RUN curl -sSL "https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_${WAZUH_VERSION}_amd64.deb" -o /tmp/wazuh-agent.deb \
  && WAZUH_MANAGER='wazuh.manager' WAZUH_AGENT_NAME='victim' dpkg -i /tmp/wazuh-agent.deb \
  && rm /tmp/wazuh-agent.deb

# The SSH private key generated at setup time, so the victim can
# reach the attacker in the capstone's exfiltration stage.
COPY keys/id_ed25519 /home/analyst/.ssh/id_ed25519
RUN chown analyst:analyst /home/analyst/.ssh/id_ed25519 \
  && chmod 600 /home/analyst/.ssh/id_ed25519

# Trim systemd units that cannot work in a container. This is the
# standard cleanup for running systemd as PID 1 in Docker.
RUN rm -f /lib/systemd/system/multi-user.target.wants/* \
  /etc/systemd/system/*.wants/* \
  /lib/systemd/system/local-fs.target.wants/* \
  /lib/systemd/system/sockets.target.wants/*udev* \
  /lib/systemd/system/sockets.target.wants/*initctl* \
  /lib/systemd/system/sysinit.target.wants/systemd-tmpfiles-setup* \
  /lib/systemd/system/systemd-update-utmp*

VOLUME ["/sys/fs/cgroup"]

CMD ["/sbin/init"]
