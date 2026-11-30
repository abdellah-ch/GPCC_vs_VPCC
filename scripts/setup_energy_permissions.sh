#!/usr/bin/env bash
# Make the RAPL energy counters readable by your user.
# Since Linux 5.10 they are root-only (CVE-2020-8694, "PLATYPUS": energy readings can leak
# information through a power side channel). Granting read access is a deliberate trade-off on a
# personal research laptop; revert with a reboot (default) or by removing the tmpfiles rule.
#   scripts/setup_energy_permissions.sh            # until next reboot
#   scripts/setup_energy_permissions.sh --persist  # every boot (tmpfiles.d rule)
set -euo pipefail
shopt -s nullglob
files=(/sys/class/powercap/intel-rapl:*/energy_uj /sys/class/powercap/intel-rapl:*/intel-rapl:*/energy_uj)
if [ ${#files[@]} -eq 0 ]; then
  echo "No powercap RAPL zones. Try: sudo modprobe intel_rapl_msr   (works for AMD Zen too, kernel >= 5.11)"
  exit 1
fi
sudo chmod a+r "${files[@]}"
for f in "${files[@]}"; do echo "$(cat "$(dirname "$f")/name") -> $(cat "$f") uJ   ($f)"; done
if [ "${1:-}" = "--persist" ]; then
  conf=/etc/tmpfiles.d/ecopcc-rapl.conf
  printf 'z %s 0444 root root -\n' "${files[@]}" | sudo tee "$conf" >/dev/null
  echo "persistent rule written to $conf (delete it to revert)"
fi
