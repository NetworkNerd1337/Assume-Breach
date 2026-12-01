#!/usr/bin/env bash
# Lab 00 — generate the SSH key pair the victim uses to reach the
# attacker in the capstone's exfiltration stage.
# Writes keys/id_ed25519 and keys/id_ed25519.pub in this directory.
# The private key never leaves your machine and is never committed:
# keys/ is in .gitignore. Run this before docker compose build.

set -e
cd "$(dirname "$0")"

mkdir -p keys

if [ -f keys/id_ed25519 ]; then
  echo "keys/id_ed25519 already exists — leaving it alone."
  echo "Delete keys/ and run this script again if you want a fresh pair."
  exit 0
fi

ssh-keygen -t ed25519 -f keys/id_ed25519 -N "" -C "assume-breach-lab"
chmod 600 keys/id_ed25519
chmod 644 keys/id_ed25519.pub

echo "Key pair written to keys/."
echo "Now build the lab machines: docker compose up -d --build"
