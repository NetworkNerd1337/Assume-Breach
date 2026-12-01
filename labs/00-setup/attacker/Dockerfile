# Lab 00 — the attacker.
#
# A small Ubuntu container running an SSH server. It stands in for
# the outside world in the capstone's exfiltration stage: the victim
# copies a file to it with scp, and the defender's job is to see
# that transfer happen. The public key is generated at setup time
# (generate-ssh-key.sh) and copied in at build time; the private key
# never leaves the victim.

FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server \
  && rm -rf /var/lib/apt/lists/* \
  && mkdir -p /var/run/sshd \
  && ssh-keygen -A

RUN useradd -m -s /bin/bash attacker \
  && mkdir -p /home/attacker/.ssh \
  && chown attacker:attacker /home/attacker/.ssh \
  && chmod 700 /home/attacker/.ssh

COPY keys/id_ed25519.pub /home/attacker/.ssh/authorized_keys
RUN chown attacker:attacker /home/attacker/.ssh/authorized_keys \
  && chmod 600 /home/attacker/.ssh/authorized_keys

EXPOSE 22

CMD ["/usr/sbin/sshd", "-D"]
