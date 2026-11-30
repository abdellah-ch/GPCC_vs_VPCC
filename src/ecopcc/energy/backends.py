"""Energy sources (backends) and their domains.

Every domain carries an explicit SCOPE so that CPU-package energy is never
reported as laptop energy:

  cpu_package          RAPL package counter (Intel: measured/modelled per generation;
                       AMD Zen: model-based estimate of the whole SoC/socket, no DRAM)
  cpu_cores            RAPL core/PP0 counter (unreliable on AMD client parts, see docs)
  dram                 RAPL DRAM counter (Intel server/desktop only; absent on AMD)
  platform_psys        Intel 'psys' platform domain (SoC + some platform parts)
  whole_system_battery battery energy drop while discharging (whole laptop, coarse)
  whole_system_external external wall/USB-C meter (whole laptop incl. PSU losses)

Counters are read as cumulative joules. Wrap-around is handled by the sampler.
"""
from __future__ import annotations

import glob
import os
from dataclasses import dataclass


def _read(p: str, default=None):
    try:
        with open(p) as f:
            return f.read().strip()
    except OSError:
        return default


def cpu_vendor() -> str:
    txt = _read("/proc/cpuinfo", "") or ""
    for line in txt.splitlines():
        if line.startswith("vendor_id"):
            v = line.split(":", 1)[1].strip()
            return {"AuthenticAMD": "amd", "GenuineIntel": "intel", "HygonGenuine": "hygon"}.get(v, v)
    return "unknown"


def cpu_model() -> str:
    txt = _read("/proc/cpuinfo", "") or ""
    for line in txt.splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return "unknown"


@dataclass
class Domain:
    key: str                 # stable id, e.g. "powercap:package-0"
    backend: str             # powercap | hwmon | battery
    scope: str               # see module docstring
    path: str                # file read for the counter
    unit_to_j: float         # multiply raw value by this to get joules
    max_raw: int | None      # wrap point of the raw counter (None = no wrap expected)
    reliability: str         # "ok" | "estimate" | "unreliable" | "coarse"
    note: str = ""

    def read_raw(self) -> int:
        with open(self.path) as f:
            return int(f.read().strip())

    def readable(self) -> tuple[bool, str]:
        try:
            self.read_raw()
            return True, ""
        except PermissionError:
            return False, "permission denied (run scripts/setup_energy_permissions.sh)"
        except (OSError, ValueError) as e:
            return False, str(e)


# --------------------------------------------------------------------------- powercap (RAPL)
def powercap_domains(root: str = "/sys/class/powercap", vendor: str | None = None) -> list[Domain]:
    vendor = vendor or cpu_vendor()
    out: list[Domain] = []
    tops = sorted(set(glob.glob(os.path.join(root, "intel-rapl:[0-9]")) +
                      glob.glob(os.path.join(root, "intel-rapl:[0-9][0-9]"))))
    for top in tops:
        zones = [top] + sorted(glob.glob(os.path.join(top, os.path.basename(top) + ":*")))
        for z in zones:
            if not os.path.exists(os.path.join(z, "energy_uj")):
                continue
            name = _read(os.path.join(z, "name"), os.path.basename(z))
            mr = _read(os.path.join(z, "max_energy_range_uj"))
            max_raw = int(mr) if mr and mr.isdigit() and int(mr) > 0 else None
            if name.startswith("package"):
                scope = "cpu_package"
                if vendor in ("amd", "hygon"):
                    rel, note = "estimate", ("AMD RAPL package energy is produced by an on-die power model "
                                             "(socket/SoC scope, no DRAM domain). Valid for comparisons on the "
                                             "same machine; not a physical measurement of the laptop.")
                else:
                    rel, note = "ok", "Intel RAPL package domain."
            elif name in ("core", "pp0"):
                scope = "cpu_cores"
                rel = "unreliable" if vendor in ("amd", "hygon") else "ok"
                note = ("On AMD the powercap 'core' zone reads the core-energy MSR of a single core "
                        "context and reports very low values; do not use it." if rel == "unreliable" else "")
            elif name == "dram":
                scope, rel, note = "dram", "ok", ""
            elif name == "psys":
                scope, rel, note = "platform_psys", "ok", "Intel platform domain"
            else:
                scope, rel, note = f"other:{name}", "ok", ""
            key_name = name if z == top else f"{_read(os.path.join(top, 'name'), 'pkg')}/{name}"
            out.append(Domain(f"powercap:{key_name}", "powercap", scope, os.path.join(z, "energy_uj"),
                              1e-6, max_raw, rel, note))
    return out


# --------------------------------------------------------------------------- hwmon amd_energy
def hwmon_domains(root: str = "/sys/class/hwmon") -> list[Domain]:
    out = []
    for h in sorted(glob.glob(os.path.join(root, "hwmon*"))):
        if _read(os.path.join(h, "name")) != "amd_energy":
            continue
        for inp in sorted(glob.glob(os.path.join(h, "energy*_input"))):
            label = _read(inp.replace("_input", "_label"), os.path.basename(inp))
            scope = "cpu_package" if label.lower().startswith("esocket") else "cpu_cores"
            out.append(Domain(f"hwmon:{label}", "hwmon", scope, inp, 1e-6, None, "estimate",
                              "amd_energy hwmon driver (accumulated in software; removed from mainline in 5.13)"))
    return out


# --------------------------------------------------------------------------- battery
def battery_domains(root: str = "/sys/class/power_supply") -> list[Domain]:
    out = []
    for b in sorted(glob.glob(os.path.join(root, "BAT*"))):
        if os.path.exists(os.path.join(b, "energy_now")):
            # energy_now in µWh -> J: * 3.6e-3. Counter DECREASES while discharging,
            # the sampler records it as consumed energy via negation (see sampler).
            out.append(Domain(f"battery:{os.path.basename(b)}", "battery", "whole_system_battery",
                              os.path.join(b, "energy_now"), -3.6e-3, None, "coarse",
                              "Battery gauge: whole laptop, only while discharging (charger unplugged), "
                              "updates every few seconds; use for windows of minutes, not stages."))
    return out


def ac_online(root: str = "/sys/class/power_supply") -> bool | None:
    vals = []
    for p in glob.glob(os.path.join(root, "*")):
        if _read(os.path.join(p, "type")) == "Mains":
            v = _read(os.path.join(p, "online"))
            if v is not None:
                vals.append(v == "1")
    return any(vals) if vals else None


def battery_status(root: str = "/sys/class/power_supply") -> str | None:
    for b in sorted(glob.glob(os.path.join(root, "BAT*"))):
        s = _read(os.path.join(b, "status"))
        if s:
            return s
    return None


def select_domains(energy_cfg: dict) -> list[Domain]:
    """Choose the domains to sample according to energy.backend."""
    be = energy_cfg.get("backend", "auto")
    pc_root = energy_cfg.get("powercap_root", "/sys/class/powercap")
    hw_root = energy_cfg.get("hwmon_root", "/sys/class/hwmon")
    ps_root = energy_cfg.get("power_supply_root", "/sys/class/power_supply")
    vendor = energy_cfg.get("vendor_override") or cpu_vendor()
    cands: list[Domain] = []
    if be in ("auto", "powercap"):
        cands += powercap_domains(pc_root, vendor)
    if be == "hwmon" or (be == "auto" and not cands):
        cands += hwmon_domains(hw_root)
    if be == "battery":
        cands += battery_domains(ps_root)
    if energy_cfg.get("include_battery") and be != "battery":
        cands += battery_domains(ps_root)
    excl = set(energy_cfg.get("exclude_reliability", ["unreliable"]))
    return [d for d in cands if d.reliability not in excl and d.readable()[0]]
