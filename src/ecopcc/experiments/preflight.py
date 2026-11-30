"""Pre-flight checks before (and during) a campaign.

Origin: in the original G-PCC work one sweep ran ~1.9x slower because the
machine was in a slow state. These checks make the machine state explicit
and are repeated during the campaign.
"""
from __future__ import annotations

import glob
import os
import time

from ..energy.backends import ac_online, battery_status


def _read(p):
    try:
        return open(p).read().strip()
    except OSError:
        return None


def governors() -> list[str]:
    return sorted({g for g in (_read(p) for p in glob.glob("/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor")) if g})


def boost_state() -> str | None:
    v = _read("/sys/devices/system/cpu/cpufreq/boost")
    if v is not None:
        return "enabled" if v == "1" else "disabled"
    v = _read("/sys/devices/system/cpu/intel_pstate/no_turbo")
    if v is not None:
        return "disabled" if v == "1" else "enabled"
    return None


def energy_perf_pref() -> list[str]:
    return sorted({g for g in (_read(p) for p in glob.glob(
        "/sys/devices/system/cpu/cpu*/cpufreq/energy_performance_preference")) if g})


def platform_profile() -> str | None:
    return _read("/sys/firmware/acpi/platform_profile")


def max_temp_c() -> float | None:
    vals = []
    for z in glob.glob("/sys/class/thermal/thermal_zone*/temp"):
        v = _read(z)
        if v and v.lstrip("-").isdigit():
            vals.append(int(v) / 1000)
    for h in glob.glob("/sys/class/hwmon/hwmon*"):
        if _read(os.path.join(h, "name")) in ("k10temp", "coretemp", "zenpower"):
            for t in glob.glob(os.path.join(h, "temp*_input")):
                v = _read(t)
                if v and v.isdigit():
                    vals.append(int(v) / 1000)
    return max(vals) if vals else None


def busy_cores(seconds: float = 1.0) -> float | None:
    """Average number of busy CPU cores over `seconds`, from /proc/stat.

    Used instead of the load average to detect background activity: the 1-minute
    load average stays near 1.0 for a minute after every long single-threaded
    encode, so it cannot tell 'our previous chain' from 'someone else is busy'."""
    def snap():
        v = list(map(int, open("/proc/stat").readline().split()[1:]))
        return sum(v), v[3] + v[4]
    try:
        t0, i0 = snap()
        time.sleep(seconds)
        t1, i1 = snap()
    except OSError:
        return None
    if t1 == t0:
        return 0.0
    return (1 - (i1 - i0) / (t1 - t0)) * (os.cpu_count() or 1)


def state(ps_root: str = "/sys/class/power_supply") -> dict:
    return {"governors": governors(), "boost": boost_state(), "epp": energy_perf_pref(),
            "platform_profile": platform_profile(), "ac_online": ac_online(ps_root),
            "battery_status": battery_status(ps_root), "load1": os.getloadavg()[0],
            "busy_cores_1s": busy_cores(1.0),
            "max_temp_c": max_temp_c()}


def check(policy: dict, ps_root: str = "/sys/class/power_supply") -> tuple[dict, list[str]]:
    s = state(ps_root)
    bad = []
    g = policy.get("governor")
    if g and s["governors"] and s["governors"] != [g]:
        bad.append(f"CPU governor is {s['governors']}, required '{g}'")
    req_ac = policy.get("require_ac")
    if req_ac is True and s["ac_online"] is False:
        bad.append("charger not connected (require_ac: true)")
    if req_ac is False and s["ac_online"] is True:
        bad.append("charger connected but battery mode requested (require_ac: false)")
    mb = policy.get("max_busy_cores")
    if mb is not None and s["busy_cores_1s"] is not None and s["busy_cores_1s"] > mb:
        bad.append(f"{s['busy_cores_1s']:.2f} CPU cores busy during the 1 s check > {mb} (background activity)")
    mt = policy.get("max_temp_c")
    if mt is not None and s["max_temp_c"] is not None and s["max_temp_c"] > mt:
        bad.append(f"temperature {s['max_temp_c']:.0f} C > {mt} C (let the machine cool down)")
    return s, bad


def enforce(policy: dict, log=print, ps_root: str = "/sys/class/power_supply") -> dict:
    """Apply the on_fail policy: abort | warn | wait (until OK or max_wait_s)."""
    s, bad = check(policy, ps_root)
    mode = policy.get("on_fail", "abort")
    waited = 0.0
    while bad and mode == "wait" and waited < policy.get("max_wait_s", 600):
        log("[preflight] waiting: " + "; ".join(bad))
        time.sleep(policy.get("wait_s", 30))
        waited += policy.get("wait_s", 30)
        s, bad = check(policy, ps_root)
    s["preflight_problems"] = bad
    s["preflight_waited_s"] = waited
    if bad:
        if mode in ("abort", "wait"):
            raise RuntimeError("pre-flight failed: " + "; ".join(bad) +
                               "\n(fix the machine state, or set energy.preflight.on_fail: warn)")
        log("[preflight] WARNING: " + "; ".join(bad))
    return s
