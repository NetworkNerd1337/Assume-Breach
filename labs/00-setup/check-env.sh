#!/usr/bin/env bash
# Lab 00 — check the machine before deploying the Wazuh stack.
# Ten checks. Every one must PASS before you run docker compose up.
# Usage: bash check-env.sh

PASS=0
FAIL=0

check() {
  local name="$1"
  local ok="$2"
  local hint="$3"
  if [ "$ok" = "yes" ]; then
    echo "PASS  $name"
    PASS=$((PASS + 1))
  else
    echo "FAIL  $name -- $hint"
    FAIL=$((FAIL + 1))
  fi
}

# 1. Docker Engine
if command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
  DOCKER_OK=yes
else
  DOCKER_OK=no
fi
check "Docker Engine runs (docker info)" "$DOCKER_OK" "install Docker Engine 24+ and start the daemon"

# 2. Docker Compose v2 plugin
if docker compose version >/dev/null 2>&1; then
  COMPOSE_OK=yes
else
  COMPOSE_OK=no
fi
check "Docker Compose v2 (docker compose)" "$COMPOSE_OK" "install the Compose plugin, not the old docker-compose binary"

# 3. Git
if command -v git >/dev/null 2>&1; then
  GIT_OK=yes
else
  GIT_OK=no
fi
check "Git installed" "$GIT_OK" "install git (needed to clone wazuh-docker)"

# 4. Python 3.11+
PY_OK=no
if command -v python3 >/dev/null 2>&1; then
  if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>/dev/null; then
    PY_OK=yes
  fi
fi
check "Python 3.11+ (helper tools)" "$PY_OK" "install Python 3.11 or newer"

# 5. PowerShell Core 7+
PWSH_OK=no
if command -v pwsh >/dev/null 2>&1; then
  if pwsh -NoProfile -Command '$PSVersionTable.PSVersion.Major -ge 7' 2>/dev/null | grep -qi true; then
    PWSH_OK=yes
  fi
fi
check "PowerShell Core 7+ (pwsh)" "$PWSH_OK" "install PowerShell 7 — the Atomic Red Team tests run under pwsh on Linux"

# 6. RAM: at least 8 GB total
RAM_GB=$(free -g 2>/dev/null | awk '/^Mem:/ {print $2}')
if [ -n "$RAM_GB" ] && [ "$RAM_GB" -ge 8 ]; then
  RAM_OK=yes
else
  RAM_OK=no
fi
check "RAM >= 8 GB (found ${RAM_GB:-unknown} GB)" "$RAM_OK" "the Wazuh stack alone wants 8 GB; 16 GB recommended"

# 7. Disk: at least 50 GB free on the current filesystem
DISK_GB=$(df -BG . 2>/dev/null | awk 'NR==2 {gsub("G", "", $4); print $4}')
if [ -n "$DISK_GB" ] && [ "$DISK_GB" -ge 50 ]; then
  DISK_OK=yes
else
  DISK_OK=no
fi
check "Disk >= 50 GB free (found ${DISK_GB:-unknown} GB)" "$DISK_OK" "free 50 GB for Wazuh images and data volumes"

# 8. vm.max_map_count >= 262144 (Linux hosts; Docker Desktop VMs checked inside Docker)
if [ "$(uname -s)" = "Linux" ]; then
  MMC=$(sysctl -n vm.max_map_count 2>/dev/null)
  if [ -n "$MMC" ] && [ "$MMC" -ge 262144 ]; then
    MMC_OK=yes
  else
    MMC_OK=no
  fi
  check "vm.max_map_count >= 262144 (found ${MMC:-unknown})" "$MMC_OK" "run: echo vm.max_map_count=262144 | sudo tee -a /etc/sysctl.conf && sudo sysctl -p"
else
  MMC=$(docker run --rm alpine sysctl -n vm.max_map_count 2>/dev/null)
  if [ -n "$MMC" ] && [ "$MMC" -ge 262144 ]; then
    MMC_OK=yes
  else
    MMC_OK=no
  fi
  check "vm.max_map_count >= 262144 inside Docker VM (found ${MMC:-unknown})" "$MMC_OK" "raise vm.max_map_count in the Docker Desktop VM before continuing"
fi

# 9. curl (used by the setup steps and the labs)
if command -v curl >/dev/null 2>&1; then
  CURL_OK=yes
else
  CURL_OK=no
fi
check "curl installed" "$CURL_OK" "install curl"

# 10. Lab ports free: 443 (dashboard), 1514/1515 (agent), 55000 (manager API)
PORTS_OK=yes
BUSY=""
for port in 443 1514 1515 55000; do
  if command -v ss >/dev/null 2>&1; then
    if ss -tln 2>/dev/null | grep -q ":${port} "; then
      PORTS_OK=no
      BUSY="$BUSY $port"
    fi
  elif command -v netstat >/dev/null 2>&1; then
    if netstat -tln 2>/dev/null | grep -q ":${port} "; then
      PORTS_OK=no
      BUSY="$BUSY $port"
    fi
  fi
done
check "Lab ports free (443, 1514, 1515, 55000)" "$PORTS_OK" "port(s)${BUSY} already in use — stop whatever owns them first"

echo
echo "$PASS passed, $FAIL failed."
if [ "$FAIL" -gt 0 ]; then
  echo "Fix the failures above, then run this script again."
  exit 1
fi
echo "Machine is ready. Continue with Lab 00, step 2."
