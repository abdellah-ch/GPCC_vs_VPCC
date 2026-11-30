"""Detect and characterise the energy counters of THIS machine.

`ecopcc detect-energy` prints and saves a report answering:
  1. which counters exist (powercap/RAPL, amd_energy hwmon, battery, perf events);
  2. their scope (CPU package, cores, DRAM, whole system);
  3. whether they are readable (permissions);
  4. their effective update period and energy quantum (measured, not assumed);
  5. whether they behave sanely (a busy-loop raises package power, idle power is plausible).
Nothing is labelled 'whole system' unless it really is (battery or external meter).
"""
from __future__ import annotations

import json
import os
import platform
import time

import numpy as np

from ..core.proc import run_capture
from .backends import (Domain, ac_online, battery_domains, battery_status, cpu_model, cpu_vendor,
                       hwmon_domains, powercap_domains)


def measure_update_period(d: Domain, duration_s: float = 0.6) -> dict:
    """Poll a counter as fast as possible; report how often its value changes."""
    t_end = time.perf_counter() + duration_s
    last, changes, quanta = None, [], []
    while time.perf_counter() < t_end:
        try:
            v = d.read_raw()
        except OSError:
            break
        t = time.perf_counter()
        if last is not None and v != last[1]:
            changes.append(t)
            quanta.append(abs(v - last[1]))
        last = (t, v)
    if len(changes) < 3:
        return {"update_period_s": None, "quantum_j": None,
                "note": "counter changed fewer than 3 times; period not measurable here"}
    dt = np.diff(changes)
    return {"update_period_s": float(np.median(dt)), "update_period_p90_s": float(np.percentile(dt, 90)),
            "quantum_j": float(min(quanta) * abs(d.unit_to_j)), "changes": len(changes)}


def _busy(seconds: float):
    t = time.perf_counter() + seconds
    x = 0
    while time.perf_counter() < t:
        x += 1
    return x


def sanity_check(d: Domain, seconds: float = 3.0) -> dict:
    """Idle vs single-core busy loop: package power must rise under load."""
    def power(fn):
        a, t0 = d.read_raw(), time.perf_counter()
        fn()
        b, t1 = d.read_raw(), time.perf_counter()
        delta = b - a
        if delta < 0 and d.max_raw:
            delta += d.max_raw + 1
        return delta * d.unit_to_j / (t1 - t0)
    p_idle = power(lambda: time.sleep(seconds))
    p_busy = power(lambda: _busy(seconds))
    return {"idle_w": p_idle, "busy_1core_w": p_busy, "rises_under_load": p_busy > p_idle * 1.05}


def perf_events() -> dict:
    rc, out = run_capture(["perf", "list", "power"], timeout_s=20)
    if rc != 0:
        return {"available": False, "note": "perf not installed or not permitted (linux-tools-$(uname -r))"}
    evs = sorted({tok for line in out.splitlines() for tok in line.split() if tok.startswith("power/")})
    return {"available": bool(evs), "events": evs,
            "note": "perf power/energy-pkg/ reads the same RAPL MSR; use it as a cross-check, not a second sensor"}


def detect(energy_cfg: dict | None = None, quick: bool = False) -> dict:
    energy_cfg = energy_cfg or {}
    vendor = energy_cfg.get("vendor_override") or cpu_vendor()
    rep = {
        "cpu_vendor": vendor, "cpu_model": cpu_model(), "kernel": platform.release(),
        "ac_online": ac_online(energy_cfg.get("power_supply_root", "/sys/class/power_supply")),
        "battery_status": battery_status(energy_cfg.get("power_supply_root", "/sys/class/power_supply")),
        "domains": [], "perf": None if quick else perf_events(), "verdict": [],
    }
    doms = (powercap_domains(energy_cfg.get("powercap_root", "/sys/class/powercap"), vendor)
            + hwmon_domains(energy_cfg.get("hwmon_root", "/sys/class/hwmon"))
            + battery_domains(energy_cfg.get("power_supply_root", "/sys/class/power_supply")))
    for d in doms:
        ok, why = d.readable()
        e = {"key": d.key, "scope": d.scope, "path": d.path, "reliability": d.reliability, "note": d.note,
             "readable": ok, "problem": why,
             "wrap_range_j": d.max_raw * abs(d.unit_to_j) if d.max_raw else None}
        if ok and not quick and d.backend != "battery":
            e.update(measure_update_period(d))
            if d.scope == "cpu_package":
                e["sanity"] = sanity_check(d)
        rep["domains"].append(e)
    v = rep["verdict"]
    pk = [e for e in rep["domains"] if e["scope"] == "cpu_package"]
    if not pk:
        v.append("NO CPU package counter found: energy will be recorded as unavailable "
                 "(an external meter can still be added after a run with `ecopcc attach-external`).")
    elif not any(e["readable"] for e in pk):
        v.append("CPU package counter exists but is not readable: run scripts/setup_energy_permissions.sh")
    else:
        e = next(e for e in pk if e["readable"])
        if vendor in ("amd", "hygon"):
            v.append(f"{e['key']} is valid on this AMD CPU: since Linux 5.11 the powercap driver exposes AMD "
                     "Zen RAPL MSRs under the historical 'intel-rapl' name. It is a MODEL-BASED estimate of "
                     "the CPU package/SoC (no DRAM domain), so report it as 'CPU package energy (AMD RAPL "
                     "estimate)', never as laptop energy.")
        s = e.get("sanity")
        if s and not s["rises_under_load"]:
            v.append("WARNING: package power did not rise under a busy loop - counter may be broken/frozen.")
    if any(e["scope"] == "cpu_cores" and e["reliability"] == "unreliable" for e in rep["domains"]):
        v.append("The powercap 'core' zone is excluded on AMD (known to under-report).")
    if rep["ac_online"] is False:
        v.append("Running on battery: CPU governor/boost behaviour may differ from AC; record it.")
    v.append("Whole-laptop energy needs either the battery gauge (unplugged, long windows) "
             "or an external meter (`ecopcc attach-external`, see docs/energy_measurement.md).")
    return rep


def save_report(rep: dict, path: str):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        json.dump(rep, f, indent=2)
