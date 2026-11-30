import os
import threading
import time

import numpy as np
import pytest

from ecopcc.energy.backends import Domain, battery_domains, powercap_domains, select_domains
from ecopcc.energy.external import integrate_power
from ecopcc.energy.integrate import above_idle, combine_idle, idle_from_trace, window_energy
from ecopcc.energy.sampler import Sampler, Trace


def make_zone(root, idx, name, value=0, max_range=1000, sub=None):
    z = os.path.join(root, f"intel-rapl:{idx}" if sub is None else f"intel-rapl:{idx}/intel-rapl:{idx}:{sub}")
    os.makedirs(z, exist_ok=True)
    open(os.path.join(z, "name"), "w").write(name)
    open(os.path.join(z, "max_energy_range_uj"), "w").write(str(max_range))
    open(os.path.join(z, "energy_uj"), "w").write(str(value))
    return z


def test_scope_amd_vs_intel(tmp_path):
    make_zone(tmp_path, 0, "package-0")
    make_zone(tmp_path, 0, "core", sub=0)
    amd = {d.key: d for d in powercap_domains(str(tmp_path), "amd")}
    intel = {d.key: d for d in powercap_domains(str(tmp_path), "intel")}
    assert amd["powercap:package-0"].scope == "cpu_package"
    assert amd["powercap:package-0"].reliability == "estimate"
    assert amd["powercap:package-0/core"].reliability == "unreliable"
    assert intel["powercap:package-0/core"].reliability == "ok"
    sel = select_domains({"backend": "powercap", "powercap_root": str(tmp_path), "vendor_override": "amd"})
    assert [d.key for d in sel] == ["powercap:package-0"]          # unreliable core zone excluded


def test_unreadable_counter_is_reported(tmp_path):
    z = make_zone(tmp_path, 0, "package-0")
    os.chmod(os.path.join(z, "energy_uj"), 0)
    d = powercap_domains(str(tmp_path), "amd")[0]
    if os.geteuid() == 0:
        pytest.skip("root can read anything")
    ok, why = d.readable()
    assert not ok and "permission" in why


def test_no_counter_gives_no_domains(tmp_path):
    assert select_domains({"backend": "auto", "powercap_root": str(tmp_path / "none"),
                           "hwmon_root": str(tmp_path / "none")}) == []


def test_battery_scope(tmp_path):
    b = tmp_path / "BAT0"
    b.mkdir()
    (b / "energy_now").write_text("40000000")
    d = battery_domains(str(tmp_path))[0]
    assert d.scope == "whole_system_battery" and d.unit_to_j < 0


def test_sampler_handles_wraparound(tmp_path):
    z = make_zone(tmp_path, 0, "package-0", value=0, max_range=999_999)    # wraps every 1 J
    d = powercap_domains(str(tmp_path), "intel")[0]
    stop = threading.Event()

    def writer():   # 10 W simulated: 10 uJ per microsecond... written every 5 ms
        e, t0 = 0.0, time.perf_counter()
        while not stop.is_set():
            time.sleep(0.005)
            e = 10.0 * (time.perf_counter() - t0) * 1e6
            tmp = os.path.join(z, "e.tmp")
            open(tmp, "w").write(str(int(e) % 1_000_000))
            os.replace(tmp, os.path.join(z, "energy_uj"))

    th = threading.Thread(target=writer)
    th.start()
    s = Sampler([d], interval_s=0.01).start()
    time.sleep(0.6)
    s.stop()
    stop.set()
    th.join()
    tr = s.trace()
    if s.wrap_risk:
        # the host descheduled the sampler for longer than one (tiny, 0.1 s) wrap period:
        # the monitor correctly reports it; wraps cannot be checked in this run
        assert s.max_gap_s > s.min_wrap_period_s
        pytest.skip(f"sampler starved for {s.max_gap_s:.3f}s by the host; wrap risk correctly flagged")
    assert s.wraps >= 4
    p = (tr.cum_j[-1, 0] - tr.cum_j[0, 0]) / ((tr.t_mono[-1] - tr.t_mono[0]) / 1e9)
    assert 8.5 < p < 11.5


def synthetic_trace(power=5.0, dt_ms=10, n=200):
    t = (np.arange(n) * dt_ms * 1_000_000).astype(np.int64)
    cum = (power * np.arange(n) * dt_ms / 1000.0)[:, None]
    return Trace(["d"], t, t, cum, 0, dt_ms / 1000)


def test_window_interpolation_exact_for_constant_power():
    tr = synthetic_trace()
    w = window_energy(tr, 15_000_000, 515_000_000)          # 0.5 s, boundaries between samples
    assert abs(w.joules["d"] - 2.5) < 1e-9
    assert w.samples_inside == 50 and not w.below_resolution
    assert abs(w.boundary_unc_j["d"] - 0.05) < 1e-9          # half of a 0.05 J interval at each side


def test_short_window_flagged():
    tr = synthetic_trace()
    w = window_energy(tr, 11_000_000, 14_000_000, min_window_s=0.2)
    assert w.below_resolution and w.notes


def test_idle_and_above_idle():
    tr = synthetic_trace(power=4.0, n=1000)
    b = idle_from_trace(tr, 0, int(9e9))
    assert abs(b.power_w["d"] - 4.0) < 1e-9 and b.power_std_w["d"] < 1e-9
    pooled = combine_idle([b, b])
    w = window_energy(synthetic_trace(power=10.0, n=1000), 0, int(2e9))
    r = above_idle(w, pooled)["d"]
    assert abs(r["gross_j"] - 20) < 1e-9 and abs(r["above_idle_j"] - 12) < 1e-9


def test_external_meter_integration():
    t = np.arange(0, 10.0, 0.5)
    p = np.full_like(t, 20.0)
    e, n = integrate_power(t, p, 1.0, 3.0)
    assert abs(e - 40.0) < 1e-9 and n == 3
    assert np.isnan(integrate_power(t, p, -1, 3)[0])        # outside the meter log -> unavailable, not invented


def test_trace_save_load(tmp_path):
    tr = synthetic_trace()
    tr.save(str(tmp_path / "t.npz"))
    t2 = Trace.load(str(tmp_path / "t.npz"))
    assert t2.keys == ["d"] and np.array_equal(t2.cum_j, tr.cum_j)


def test_idle_pooling_excludes_contaminated_windows():
    from ecopcc.energy.integrate import IdleBaseline
    b = [IdleBaseline({"d": v}, {"d": 0.1}, 20) for v in (4.5, 4.6, 4.4, 16.5, 4.5)]
    pooled = combine_idle(b)
    assert abs(pooled.power_w["d"] - 4.5) < 1e-9 and pooled.excluded["d"] == 1


def test_busy_cores_measurement():
    from ecopcc.experiments.preflight import busy_cores
    v = busy_cores(0.2)
    assert v is None or 0.0 <= v <= (os.cpu_count() or 1) + 0.01


def test_wrap_risk_flag_when_gap_exceeds_wrap_period():
    d = Domain("k", "powercap", "cpu_package", "/dev/null", 1e-6, 999_999, "ok")
    s = Sampler([d], interval_s=0.001, max_power_w=10.0)       # wrap period 0.1 s at 10 W
    s.max_gap_s = 0.5
    assert s.wrap_risk
