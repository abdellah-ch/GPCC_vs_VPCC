#!/usr/bin/env bash
# Put the laptop in a documented, stable state before a measurement session.
# Everything here is reverted by a reboot. The state is recorded by the benchmark itself.
set -euo pipefail
echo "== power profile / governor"
if command -v powerprofilesctl >/dev/null; then powerprofilesctl set performance || true; fi
for g in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do echo performance | sudo tee "$g" >/dev/null; done
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_driver 2>/dev/null | sed 's/^/scaling driver: /'
cat /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference 2>/dev/null | sed 's/^/EPP: /' || true
echo "== boost (recorded, not changed: decide once and keep it identical for all sessions)"
cat /sys/devices/system/cpu/cpufreq/boost 2>/dev/null | sed 's/^/boost: /' || echo "boost: n/a"
echo "== background activity"
command -v balooctl >/dev/null && balooctl suspend || true      # KDE file indexer
echo "Close browser, IDE, sync clients; disable automatic updates; keep charger connected; lid open."
echo "Check:  uptime   (1-min load should be < 1)"
uptime
